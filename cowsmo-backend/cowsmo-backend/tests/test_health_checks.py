import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from pymongo.errors import PyMongoError

from app import main


class HealthCheckTests(unittest.IsolatedAsyncioTestCase):
    @staticmethod
    def fake_app(indexes_ready=True):
        return SimpleNamespace(state=SimpleNamespace(
            mongo_indexes_ready=indexes_ready,
            dependency_status={},
        ))

    @staticmethod
    async def inline_threadpool(function, *args):
        return function(*args)

    def test_liveness_does_not_call_external_dependencies(self):
        with (
            patch.object(main, "check_mongodb", side_effect=AssertionError("must not probe")),
            patch.object(main, "check_mysql", side_effect=AssertionError("must not probe")),
        ):
            response = main.health_live()
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"alive", response.body)

    async def test_readiness_returns_ready_when_required_dependencies_work(self):
        app = self.fake_app()
        with (
            patch.object(main, "run_in_threadpool", side_effect=self.inline_threadpool),
            patch.object(main, "check_mongodb", return_value=True),
            patch.object(main, "check_mysql", return_value=True),
            patch.object(main, "check_rate_limiter_storage", return_value=True),
        ):
            ready, services = await main.readiness_report(app)
        self.assertTrue(ready)
        self.assertEqual(services["mongodb"], "available")
        self.assertEqual(services["mysql"], "available")
        self.assertEqual(services["rate_limiter"], "available")

    async def test_ready_endpoint_uses_503_when_report_is_degraded(self):
        app = self.fake_app()
        request = SimpleNamespace(app=app)
        with patch.object(main, "readiness_report", new=AsyncMock(return_value=(False, {
            "mongodb": "available", "mysql": "unavailable",
            "mongodb_indexes": "ready", "rate_limiter": "available",
        }))):
            response = await main.health_ready(request)
        self.assertEqual(response.status_code, 503)
        self.assertIn(b"degraded", response.body)

    async def test_ready_endpoint_returns_200_when_every_dependency_is_ready(self):
        request = SimpleNamespace(app=self.fake_app())
        with patch.object(main, "readiness_report", new=AsyncMock(return_value=(True, {
            "mongodb": "available", "mysql": "available",
            "mongodb_indexes": "ready", "rate_limiter": "available",
            "email_configuration": "configured",
        }))):
            response = await main.health_ready(request)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"ready", response.body)

    async def test_startup_does_not_abort_when_mongodb_is_offline(self):
        app = self.fake_app(indexes_ready=False)
        async with (
            patch.object(main, "run_in_threadpool", side_effect=self.inline_threadpool),
            patch.object(main, "check_mongodb", side_effect=RuntimeError("private connection details")),
            patch.object(main.mysql_engine, "dispose"),
            patch.object(main.mongo_client, "close"),
        ):
            async with main.lifespan(app):
                await asyncio.sleep(0)
                self.assertFalse(app.state.mongo_indexes_ready)

    async def test_readiness_is_degraded_when_mysql_is_unavailable(self):
        app = self.fake_app()
        with (
            patch.object(main, "run_in_threadpool", side_effect=self.inline_threadpool),
            patch.object(main, "check_mongodb", return_value=True),
            patch.object(main, "check_mysql", side_effect=RuntimeError("private connection details")),
            patch.object(main, "check_rate_limiter_storage", return_value=True),
        ):
            ready, services = await main.readiness_report(app)
        self.assertFalse(ready)
        self.assertEqual(services["mysql"], "unavailable")
        self.assertNotIn("private connection details", repr(services))

    async def test_mongodb_failure_marks_rate_limiter_unavailable(self):
        app = self.fake_app()
        with (
            patch.object(main, "run_in_threadpool", side_effect=self.inline_threadpool),
            patch.object(main, "check_mongodb", side_effect=RuntimeError("offline")),
            patch.object(main, "check_mysql", return_value=True),
            patch.object(main, "check_rate_limiter_storage") as check_limiter,
        ):
            ready, services = await main.readiness_report(app)
        self.assertFalse(ready)
        self.assertEqual(services["mongodb"], "unavailable")
        self.assertEqual(services["rate_limiter"], "unavailable")
        check_limiter.assert_not_called()

    async def test_rate_limiter_storage_failure_blocks_readiness(self):
        app = self.fake_app()
        with (
            patch.object(main, "run_in_threadpool", side_effect=self.inline_threadpool),
            patch.object(main, "check_mongodb", return_value=True),
            patch.object(main, "check_mysql", return_value=True),
            patch.object(main, "check_rate_limiter_storage", side_effect=RuntimeError("storage offline")),
        ):
            ready, services = await main.readiness_report(app)
        self.assertFalse(ready)
        self.assertEqual(services["rate_limiter"], "unavailable")

    async def test_readiness_recovers_after_a_dependency_returns(self):
        app = self.fake_app()
        with (
            patch.object(main, "run_in_threadpool", side_effect=self.inline_threadpool),
            patch.object(main, "check_mongodb", return_value=True),
            patch.object(main, "check_mysql", side_effect=[RuntimeError("offline"), True]),
            patch.object(main, "check_rate_limiter_storage", return_value=True),
        ):
            first_ready, _ = await main.readiness_report(app)
            second_ready, services = await main.readiness_report(app)
        self.assertFalse(first_ready)
        self.assertTrue(second_ready)
        self.assertEqual(services["mysql"], "available")

    async def test_missing_mongo_indexes_blocks_readiness(self):
        app = self.fake_app(indexes_ready=False)
        with (
            patch.object(main, "run_in_threadpool", side_effect=self.inline_threadpool),
            patch.object(main, "check_mongodb", return_value=True),
            patch.object(main, "check_mysql", return_value=True),
            patch.object(main, "check_rate_limiter_storage") as check_limiter,
        ):
            ready, services = await main.readiness_report(app)
        self.assertFalse(ready)
        self.assertEqual(services["mongodb_indexes"], "not_ready")
        check_limiter.assert_not_called()

    async def test_shutdown_disposes_database_clients(self):
        app = self.fake_app(indexes_ready=False)
        async with (
            patch.object(main, "run_in_threadpool", side_effect=self.inline_threadpool),
            patch.object(main, "check_mongodb", return_value=True),
            patch.object(main, "create_indexes") as create_indexes,
            patch.object(main.mysql_engine, "dispose") as dispose_mysql,
            patch.object(main.mongo_client, "close") as close_mongo,
        ):
            async with main.lifespan(app):
                await asyncio.sleep(0)
            create_indexes.assert_called_once()
            dispose_mysql.assert_called_once()
            close_mongo.assert_called_once()

    async def test_database_error_handler_does_not_return_exception_text(self):
        response = await main.mongodb_error_handler(None, PyMongoError("mongodb://user:password@host"))
        self.assertEqual(response.status_code, 503)
        self.assertNotIn(b"password", response.body)

    async def test_internal_error_handler_returns_generic_500(self):
        response = await main.internal_error_handler(None, RuntimeError("private stack and secret"))
        self.assertEqual(response.status_code, 500)
        self.assertNotIn(b"secret", response.body)


if __name__ == "__main__":
    unittest.main()

import asyncio
import json
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import FastAPI, HTTPException

from app.api.v1.social import (
    add_favorite, create_player_social_post, create_social_comment, hide_social_content, like_social_post,
    list_social_comments, list_social_posts, report_social_content, unlike_social_post,
)
from app.api.v1.profiles import get_social_activity
from app.core.social_visibility import visible_social_posts
from app.core.websocket_manager import ConnectionManager
from app.core.dependencies import get_current_user
from app.main import websocket_endpoint
from app.api.v1.social import router as social_router
from app.schemas import FavoriteCreate, SocialCommentCreate, SocialHideCreate, SocialPostCreate, SocialReportCreate


class SocialRealtimeTests(unittest.IsolatedAsyncioTestCase):
    async def test_comment_reaches_two_authenticated_websocket_connections(self):
        app = FastAPI()
        app.include_router(social_router)
        app.add_api_websocket_route("/ws", websocket_endpoint)
        app.dependency_overrides[get_current_user] = lambda: {"_id": "owner"}
        posts = MagicMock()
        posts.find_one.return_value = {"_id": "post-1", "author_id": "owner", "privacy": "public"}
        posts.update_one.return_value.matched_count = 1
        comments = MagicMock()
        profiles = MagicMock()
        profiles.find_one.return_value = {"display_name": "Jugador"}
        users = MagicMock()
        users.find_one.return_value = {"_id": "owner", "role": "user"}

        async def open_socket():
            incoming, outgoing = asyncio.Queue(), asyncio.Queue()
            scope = {
                "type": "websocket", "asgi": {"version": "3.0"}, "scheme": "ws",
                "path": "/ws", "raw_path": b"/ws", "query_string": b"",
                "headers": [], "client": ("127.0.0.1", 1), "server": ("test", 80),
                "subprotocols": [],
            }
            task = asyncio.create_task(app(scope, incoming.get, outgoing.put))
            await incoming.put({"type": "websocket.connect"})
            self.assertEqual((await asyncio.wait_for(outgoing.get(), 2))["type"], "websocket.accept")
            await incoming.put({"type": "websocket.receive", "text": json.dumps({"type": "authenticate", "token": "test"})})
            self.assertEqual(json.loads((await asyncio.wait_for(outgoing.get(), 2))["text"])["type"], "authenticated")
            return incoming, outgoing, task

        with (
            patch("app.main.db", SimpleNamespace(users=users)),
            patch("app.main.decode_access_token", return_value={"sub": "owner"}),
            patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts, social_comments=comments, profiles=profiles)),
            patch("app.api.v1.social.ensure_reputation_initialized", return_value=100),
        ):
            first = await open_socket()
            second = await open_socket()
            incoming, outgoing = asyncio.Queue(), asyncio.Queue()
            body = json.dumps({"text": "Hola"}).encode()
            await incoming.put({"type": "http.request", "body": body, "more_body": False})
            scope = {
                "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
                "method": "POST", "scheme": "http", "path": "/social/posts/post-1/comments",
                "raw_path": b"/social/posts/post-1/comments", "query_string": b"",
                "headers": [(b"content-type", b"application/json")],
                "client": ("127.0.0.1", 1), "server": ("test", 80),
            }
            await asyncio.wait_for(app(scope, incoming.get, outgoing.put), 2)
            self.assertEqual((await outgoing.get())["status"], 201)
            expected = {"type": "social.comments.changed", "post_id": "post-1"}
            for socket in (first, second):
                message = await asyncio.wait_for(socket[1].get(), 2)
                self.assertEqual(json.loads(message["text"]), expected)
                await socket[0].put({"type": "websocket.disconnect", "code": 1000})
                await asyncio.wait_for(socket[2], 2)

    async def test_broadcast_reaches_each_connected_session(self):
        manager = ConnectionManager()
        received = asyncio.Event()
        messages = []

        class Socket:
            async def accept(self):
                pass

            async def send_json(self, message):
                messages.append(message)
                if len(messages) == 2:
                    received.set()

        await manager.connect("first", Socket())
        await manager.connect("second", Socket())
        event = {"type": "social.comments.changed", "post_id": "post-1"}
        await asyncio.to_thread(manager.publish_broadcast, event)
        await asyncio.wait_for(received.wait(), timeout=2)
        self.assertEqual(messages, [event, event])


class SocialFeedTests(unittest.TestCase):
    def test_feed_includes_all_country_regions_and_prioritizes_user_region(self):
        created_at = datetime.now(timezone.utc)
        posts = MagicMock()
        posts.aggregate.return_value = [
            {
                "_id": "same-region",
                "zone": "green",
                "country": "México",
                "region": "Yucatán",
                "language": "Español",
                "created_at": created_at,
                "updated_at": created_at,
                "category": "Conservación",
                "content": "Publicación de mi región",
                "status": "published",
            },
            {
                "_id": "other-region",
                "zone": "green",
                "country": "México",
                "region": "Jalisco",
                "language": "Español",
                "created_at": created_at,
                "updated_at": created_at,
                "category": "Conservación",
                "content": "Publicación de otra región",
                "status": "published",
            },
        ]
        hidden_items = MagicMock()
        hidden_items.find.return_value = []
        likes = MagicMock()
        likes.find.return_value = []
        database = SimpleNamespace(
            social_posts=posts,
            hidden_social_items=hidden_items,
            social_likes=likes,
        )

        with patch("app.api.v1.social.db", database):
            result = list_social_posts(
                country="México",
                region="Yucatán",
                language="Español",
                user={"_id": "reader-1"},
            )

        pipeline = posts.aggregate.call_args.args[0]
        self.assertEqual(pipeline[0]["$match"]["country"], "México")
        self.assertEqual(pipeline[0]["$match"]["language"], "Español")
        self.assertEqual(pipeline[0]["$match"]["$or"], visible_social_posts("reader-1")["$or"])
        self.assertNotIn("region", pipeline[0]["$match"])
        self.assertEqual(
            pipeline[1]["$addFields"]["_region_priority"]["$cond"],
            [{"$eq": ["$region", "Yucatán"]}, 0, 1],
        )
        self.assertEqual(
            pipeline[2]["$sort"],
            {"_region_priority": 1, "created_at": -1},
        )
        self.assertEqual([item["id"] for item in result["items"]], ["same-region", "other-region"])

    def test_visibility_query_allows_legacy_public_and_owner_private(self):
        branches = visible_social_posts("owner")["$or"]
        self.assertIn({"privacy": "public"}, branches)
        self.assertIn({"privacy": {"$exists": False}}, branches)
        self.assertIn({"privacy": "private", "author_id": "owner"}, branches)
        self.assertNotIn({"privacy": "private"}, branches)

    def test_comments_require_visible_post(self):
        posts = MagicMock()
        posts.find_one.return_value = None
        comments = MagicMock()
        with patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts, social_comments=comments)):
            with self.assertRaises(HTTPException) as error:
                list_social_comments("post-1", user={"_id": "reader"})
        self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(posts.find_one.call_args.args[0]["$or"], visible_social_posts("reader")["$or"])
        comments.find.assert_not_called()

    def test_comment_total_is_not_limited_to_the_page_size(self):
        posts = MagicMock()
        posts.find_one.return_value = {"_id": "post-1"}
        comments = MagicMock()
        comments.find.return_value.sort.return_value.limit.return_value = []
        comments.count_documents.return_value = 250
        with patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts, social_comments=comments)):
            result = list_social_comments("post-1", limit=200, user={"_id": "reader"})
        self.assertEqual(result["total"], 250)

    def test_comment_events_respect_post_privacy(self):
        for privacy in ("public", "private"):
            for parent_id in (None, "parent"):
                with self.subTest(privacy=privacy, parent_id=parent_id):
                    posts = MagicMock()
                    posts.find_one.return_value = {"_id": "post-1", "author_id": "owner", "privacy": privacy}
                    posts.update_one.return_value.matched_count = 1
                    comments = MagicMock()
                    comments.find_one.return_value = {"_id": "parent"}
                    profiles = MagicMock()
                    profiles.find_one.return_value = {"display_name": "Jugador"}
                    database = SimpleNamespace(social_posts=posts, social_comments=comments, profiles=profiles)
                    with (
                        patch("app.api.v1.social.db", database),
                        patch("app.api.v1.social.ensure_reputation_initialized", return_value=100),
                        patch("app.api.v1.social.connection_manager") as manager,
                    ):
                        create_social_comment(
                            "post-1", SocialCommentCreate(text="Hola", parent_comment_id=parent_id),
                            user={"_id": "owner"},
                        )
                    event = {"type": "social.comments.changed", "post_id": "post-1"}
                    if privacy == "private":
                        manager.publish_personal.assert_called_once_with("owner", event)
                        manager.publish_broadcast.assert_not_called()
                    else:
                        manager.publish_broadcast.assert_called_once_with(event)
                        manager.publish_personal.assert_not_called()

    def test_create_private_post_persists_privacy_and_author(self):
        posts = MagicMock()
        profiles = MagicMock()
        profiles.find_one.return_value = {"display_name": "Explorador"}
        data = SocialPostCreate(
            zone="green", privacy="private", country="México", region="Yucatán",
            language="Español", category="Naturaleza", content="Mi publicación",
        )
        with (
            patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts, profiles=profiles)),
            patch("app.api.v1.social.ensure_reputation_initialized", return_value=100),
            patch("app.api.v1.social.record_user_activity"),
        ):
            result = create_player_social_post(data, user={"_id": "owner"})
        self.assertEqual(posts.insert_one.call_args.args[0]["privacy"], "private")
        self.assertEqual(posts.insert_one.call_args.args[0]["author_id"], "owner")
        self.assertEqual(result["privacy"], "private")

    def test_saved_activity_queries_only_visible_posts(self):
        for section, collection_name, id_field in (
            ("likes", "social_likes", "post_id"),
            ("favorites", "favorites", "target_id"),
        ):
            with self.subTest(section=section):
                saved = MagicMock()
                saved.find.return_value.sort.return_value.limit.return_value = [{id_field: "post-1"}]
                posts = MagicMock()
                posts.find.return_value = []
                database = SimpleNamespace(social_posts=posts, **{collection_name: saved})
                with patch("app.api.v1.profiles.db", database):
                    result = get_social_activity(section=section, user={"_id": "reader"})
                self.assertEqual(result["items"], [])
                self.assertEqual(posts.find.call_args.args[0]["$or"], visible_social_posts("reader")["$or"])

    def test_post_actions_reject_inaccessible_post(self):
        user = {"_id": "reader"}
        cases = [
            lambda: create_social_comment("post-1", SocialCommentCreate(text="Hola"), user=user),
            lambda: like_social_post("post-1", user=user),
            lambda: unlike_social_post("post-1", user=user),
            lambda: hide_social_content("post-1", SocialHideCreate(scope="post"), user=user),
            lambda: report_social_content("post-1", SocialReportCreate(target="post", reason="Motivo"), user=user),
            lambda: add_favorite(FavoriteCreate(target_type="post", target_id="post-1"), user=user),
        ]
        for action in cases:
            with self.subTest(action=action):
                posts = MagicMock()
                posts.find_one.return_value = None
                with patch("app.api.v1.social.db", SimpleNamespace(social_posts=posts)):
                    with self.assertRaises(HTTPException) as error:
                        action()
                self.assertEqual(error.exception.status_code, 404)
                self.assertEqual(posts.find_one.call_args.args[0]["$or"], visible_social_posts("reader")["$or"])


if __name__ == "__main__":
    unittest.main()

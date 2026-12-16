import unittest

from app.api.v1.social import list_social_locations
from app.core.social_locations import SOCIAL_LOCATIONS, build_location_seed_posts
from app.schemas import SocialPostCreate


class SocialLocationsTests(unittest.TestCase):
    def test_location_catalog_is_exposed_as_dropdown_options(self):
        response = list_social_locations()
        self.assertEqual(
            {country["name"]: country["regions"] for country in response["countries"]},
            SOCIAL_LOCATIONS,
        )

    def test_seed_contains_both_zones_and_languages_for_every_location(self):
        posts = build_location_seed_posts()
        keys = {
            (post["country"], post["region"], post["zone"], post["language"])
            for post in posts
        }
        expected = {
            (country, region, zone, language)
            for country, regions in SOCIAL_LOCATIONS.items()
            for region in regions
            for zone in ("green", "blue")
            for language in ("Español", "English")
        }
        self.assertEqual(keys, expected)
        self.assertEqual(len(posts), len(expected))
        self.assertEqual(len({post["content"] for post in posts}), len(posts))
        self.assertGreater(
            len({post["category"] for post in posts if post["zone"] == "green" and post["language"] == "Español"}),
            1,
        )
        self.assertTrue(
            all(
                "cowsmo" in post["content"].lower()
                for post in posts
                if post["zone"] == "blue"
            )
        )

    def test_social_post_rejects_region_not_belonging_to_country(self):
        with self.assertRaises(ValueError):
            SocialPostCreate(
                zone="green",
                country="México",
                region="Antioquia",
                language="Español",
                category="Conservación",
                content="Actividad comunitaria de prueba.",
            )


if __name__ == "__main__":
    unittest.main()

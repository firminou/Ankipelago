import json
import tempfile
import unittest
import zipimport
from pathlib import Path
from zipfile import ZipFile

from study_manual import TEMPLATE_DIR, create_manual, write_apworld


class CreateManualTests(unittest.TestCase):
    def test_creates_one_location_and_progression_item_per_day(self):
        documents = create_manual(28)

        self.assertEqual(len(documents["data/items.json"]["data"]), 28)
        self.assertEqual(len(documents["data/locations.json"]["data"]), 28)
        self.assertEqual(
            documents["data/game.json"]["game"],
            "Anki",
        )
        self.assertEqual(
            documents["data/game.json"]["creator"],
            "furman314",
        )
        self.assertEqual(
            documents["data/items.json"]["data"][0],
            {"name": "Anki - Day 1 Complete", "progression": True},
        )

    def test_locations_gate_each_day_and_last_day_is_goal(self):
        locations = create_manual(3)["data/locations.json"]["data"]

        self.assertNotIn("requires", locations[0])
        self.assertEqual(locations[1]["requires"], "|Anki - Day 1 Complete|")
        self.assertEqual(locations[2]["requires"], "|Anki - Day 2 Complete|")
        self.assertTrue(locations[2]["victory"])
        self.assertNotIn("victory", locations[0])
        self.assertNotIn("victory", locations[1])

    def test_single_day_world_is_immediately_winnable(self):
        locations = create_manual(1)["data/locations.json"]["data"]

        self.assertEqual(len(locations), 1)
        self.assertTrue(locations[0]["victory"])
        self.assertNotIn("requires", locations[0])

    def test_rejects_non_positive_day_count(self):
        with self.assertRaises(ValueError):
            create_manual(0)


class WriteApworldTests(unittest.TestCase):
    def test_builds_importable_apworld_from_template(self):
        documents = create_manual(3)
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "anki.apworld"
            write_apworld(output_path, documents, TEMPLATE_DIR)

            with ZipFile(output_path) as archive:
                names = set(archive.namelist())
                self.assertIn("anki/__init__.py", names)
                self.assertIn("anki/data/game.json", names)
                self.assertFalse(any(name.startswith("stable/") for name in names))

                game = json.loads(archive.read("anki/data/game.json"))
                items = json.loads(archive.read("anki/data/items.json"))
                locations = json.loads(archive.read("anki/data/locations.json"))
                events = json.loads(archive.read("anki/data/events.json"))
                categories = json.loads(archive.read("anki/data/categories.json"))
                regions = json.loads(archive.read("anki/data/regions.json"))

            self.assertEqual(game["game"], "Anki")
            self.assertEqual(game["creator"], "furman314")
            self.assertEqual(len(items["data"]), 3)
            self.assertEqual(len(locations["data"]), 3)
            self.assertTrue(locations["data"][-1]["victory"])
            self.assertEqual(events["data"], [])
            self.assertNotIn("Example Logic only category", categories)
            self.assertNotIn("ExampleRegion", regions)
            self.assertIsNotNone(
                zipimport.zipimporter(str(output_path)).find_spec("worlds.anki")
            )

    def test_refuses_to_overwrite_without_force(self):
        documents = create_manual(1)
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "anki.apworld"
            write_apworld(output_path, documents, TEMPLATE_DIR)

            with self.assertRaises(FileExistsError):
                write_apworld(output_path, documents, TEMPLATE_DIR)

            write_apworld(output_path, documents, TEMPLATE_DIR, force=True)


if __name__ == "__main__":
    unittest.main()

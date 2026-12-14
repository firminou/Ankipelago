import json
import tempfile
import unittest
from pathlib import Path

from study_manual import create_manual, default_output_dir, write_manual


class CreateManualTests(unittest.TestCase):
    def test_default_output_directory_has_unique_eight_character_suffix(self):
        first = default_output_dir()
        second = default_output_dir()

        self.assertRegex(first.name, r"^study_manual_[0-9a-f]{8}$")
        self.assertRegex(second.name, r"^study_manual_[0-9a-f]{8}$")
        self.assertNotEqual(first, second)

    def test_creates_one_location_and_progression_item_per_day(self):
        documents = create_manual(28, "Study Manual", "Ankipelago")

        self.assertEqual(documents["game.json"], {
            "game": "Study Manual",
            "creator": "Ankipelago",
        })
        self.assertEqual(len(documents["items.json"]), 28)
        self.assertEqual(len(documents["locations.json"]), 28)
        self.assertEqual(documents["items.json"][0], {
            "name": "Study Day 1 Complete",
            "progression": True,
        })

    def test_locations_gate_each_day_and_last_day_is_goal(self):
        locations = create_manual(3, "Study Manual", "Ankipelago")["locations.json"]

        self.assertNotIn("requires", locations[0])
        self.assertEqual(locations[1]["requires"], "|Study Day 1 Complete|")
        self.assertEqual(locations[2]["requires"], "|Study Day 2 Complete|")
        self.assertTrue(locations[2]["victory"])
        self.assertNotIn("victory", locations[0])
        self.assertNotIn("victory", locations[1])

    def test_single_day_world_is_immediately_winnable(self):
        documents = create_manual(1, "Study Manual", "Ankipelago")

        self.assertEqual(len(documents["locations.json"]), 1)
        self.assertTrue(documents["locations.json"][0]["victory"])
        self.assertNotIn("requires", documents["locations.json"][0])

    def test_rejects_non_positive_day_count(self):
        with self.assertRaises(ValueError):
            create_manual(0, "Study Manual", "Ankipelago")


class WriteManualTests(unittest.TestCase):
    def test_writes_json_and_refuses_overwrite_without_force(self):
        documents = create_manual(1, "Study Manual", "Ankipelago")
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            write_manual(output_dir, documents)

            with (output_dir / "locations.json").open(encoding="utf-8") as file:
                self.assertEqual(json.load(file), documents["locations.json"])

            with self.assertRaises(FileExistsError):
                write_manual(output_dir, documents)

            write_manual(output_dir, documents, force=True)


if __name__ == "__main__":
    unittest.main()

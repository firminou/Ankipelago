#!/usr/bin/env python3
"""Build an Anki Manual for Archipelago APWorld from the supplied template."""

import argparse
import json
import os
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any
from zipfile import ZIP_DEFLATED, ZipFile


TEMPLATE_DIR = Path(__file__).resolve().parent / "template_apworld"
SCHEMA_BASE = (
    "https://github.com/ManualForArchipelago/Manual/raw/main/schemas/"
)
GAME_NAME = "Anki"


def positive_integer(value: str) -> int:
    """Parse a positive integer for argparse."""
    try:
        days = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a whole number") from error
    if days < 1:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return days


def prompt_for_days() -> int:
    """Prompt until the user supplies a positive whole number of days."""
    while True:
        answer = input("How many days do you want to study? ")
        try:
            return positive_integer(answer)
        except argparse.ArgumentTypeError as error:
            print(f"Please enter a positive whole number ({error}).")


def slot_name_argument(value: str) -> str:
    """Validate and normalize a player slot name."""
    slot_name = value.strip()
    if not slot_name:
        raise argparse.ArgumentTypeError("slot name cannot be empty")
    return slot_name


def prompt_for_slot_name() -> str:
    """Prompt until the user supplies a non-empty player slot name."""
    while True:
        answer = input("What name should this player slot use? ")
        try:
            return slot_name_argument(answer)
        except argparse.ArgumentTypeError as error:
            print(f"Please enter a slot name ({error}).")


def create_player_yaml(slot_name: str) -> str:
    """Create the Archipelago player YAML for this Manual world."""
    normalized_name = slot_name.strip()
    if not normalized_name:
        raise ValueError("slot name cannot be empty")
    return (
        f"name: {json.dumps(normalized_name)}\n"
        "description: Generated Anki Manual player settings\n\n"
        f"game: {GAME_NAME}\n\n"
        f"{GAME_NAME}:\n"
        "    progression_balancing: 50\n"
        "    accessibility: items\n"
        "    non_local_items:\n"
        "        - Anki Day\n"
    )


def create_manual(days: int) -> dict[str, Any]:
    """Build Manual data documents for the requested study duration."""
    if days < 1:
        raise ValueError("days must be greater than zero")

    items = [
        {"name": "Anki Day", "count": days - 1, "progression": True},
        {"name": "Done Studying", "count": 1, "progression": True},
    ]
    locations = []
    for day in range(1, days + 1):
        location: dict[str, Any] = {"name": f"Anki - Day {day}"}
        if day > 1:
            location["requires"] = f"|Anki Day: {day - 1}|"
        if day == days:
            location["place_item"] = ["Done Studying"]
        locations.append(location)
    locations.append(
        {
            "name": "Done Studying",
            "requires": "|Done Studying|",
            "victory": True,
        }
    )

    return {
        "data/game.json": {
            "$schema": f"{SCHEMA_BASE}Manual.game.schema.json",
            "game": "Anki",
            "creator": "furman314",
        },
        "data/items.json": {
            "$schema": f"{SCHEMA_BASE}Manual.items.schema.json",
            "data": items,
        },
        "data/locations.json": {
            "$schema": f"{SCHEMA_BASE}Manual.locations.schema.json",
            "data": locations,
        },
        "data/regions.json": {
            "$schema": f"{SCHEMA_BASE}Manual.regions.schema.json",
        },
        "data/categories.json": {
            "$schema": f"{SCHEMA_BASE}Manual.categories.schema.json",
        },
        "data/events.json": {
            "$schema": f"{SCHEMA_BASE}Manual.events.schema.json",
            "data": [],
        },
        "data/options.json": {
            "$schema": f"{SCHEMA_BASE}Manual.options.schema.json",
            "core": {},
            "user": {},
        },
        "data/meta.json": {
            "$schema": f"{SCHEMA_BASE}Manual.meta.schema.json",
            "docs": {
                "apworld_description": [
                    "An Anki study plan represented as a Manual for Archipelago world.",
                    "Each checked study day unlocks the next day's location.",
                ],
            },
        },
    }


def _json_bytes(document: Any) -> bytes:
    return (json.dumps(document, indent=2, ensure_ascii=True) + "\n").encode("utf-8")


def write_apworld(
    output_path: Path,
    documents: dict[str, Any],
    slot_name: str,
    template_dir: Path = TEMPLATE_DIR,
    force: bool = False,
) -> None:
    """Package the template and write its matching player YAML."""
    if not template_dir.is_dir() or not (template_dir / "__init__.py").is_file():
        raise FileNotFoundError(
            f"Manual APWorld template not found or incomplete: {template_dir}"
        )
    if output_path.suffix != ".apworld":
        raise ValueError("output filename must end in .apworld")
    package_name = output_path.stem
    if not package_name.isidentifier():
        raise ValueError("APWorld filename must be a valid Python package name")

    yaml_path = output_path.with_suffix(".yaml")
    conflicts = [path for path in (output_path, yaml_path) if path.exists()]
    if conflicts and not force:
        names = ", ".join(str(path) for path in conflicts)
        raise FileExistsError(
            f"refusing to overwrite existing file(s): {names}; use --force to replace them"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output_path.parent) as temp_dir:
        archive_path = Path(temp_dir) / output_path.name
        yaml_temp_path = Path(temp_dir) / yaml_path.name
        with ZipFile(archive_path, "w", compression=ZIP_DEFLATED) as archive:
            written_data_files = set()
            for source_path in sorted(template_dir.rglob("*")):
                if not source_path.is_file():
                    continue
                relative_path = source_path.relative_to(template_dir)
                if (
                    "__pycache__" in relative_path.parts
                    or source_path.suffix in {".pyc", ".pyo"}
                    or relative_path.as_posix()
                    == "docs/en_Manual_UltimateMarvelVsCapcom3_ManualTeam.md"
                ):
                    continue

                relative_name = relative_path.as_posix()
                if relative_name in documents:
                    content = _json_bytes(documents[relative_name])
                    written_data_files.add(relative_name)
                else:
                    content = source_path.read_bytes()
                archive_name = PurePosixPath(
                    package_name, *relative_path.parts
                ).as_posix()
                archive.writestr(archive_name, content)

            missing_files = set(documents) - written_data_files
            if missing_files:
                missing = ", ".join(sorted(missing_files))
                raise FileNotFoundError(
                    f"template is missing expected data file(s): {missing}"
                )

        yaml_temp_path.write_text(
            create_player_yaml(slot_name),
            encoding="utf-8",
        )
        os.replace(archive_path, output_path)
        os.replace(yaml_temp_path, yaml_path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build an Anki Manual for Archipelago APWorld."
    )
    parser.add_argument(
        "--days",
        type=positive_integer,
        help="number of study days (prompted for if omitted)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("anki.apworld"),
        help="output APWorld file (default: anki.apworld)",
    )
    parser.add_argument(
        "--slot-name",
        type=slot_name_argument,
        help="player slot name (prompted for if omitted)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite the APWorld and YAML files if they already exist",
    )
    args = parser.parse_args()
    days = args.days if args.days is not None else prompt_for_days()
    slot_name = args.slot_name or prompt_for_slot_name()

    try:
        write_apworld(
            args.output,
            create_manual(days),
            slot_name,
            force=args.force,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(
        f"Created {args.output} and {args.output.with_suffix('.yaml')} "
        f"for {slot_name} ({days} study days)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

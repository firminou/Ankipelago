#!/usr/bin/env python3
"""Build an Anki Manual for Archipelago APWorld from the supplied template."""

import argparse
import json
import os
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any
from zipfile import ZIP_DEFLATED, ZipFile


PACKAGE_NAME = "anki"
TEMPLATE_DIR = Path(__file__).resolve().parent / "template_apworld"
SCHEMA_BASE = (
    "https://github.com/ManualForArchipelago/Manual/raw/main/schemas/"
)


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


def create_manual(days: int) -> dict[str, Any]:
    """Build Manual data documents for the requested study duration."""
    if days < 1:
        raise ValueError("days must be greater than zero")

    items = [
        {"name": f"Anki - Day {day} Complete", "progression": True}
        for day in range(1, days + 1)
    ]
    locations = []
    for day in range(1, days + 1):
        location: dict[str, Any] = {"name": f"Anki - Day {day}"}
        if day > 1:
            location["requires"] = f"|Anki - Day {day - 1} Complete|"
        if day == days:
            location["victory"] = True
        locations.append(location)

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
    template_dir: Path = TEMPLATE_DIR,
    force: bool = False,
) -> None:
    """Package the template and generated Manual data as an APWorld."""
    if not template_dir.is_dir() or not (template_dir / "__init__.py").is_file():
        raise FileNotFoundError(
            f"Manual APWorld template not found or incomplete: {template_dir}"
        )
    if output_path.exists() and not force:
        raise FileExistsError(
            f"refusing to overwrite {output_path}; use --force to replace it"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output_path.parent) as temp_dir:
        archive_path = Path(temp_dir) / "anki.apworld"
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
                    PACKAGE_NAME, *relative_path.parts
                ).as_posix()
                archive.writestr(archive_name, content)

            missing_files = set(documents) - written_data_files
            if missing_files:
                missing = ", ".join(sorted(missing_files))
                raise FileNotFoundError(
                    f"template is missing expected data file(s): {missing}"
                )

        os.replace(archive_path, output_path)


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
        "--force",
        action="store_true",
        help="overwrite the output APWorld if it already exists",
    )
    args = parser.parse_args()
    days = args.days if args.days is not None else prompt_for_days()

    try:
        write_apworld(args.output, create_manual(days), force=args.force)
    except OSError as error:
        parser.error(str(error))

    print(f"Created {args.output} for {days} study days.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

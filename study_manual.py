#!/usr/bin/env python3
"""Generate a study-day world for Manual for Archipelago."""

import argparse
import json
import secrets
from pathlib import Path
from typing import Any


def default_output_dir() -> Path:
    """Return a fresh output directory name with an eight-character suffix."""
    return Path(f"study_manual_{secrets.token_hex(4)}")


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


def create_manual(days: int, game: str, creator: str) -> dict[str, Any]:
    """Build the three JSON documents required for a basic Manual world."""
    if days < 1:
        raise ValueError("days must be greater than zero")

    items = [
        {"name": f"Study Day {day} Complete", "progression": True}
        for day in range(1, days + 1)
    ]
    locations = []
    for day in range(1, days + 1):
        location: dict[str, Any] = {"name": f"Study Day {day}"}
        if day > 1:
            location["requires"] = f"|Study Day {day - 1} Complete|"
        if day == days:
            location["victory"] = True
        locations.append(location)

    return {
        "game.json": {"game": game, "creator": creator},
        "items.json": items,
        "locations.json": locations,
    }


def write_manual(
    output_dir: Path, documents: dict[str, Any], force: bool = False
) -> None:
    """Write generated JSON files without replacing existing files by default."""
    output_dir.mkdir(parents=True, exist_ok=True)
    conflicts = [output_dir / name for name in documents if (output_dir / name).exists()]
    if conflicts and not force:
        names = ", ".join(str(path) for path in conflicts)
        raise FileExistsError(
            f"refusing to overwrite existing file(s): {names}; use --force to replace them"
        )

    for filename, document in documents.items():
        with (output_dir / filename).open("w", encoding="utf-8") as file:
            json.dump(document, file, indent=2, ensure_ascii=True)
            file.write("\n")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a Manual for Archipelago study-day world."
    )
    parser.add_argument(
        "--days",
        type=positive_integer,
        help="number of study days (prompted for if omitted)",
    )
    parser.add_argument("--game", default="Study Manual", help="Manual game name")
    parser.add_argument("--creator", default="Ankipelago", help="world creator name")
    parser.add_argument(
        "--output",
        type=Path,
        help="directory for game.json, items.json, and locations.json "
        "(default: a unique study_manual_<8 hex chars> directory)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite generated JSON files if they already exist",
    )
    args = parser.parse_args()
    days = args.days if args.days is not None else prompt_for_days()
    output_dir = args.output if args.output is not None else default_output_dir()

    try:
        write_manual(
            output_dir,
            create_manual(days, args.game, args.creator),
            args.force,
        )
    except OSError as error:
        parser.error(str(error))

    print(f"Created a {days}-day Manual world in {output_dir}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

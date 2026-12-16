from typing import ClassVar

from BaseClasses import Item, ItemClassification, Location, Region
from Options import PerGameCommonOptions, Range
from worlds.AutoWorld import WebWorld, World


MAX_STUDY_DAYS = 365
MAX_TOTAL_ITEMS = 365


class StudyDays(Range):
    """Number of study days in the plan."""

    display_name = "Study Days"
    range_start = 1
    range_end = MAX_STUDY_DAYS
    default = 28


class TotalItems(Range):
    """Total number of progression items and daily checks."""

    display_name = "Total Items"
    range_start = 0
    range_end = MAX_TOTAL_ITEMS
    default = 0


class AnkiOptions(PerGameCommonOptions):
    days: StudyDays
    total_items: TotalItems


def distribute_items(total_items: int, days: int) -> list[int]:
    items_per_day, extra_items = divmod(total_items, days)
    return [
        items_per_day + (1 if day < extra_items else 0)
        for day in range(days)
    ]


class AnkiWeb(WebWorld):
    theme = "ice"


class AnkiItem(Item):
    game = "Anki"


class AnkiLocation(Location):
    game = "Anki"


class AnkiWorld(World):
    game = "Anki"
    web = AnkiWeb()
    options_dataclass = AnkiOptions
    data_version = 2
    item_name_to_id: ClassVar[dict[str, int]] = {
        "Anki Day": 1,
    }
    location_name_to_id: ClassVar[dict[str, int]] = {}
    next_location_id = 1
    for day in range(1, MAX_STUDY_DAYS + 1):
        max_checks_for_day = (MAX_TOTAL_ITEMS + day - 1) // day
        for check in range(1, max_checks_for_day + 1):
            location_name_to_id[
                f"Anki - Day {day} - Check {check}"
            ] = next_location_id
            next_location_id += 1
    location_name_to_id["Done Studying"] = next_location_id

    def get_daily_item_counts(self) -> list[int]:
        total_items = self.options.total_items.value or self.options.days.value
        return distribute_items(total_items, self.options.days.value)

    def create_regions(self) -> None:
        region = Region("Study Plan", self.player, self.multiworld)
        self.multiworld.regions.append(region)

        for day, daily_count in enumerate(self.get_daily_item_counts(), start=1):
            for check in range(1, daily_count + 1):
                name = f"Anki - Day {day} - Check {check}"
                region.locations.append(
                    AnkiLocation(
                        self.player,
                        name,
                        self.location_name_to_id[name],
                        region,
                    )
                )

        goal = AnkiLocation(self.player, "Done Studying", None, region)
        region.locations.append(goal)
        goal.place_locked_item(self.create_item("Victory"))

    def create_items(self) -> None:
        self.multiworld.itempool += [
            self.create_item("Anki Day")
            for _ in range(sum(self.get_daily_item_counts()))
        ]

    def create_item(self, name: str) -> Item:
        if name == "Victory":
            return AnkiItem(
                name,
                ItemClassification.progression,
                None,
                self.player,
            )

        return AnkiItem(
            name,
            ItemClassification.progression,
            self.item_name_to_id[name],
            self.player,
        )

    def set_rules(self) -> None:
        required_items = 0
        for day, daily_count in enumerate(self.get_daily_item_counts(), start=1):
            for check in range(1, daily_count + 1):
                location = self.multiworld.get_location(
                    f"Anki - Day {day} - Check {check}", self.player
                )
                location.access_rule = (
                    lambda state, count=required_items: state.has(
                        "Anki Day", self.player, count
                    )
                )
            required_items += daily_count

        goal = self.multiworld.get_location("Done Studying", self.player)
        goal.access_rule = (
            lambda state: state.has("Anki Day", self.player, required_items)
        )
        self.multiworld.completion_condition[self.player] = (
            lambda state: state.has("Victory", self.player)
        )

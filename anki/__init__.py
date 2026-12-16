from typing import ClassVar

from BaseClasses import Item, ItemClassification, Location, Region
from Options import PerGameCommonOptions, Range
from worlds.AutoWorld import WebWorld, World


MAX_STUDY_DAYS = 365


class StudyDays(Range):
    """Number of study days in the plan."""

    display_name = "Study Days"
    range_start = 1
    range_end = MAX_STUDY_DAYS
    default = 28


class AnkiOptions(PerGameCommonOptions):
    days: StudyDays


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
    data_version = 1
    item_name_to_id: ClassVar[dict[str, int]] = {
        "Anki Day": 1,
        "Done Studying": 2,
    }
    location_name_to_id: ClassVar[dict[str, int]] = {
        **{
            f"Anki - Day {day}": day
            for day in range(1, MAX_STUDY_DAYS + 1)
        },
        "Done Studying": MAX_STUDY_DAYS + 1,
    }

    def create_regions(self) -> None:
        region = Region("Study Plan", self.player, self.multiworld)
        self.multiworld.regions.append(region)

        days = self.options.days.value
        for day in range(1, days + 1):
            location = AnkiLocation(
                self.player,
                f"Anki - Day {day}",
                self.location_name_to_id[f"Anki - Day {day}"],
                region,
            )
            region.locations.append(location)

        final_day = region.locations[-1]
        final_day.place_locked_item(self.create_item("Done Studying"))

        goal = AnkiLocation(self.player, "Done Studying", None, region)
        region.locations.append(goal)
        goal.place_locked_item(self.create_item("Victory"))

    def create_items(self) -> None:
        self.multiworld.itempool += [
            self.create_item("Anki Day")
            for _ in range(self.options.days.value - 1)
        ]

    def create_item(self, name: str) -> Item:
        if name == "Victory":
            return AnkiItem(name, ItemClassification.progression, None, self.player)

        classification = ItemClassification.progression
        return AnkiItem(
            name,
            classification,
            self.item_name_to_id[name],
            self.player,
        )

    def set_rules(self) -> None:
        for day in range(2, self.options.days.value + 1):
            location = self.multiworld.get_location(
                f"Anki - Day {day}", self.player
            )
            required_days = day - 1
            location.access_rule = (
                lambda state, count=required_days: state.has(
                    "Anki Day", self.player, count
                )
            )

        goal = self.multiworld.get_location("Done Studying", self.player)
        goal.access_rule = lambda state: state.has("Done Studying", self.player)
        self.multiworld.completion_condition[self.player] = (
            lambda state: state.has("Victory", self.player)
        )

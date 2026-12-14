# Ankipelago

A small, dependency-free Python script that generates the JSON source files for a
study-day world using [Manual for Archipelago](https://github.com/ManualForArchipelago/Manual).

For a 28-day plan, it creates 28 study locations and 28 progression items. Day 1
is available immediately; each later day requires the previous day's completion
item. The final day is the victory location, so Archipelago can randomize the
completion items across the locations while respecting that progression.

## Generate a world

Run the interactive prompt:

```sh
python3 study_manual.py
```

Or specify the day count directly:

```sh
python3 study_manual.py --days 28
```

By default, the script writes `game.json`, `items.json`, and `locations.json`
into `study_manual/`. Customize the world metadata and output directory with
`--game`, `--creator`, and `--output`. Existing generated files are preserved
unless `--force` is provided.

These are Manual world source files, not a packaged `.apworld`. Use the
[Manual Builder](https://manualforarchipelago.github.io/ManualBuilder/) or the
Manual documentation's world-building process to package and play the world.

## Tests

```sh
python3 -m unittest
```

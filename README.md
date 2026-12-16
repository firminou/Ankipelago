# Ankipelago

An Archipelago world for tracking a multi-day Anki study plan.

The repository includes the packaged world, `anki.apworld`, and a player
configuration, `anki.yaml`. Set `days` in the YAML to choose the length of the
plan (1–365 days; defaults to 28):

```yaml
Anki:
  days: 28
  total_items: 0
```

`total_items` sets the number of `Anki Day` progression items and checks
(1–365). A value of `0` means one item per day. Items are split as evenly as
possible, with any remainder assigned to the earlier days; for example, 7
items over 3 days are allocated 3, 2, and 2. Day 1 checks are available
immediately, and each later day's checks require all the items allocated to
the preceding days. The game is complete when all configured items are
collected and the `Done Studying` victory location is reached.

Copy `anki.apworld` into Archipelago's `custom_worlds/` directory and
`anki.yaml` into `Players/`, then restart Archipelago and generate the
multiworld.

## Development

The `anki/` directory contains the APWorld source and is also the package
included in `anki.apworld`. After changing the source, rebuild the archive
from the repository root:

```sh
python3 -c 'from pathlib import Path; from zipfile import ZIP_DEFLATED, ZipFile; z = ZipFile("anki.apworld", "w", ZIP_DEFLATED); [z.write(p, p.as_posix()) for p in Path("anki").rglob("*") if p.is_file() and "__pycache__" not in p.parts]; z.close()'
```

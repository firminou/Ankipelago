# Ankipelago

An Archipelago world for tracking a multi-day Anki study plan.

The repository includes the packaged world, `anki.apworld`, and a player
configuration, `anki.yaml`. Set `days` in the YAML to choose the length of the
plan (1–365 days; defaults to 28):

```yaml
Anki:
  days: 28
```

Each day is an Anki location. Day 1 is available immediately, and each later
day requires one additional `Anki Day` progression item. The final day awards
`Done Studying`, which unlocks the victory location.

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

# Ankipelago

A dependency-free Python script that builds an `anki.apworld` from the supplied
`template_apworld/` Manual template.

For a 28-day plan, it creates 28 locations and 28 progression items. Day 1 is
available immediately; each later day requires the previous day's completion
item. The final day is the victory location. The resulting archive contains the
template package under `anki/`, matching the `anki.apworld` filename so
Archipelago can import it.

## Generate a world

Run the interactive prompt:

```sh
python3 study_manual.py
```

Or specify the day count directly:

```sh
python3 study_manual.py --days 28
```

By default, the script writes `anki.apworld` in the current directory. It
expects `template_apworld/` beside the script, replaces the template's sample
data with the generated Anki world data, and retains the Manual template code
and supporting files. Existing output is preserved unless `--force` is provided.

Copy `anki.apworld` into Archipelago's `custom_worlds/` directory, then restart
Archipelago. The generated game metadata is `Anki` by `furman314`.

## Tests

```sh
python3 -m unittest test_ankipelago
```

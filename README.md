# Ankipelago

A dependency-free Python script that builds an `anki.apworld` from the supplied
`template_apworld/` Manual template.

For a 28-day plan, it creates 28 study-day locations, 27 copies of the
`Anki Day` progression item, and one `Done Studying` progression reward. Day 1
is available immediately; each later day requires one more `Anki Day` item than
the previous day. The final day guarantees the `Done Studying` reward, which
unlocks the victory location. The generated player YAML forces `Anki Day`
items into other players' worlds rather than the Anki player's own world. The
resulting archive contains the template package under `anki/`, matching the
`anki.apworld` filename so Archipelago can import it.

## Generate a world

Run the interactive prompts for the number of study days and the player slot name:

```sh
python3 study_manual.py
```

Or specify the day count directly:

```sh
python3 study_manual.py --days 28
```

Use `--slot-name "Study Player"` to provide the slot name without prompting.
By default, the script writes both `anki.apworld` and `anki.yaml` in the current
directory. It expects `template_apworld/` beside the script, replaces the
template's sample data with the generated Anki world data, and retains the
Manual template code and supporting files. Existing output files are preserved
unless `--force` is provided.

Copy `anki.apworld` into Archipelago's `custom_worlds/` directory and `anki.yaml`
into `Players/`, then restart Archipelago and generate the multiworld. The game
is registered as `Anki`; its Manual metadata records `furman314` as creator.

## Tests

```sh
python3 -m unittest test_ankipelago
```

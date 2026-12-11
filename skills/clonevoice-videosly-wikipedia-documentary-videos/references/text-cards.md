# Text cards

Purpose: render every picture whose job is to show words (dates, names, quotes, numbers, documents, timelines, titles, credits) on the user's computer with `scripts/make_cards.py`, so the spelling is exact.

`$SKILL` below is the path of this skill folder (from the repo root: `skills/clonevoice-videosly-wikipedia-documentary-videos`). Run the commands from the folder that holds `output/`.

Never ask Videosly's image model to draw words. Image models misspell, invent letters and drift on numbers. A card is rendered from the text you give it, letter for letter.

## Card types

Each `card` picture in `plan.json` has a `card` object with a `type` and its fields. Field names match `make_cards.py` (its docstring lists them; `?` there means optional). If a later script version differs, the script wins over this table. Worked examples: [plan.example.json](../scripts/plan.example.json).

| Type | Shows | Fields | Use for |
|---|---|---|---|
| `title` | Video title, optional subtitle | `text`, optional `sub` | Opening title, end title |
| `chapter` | Chapter heading with an optional chapter number | optional `number`, `text` | Chapter breaks in videos of 3 minutes and up |
| `date` | A big date and a place line | `text`, optional `sub` | "JUNE 1858 / London, England" |
| `name` | Name tag | `name`, optional `role` and `years` | A real person with no free portrait, or a label after a portrait |
| `quote` | A verbatim quote | `text`, optional `who` and `year` | Only exact, sourced words |
| `stat` | One big number and a label | `value`, `label`, optional `sub` | Deaths, cost, distance, count |
| `document` | Typed paper with a heading and body lines; one phrase can get a red underline | `heading`, `lines` (list), optional `underline` (an exact phrase from one line) | A letter, report, telegram or law, as a typed transcription |
| `timeline` | 3 to 6 dated points | `points` (each with `date` and `text`) | Sequences, recaps |
| `map-label` | A place name and coordinates on plain paper | `place`, optional `coords` and `sub` | Where something happened, when no free map fits |
| `credits` | List of sources and picture credits | optional `heading`, `lines` (list) | Last picture, if credits are wanted in the video |

Example `card` pictures:

```json
{"n": 2, "route": "card", "card": {"type": "date", "text": "JUNE 1858", "sub": "London, England"}, "file": "pics/02_date.png", "cue": "summer"}
{"n": 6, "route": "card", "card": {"type": "name", "name": "Joseph Bazalgette", "role": "Chief Engineer, Metropolitan Board of Works", "years": "1819–1891"}, "file": "pics/06_bazalgette_tag.png", "cue": "Bazalgette"}
{"n": 9, "route": "card", "card": {"type": "stat", "value": "1,100 miles", "label": "of street sewers"}, "file": "pics/09_stat.png", "cue": "miles"}
```

Every value on a card is a fact from the checked story notes. Copy it from the notes, not from memory.

## Render

```bash
python3 "$SKILL/scripts/make_cards.py" --plan output/<slug>/plan.json
python3 "$SKILL/scripts/make_cards.py" --plan output/<slug>/plan.json --only 6
python3 "$SKILL/scripts/make_cards.py" --plan output/<slug>/plan.json --preview
```

- The first form renders every `card` picture to its `file`.
- `--only n` renders one picture by its number, after a fix.
- `--preview` also writes a contact sheet, `cards_contact.jpg`, beside `plan.json`. Open it and read every card.

Output is the exact canvas for the plan's ratio: 1920×1080 for 16:9, 1080×1920 for 9:16, 1080×1080 for 1:1. The script uses no network and no downloaded assets.

## Style

The look is a documentary "dossier": warm paper with a procedurally generated texture, typewriter and serif type, and red used only for emphasis.

- **One accent colour.** Red `#d0312d` marks only what matters: an underline in a document, a key word, the date rule. Everything else is ink on paper.
- **Safe margins of 8 %.** Nothing sits closer to the edge. This also survives Videosly's own framing.
- **Text auto-fits.** The script shrinks text to fit; it never overflows. If text becomes small, the card says too much: cut words.
- **Fonts.** Typewriter or serif fonts found on macOS, Windows or Linux, then Pillow's default. For each line the script uses the first candidate font that has every character, and stops with an error naming the card and the character if no installed font has it (so no empty boxes reach a card). Prime marks in `map-label` `coords` (′ ″, as Wikipedia writes coordinates) are turned into ' and ". Look at the contact sheet: on a machine with few fonts the fallback is plainer.
- **Short.** About 3 to 12 words on screen for title, date, name, stat and map-label cards. Documents up to about 6 short lines; timelines 3 to 6 points. Viewers need about 1 second per 3 words, plus a moment to look: hold a card at least 2 to 3 seconds.
- **Match the narration.** The card's words should be close to what is being said when it appears; a card that says something different from the voice splits attention.

## Honesty rules for cards

- **Quotes** are verbatim, attributed and sourced in the story notes. No quote card for a paraphrase.
- **Documents** are typed transcriptions of real text, not fake facsimiles. No forged signatures, seals or letterheads. If the real document exists on Commons, use the `wikipedia` route for the scan and, if needed, a `document` card for the readable line.
- **Numbers** carry their unit and, where sources differ, the safer figure or a range ("about 10,000", "10,000–14,000").
- **Name tags** use the spelling of the person's Wikipedia article and their life dates from it.

## Check before upload

1. Open `cards_contact.jpg` and read every card against the story notes: spelling, dates, numbers, accents.
2. Run `python3 "$SKILL/scripts/plan_check.py" output/<slug>/plan.json`. It fails on a missing file or a wrong canvas size.
3. After the Videosly project is ready, check in the player that captions do not cover card text. If they do, move the captions with the caption position in `look.captions` or the caption edit op the live `videosly_edit_video` schema offers (shown in earlier schemas as `set_captions`) **(to confirm in a run)**.

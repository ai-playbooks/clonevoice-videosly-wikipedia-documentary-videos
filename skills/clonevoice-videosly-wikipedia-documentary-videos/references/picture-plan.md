# Picture plan

Purpose: turn the approved script into one picture per beat, give each picture exactly one route, write the plan table for the user and the `plan.json` file for the scripts.

`$SKILL` below is the path of this skill folder (from the repo root: `skills/clonevoice-videosly-wikipedia-documentary-videos`). Run the commands from the folder that holds `output/`.

## How many pictures

- Short videos (60 to 180 s): about one picture every 4 to 8 seconds. A 60-second video has 8 to 15 pictures.
- Long videos (3 min and up): about one picture every 6 to 12 seconds.
- Early beats can hold longer (5 to 8 s); speed up toward the climax.
- Check the Videosly picture allowance in `videosly_get_usage` before you commit to a count. Whether uploaded `lib:` pictures count against it is **(to confirm in a run)**; drawn pictures do.

## The three routes

Every picture gets exactly one `route`: `wikipedia`, `card` or `videosly`.

| Route | Use it for | Never use it for |
|---|---|---|
| `wikipedia` | A real named person, a real place, a real event photo, a real document or newspaper page, a map, a flag, an artwork, the logo or seal of a historic organisation | Anything without a free licence (see [wikipedia-images.md](wikipedia-images.md)) |
| `card` | Any picture whose job is to show words: a date, a name tag, a quote, a statistic, a headline, a list, a timeline, letter or document text, the chapter title, the end title, the source credits | Photos or moods |
| `videosly` | Mood and atmosphere, metaphors, objects, landscapes, weather, generic people seen from behind or in silhouette, generic crowds or soldiers, reconstructions of unphotographed moments with no identifiable real face | Words of any kind, a real identifiable person, a fake of a real event photograph |

Decision order for each beat:

1. Does the picture need to show words? Then `card`. Never ask an image model to draw words, numbers, signs or labels.
2. Is it a real person, place, document or event? Then `wikipedia`. If Commons has no free image of a real person, use a `card` name tag with their dates instead. Never draw a real person with the image model.
3. Otherwise it is mood or metaphor: `videosly`.

Mix guidance (not a law): about 40 to 60 % `wikipedia`, 15 to 30 % `card`, 20 to 40 % `videosly`. Avoid the same route three times in a row when the story allows. More examples: [picture routing](../../../docs/picture-routing.md).

## Cue words

Each picture has a `cue`: one word from its segment's narration where the picture should appear. Pick the word the picture illustrates ("1858" for the date card, "Bazalgette" for his portrait). The cue must appear in that segment's narration, spelled the same way. The cue and timing field names Videosly accepts come from `videosly_get_guide` or the chosen `videosly_get_skill`; map `cue` to whatever the live schema names it when you build the generate call **(to confirm in a run)**.

## The plan table (what the user sees at stage 3)

One row per picture, in playback order:

| # | Passage | Narration (cue in bold) | Route | Picture | Source or caption |
|---|---|---|---|---|---|
| 1 | 1 | In the summer of **1858**, London could not breathe. | wikipedia | Punch cartoon of the Thames, 1858 | Commons search: `Great Stink 1858 Punch cartoon` |
| 2 | 1 | In the **summer** of 1858 ... | card | Date card: JUNE 1858 / London, England | rendered locally |
| 3 | 1 | ... London could not **breathe**. | videosly | Haze over a river at dawn | "Thick yellow haze over a river at dawn, cinematic illustration, painterly, muted colours, no text" |

Under the table give the counts per route and the planned length per picture (words between cues divided by the speaking rate).

## plan.json

When the user approves the plan at stage 3, save it as `output/<slug>/plan.json` (no files, credits or media yet). Stage 4 adds `voice`; after **start**, update the same file as the build fills in files, credits and `lib:` ids. Copy the field layout from [plan.example.json](../scripts/plan.example.json):

```json
{
  "slug": "great-stink-1858",
  "title": "The Great Stink of 1858",
  "aspectRatio": "16:9",
  "language": "en",
  "voice": {"choice": "clone", "value": "clonevoice:12345", "name": "Paul narrator"},
  "captions": true,
  "music": "none",
  "targetSeconds": 60,
  "segments": [
    {
      "passage": 1,
      "narration": "In the summer of 1858, London could not breathe.",
      "pictures": [
        {"n": 1, "route": "wikipedia", "query": "Great Stink 1858 Punch cartoon", "file": "pics/01_punch_cartoon.jpg", "cue": "1858"},
        {"n": 2, "route": "card", "card": {"type": "date", "text": "JUNE 1858", "sub": "London, England"}, "file": "pics/02_date.png", "cue": "summer"},
        {"n": 3, "route": "videosly", "caption": "Thick yellow haze over a river at dawn, cinematic illustration, painterly, muted colours, no text", "cue": "breathe"}
      ]
    }
  ]
}
```

Rules:

- `route` is exactly `wikipedia`, `card` or `videosly`.
- `voice.choice` is `clone`, `existing` or `system`, matching answer A, B or C.
- `wikipedia` pictures have a `query` and a planned `file` (`pics/NN_short_name.jpg`, relative to the plan's folder). An optional `pick` (`"File:<exact Commons title>"`) fixes the exact Commons file; `--pick` on the command line wins over it and is saved as the new `pick`. An optional `fit` (`"crop"` or `"pad"`) overrides the run-wide `--crop` for that picture; in 9:16, use `"fit": "crop"` for a landscape photo whose subject sits in the middle. Do not write `credit` yourself: `wiki_images.py fetch` fills `file`, `credit` and `source_title`.
- `card` pictures have a `card` object and a `file` (`pics/NN_short_name.png`). `make_cards.py` renders it. Card fields: [text-cards.md](text-cards.md).
- `videosly` pictures have only a `caption` and a `cue`. No `file`, no `media`.
- After upload, every `wikipedia` and `card` picture gets `"media": "lib:<id>"`.
- `n` counts pictures through the whole video, starting at 1, and is unique across the whole plan (`plan_check.py` reports a duplicate).
- Top-level `targetSeconds` records the agreed length. `plan_check.py` uses it for the word budget (or pass `--target-seconds S`).
- Narration in `plan.json` is the approved script, word for word, split across segments.

Run `python3 "$SKILL/scripts/plan_check.py" output/<slug>/plan.json --allow-missing-files` as soon as the plan is saved at stage 3 (pictures not built yet: missing files and Wikipedia credits are warnings), and without the flag after the build. It checks routes, files, sizes (for `wikipedia` pictures, the Commons original recorded in `credits.json`), captions, credits, the word budget, picture density and the route mix, prints a table, and exits non-zero on errors. Warnings (mix, density, a few seconds over target) are for your judgement; fix them or tell the user why not.

## Writing captions for Videosly-drawn pictures

Videosly's built-in image model draws each `videosly` picture from its caption inside the project. Write the caption as a short picture description:

`<subject>, <setting and era>, <light and weather>, <style>, <colour>, no text`

- **Subject first, concrete.** "An empty cobbled street at night", not "the feeling of fear".
- **Era cues.** Clothing, vehicles, lamps, architecture: "gas lamps", "1950s cars", "Victorian brick warehouses".
- **A style that cannot pass for evidence.** Drawn pictures sit between real Commons pictures with no label, so they must not look like period photographs. For old stories: "cinematic illustration, muted sepia palette" or "painterly, soft-focus reconstruction". For recent stories: "cinematic illustration, natural light". Never write "archival", "historical photograph", "period photo" or "vintage photo" in a caption for a scene of the story's actual event or place; `plan_check.py` warns on these words.
- **People only as generic figures.** "a man in a long coat seen from behind", "silhouettes of soldiers on a ridge", "a crowd, faces not visible". Never a named or recognisable real person.
- **End with "no text".** Leave out anything that invites lettering: signs, headlines, newspapers, letters, labels, logos, banners, book covers, screens with writing. If the beat needs those, it is a `card` or `wikipedia` picture. `plan_check.py` flags captions that ask for text, letters, words or a logo; "no text" itself is fine.
- **No gore.** Aftermath, smoke, empty rooms, objects left behind.
- **One idea per picture.** 12 to 30 words.

Examples:

- "Thick yellow haze over a river at dawn, cinematic illustration, painterly, muted colours, no text"
- "A brass pocket watch on a dark wooden desk, single lamp, shallow focus, painterly still life, no text"
- "Silhouettes of three men on a foggy dock at night, 1950s, cinematic illustration, muted blue-grey, no text"
- "A radar screen glowing green in a dark control room, 1950s equipment, cinematic, no text" (a screen with no readable symbols)

The caption field name in the generate call comes from the live guide or skill. Show the user every caption at stage 3; a changed caption needs their OK again.

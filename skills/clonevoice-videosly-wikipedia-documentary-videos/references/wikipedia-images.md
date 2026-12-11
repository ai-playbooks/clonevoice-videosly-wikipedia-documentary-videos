# Wikipedia images

Purpose: find real, freely licensed pictures on Wikipedia and Wikimedia Commons, check them, download them at the right size and record their credits with `scripts/wiki_images.py`.

`$SKILL` below is the path of this skill folder (from the repo root: `skills/clonevoice-videosly-wikipedia-documentary-videos`). Run the commands from the folder that holds `output/`.

## What is allowed

- **Licences kept:** public domain (PD, any PD tag), CC0, CC BY and CC BY-SA, any version. The script drops everything else unless you pass `--any-licence`; do not use that flag for a video.
- **Never use:** fair-use or non-free files (many portraits and logos on English Wikipedia are local non-free uploads, not Commons files), "all rights reserved", "permission for Wikipedia only", non-commercial (NC) or no-derivatives (ND) licences, and images with watermarks.
- **Record every credit:** author, licence and source URL go into `output/<slug>/credits.json` (the script writes it) and into the video description at delivery. CC BY and CC BY-SA need the author, the licence name with a link to the licence, the file page, and a note that the image was changed (fitting it to the video always resizes it, and pads or crops it); the script builds that line. An image fitted from a CC BY-SA file stays under CC BY-SA: name and link that licence in the credit. Public domain files still get a source line.
- **Size:** prefer at least 1000 px on the long side. Under 800 px, warn the user and look for another file. The script downloads the original or a thumbnail of at least 1600 px, then pads or crops it to the full canvas, so the saved file always has canvas size; the real size check uses the Commons original recorded in `credits.json`. SVG files are drawn at 1920 px and never count as small.
- **Etiquette:** the script sends a generic descriptive User-Agent with no personal email, waits at least 1 second between requests and retries at most 3 times with backoff. Do not run several copies in parallel.

## Find candidates

Search Commons (file namespace) for a beat:

```bash
python3 "$SKILL/scripts/wiki_images.py" search "Great Stink 1858 Punch cartoon" --limit 8
```

It prints JSON candidates: title, file page URL, width, height, licence short name, author or artist in plain text, a ready credit line and a thumbnail URL.

List the images used on a Wikipedia article (often the best, already-curated pictures for the topic):

```bash
python3 "$SKILL/scripts/wiki_images.py" article "Great Stink"
```

Query tips:

- Name plus year plus kind: `Joseph Bazalgette portrait`, `Crossness Pumping Station 1865`, `Thames embankment construction engraving`.
- For documents and newspapers: add `newspaper`, `letter`, `telegram`, `report`, `headline`.
- For maps: `map of <place> <year>`, `<event> map`.
- Commons titles are often in the original language: try the local-language name of a place or event.
- Use the article listing first, then search for beats the article does not cover.

## Check each candidate before choosing it

Open the file page (the URL in the JSON) and look at the picture itself.

1. **Right subject.** The description, date and categories match the person, place or event in the narration. A portrait of a namesake or a later reconstruction is not evidence; say "illustration" or "later engraving" in the plan if that is what it is.
2. **Right era.** A modern photo of a historic site is fine only if the narration is about the site, not the event.
3. **Licence on the file page** matches what the script reported. If the tags conflict or are unclear, skip it. If the file page carries a note about third-party copyright claims or a non-copyright restriction, skip it and prefer a clean copy (Library of Congress, Wellcome). `fetch` prints a warning for such notes, but the licence filter alone lets these files through.
4. **Usable crop.** The subject survives being fitted into the plan's aspect ratio. Tall portraits in a 16:9 video are padded, not cropped, by default. In 9:16, a landscape photo shrinks to a thin strip in a blurred frame: give it `"fit": "crop"` when its subject sits in the middle.
5. **No watermark, no heavy text overlay** added by an uploader.
6. **Real people.** Use photos of real people only where they appear in the story. Some files carry a personality-rights warning; keep the use factual.

If nothing free and correct exists for a real person, switch that picture to a `card` name tag (name, role, life dates). Never let Videosly draw a real person instead. [Picture plan](picture-plan.md)

## Download into the plan

After the plan is approved, fetch every `wikipedia` picture whose file is not on disk yet:

```bash
python3 "$SKILL/scripts/wiki_images.py" fetch --plan output/<slug>/plan.json
```

For each such picture it takes the first acceptable result for its `query` that is at least 800 px on its long side (or the file named in its `pick`, if the picture has one), saves it as an RGB JPG at the plan's `file` path (or `pics/NN_<query>.jpg` if `file` is empty), fits it to the plan's aspect ratio, adds an entry to `output/<slug>/credits.json` (Commons title, file page, author, licence, licence URL, credit line, original size, file type), and fills `file`, `credit` and `source_title` in `plan.json`. Pictures whose file already exists are skipped.

- **Fit:** the default pads with a blurred copy of the same image so nothing is cut. Add `--crop` to fill the frame instead for the whole run, only when the subject sits well inside the centre. For one picture, set `"fit": "crop"` or `"fit": "pad"` on it in `plan.json`; that wins over `--crop`.
- **A specific file for one picture:** when you chose a candidate by hand, either add `"pick": "File:<exact Commons title>"` to that picture in `plan.json`, or run it for that picture number:

  ```bash
  python3 "$SKILL/scripts/wiki_images.py" fetch --plan output/<slug>/plan.json --n 4 --pick "File:<exact Commons title>" --force
  ```

  `--pick` needs `--n`. A `--pick` on the command line wins over a `pick` stored in the plan, and is saved as the picture's new `pick`. Without `--pick`, the script says when it uses a stored pick.
- **Replace a picture:** improve its `query` or set a `pick`, then run `fetch --n <n> --force` (or delete the file and run `fetch` again).
- Errors name the passage and picture number (no eligible image, unsupported licence, unreadable file, network error). A picked file with a non-free licence is refused. A picked file under 800 px is downloaded with a warning, and `plan_check.py` then reports it as an error: replace it.

After fetching, open every downloaded picture and look at it. Then run:

```bash
python3 "$SKILL/scripts/plan_check.py" output/<slug>/plan.json
```

It fails on a missing file, a wrong canvas size, a Commons original under 800 px on its long side (read from `credits.json`) or a `wikipedia` picture without a credit.

## Credits at delivery

Give the user a plain credits block for the video description, one line per picture, built from `credits.json`:

`<what it shows>: <author>, <licence> (<licence URL>), via Wikimedia Commons, <file page URL>; <change note>`

For public domain and CC0 files, leave out the licence URL and the change note. For CC BY and CC BY-SA, keep both; the `credit` field in `credits.json` already has them (for example `resized and padded for video`, or `rasterised, resized and padded for video` for an SVG).

Example shape: `Punch cartoon of the Thames, 1858: <author as given on the file page>, public domain, via Wikimedia Commons, https://commons.wikimedia.org/wiki/File:<name>`

If the user wants credits inside the video too, add a `credits` card at the end ([text-cards.md](text-cards.md)).

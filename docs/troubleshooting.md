# Troubleshooting

Start at the failed step. Keep what already worked: `output/<slug>/plan.json`, downloaded pictures, rendered cards, `lib:<id>` values, the voice id and any `videoId`. A retry should reuse them. Rows that depend on steps not yet run are **(to confirm in a run)**; see [tested-run.md](tested-run.md).

Paths below: `$SKILL` is `skills/clonevoice-videosly-wikipedia-documentary-videos`. MCP steps: [videosly-mcp-flow.md](../skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-mcp-flow.md). Browser steps: [videosly-browser-fallback.md](../skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-browser-fallback.md).

## Setup

| What you see | What to do |
|---|---|
| No `videosly_*` tools, or reads work but create or upload is missing | The user connects or reauthorises Videosly privately in their client. Repeat `videosly_get_guide` and `videosly_get_usage`. Hold the build until the write tools work. |
| `features.has_mcp` is false or usage shows no allowance | The account lacks MCP or allowance. The user decides any plan change. Stop before stage 5. |
| No browser tool in this chat | Offer voice answer C (a Videosly system voice), or ask the user to do the CloneVoice steps and give the numeric `id` from the clone's result block. Upload pictures through the MCP route. |
| `ModuleNotFoundError: requests` or `PIL`, or a script says it needs requests or Pillow | Make a virtual environment and install into it: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` (or `.venv/bin/pip install "requests>=2.28" "Pillow>=10.0"`), then run the scripts with `.venv/bin/python`. |
| `error: externally-managed-environment` from `pip install` (PEP 668, for example Homebrew Python) | Do not force it into the system Python. Use the virtual environment above. |
| A script says it needs Python 3.9 or newer, or says `requests`/`Pillow` is missing | Use Python 3.9+ (stock macOS `python3` works) and run the scripts with the venv's Python after `pip install -r requirements.txt`. A `NotOpenSSLWarning` on stock macOS is harmless. |
| The code tool has no internet (`wiki_images.py` or the PUT fails with a connection error) | Run those two scripts on the user's computer, or download the chosen Commons files by browser and place them at the `file` paths in `plan.json`, then use the browser Media Library upload. |

## Wikimedia Commons pictures

| What you see | What to do |
|---|---|
| HTTP 403 or 429 from Commons | Slow down: one request per second, one copy of the script at a time. Check that the script sends its generic descriptive User-Agent. Wait a minute before retrying; the script retries at most 3 times. |
| Search finds nothing usable | Try `wiki_images.py article "<Wikipedia article>"` first, then other words: the person's full name, the year, "engraving", "photograph", "map", the local-language name. |
| The only image of a real person is non-free (fair use, local upload on English Wikipedia) | Do not use it. Use a `name` card. Never draw the person. |
| The licence is unclear, NC, ND or "all rights reserved" | Skip the file. Only PD, CC0, CC BY and CC BY-SA. |
| The file page has a note about third-party copyright claims | Prefer another copy of the same image (for example a Library of Congress or Wellcome copy) with a clean public-domain tag. |
| Image under 800 px on the long side (a fetch warning, then a `plan_check.py` error about the Commons original) | Warn the user and look for another file. Between 800 and 1000 px is usable but soft at 1080p. A fetch without a `pick` already skips results under 800 px. |
| A portrait or tall image in a 16:9 video | Keep the default blurred-background pad so no face or text is cut. Use `--crop` (or `"fit": "crop"` on that picture) only when the subject sits in the middle. |
| A landscape photo in a 9:16 video comes out as a thin strip | Set `"fit": "crop"` on that picture in `plan.json` if its subject sits in the middle, and run `fetch --n <n> --force`. Keep maps and portraits padded. |
| A credit reads like two names glued together (for example "AnonymousUnknown author") | The script drops hidden text in the file page's author field; re-run `fetch --n <n> --force` with the current script, or fix the `credit` text by hand from the file page. |
| An SVG map | Use the PNG thumbnail Commons renders at 1920 px (the script asks for `iiurlwidth=1920`). Check that the labels are readable. |
| The picture shows the wrong subject or a later copy | Run `wiki_images.py fetch --plan ... --n <n> --pick "File:<right title>" --force`; `--pick` wins over a `pick` stored in the plan and is saved as the new `pick`. Or change that picture's `pick` in `plan.json` and run `fetch --plan ... --n <n> --force`. Never use a similar picture of a different person or place. |
| `credits.json` misses a picture | Re-run `wiki_images.py fetch --plan ...` for it. Every `wikipedia` picture needs a credit before upload. |

## Text cards

| What you see | What to do |
|---|---|
| Text is very small on the card | The card says too much. Cut words; aim for 3 to 12 on title, date, name and stat cards. |
| Boxes or wrong characters for accents, dashes or non-Latin text | `make_cards.py` now tries each installed candidate font and stops with an error naming the card and the character if none can draw it. Install a font that has it, or replace the character (prime marks in `coords` are turned into ' and " for you). Re-render with `--only n` and check the contact sheet. |
| Video captions cover card text | Move the captions with the caption position in `look.captions` or the caption edit in the live schema. Keep the main card text out of the bottom quarter. |
| A fact on a card differs from the narration | Fix the card from the story notes, re-render with `--only n`, re-upload and replace that picture. |

## Plan check

| What you see | What to do |
|---|---|
| `plan_check.py` reports a missing file or wrong canvas size | Re-run `wiki_images.py fetch` or `make_cards.py` for that picture. Do not resize by hand. |
| A caption is flagged for asking for text, letters, words or a logo | Rewrite the caption as a picture with nothing to read, or move the beat to a `card`. |
| Word count is over the target | Trim the narration and show the user the new script. Estimate 130 words a minute for a cloned voice. |
| A `videosly` picture has a `media` field, or a `wikipedia` picture has no credit | Fix `plan.json`; each route has its own fields. A missing credit before fetch is only a warning with `--allow-missing-files`; `wiki_images.py fetch` fills it. |
| Duplicate picture `n` | `n` must be unique across the whole plan, or `make_cards.py --only` and `fetch --n` cannot pick one picture. Renumber in playback order. |
| A caption is flagged for an archival or period-photo look | Rewrite the style as a clearly drawn look ("cinematic illustration", "painterly"), so the drawn picture cannot pass for a real photograph. |

## Upload to Videosly

| What you see | What to do |
|---|---|
| `videosly_upload_media` refuses `image/jpeg` or `image/png` | **(to confirm in a run)** Use the browser Media Library upload, then find each file with `videosly_find_media` by filename. |
| The PUT fails with 403 or "expired" | Signed upload URLs expire. Start a new upload with `videosly_upload_media {filename, mimeType, size}` and PUT straight away. Never print the full URL. |
| `size` mismatch error | Use the byte size from `upload_to_videosly.py --list`, measured after the last re-render. |
| Finalising returns no `lib:<id>` | Read the response; call `videosly_upload_media {uploadId}` once more for the same id. Do not start a duplicate upload until the first is clearly failed. |
| An uploaded file does not show in `videosly_find_media` | Allow a minute for sync and search again by exact filename. Never use a similar file. |

## Generate

| What you see | What to do |
|---|---|
| The guide's picture fields differ from `caption` and `cue` | Use the live field names. This repo's names are stand-ins. |
| Generate rejects a mix of `lib:` and drawn pictures | **(to confirm in a run)** Generate with every picture drawn (evidence pictures as plain placeholder captions with no text), then swap each placeholder with one `videosly_edit_video` call holding one `replace_picture` op per picture: `{op: "replace_picture", sceneId, picture, media: "lib:<id>"}`. |
| Generate rejects `look.voice` | Check the prefix (`clonevoice:` once) and that the value is the numeric `id`, not the `uuid`. For a system voice, use the exact value `videosly_find_options` returned. |
| The video fails with "CloneVoice: The voice id field is required." | The `uuid` was used. Pass the numeric `id` from the clone's result block in My Voices. |
| Videosly reports CloneVoice is not connected | The user connects CloneVoice under Integrations in Videosly and pastes their key privately. See the browser fallback. |
| The create result is unclear (timeout, no `videoId`) | Reconcile before resending: look for the project by its unique title. Re-send only an identical payload with the same `idempotencyKey`. |
| Status stays "generating" with the voiceover count one short | Follow the [stall guard](../skills/clonevoice-videosly-wikipedia-documentary-videos/references/stall-recovery.md): one cloned-voice project at a time; only a verified stall gets one replacement. |
| "The file the video opens on could not be used ... 404" | Call `videosly_retry_video` once, unchanged. That fixed it in a sibling run. |
| A limit, queue or allowance message | Read `videosly_get_usage`. Wait for running jobs. Reduce pictures or length if needed; the user decides any plan change. |

## Review and edit

| What you see | What to do |
|---|---|
| A drawn picture contains garbled letters or a face that looks like a real person | Replace it: render a `card` or pick a Commons file, upload it and use `replace_picture`. Or use a redraw edit if the live `videosly_edit_video` schema offers one **(to confirm in a run)**. |
| Pictures appear on the wrong words | Check the cue words with `videosly_get_scene`. Fix the cue or timing fields with an edit, per the live schema. |
| Pictures are out of order | Compare `videosly_get_scene` with the plan's `n` order. Replace the wrong picture; do not regenerate the whole project. |
| A caption mishears a name | Correct the caption text if the schema offers it; otherwise use the browser fallback for that one edit. |
| The video runs longer than planned | Expect about 2.2 words per second for a clone. Trim the narration for the next version; check `limits.video.max_duration_sec`. |
| The MP4 is from before the edits | Edits do not update an old MP4. Call `videosly_render_video` once and watch `mp4Status` for `downloadUrl`. |
| MCP returns a player but no editor URL | Deliver the player link and project id. Never guess a private link. |

Never ask the user to paste a password, key, code or a screenshot of one into the chat.

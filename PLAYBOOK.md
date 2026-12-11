# Make a Wikipedia documentary video in a cloned voice

The finished deliverable is one editable Videosly project and its MP4. Evidence pictures (real people, places, documents, maps and anything with words) come from Wikimedia Commons or from text cards rendered on the user's computer, and are uploaded to the Videosly media library as `lib:<id>`. Abstract pictures (mood, metaphor, atmosphere) are drawn by Videosly's image model from a caption. The narrator is a CloneVoice clone or a Videosly system voice.

**Verification status.** This repo has not been run end to end. The CloneVoice form, the numeric voice ID, generation with uploaded `lib:` clips, polling, automatic MP4 rendering and the stall guard were confirmed in sibling runs on 2026-12-04 ([what was confirmed](docs/tested-run.md)). Uploading still images, pictures drawn by Videosly from captions, mixing `lib:` and drawn pictures in one call, `replace_picture` edits and the scripts in this repo are **(to confirm in a run)**. Read the live tool schema before every Videosly write; arguments here are examples.

Skill folder used in the commands below: `skills/clonevoice-videosly-wikipedia-documentary-videos` (written `$SK`). Run commands from the repo root.

```bash
SK=skills/clonevoice-videosly-wikipedia-documentary-videos
```

## The stage gates

Do one stage per reply, show its result, then stop and wait. Move on when the user approves, picks a number or says "next". If the user asks for changes, redo the same stage. End each stage reply with one line naming the next step. If the user already gave a later input (a topic, a length, a voice), skip the stage it answers.

| # | Stage | User gives | Agent delivers, then stops |
|---|---|---|---|
| 1 | Topic | nothing, a niche or a topic | 15 topic ideas in 3 sections, or accepts the user's topic |
| 2 | Length and ratio | a topic choice | length and ratio menu with word and picture counts |
| 3 | Script and picture plan | a length choice | verified story notes, clean narration, picture plan table, sources |
| 4 | Voice | plan approval | the A/B/C voice question; resolves the voice |
| 5 | Build | the word **start** (or a clear OK) | pictures, upload, generation, review; nothing in between unless blocked |
| 6 | Delivery and revisions | change requests | project, player and MP4 links, sources, credits; edits on the same project |

## 0. Check the client before stage 1

1. Confirm the chat can call the Videosly tools. Call `videosly_get_guide {}` once per conversation and `videosly_get_usage {}`. Check `features.has_mcp`, `limits.video.max_duration_sec`, concurrency limits and the picture allowance. Confirm upload, generate and edit tools exist (`videosly_upload_media`, `videosly_generate_video`, `videosly_edit_video`). If MCP is missing or expired, the user connects or reauthorises it privately, then repeat the reads.
2. Note whether the chat has browser automation (needed for voice choices A and B) and a shell or code tool (needed for the scripts). Without a shell, use the chat's own code tool to run the same scripts, or give the user the exact `python3 ...` commands to run locally. Without a way to upload files over HTTP, use the [Videosly browser fallback](skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-browser-fallback.md) for the media library upload.
3. Note whether web search is available. Recent-news topics need it.

Say plainly what is missing and which step it blocks. Do not ask the user for keys or passwords.

## 1. Stage 1: topic

If the user named a topic, accept it and go to stage 2. Otherwise offer 15 ideas in 3 sections, 5 each, one line per idea with a hook question:

1. **Recent news.** Real events from recent weeks or months. Verify each by web search before listing it. If web search is unavailable, say so and leave this section out.
2. **Historical.** Disasters, inventions, wars and how they started, epidemics, engineering feats, court cases.
3. **Mysteries, UFOs, spies and heists.** Declassified sightings, espionage cases, famous robberies, unsolved disappearances.

Strong topics have a date, a place you can show, named people with free photos on Commons, a turning point and a question the viewer wants answered. Prefer topics whose Wikipedia article has several images. Details and examples: [research and script](skills/clonevoice-videosly-wikipedia-documentary-videos/references/research-and-script.md).

## 2. Stage 2: length and ratio

Ask once. Default 60 seconds, 16:9. Offer:

| Length | Planning words (140/min) | Pictures (approx.) |
|---|---|---|
| 30 s | ~70 | 5–8 |
| 60 s (default) | ~140 | 8–15 |
| 3 min | ~420 | 23–45 |
| 5 min | ~700 | 25–50 |
| 10 min | ~1,400 | 50–100 |

Short videos (60–180 s) get one picture every 4–8 seconds; longer ones one every 6–12 seconds. Offer 9:16 for Shorts, Reels and TikTok. Check the choice against `limits.video.max_duration_sec` and the picture allowance from `videosly_get_usage`. If the account cannot deliver it, say so before writing anything.

## 3. Stage 3: research, script and picture plan

### Research

Run several searches (timeline, causes, key people, numbers, aftermath, disputes). Read the Wikipedia article and its cited sources as the minimum. Check every date, name and number that will be spoken or shown on a card against at least one reliable source. Note where sources disagree and say both. Recent-news topics stick to reported facts. No defamation of living people. Violence stays non-graphic.

### Script

Write for the ear: sentences of 6–16 words, one idea each, concrete dates, places, names and numbers. Open on the most dramatic moment, then step back. Give the eye something new every few seconds. End by answering the opening question with one memorable line. No "like and subscribe".

Word budget: plan at about 140 words a minute. Cloned CloneVoice voices read about 2.2 words a second (about 130 a minute) in Videosly tests: a 149-word script came out at 69 seconds. If the account's limit is tight, plan at 130 a minute.

Spell numbers and abbreviations the way they should be read ("eighteen fifty-eight", "Member of Parliament") when the voice might misread them. Cards keep the written form.

### Picture plan

Split the narration into beats. Give each beat one to three pictures, and give each picture exactly one route:

- **`wikipedia`**: a real named person, real place, real event photo, real document, newspaper, map, flag, artwork or historic logo.
- **`card`**: any picture whose job is to show words (date, name tag, quote, statistic, headline, list, timeline, letter text, chapter title, end title, source credits). Rendered locally so the spelling is exact. Never ask an image model to draw words.
- **`videosly`**: mood, atmosphere, metaphor, generic people from behind or in silhouette, objects, landscapes, reconstructions of unphotographed moments with no identifiable real face.

Never use the image model to fake a real identifiable person or a real event photograph. If Commons has no free image of a real person, use a `card` name tag with their dates. Avoid the same route three times in a row when you can. Aim for roughly 40–60 % `wikipedia`, 15–30 % `card`, 20–40 % `videosly`. Every picture gets a `cue`: the word in its narration where it should appear.

Captions for `videosly` pictures describe one visible scene, the era, the light and the look, and end with "no text". They never ask for letters, words, signs, logos or a named person. Details: [picture plan](skills/clonevoice-videosly-wikipedia-documentary-videos/references/picture-plan.md) · [routing rules and examples](docs/picture-routing.md).

### What the user sees in stage 3

1. **Story notes**: a short summary, a dated timeline, key people and places, numbers with their source, disputed points.
2. **Clean narration**: the full spoken script in one block, with no beat markers, timestamps or tags, and its word count and expected length.
3. **Picture plan table**: beat, narration, route, what the picture is, and the source search or caption.
4. **Sources**: links.

Then stop and wait for approval. When the user approves, save the plan as `output/<slug>/plan.json` (shape in [5.1](#51-complete-the-plan-file), with `targetSeconds` but no files, credits or media yet) and check it with `python3 $SK/scripts/plan_check.py output/<slug>/plan.json --allow-missing-files` before you ask the voice question. Missing files and Wikipedia credits show as warnings at this point; fix every error.

## 4. Stage 4: voice

Ask one question with three choices:

> Which voice should narrate?
> **(A)** Upload an MP3 or WAV of a natural-sounding voice and I will clone it in CloneVoice (you attach the file and tick the terms box).
> **(B)** Tell me the name of a voice already in your CloneVoice My Voices.
> **(C)** Use a Videosly system voice (I will list a few that fit).

- **A.** Clone only the user's own voice or a voice they have written permission to use; ask if unclear. At app.clonevoice.ai, reuse a completed clone of the same speaker if My Voices has one. Otherwise open **Clone Voice** (`/voice/create`), fill Voice Name, Language and Gender, let the user attach the file (MP3, WAV, WEBM, OGG, M4A, up to 10 minutes) and tick the terms box, click **Clone Voice** once and wait for **Completed** in My Voices. Read the numeric `id` from the clone's result block.
- **B.** Open CloneVoice **My Voices** in the browser, find the named voice, check it is Completed, read its numeric `id`.
- **C.** Call `videosly_find_options {"kind":"voices","query":"<style, gender or language>"}`, show three or four that fit, and use the value the user picks.

For A and B use `look.voice: "clonevoice:<numeric id>"`. Never use the `uuid` from the same block: the call is accepted and the video then fails with "CloneVoice: The voice id field is required." Clones are not listed by `videosly_find_options` but work by ID. CloneVoice must be connected inside Videosly; if it is not, the user connects it once under Integrations with their own key **(to confirm in app)**. Avoid CloneVoice `/purchases`. Details: [voice choice](skills/clonevoice-videosly-wikipedia-documentary-videos/references/voice-choice.md) · [CloneVoice browser flow](skills/clonevoice-videosly-wikipedia-documentary-videos/references/clonevoice-browser-flow.md).

Record the voice in `plan.json` (`voice`), then wait for **start**.

## 5. Stage 5: build

Do not stop between steps unless something blocks. Report a blocker with the step and what the user must do.

### 5.1 Complete the plan file

Update `output/<slug>/plan.json`, the single source of truth for every script and call. It was saved at the end of stage 3 and got its `voice` at stage 4. Shape (see [plan.example.json](skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/plan.example.json)):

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

`targetSeconds` is the agreed length; `plan_check.py` uses it for the word budget. `voice.choice` is `clone`, `existing` or `system`. `n` is unique across the whole video. `route` is exactly `wikipedia`, `card` or `videosly`. `wikipedia` and `card` pictures have a local `file` (relative to the plan's folder) and, after upload, a `media` field `lib:<id>`. `videosly` pictures have only a `caption`, never `media`. Do not write a `wikipedia` picture's `credit` yourself: `wiki_images.py fetch` fills `credit` and `source_title` from the file page. A `wikipedia` picture may also carry `pick` (a Commons `File:` title) and `fit` (`"crop"` or `"pad"`).

### 5.2 Fetch the Wikipedia pictures

Search candidates for each `wikipedia` picture and look at them before choosing:

```bash
python3 $SK/scripts/wiki_images.py search "Great Stink 1858 Punch cartoon" --limit 8
python3 $SK/scripts/wiki_images.py article "Great Stink"
```

Pick files that are public domain, CC0, CC BY or CC BY-SA (the script filters the rest out unless `--any-licence` is given; do not use that flag for this workflow). Prefer at least 1,000 px on the long side; warn the user under 800 px. No fair-use or "all rights reserved" images. Then download, convert and fit them to the plan's ratio:

```bash
python3 $SK/scripts/wiki_images.py fetch --plan output/<slug>/plan.json
```

The default pads with a blurred background so nothing is cut; `--crop` fills the frame instead for the whole run, and a picture's own `"fit": "crop"` or `"pad"` wins over it (in 9:16, crop a landscape photo whose subject sits in the middle). Without a `pick`, fetch takes the first free result that is at least 800 px on its long side. Use `--n <n> --pick "File:<name>" --force` for one picture (or store `pick` in plan.json); `--pick` on the command line wins over a stored pick and is saved as the new `pick`. The script writes `credits.json` (author, licence, source URL) and updates `file` and `credit` in the plan. It sends a generic User-Agent, makes at most one request a second and retries at most three times. If no free image exists for a real person, change that picture to a `card` name tag. Details: [Wikipedia images](skills/clonevoice-videosly-wikipedia-documentary-videos/references/wikipedia-images.md).

### 5.3 Render the text cards

```bash
python3 $SK/scripts/make_cards.py --plan output/<slug>/plan.json --preview
```

Card types: `title`, `chapter`, `date`, `name`, `quote`, `stat`, `document`, `timeline`, `map-label`, `credits`. Output is exactly 1920×1080 (16:9), 1080×1920 (9:16) or 1080×1080 (1:1), dossier style: warm paper, typewriter or serif type, red `#d0312d` only for emphasis, 8 % safe margins, text shrunk to fit. Open `cards_contact.jpg` and check every spelling, date and number against the story notes. Re-render one card with `--only <n>`. Details: [text cards](skills/clonevoice-videosly-wikipedia-documentary-videos/references/text-cards.md).

### 5.4 Check the plan

```bash
python3 $SK/scripts/plan_check.py output/<slug>/plan.json
```

It checks routes, that each `wikipedia` and `card` file exists at the right canvas size and at least 800 px, that `videosly` pictures have a caption and no media, that no caption asks for text, letters, words or a logo, that every `wikipedia` picture has a credit, that no Commons original (read from `credits.json`) is under 800 px on its long side (wikipedia files are padded to the canvas, so this is the real size check), that every `n` is unique, and the word count against `targetSeconds` (a warning when an estimate runs over 10 %). Fix every error before uploading. It exits non-zero on errors.

### 5.5 Upload the local pictures to Videosly

**(to confirm in a run)** for still images; this route was confirmed for video clips.

```bash
python3 $SK/scripts/upload_to_videosly.py --list output/<slug>/plan.json
```

This prints filename, `mimeType` and byte size for every `wikipedia` and `card` picture. For each picture, in plan order:

1. Call `videosly_upload_media {"filename":"01_punch_cartoon.jpg","mimeType":"image/jpeg","size":<bytes>}`. It returns an upload URL and an `uploadId`.
2. PUT the bytes: `python3 $SK/scripts/upload_to_videosly.py --url "<upload url>" --file output/<slug>/pics/01_punch_cartoon.jpg --content-type image/jpeg`. The script prints only the host and status; treat the signed URL as private and do not paste it into chat.
3. Call `videosly_upload_media {"uploadId":"<uploadId>"}` to finalise. It returns `lib:<id>`. Write it into that picture's `media` field at once.

If the MCP upload refuses images or the chat cannot PUT a file, use the browser: app.videosly.ai → **Media Library → My Media → Images → Upload file**, then find each file with `videosly_find_media` (source per the live schema) and record its `lib:<id>` **(to confirm in a run)**. Run `plan_check.py` again so every uploaded picture has its `media`. [Videosly browser fallback](skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-browser-fallback.md)

### 5.6 Choose the look

- Call `videosly_list_skills` and, if one fits a documentary or still-picture video, `videosly_get_skill` for its instructions. Take the caption field name and the cue/timing field names for pictures from `videosly_get_guide` or that skill.
- Captions: `videosly_find_options {"kind":"captions","query":"clean"}` and use the returned preset.
- Music: default none (`music: {"track": "none"}`). If the user asked for music, use `videosly_find_options {"kind":"music"}` and keep it low under the narration.

### 5.7 Generate one project

Apply the prevention checks of the [stall guard](skills/clonevoice-videosly-wikipedia-documentary-videos/references/stall-recovery.md) first: one cloned-voice project at a time, write down the payload and its `idempotencyKey` before sending.

Call `videosly_generate_video` once with `title`, `description` (include the image credits), `hashtags`, `aspectRatio`, a unique `idempotencyKey`, `composition: {language, segments}` and `look: {voice, captions, music}`. One composition segment per plan segment, in order, with its `passage`, `narration` and `images` in picture order:

- uploaded picture: `{"media": "lib:<id>"}` plus the cue field from the guide;
- drawn picture: the caption in the guide's caption field plus the cue field, and no media id.

Mixing `lib:` and drawn pictures in one call is **(to confirm in a run)**. If Videosly rejects it, generate with every picture as a drawn caption (each `wikipedia` and `card` picture described as a plain placeholder with no text), then, once ready, swap each placeholder with one `videosly_edit_video` call that holds one `replace_picture` per picture: `{"op":"replace_picture","sceneId":"<scene id>","picture":<n>,"media":"lib:<id>"}`. That operation is in the schema but not yet confirmed in a run. Full call shapes: [Videosly MCP flow](skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-mcp-flow.md).

Save the returned `videoId` at once. If the create outcome is unclear (timeout, lost answer), check before sending again, and reuse the same `idempotencyKey` only for an identical retry.

### 5.8 Wait

Poll `videosly_get_video` at the returned `pollAfterSec`. Record `status`, `step` and the voiceover counts each time. Slow is not stalled. On `failed`, read the reason and any list of missing pictures (a field such as `missingPictures`, per the live schema **(to confirm in a run)**); a failed project gets one unchanged `videosly_retry_video`. Only a verified stall gets one replacement project. Follow the [stall guard](skills/clonevoice-videosly-wikipedia-documentary-videos/references/stall-recovery.md).

## 6. Review

Open the ready project with `videosly_open_video` to get the player and scene ids. Call `videosly_get_scene` for each scene to read picture numbers, captions and cue words (it returns no image URLs). Check:

- picture order matches the plan, and every `lib:` picture landed on its beat;
- no drawn picture shows invented words, a fake real person or a fake event photo;
- the voice is the chosen one in every scene;
- captions match the narration (captions transcribed from audio can differ from the script);
- aspect ratio (16:9 measured 1920×1088 in earlier runs) and actual duration against the target and `limits.video.max_duration_sec`.

If a check needs playback you cannot hear or see, say which one is still open. Fix problems with `videosly_edit_video` on the same `videoId` (for example `replace_picture` for a wrong picture, or the caption and music ops the live schema lists, shown in earlier schemas as `set_captions` and `set_music` **(to confirm in a run)**). Read the live schema first. Use `videosly_undo` to step back a bad edit. A changed narration line goes back to the user for approval first. If the read runs over the limit, trim words in the script, get approval, and edit. Use the browser fallback only for a single edit MCP cannot do, then read the project back through MCP.

## 7. Render and deliver

The MP4 normally renders by itself when the project becomes ready. Edits do not update an earlier MP4: after any edit, call `videosly_render_video` once and watch `mp4Status` with `videosly_get_video`. On completion take the `downloadUrl`. If the render fails, report the reason and still give the editable project.

Deliver in the chat:

1. Videosly project link and player link, exactly as returned, and the `videoId`.
2. MP4 download link.
3. Voice used, actual duration and aspect ratio.
4. Sources for every fact (links).
5. Image credits from `credits.json` (author, licence, source URL), already in the video description.
6. Any check still open.

Nothing is published, scheduled or deleted by this workflow.

## 8. Revisions

Make changes on the same project with `videosly_edit_video`. For a new Wikipedia picture or card: fetch or render it, run `plan_check.py`, upload it, then `replace_picture`. For a new drawn picture: change its caption through the operation the live schema offers. Keep `plan.json` in step with every change. Render once after the last edit and deliver the new MP4 link. [Troubleshooting](docs/troubleshooting.md) · [Worked example](examples/the-great-stink-1858.md)

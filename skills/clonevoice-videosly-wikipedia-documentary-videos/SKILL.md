---
name: clonevoice-videosly-wikipedia-documentary-videos
description: Make a narrated documentary video from a topic, with real Wikipedia / Wikimedia Commons pictures, locally rendered text cards (dates, names, quotes, documents, timelines), Videosly-drawn mood pictures and a CloneVoice or Videosly voice, assembled in one editable Videosly project. Use for documentary, history, true-story, mystery, spy, heist, UFO or recent-news explainer videos, faceless history channels, "make a documentary about X", Wikipedia-image videos, or any request that names Videosly with CloneVoice for a narrated factual video.
---

# Make a documentary video with Wikipedia pictures and a CloneVoice voice

Take a topic (or offer topics) and a voice choice. Research the story, write the narration, plan one picture per beat, build the pictures, upload them to the Videosly media library, and assemble one editable, captioned Videosly project. Defaults: about 60 seconds, 16:9, captions on, no music. Deliver the project link, player link and MP4 link in the chat.

Everything for one video lives in `output/<slug>/` in the working folder. `output/<slug>/plan.json` is the single source of truth: narration, pictures, routes, files, credits and `lib:` ids. Its format is in [picture-plan.md](references/picture-plan.md) and [scripts/plan.example.json](scripts/plan.example.json). Below, `$SKILL` is the path of this skill folder.

**(to confirm in a run)** marks a step not yet confirmed in a real run of this repo. Read the live Videosly tool schema before every write; arguments shown in the references are examples.

## Steps

1. **Check the tools.** The chat needs the Videosly MCP, browser automation (for app.clonevoice.ai and Videosly fallbacks) and a shell or code tool with Python 3.9+ (`requests`, `Pillow`). Set up the scripts once in the working folder: `python3 -m venv .venv && .venv/bin/pip install "requests>=2.28" "Pillow>=10.0"` (on Windows `.venv\Scripts\pip`; with the full repo, `pip install -r requirements.txt` does the same). Stock macOS `python3` (3.9) works. Installing into the system Python can fail with `externally-managed-environment`; the venv avoids that. From then on, every `python3 ...` command in this skill and its references means `.venv/bin/python` (on Windows `.venv\Scripts\python`). Call `videosly_get_guide {}` once and `videosly_get_usage {}`. Check `features.has_mcp`, `limits.video.max_duration_sec`, concurrency and picture allowance. If a tool is missing, say which one and what it blocks. The user handles passwords, sign-in, API keys, connector authorisation, consent and terms boxes, and billing. Never type credentials.

2. **Work in stage gates.** One stage per reply. Show the result, end with one line `Next: <what happens next> (reply "next" or tell me changes)`, and wait. If the user already gave a later-stage input (topic, length, script, voice), skip the stages it covers. [Stage gates, research and script](references/research-and-script.md)

3. **Stage 1: topics.** Offer 15 ideas in 3 sections: recent news (verify each by web search first), historical, and mysteries / UFO / spies / heists. Five per section, one-line hook each. Accept the user's own topic.

4. **Stage 2: length and shape.** Ask for duration (30 s, 60 s, 3 min, 5 min, 10 min; default 60 s) and aspect ratio (16:9 default, or 9:16). Check the duration against `limits.video.max_duration_sec`.

5. **Stage 3: story, script and picture plan.** Research the story and check every date, name and number against at least one reliable source (the Wikipedia article and its citations at minimum). Deliver three things: the verified story notes with sources, the clean narration script (no beat markers, no timestamps) inside the word budget, and the picture plan table. Route every picture to exactly one of three routes:
   - `wikipedia`: real people, places, events, documents, maps, artworks. Free licences only. [Wikipedia images](references/wikipedia-images.md)
   - `card`: anything whose job is to show words (date, name tag, quote, number, document text, timeline, titles, credits). Rendered locally so spelling is exact. [Text cards](references/text-cards.md)
   - `videosly`: mood, atmosphere, metaphor, generic scenes with no text and no identifiable real person. Write only the caption; Videosly draws it **(to confirm in a run)**.
   Never ask an image model to draw words or to fake a real person or a real event photograph. [Picture plan and routing](references/picture-plan.md) · [Routing examples](../../docs/picture-routing.md)
   When the user approves, save the plan as `output/<slug>/plan.json` (with `targetSeconds`; no files, credits or media yet) and check it with `python3 "$SKILL/scripts/plan_check.py" output/<slug>/plan.json --allow-missing-files`. Missing files and Wikipedia credits are warnings at this point; fix every error.

6. **Stage 4: ask the voice question.** Ask it once, as one message with three choices, and wait for the answer. Never pick a voice for the user. Use the full wording in [voice-choice.md](references/voice-choice.md); in short:

   > **Which voice should narrate this documentary?** Reply with A, B or C.
   > **A. Clone a voice from a recording.** Attach an MP3 or WAV of one person speaking naturally (your own voice, or one you have written permission to use). I fill in the CloneVoice form; you attach the file and tick the terms box.
   > **B. Use a voice you already have in CloneVoice.** Tell me its exact name in **My Voices**.
   > **C. Use a Videosly narrator.** Describe the voice you want and I will list matching Videosly voices.

   A: clone at app.clonevoice.ai by browser; the user attaches the file and ticks the terms box. B: read the clone's numeric `id` in My Voices. Both give `look.voice: "clonevoice:<numeric id>"`, never the `uuid`. C: `videosly_find_options {"kind":"voices","query":"<style>"}` and use the returned voice value. Write the result into `plan.json` as `voice`. [Voice choice](references/voice-choice.md) · [CloneVoice browser flow](references/clonevoice-browser-flow.md)

7. **Stage 5: build after "start".** Complete `output/<slug>/plan.json` (it already holds the approved plan, `targetSeconds` and `voice`; update it if anything changed). Then build the pictures and check the plan:

   ```bash
   python3 "$SKILL/scripts/wiki_images.py" fetch --plan output/<slug>/plan.json
   python3 "$SKILL/scripts/make_cards.py" --plan output/<slug>/plan.json --preview
   python3 "$SKILL/scripts/plan_check.py" output/<slug>/plan.json
   ```

   Look at every downloaded picture and the card contact sheet yourself. Fix wrong subjects, low resolution, misspellings and overflow before going on. `plan_check.py` must exit with no errors.

8. **Upload to the Videosly media library.** List what to upload with `python3 "$SKILL/scripts/upload_to_videosly.py" --list output/<slug>/plan.json`. For each file: `videosly_upload_media {filename, mimeType, size}` returns an upload URL and `uploadId`; PUT the bytes with `upload_to_videosly.py --url "<upload url>" --file <path> --content-type image/jpeg` (or `image/png`); then `videosly_upload_media {uploadId}` returns `lib:<id>`. Write it into that picture's `media` field. Still images by this route are **(to confirm in a run)**. If it fails, upload in the browser Media Library and find the ids with `videosly_find_media`. [Videosly MCP flow](references/videosly-mcp-flow.md) · [Browser fallback](references/videosly-browser-fallback.md)

9. **Generate once.** Apply the [stall guard](references/stall-recovery.md) first: one cloned-voice project at a time, a unique `idempotencyKey`, the payload saved before sending. Call `videosly_generate_video` once with every segment in order: uploaded pictures as `{"media":"lib:<id>"}` and drawn pictures as captions, plus `look.voice`, captions and `music: {"track":"none"}` unless asked. Mixing `lib:` and drawn pictures in one call is **(to confirm in a run)**; if rejected, use the placeholder-then-`replace_picture` fallback in [the MCP flow](references/videosly-mcp-flow.md). Save the returned `videoId` at once.

10. **Poll and review.** Poll `videosly_get_video` at `pollAfterSec`. When `ready`, call `videosly_open_video` and `videosly_get_scene` per scene. Check picture order against the plan, cue words, captions against the narration, the voice, card text not covered by captions, and the actual duration. Fix with `videosly_edit_video` on the same `videoId`. A failed project gets one unchanged `videosly_retry_video`; only a verified stall gets one replacement.

11. **Render and deliver.** The MP4 normally renders automatically. After edits, call `videosly_render_video` once and watch `mp4Status` until it returns `downloadUrl`. In the chat, give the project link, player link and MP4 link (only links the tools returned), the video id, voice used, duration, the sources list and the picture credits text for the video description (from `output/<slug>/credits.json`). Then offer revisions. No publishing, scheduling or deletion.

## Rules

- Facts first: no date, name, number or quote goes into narration or a card unless a source supports it. Recent-news topics stick to reported facts. No defamation of living people. Violence stays non-graphic.
- Images: public domain, CC0, CC BY or CC BY-SA only, with author, licence and source URL recorded. No fair-use or all-rights-reserved files. Prefer at least 1000 px on the long side; warn under 800 px.
- Wikimedia etiquette: a generic descriptive User-Agent with no personal email, at most 1 request per second.
- Voice: ask for ownership or written permission before cloning anyone's voice. Reuse an existing completed clone of the same speaker. Avoid `/purchases` in CloneVoice.
- Keep `plan.json` current after every step so a new chat can resume from it.

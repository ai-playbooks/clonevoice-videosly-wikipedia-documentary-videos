# Changelog

## 0.1.0 (2026-12-11, first draft)

- First draft of the topic-to-documentary workflow: stage gates (topic, length and ratio, script and picture plan, voice, build, delivery), research and fact-check rules, and a word budget of 140 words a minute for planning and about 130 for cloned voices.
- Three picture routes, one per picture: `wikipedia` (Wikimedia Commons, free licences only, credits recorded), `card` (text cards rendered locally) and `videosly` (drawn by Videosly's image model from a caption). Routing rules in [docs/picture-routing.md](docs/picture-routing.md).
- One voice question with three choices: (A) clone an uploaded MP3 or WAV in CloneVoice, (B) use an existing CloneVoice voice, (C) use a Videosly system voice.
- `plan.json` as the single source of truth, and four scripts: `wiki_images.py`, `make_cards.py`, `upload_to_videosly.py`, `plan_check.py`.
- Reused facts from sibling runs on 2026-12-04: numeric CloneVoice `id` (not the `uuid`), the CloneVoice form, the `videosly_upload_media` route for clips, generation with `lib:` media, automatic MP4, 1920×1088 output for 16:9, and the stall guard. See [docs/tested-run.md](docs/tested-run.md).
- Agent entry points for ChatGPT, Claude, Codex, Gemini and Grok, a paste-in prompt, a system prompt and a worked example ([The Great Stink of 1858](examples/the-great-stink-1858.md)).

### Not yet run

- The whole workflow end to end.
- Pictures drawn by Videosly from captions.
- Uploading still images (JPG, PNG) through `videosly_upload_media`, and the browser Media Library upload fallback.
- Mixing uploaded `lib:` pictures and Videosly-drawn pictures in one `videosly_generate_video` call; the caption and cue field names come from the live guide.
- The placeholder-then-`replace_picture` fallback in `videosly_edit_video`.
- All four scripts against the live Commons API and a real Videosly upload URL.
- Connecting CloneVoice under Videosly Integrations (it was already connected in the sibling runs).
- Vertical 9:16 output, videos longer than 150 seconds, and how drawn and uploaded pictures count against the picture allowance.

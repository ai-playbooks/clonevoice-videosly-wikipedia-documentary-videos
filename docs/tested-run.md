# What has been tested

This repo (version 0.1.0, 2026-12-11) has **not been run end to end**. Its voice and Videosly steps reuse facts from real runs of the two sibling repos on 2026-12-04: [clonevoice-videosly-videoexpress-your-voice-videos](https://github.com/ai-playbooks/clonevoice-videosly-videoexpress-your-voice-videos) and its animated-scenes variant. Those runs used real, signed-in accounts, drove CloneVoice in a browser and Videosly through its MCP tools.

## Confirmed in the sibling runs (2026-12-04)

| Step | What happened |
|---|---|
| CloneVoice form | app.clonevoice.ai → Clone Voice (`/voice/create`) has Voice Name, Language, an optional sample script, an uploader (MP3, WAV, WEBM, OGG, M4A, up to 10 minutes; microphone up to 1 minute), Gender (Male/Female), a terms checkbox and one Clone Voice button. |
| Clone status | My Voices shows the clone's card with status **Completed**. |
| Voice ID | The clone's result block holds a `uuid` and a numeric `id`. Videosly takes `look.voice: "clonevoice:<numeric id>"`. With the `uuid` the call is accepted and the video then fails: "CloneVoice: The voice id field is required." |
| Voice lookup | `videosly_find_options` (voices) lists Videosly's system voices only. Clones are not listed and still work by ID. |
| Guide and usage | `videosly_get_guide {}` and `videosly_get_usage {}` answer at the start; usage shows `features.has_mcp`, `limits.video.max_duration_sec`, concurrency and the picture allowance. |
| Upload route | `videosly_upload_media {filename, mimeType, size}` returned an upload URL and `uploadId`; an HTTP PUT of the file bytes, then `videosly_upload_media {uploadId}`, returned `lib:<id>`. This was done with **video clips**. |
| Generate with uploaded media | Four films of 60 to 150 seconds built from uploaded clips (`{"media":"lib:<id>", "start", "end", "volume": 0}`) were narrated in a cloned voice through one `videosly_generate_video` call each, with `music.track: "none"`. |
| Duration | A 60-second plan of 149 words came out at 69 seconds in a cloned voice (about 2.2 words per second). |
| Output | 16:9 output measured 1920×1088. The MP4 rendered automatically. |
| Review | `videosly_get_video` polled at `pollAfterSec`; `videosly_open_video` gave the player and scene ids; `videosly_get_scene` gave picture numbers, captions and cue words, but no image URLs. |
| Stall | With five cloned-voice projects generating at once, two stayed one voice take short for 25 minutes although CloneVoice showed every take Completed. One resubmitted alone finished in about 2 minutes. A "file the video opens on could not be used ... 404" failure was fixed by one unchanged `videosly_retry_video`. |

## Checked while writing this repo (2026-12-11)

- The Commons API calls the worked example relies on: `list=search` in namespace 6 and `prop=imageinfo` with `extmetadata` returned the titles, sizes, licences and authors listed in [the Great Stink example](../examples/the-great-stink-1858.md). These were run by hand, not through `wiki_images.py`.
- The facts in that example's narration against the English Wikipedia articles "Great Stink" and "Joseph Bazalgette" on the same day.

## Not yet run in this repo

- **The whole workflow end to end**, in any client.
- **Uploading still images** (JPG, PNG) through `videosly_upload_media`. Only clips were uploaded in the sibling runs.
- **The browser Media Library upload** and finding those files with `videosly_find_media`.
- **Pictures drawn by Videosly from captions.** The animated-scenes sibling planned this route but also did not run it.
- **Mixing `lib:` pictures and drawn pictures** in one `videosly_generate_video` call, and the caption and cue field names the live guide gives for that.
- **The placeholder-then-`replace_picture` fallback.** The op is in the `videosly_edit_video` schema but was not used in a run.
- **The four scripts** (`wiki_images.py`, `make_cards.py`, `upload_to_videosly.py`, `plan_check.py`) against the live Commons API and a real Videosly upload URL.
- **Cloning by the agent.** In the sibling runs the clone already existed. Attaching the file and ticking the terms box are written as user steps.
- **Connecting CloneVoice under Videosly Integrations.** It was already connected.
- **How uploaded and drawn pictures count** against the picture allowance.
- **Vertical 9:16** and videos longer than 150 seconds.
- **ChatGPT, Gemini and Grok clients** for this workflow. Their setup pages mark client-specific steps **(to confirm in a run)**.

## Practical notes carried over

- Run one cloned-voice project at a time. See the [stall guard](../skills/clonevoice-videosly-wikipedia-documentary-videos/references/stall-recovery.md).
- Plan with 140 words a minute, then expect about 130 a minute (2.2 words per second) from a cloned voice. Trim if the estimate passes `limits.video.max_duration_sec`.
- Fill text fields with a form-fill action. In a sibling run, select-all and type merged the new text into the old.
- Text cards are rendered at 1920×1080; Videosly's 16:9 frame is 1920×1088. Check in the player that nothing important sits at the very top or bottom edge.

When you run this workflow, add a dated section here with what worked, what failed and the exact field names the live guide used.

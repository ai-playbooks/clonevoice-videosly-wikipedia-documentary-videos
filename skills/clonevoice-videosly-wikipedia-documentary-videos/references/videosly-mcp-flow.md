# Upload, generate and edit with the Videosly MCP

Purpose: turn an approved `plan.json` into one editable Videosly project: upload every Wikipedia and card picture as `lib:<id>`, generate with those plus Videosly-drawn pictures, check it, edit it, render it and deliver the links.

What earlier runs of the sibling repos confirmed (2026-12-04): the upload route with video clips, `lib:` media narrated in a cloned voice, `clonevoice:<numeric id>`, polling and the automatic MP4. What this repo has **not** run yet: uploading still images, mixing `lib:` and drawn pictures in one call, and `replace_picture` edits. Those steps are marked **(to confirm in a run)**. Always read the live tool schema before a write. Every argument below is an example. See [tested run](../../../docs/tested-run.md).

Commands below run from the repo root. The scripts are in [`../scripts/`](../scripts/).

## 1. Check the connector

1. Call `videosly_get_guide {}` once per conversation and `videosly_get_usage {}`.
2. Check `features.has_mcp`, `limits.video.max_duration_sec`, the concurrency limit and the picture allowance.
3. Confirm these tools are present: `videosly_upload_media`, `videosly_find_options`, `videosly_find_media`, `videosly_generate_video`, `videosly_get_video`, `videosly_open_video`, `videosly_get_scene`, `videosly_edit_video`, `videosly_retry_video`, `videosly_render_video`, `videosly_undo`. If they are missing, ask the user to connect or re-authorise the Videosly MCP in their client privately, then read again.
4. Stop before spending credits if the aspect ratio, the target duration or the number of drawn pictures cannot be delivered. Tell the user what the limit is.

## 2. Read the picture fields and pick a skill

1. Call `videosly_list_skills`. If one fits a still-picture documentary, read it with `videosly_get_skill`. Use its style preset if the user has no other wish.
2. From the guide and the chosen skill, write down:
   - the field name for a drawn picture's visual caption;
   - the field name(s) that place a picture on a word (cue) or a time;
   - how passages group segments.
3. The JSON below uses this repo's `plan.json` names, `caption` and `cue`, as stand-ins. **Rename them to the live field names** before you send anything. If the guide has no cue field, leave cues out and let Videosly spread the pictures over the segment.
4. Count the `videosly` pictures in `plan.json`. They are drawn by Videosly and use picture allowance. Compare with the allowance from `videosly_get_usage`. Whether uploaded `lib:` pictures also count is **(to confirm in a run)**.

## 3. Upload every Wikipedia and card picture

Do this only after `plan_check.py` passes:

```bash
python3 skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/plan_check.py output/<slug>/plan.json
python3 skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/upload_to_videosly.py --list output/<slug>/plan.json
```

`--list` prints filename, mimeType and byte size for every `wikipedia` and `card` picture. Then, **one picture at a time**, in plan order:

**Step 1, ask for an upload slot.**

```json
{"filename": "01_punch_cartoon.jpg", "mimeType": "image/jpeg", "size": 412883}
```

Call `videosly_upload_media` with these values. It returns an upload URL and an `uploadId`. Treat the URL as private: do not paste it into the chat or a file, and pass it straight to the next command.

**Step 2, send the bytes.**

```bash
python3 skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/upload_to_videosly.py --url "<upload url>" --file output/<slug>/pics/01_punch_cartoon.jpg --content-type image/jpeg
```

The script does an HTTP PUT and prints only the host and status. Use `image/png` for PNG cards. Without the script, `curl -sS -X PUT -H "Content-Type: image/jpeg" --data-binary @<file> "<upload url>"` does the same.

**Step 3, finalise.**

```json
{"uploadId": "<uploadId from step 1>"}
```

Call `videosly_upload_media` again with only the `uploadId`. It returns `lib:<id>`. Write it into that picture's `media` field in `plan.json` straight away.

Rules for this section:

- Uploading still JPG/PNG images by this route is **(to confirm in a run)**. It was confirmed with video clips.
- If the PUT fails, retry it once. If the URL has expired or the retry fails, start again at step 1 for that file only.
- If a finalise answer is unclear, check with `videosly_find_media` (source and query per the live schema, for example the filename) before uploading the same file again.
- If the client has no shell or no network for the PUT, or Videosly refuses image uploads, use the [Media Library upload](videosly-browser-fallback.md#upload-pictures-in-the-media-library) and look the files up with `videosly_find_media`.
- When done, every `wikipedia` and `card` picture has `media: "lib:<id>"`, and no `videosly` picture has `media`. Run `plan_check.py` again.

## 4. Build the composition

Map `plan.json` straight across. Keep segment and picture order.

| plan.json | composition |
|---|---|
| `language` | `composition.language` |
| each segment's `passage` and `narration` | `segments[].passage`, `segments[].narration` |
| a `wikipedia` or `card` picture | `{"media": "lib:<id>", "cue": "<word>"}` |
| a `videosly` picture | `{"caption": "<visual caption>", "cue": "<word>"}` (no media) |
| `aspectRatio` | `aspectRatio` |
| `voice.value` | `look.voice` |
| `captions` | `look.captions` with a preset from `videosly_find_options {"kind":"captions","query":"clean"}` |
| `music` | `look.music`; default `{"track": "none"}`; otherwise a track from `videosly_find_options {"kind":"music",...}` |

Fill `title`, `description` and `hashtags` as the guide asks. Put the Wikimedia credit lines in `description` if they fit the guide's limits; the full list from `output/<slug>/credits.json` always goes in the delivery message.

The user approved the narration and picture plan at stage 3 and wrote "start" at stage 5; do not ask again unless the narration, a caption or the picture list changed since then (then show only the change and get an OK). Go straight to the **Prevent** checks in the [stall guard](stall-recovery.md#prevent-before-the-create-call).

## 5. Generate (mixed call)

**(to confirm in a run)**: `lib:` pictures and drawn pictures in one call.

```json
{
  "title": "The Great Stink of 1858",
  "description": "In the hot summer of 1858 the Thames turned into an open sewer and London's Parliament had to act. Images: Wikimedia Commons, see credits.",
  "hashtags": ["history", "london", "documentary"],
  "aspectRatio": "16:9",
  "idempotencyKey": "great-stink-1858-v1",
  "composition": {
    "language": "en",
    "segments": [
      {
        "passage": 1,
        "narration": "In the summer of 1858, London could not breathe.",
        "images": [
          {"media": "lib:<id of 01_punch_cartoon.jpg>", "cue": "1858"},
          {"media": "lib:<id of 02_date.png>", "cue": "summer"},
          {"caption": "Thick yellow haze over a river at dawn, cinematic illustration, painterly, muted colours, no text", "cue": "breathe"}
        ]
      }
    ]
  },
  "look": {
    "voice": "clonevoice:<numeric id>",
    "captions": {"preset": "<returned preset id>"},
    "music": {"track": "none"}
  }
}
```

1. Write down the payload, the `idempotencyKey` and the time **before** you send it.
2. Call `videosly_generate_video` once. Save the returned `videoId` at once.
3. If the answer is unclear (timeout, lost reply), do not send a different payload. Follow the key rules in the [stall guard](stall-recovery.md#prevent-before-the-create-call): an identical retry reuses the identical key.
4. If the call is **rejected** with a clear validation error about mixing media and captions, no project was made. Go to [section 6](#6-fallback-if-the-mixed-call-is-rejected). For any other error, read it and fix the named input (voice ID, a `lib:` id, a limit) first.

## 6. Fallback if the mixed call is rejected

**(to confirm in a run)**: `replace_picture` is in the edit schema but has not been used in a run.

1. Rebuild the composition with **every** picture as a drawn caption. For each `wikipedia` and `card` picture, use a plain placeholder caption, for example `"Plain warm paper background, empty, soft light, no text"`. Keep the same cues. The placeholders use picture allowance, so check it again.
2. This is a different payload, so use a new key, for example `great-stink-1858-v1-drawn`. Generate once and save the `videoId`.
3. Poll to `ready` (section 7). Call `videosly_open_video` for the scene IDs, then `videosly_get_scene` for each scene to read every picture's number, caption and cue word. Match each placeholder to its plan picture by scene, cue word and order.
4. Swap all placeholders in **one** `videosly_edit_video` call, one `replace_picture` op per picture:

```json
{
  "videoId": "<video id>",
  "operations": [
    {"op": "replace_picture", "sceneId": "<scene id>", "picture": 1, "media": "lib:<id of 01_punch_cartoon.jpg>"},
    {"op": "replace_picture", "sceneId": "<scene id>", "picture": 2, "media": "lib:<id of 02_date.png>"}
  ]
}
```

5. Read back with `videosly_get_video` (check the last-edit field the live schema returns, shown in earlier schemas as `lastEdit` **(to confirm in a run)**, before any retry of an unclear edit) and `videosly_get_scene`. If a swap landed on the wrong picture, use `videosly_undo` and redo that op.
6. If `replace_picture` is refused too, report it, keep the project and use the [browser fallback](videosly-browser-fallback.md#a-specific-edit-the-mcp-cannot-do) for the swaps.

## 7. Poll

Call `videosly_get_video {"videoId":"<id>"}` and wait the returned `pollAfterSec` between calls. Follow the **Watch** rules in the [stall guard](stall-recovery.md#watch-after-the-create-call) for cloned voices.

- `status: "ready"`: go on.
- `status: "failed"`: read the reason and any list of missing pictures (a field such as `missingPictures`, per the live schema **(to confirm in a run)**), then use the [recover table](stall-recovery.md#recover).
- Slow is not stalled. Do not send a new generate call because a job is slow.

## 8. Open and check the project

1. `videosly_open_video {"videoId":"<id>"}` returns the player link and scene IDs. Share only links a tool or the app actually returned. An editor URL is **(to confirm in a run)**.
2. `videosly_get_scene` for each scene returns picture numbers, captions and cue words. It returns no image URLs.
3. Check against `plan.json`:
   - one scene per segment, in order, with the approved narration;
   - every `lib:` picture in its place, on its cue word;
   - every drawn picture close to its caption, with no garbled lettering, no fake real faces and nothing graphic;
   - the voice is the chosen one (project state and, if you can, by listening);
   - captions match what is heard;
   - runtime is near the target and under `limits.video.max_duration_sec`. 16:9 output measured 1920×1088 in earlier runs.
4. If you cannot play the video, say which checks are still open.

## 9. Edit the same project

Use `videosly_edit_video` with the same `videoId` and an `operations` array. Read the live schema first. Only `replace_picture` is a known op name (from the schema, not yet used in a run); the other op names below are examples of what the live `videosly_edit_video` schema may offer. Use the names it actually lists. Call `videosly_get_scene` with the real scene ID before you change anything in a scene. Changed narration needs the user's OK first.

| Change | Operation |
|---|---|
| A drawn picture came out wrong or shows lettering | Make a card or find a Commons image instead, upload it (section 3), then `replace_picture` with its `lib:<id>`. If the live schema has an op that redraws from a new caption, you may use that instead. |
| Wrong `lib:` picture in a slot | `replace_picture` with `sceneId`, `picture` and the right `media` |
| Caption style or emphasis | The caption op the live schema offers (shown in earlier schemas as `set_captions`, with preset and position) or its highlight op (for example `set_highlights`, exact words and scene ID) **(to confirm in a run)** |
| Music or transition | The music op (for example `set_music`, track and volume) or transition op (for example `set_transition`, type and scene ID) per the live schema **(to confirm in a run)** |
| Different voice | The voice op (for example `change_voice`) if the live schema has one and accepts the value **(to confirm in a run)**; otherwise the [voice picker](videosly-browser-fallback.md#apply-a-voice-with-the-picker) |
| Undo the last edit | `videosly_undo` |

Read back after every edit. A voice change regenerates narration and captions, so check every scene again.

## 10. Render and deliver

1. The MP4 normally renders by itself after generation. Edits do not update an old MP4. After the last edit, call `videosly_render_video` **once**, then poll `videosly_get_video` for `mp4Status`.
2. On `mp4Status: "completed"`, take the returned `downloadUrl`. If it is queued, wait. If it failed, report the reason and hand over the editable project.
3. Deliver in the chat:
   - project link, player link and MP4 link (only links the tools returned);
   - `videoId`, voice name and value, aspect ratio, actual runtime;
   - the image credits from `output/<slug>/credits.json` (author, licence, source URL), ready to paste into a description;
   - the sources used for the facts;
   - any check still open and anything that ran on a fallback.
4. Do not post, schedule, share publicly or delete anything. Those are the user's choices.

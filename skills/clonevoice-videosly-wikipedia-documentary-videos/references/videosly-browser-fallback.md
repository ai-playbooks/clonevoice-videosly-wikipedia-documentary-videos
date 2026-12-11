# Videosly browser fallback

Purpose: do one step at [app.videosly.ai](https://app.videosly.ai/) by browser automation when the Videosly MCP cannot do it: upload pictures, connect CloneVoice, apply a voice with the picker, or make one edit.

Use it for **one missing step at a time**, then go back to the [MCP flow](videosly-mcp-flow.md). A pending generation, a busy render queue or a passing error is not a reason to switch: keep using the MCP status calls. A disconnected MCP client needs reconnection by the user in their client, not the browser.

None of the signed-in screens below were used in a run. Every path here is **(to confirm in a run)**. Follow the controls you actually see and stop if they do not match. Never read page storage, hidden fields, network traffic or key values to find an ID.

## Who does what

The user does these steps privately: sign-in, passwords, verification codes, API keys, connection grants, consent and terms boxes, billing, purchases and account or user screens. Before any such screen, say what the user must do and where you will pick up, then stop reading and capturing the screen until the user is back on a normal view. Posting, scheduling and deleting are outside this workflow.

## Upload pictures in the Media Library

Use this when `videosly_upload_media` is missing, refuses still images, or the client has no shell or network for the PUT step.

1. Make the files easy to find: the names from `plan.json` already start with the picture number (`01_punch_cartoon.jpg`). If two projects could share names, ask the user whether to rename them with the slug first (`great-stink-1858_01_punch_cartoon.jpg`) and update `file` in `plan.json`.
2. Open **Media Library → My Media → Images** and use **Upload file**.
3. Many browser tools cannot fill a file input. If yours cannot, tell the user which files to attach, from which folder (`output/<slug>/pics/`), and wait for "done". Several files in one pick is fine if the uploader allows it.
4. Wait until every file shows as uploaded in the library.
5. Back in MCP, call `videosly_find_media` for each file. Use the source value the live schema gives for the user's own uploads and the filename as the query. Match by filename and preview. Write the returned `lib:<id>` into `media` in `plan.json`.
6. If a file does not show up, allow a minute for sync and search again. If it still does not show up, report which file is missing. Never use a similar picture in its place.

Then run `plan_check.py` again and continue at [build the composition](videosly-mcp-flow.md#4-build-the-composition).

## Connect CloneVoice in Videosly

Use this when Videosly reports that CloneVoice is not connected, or a generate with a correct numeric `clonevoice:<id>` fails with a connection error. The sibling run had the connection in place already.

1. Open **Integrations** (name from Videosly's public help) and find the **CloneVoice** entry.
2. Hand over before any key or authorisation screen. The user gets their key from their CloneVoice account, pastes it in Videosly privately, saves, closes any view that shows the key and tells you "done".
3. Do not read, copy, store or repeat the key.
4. Back in MCP, generate with the same numeric ID. `videosly_find_options` does not list clones, so an empty voice search is not a test of the connection.

## Apply a voice with the picker

Use this only for an **existing** project of this job, when the live schema's voice edit op (for example `change_voice`, **to confirm in a run**) cannot apply the chosen voice, or when only the voice name is visible and no numeric ID can be read.

1. Open the project that matches this job's `videoId` or its unique title and scene order. Do not touch other projects.
2. Open **Script → CloneVoice** (named in Videosly's public help) and pick the exact named voice. Check scope (all scenes) and any regeneration prompt before you apply. Save if asked.
3. If the project starts processing, let it finish. Then read it back with `videosly_get_video` and `videosly_open_video` on the same `videoId`, and check every scene.
4. Do not send a second generate call for the same video.

### New video, but the voice can only be set in the picker

Use these branches in order.

1. If the live MCP documents a draft without synthesised speech on the same ID, create that, apply the voice in the picker, then read it back by MCP.
2. Otherwise ask before you spend anything: "Videosly's voice picker is inside the editor. May I create a private working version with a temporary Videosly narrator, then switch it to your voice? Switching may use extra voice generation." Only with a clear yes: generate once with a temporary voice from `videosly_find_options`, wait for `ready`, switch the voice in the picker, wait for revoicing, and check every scene by MCP. No MP4 and no delivery until your chosen voice is applied and checked.
3. If the user says no, or the voice cannot be applied, keep the work and report exactly which step is blocked. Do not deliver with a substitute narrator.

## A specific edit the MCP cannot do

1. Open only this job's project.
2. Find a visible control for that one edit (for example swapping one picture for a Media Library image, or fixing one caption word). Apply it once and save.
3. If the control or the result is unclear, stop rather than guess.
4. Read back with `videosly_get_video` and `videosly_open_video`. Use the scene IDs from that read for the next MCP edit.

# Keep a Videosly video from hanging

Purpose: prevent, spot and recover from a Videosly project that stalls or fails, without making duplicate projects.

Two failures showed up in real runs of the sibling repos on 2026-12-04, both with cloned voices. Use this page on every run with a CloneVoice voice. The **Prevent** checks come before `videosly_generate_video`, the rest after it. With a Videosly narrator the voice-count part is less likely to matter, but the key, retry and delivery rules still apply.

## What was observed

| Failure | What it looked like | What is known |
|---|---|---|
| **Voice take never arrives** | Two of five cloned-voice projects generating at the same time stayed on `status: "generating"`, step "Creating the scenes", one voice take short (`4 of 5`, `1 of 2`) with `failed: 0`, through the last look 25 minutes later. They never became `failed`, so `videosly_retry_video` was refused. | CloneVoice **My Audio** showed every expected take as **Completed**. Where the two systems fell out of step is unknown. The same two compositions finished in about 2 minutes each when submitted again on their own. |
| **Media file not found** | A project run on its own had its voice takes ready in under 2 minutes, then went to `status: "failed"`: "The file the video opens on could not be used: Request failed with status code 404". | That run used a video clip, finished for over 20 minutes. One unchanged `videosly_retry_video` made the project ready. Whether uploaded `lib:` images can fail the same way is **(to confirm in a run)**. |

Running one project at a time is a precaution drawn from these few runs. It does not prove that a project run alone can never stall.

## Prevent (before the create call)

1. **One queue.** Cloned-voice projects go through one queue, one at a time. Start the next only when the one before is `ready`, `failed` and dealt with, or a verified stall that has been reported.
2. **Finished uploads only.** Every `wikipedia` and `card` picture has a finalised `lib:<id>` from step 3 of the [upload](videosly-mcp-flow.md#3-upload-every-wikipedia-and-card-picture), and `plan_check.py` passes. Never generate while an upload is half done.
3. **Write the attempt down before sending it.** Save the approved composition, its `idempotencyKey`, the time, and whether it is the original, the [drawn-only fallback](videosly-mcp-flow.md#6-fallback-if-the-mixed-call-is-rejected) or a replacement. Save the returned `videoId` at once.
4. **Keys.** An unclear create (timeout, restart, lost answer) is repeated only with the identical payload, title and key, inside the 24-hour window: that returns the first attempt instead of making a second. A different payload always gets a new key. A new key for the same payload is used for one thing only: the single replacement of a verified stall.
5. **Project cap.** At most two projects are ever created for one approved video, across all sessions. A call rejected with a clear validation error made no project and does not count; a call with an unclear answer counts until you have checked. If the outcome of a create is still unknown after the 24-hour window, stop and report.

## Watch (after the create call)

At each `pollAfterSec`, record the time, `status`, `step` and all three voiceover counts (`total`, `ready`, `failed`).

- **The stall clock** runs only while `status` is `generating`, `total` is above 0, `ready` is below `total` and `failed` is 0. That includes `ready: 0`. It restarts whenever a count or the step changes.
- Once `ready` equals `total`, the voice part is done. Leave this section and wait for assembly. Drawn pictures may be made in this phase, so a project with many drawn pictures may take longer here **(to confirm in a run)**.
- If `failed` is above 0, read the error. Do not treat it as a stall.
- A poll that errors or lacks these fields proves nothing. Poll again.
- Slow is not stalled: a ten-take film took 13.5 minutes in testing and finished on its own.

**At 5 minutes with no change**, open CloneVoice **My Audio** (`app.clonevoice.ai/audio`, newest first, 20 per page). Match every expected take of this attempt one to one: the row's first words equal the start of the narration line, and its "Created" time fits this attempt's submit time. A replacement uses the same words, so the time is what tells attempts apart. Write down when all matched takes first show **Completed**.

**A verified stall** needs all of these:

1. the Videosly counts have not changed for at least 20 minutes;
2. two My Audio checks at least 10 minutes apart both show every matched take Completed;
3. a fresh `videosly_get_video` right now still shows the same counts.

If My Audio cannot be opened, a match is unclear, or a take is Processing, failed or missing, there is no verified stall. Keep polling. At 30 minutes without change, report what both apps show and ask the user. Time alone never allows a replacement.

## Recover

| State | Action |
|---|---|
| `status: "failed"`, file-not-found 404 as above, `retriesLeft` above 0 | Note the retry, call `videosly_retry_video` once on this ID with no changes, and poll to the end. If that call's answer is unclear, read status and `retriesLeft` before doing anything else. If the 404 comes back, report the ID, the error and which picture it names. |
| `status: "failed"` with a list of missing pictures (a field such as `missingPictures`, per the live schema **(to confirm in a run)**) | Read which pictures. For a `lib:` picture, check with `videosly_find_media` that the upload exists; re-upload only that file if it does not. For a drawn picture, check that its caption asks for no text, no real person and nothing graphic. Tell the user what you found before you change anything. |
| `status: "failed"` for another reason | Find the input the error names first: wrong voice ID (use the numeric `id`, not the `uuid`), a missing picture, a limit. Keep the approved voice, script and pictures. The service's retry count is a ceiling, not a target. |
| Verified stall | Refresh the original first. If it moved, go back to watching it. If it is `ready`, review it. If it is `failed`, use the rows above. If it still meets the test, create **one** replacement: same composition, a new key, a title that marks it as the second attempt, at a moment when no other cloned-voice project is progressing or being diagnosed. The stalled original still counts toward the account's concurrent limit (5 in testing). If no slot is free, report that. |
| The replacement stalls or fails too | Stop. Report both IDs, the counts and what My Audio shows. No third project. |

Keep both IDs. Deliver only the one that passes the check below. Tell the user the ID of the stalled one; deleting it is their choice.

## Before delivery

On the chosen `videoId`:

1. `videosly_get_video` returns `status: "ready"`.
2. `videosly_open_video` lists one scene per approved segment, in order, each with the approved narration and a length.
3. `videosly_get_scene` shows every picture in plan order: `lib:` pictures in their slots, drawn pictures with their approved captions, cues on the planned words.
4. Play it. Check that the narration is audible and in the chosen voice, captions match the words, no drawn picture shows garbled lettering or a fake real face, and there is no unwanted silence.
5. After any edit, call `videosly_render_video` once and wait for `mp4Status: "completed"` and a `downloadUrl`. A failed render can leave the project ready: report the failure and deliver the editable project.

If playback cannot be checked, hand it over as work in progress and name the check that is open. Changed wording needs the user's OK again; then fix it on this project and replay the changed scenes.

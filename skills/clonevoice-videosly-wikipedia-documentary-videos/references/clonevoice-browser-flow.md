# Get the CloneVoice voice ID in the browser

Purpose: with browser automation at [CloneVoice](https://app.clonevoice.ai/), either clone a new voice (choice A) or find an existing one by name (choice B), and read the numeric `id` that Videosly needs.

The form and the My Voices card below were recorded in the signed-in app on 2026-12-04 by the sibling repo. The clone itself already existed in that run, so the agent attaching a file has not been tested. See [tested run](../../../docs/tested-run.md).

## Before you start

- The [right-to-use check](voice-choice.md#check-the-right-to-use-the-voice) is done.
- The user is signed in to CloneVoice. If a sign-in screen appears, hand over to the user and wait. Do not look at or type credentials.
- Do not open `/purchases`. A quota, storage or plan limit is the user's decision. Leave the delete buttons alone.

## B. Pick an existing voice by name

Use this when the user named a voice that is already in their account. **(to confirm in a run)**: this branch uses the same My Voices card as the tested run, with a voice the user names.

1. Open **My Voices** (`app.clonevoice.ai/voice`).
2. Find the card whose name matches the user's name exactly. Each card shows name, language, gender and status, with play, favourite, default, download and delete buttons. Page or scroll if the list is long.
3. Handle the match:
   - **One exact match with status Completed:** use it.
   - **Several cards with the same name:** show the user their language, gender and status, offer to play each preview, and ask which one.
   - **A close but not exact match** (case, spacing, a number at the end): ask the user to confirm that card. Never pick a near match on your own.
   - **Status is not Completed:** wait and reload. If it stays unfinished or failed, tell the user and offer A or C.
   - **No match:** list the voice names you can see on the page and ask the user which one they meant. If none, offer A or C.
4. Open the card's result block with **Copy voice result JSON**. It holds a `uuid` and a numeric `id`. Read the numeric `id`. If your browser tool cannot read the copied text or the block, ask the user to paste the block into the chat. It holds voice details, not a key. How the block shows on screen is **(to confirm in a run)**.
5. Go to [record the result](#record-the-result).

## A. Clone a new voice

Use this when the user supplied a recording (MP3 or WAV; the uploader also takes WEBM, OGG and M4A).

**Check first.** Open **My Voices** (`/voice`). If a completed clone of the same speaker is already there, ask the user whether to reuse it. If yes, follow branch B with that card. A second clone of the same sample only uses quota.

1. Open **Clone Voice** (`app.clonevoice.ai/voice/create`). The form has **Voice Name**, **Language**, an optional sample script to read aloud, a file uploader, **Gender** (Male or Female), a terms-of-service checkbox and one **Clone Voice** button. The uploader takes files up to 10:00 minutes. Recording by microphone is capped at 1:00.
2. Enter a clear, non-personal **Voice Name** that will be easy to find later, for example `Great Stink narrator`. Set **Language** to the recording's language. Set **Gender** as the user states it; if they did not say, ask.
3. Hand over to the user for two steps: attaching the file and ticking the terms box. Many browser tools cannot fill a file input. Leave the rest of the form filled in, say exactly what to do ("attach `narrator.mp3`, tick the terms box, then tell me 'done'") and wait.
4. When the user says done, check that a file is attached and the box is ticked, then click **Clone Voice** once.
5. If anything interrupts the submit (timeout, reload, unclear result), open **My Voices** and look for the new name before you submit again. Never send the form twice for the same recording.
6. In **My Voices**, find the card with the exact name and wait for status **Completed**. Reload every 30 to 60 seconds. If it fails, tell the user what the card shows and offer to try again with a cleaner recording, or to use B or C.
7. Offer to play the preview so the user can judge the likeness before you spend Videosly credits.
8. Read the numeric `id` from the card's result block, as in branch B step 4.

## Record the result

- `look.voice` is `"clonevoice:<numeric id>"`, for example `clonevoice:424609`. Add the prefix once.
- **Never use the `uuid`.** Videosly accepts it at submit and the video then fails with "CloneVoice: The voice id field is required."
- An API key, the voice name or a number from a page URL never identifies the voice. If you cannot read the numeric `id`, stop before generating and say which step is blocked.
- `videosly_find_options` does not list CloneVoice clones. Do not search there to confirm the clone. It works by ID.
- Write it to `plan.json`: `"voice": {"choice": "clone" or "existing", "value": "clonevoice:<id>", "name": "<exact card name>"}`.

The connection that carries the voice is CloneVoice to Videosly. If Videosly says CloneVoice is not connected, follow [connect CloneVoice](videosly-browser-fallback.md#connect-clonevoice-in-videosly). The user handles the key privately.

Next: [upload the pictures and generate](videosly-mcp-flow.md).

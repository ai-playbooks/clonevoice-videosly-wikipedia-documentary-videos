# Choose the narrator voice

Purpose: ask the user one voice question with three choices, check the right to use the voice, and turn the answer into one `look.voice` value in `plan.json`.

This is stage 4 of the [stage gates](research-and-script.md). Ask it after the user has approved the script and picture plan, and before you build anything. Ask once, as one message, and wait for the answer. Never pick a voice for the user and never let a missing voice fall back to a default without saying so.

## The question to show

Copy this text. Fill in the language of the approved script.

> **Which voice should narrate this documentary?** Reply with A, B or C.
>
> **A. Clone a voice from a recording.** Attach an MP3 or WAV of one person speaking naturally: clean sound, no music, ideally 1 to 3 minutes (10 minutes at most). It must be your own voice, or you must have written permission from the speaker. I will fill in the CloneVoice form at app.clonevoice.ai. You attach the file there and tick the terms box yourself.
>
> **B. Use a voice you already have in CloneVoice.** Tell me its exact name as it appears in **My Voices** at app.clonevoice.ai. I will look up its ID.
>
> **C. Use a Videosly narrator.** Describe the voice you want, for example "calm British male documentary narrator" or "warm American female". I will list matching Videosly voices for [language] and you pick one.

If the user answers with something else (a celebrity, a voice from a YouTube clip, "surprise me"), ask again with the same three choices.

## Check the right to use the voice

Do this before any upload or clone.

- **A:** The speaker must be the user, or the user must have written permission from the speaker. Accept a clear statement already in the chat ("this is my voice", "I have my co-host's written OK"). If it is unclear, ask: "Is this your own voice, or do you have written permission from the speaker?" Without a yes, do not clone. Offer B or C.
- **A:** Do not clone a public figure, an actor, a famous narrator or a historical person from found audio, even for a documentary about them. Offer C instead.
- **B:** The voice is already in the user's own CloneVoice account. Still ask if the name suggests it belongs to someone else and nothing in the chat covers it.
- **C:** Videosly's own narrators need no permission check.

The user handles sign-in, passwords, API keys, the terms checkbox, connector grants and billing in every route. You never type a credential.

## How each choice becomes `look.voice`

| Choice | `plan.json` `voice.choice` | What you do | `voice.value` (used as `look.voice`) |
|---|---|---|---|
| A | `clone` | Follow [clone a new voice](clonevoice-browser-flow.md#a-clone-a-new-voice). Reuse a completed clone of the same speaker if one exists. | `clonevoice:<numeric id>` from the clone's result block |
| B | `existing` | Follow [pick an existing voice](clonevoice-browser-flow.md#b-pick-an-existing-voice-by-name). | `clonevoice:<numeric id>` from that voice's result block |
| C | `system` | Call `videosly_find_options` (below), show the matches, let the user pick one. | the voice value the result returns, exactly as returned |

Write the result into `output/<slug>/plan.json` (saved when the stage 3 plan was approved) before you go on, for example:

```json
"voice": {"choice": "existing", "value": "clonevoice:424609", "name": "Archive narrator"}
```

### Rules for CloneVoice voices (A and B)

- Use the numeric `id`, never the `uuid`. With the `uuid` the generate call is accepted and the video then fails with "CloneVoice: The voice id field is required." (seen in an earlier real run).
- A CloneVoice clone is **not** listed by `videosly_find_options`. That is normal. It still works by ID. An empty search does not mean the connection is broken.
- A name, an API key or a number from a page URL is not a voice ID. If you cannot read the numeric `id`, stop before generating and tell the user which step is blocked.
- Videosly reaches CloneVoice through its own connection. If Videosly reports that CloneVoice is not connected, use [connect CloneVoice](videosly-browser-fallback.md#connect-clonevoice-in-videosly). The user pastes their key privately.

### Videosly narrators (C)

1. Call `videosly_find_options {"kind":"voices","query":"<user's description>"}`. Add the language if the live schema has a language filter. Read the live schema first.
2. Show 3 to 5 matches as a short list: name, language, gender or style if returned, and a sample link only if the tool returned one. Ask the user to pick one.
3. Store the returned voice value unchanged. Do not add the `clonevoice:` prefix.
4. If nothing matches, try one broader query (for example "documentary" or "narrator"), then show what you found and ask.

## Speaking rate

The voice sets the real length. Cloned voices read about 2.2 words a second (about 130 a minute) in earlier Videosly tests. Plan at 140 words a minute, then check the actual runtime after generation against `limits.video.max_duration_sec` and the target. Videosly narrators may read at a different rate **(to confirm in a run)**. See the word budget in [research and script](research-and-script.md).

## If the user changes their mind later

Before generation: resolve the new choice the same way and update `plan.json`. After generation: use the voice op the live `videosly_edit_video` schema offers (for example `change_voice`) if it accepts the new value **(to confirm in a run)**, otherwise the [voice picker fallback](videosly-browser-fallback.md#apply-a-voice-with-the-picker). A voice change regenerates narration, so check every scene again.

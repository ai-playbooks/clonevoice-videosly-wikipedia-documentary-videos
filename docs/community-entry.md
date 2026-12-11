# Wikipedia Documentary Videos in a Cloned Voice

- **Built with** CloneVoice.ai and Videosly.ai, with pictures from Wikipedia and Wikimedia Commons
- **Workflow slug** `clonevoice-videosly-wikipedia-documentary-videos`
- **Version** 0.1.0 · first draft 2026-12-11 · not yet run end to end
- **Tags** Documentary, history, faceless video, voice cloning, Wikimedia Commons, text cards, captions, browser automation, MCP

Give your AI a documentary topic and pick a voice. It researches the story, writes the narration and plans one picture per beat. Real people, places and documents come from Wikimedia Commons with their credits. Dates, names, quotes and numbers become text cards rendered on your computer, so the spelling is exact. Mood pictures are drawn by Videosly **(to confirm in a run)**. CloneVoice reads the narration, and Videosly assembles one editable, captioned video and an MP4.

## What you need

- One chat with the **Videosly MCP** connected. Videosly includes its MCP with All-Access. [Videosly setup help](https://videosly.ai/knowledge-base/getting-started/)
- **Browser automation** in the same chat if you want to clone a voice or use one from your CloneVoice account.
- **Python 3.9+** with `requests` and `Pillow`, in the chat's shell or on your own computer, for the picture and card scripts.
- For a cloned voice: an MP3 or WAV with one clear, natural speaker. Use your own voice or one you have written permission to clone.

## Run the workflow

1. Paste the prompt below. Put a topic on the first line, or leave it blank and pick one of 15 ideas: recent news, history, and mysteries, UFO, spy or heist stories.
2. Choose the length and shape. The default is about 60 seconds, landscape 16:9, captions on, no music.
3. Read the checked story notes, the narration and the picture plan. Every picture shows its route: Wikipedia, text card or drawn by Videosly.
4. Answer the voice question: (A) upload an MP3 or WAV to clone, (B) name a voice already in your CloneVoice My Voices, or (C) pick a Videosly system voice. For A, you attach the file and tick the terms box yourself.
5. Write **start**. The agent downloads the free-licensed pictures, renders the cards, uploads both to Videosly, and generates the video with the drawn pictures in the same project.
6. Get the project link, player link and MP4 link, plus the sources and the picture credits for your description. Ask for changes in the same chat.

You handle sign-in, keys, connector authorisation, terms boxes and billing. The agent does not publish, schedule or delete anything.

**Status.** First draft, not yet run end to end. The CloneVoice voice id rule, the Videosly upload route for clips, generation with uploaded media and the stall guard were confirmed in earlier runs of the sibling workflow on 2026-12-04. Uploading still images, pictures drawn by Videosly from captions, mixing uploaded and drawn pictures in one video, and the scripts are **(to confirm in a run)**. Details: [tested-run.md](tested-run.md).

## Copy this prompt

Same text as [PROMPT_COMPACT.md](../PROMPT_COMPACT.md).

```text
Topic: <your documentary topic, or leave blank for ideas>

Make a short documentary as one editable, captioned Videosly project and an MP4. Default: about 60 seconds, 16:9, English, captions on, no music, unless I say otherwise.

First, call videosly_get_guide and videosly_get_usage, and tell me if a tool you need (Videosly MCP, browser, a shell with Python) is missing.

Work in stages, one per reply, and wait for my OK each time:
1. If I gave no topic, suggest 5 recent news stories (verified by web search), 5 historical stories and 5 mysteries, UFO, spy or heist stories, one line each.
2. Ask the length (30 s, 60 s, 3 min, 5 min, 10 min) and 16:9 or 9:16. Check it against the videosly_get_usage limits.
3. Show verified story notes with sources, the clean narration in one block (no markers, ~140 words per minute) and a picture plan table: beat, narration, route, picture, source or caption.
4. Ask me this one question: "Which voice? (A) clone a voice from your MP3 or WAV of a natural-sounding voice: I open the CloneVoice form, you attach the file there and tick the terms box, (B) name a voice already in your CloneVoice My Voices, or (C) pick a Videosly system voice." For A, use the browser at app.clonevoice.ai; I attach the file and tick the terms box myself. For B, find the named voice in My Voices. For A and B, read the numeric id from the clone's result block in My Voices and use look.voice "clonevoice:<numeric id>", never the uuid. For C, list voices with videosly_find_options {"kind":"voices"} and use the returned value. Clone only my own voice or one I have permission to use.
5. Build when I write "start".
Skip any stage I already answered (topic, length, ratio, voice) and say so.

Picture routes, one per picture: real people, places, documents, maps, artworks and event photos come from Wikipedia / Wikimedia Commons (public domain, CC0, CC BY or CC BY-SA only; record author, licence and link). Anything that shows words (dates, names, quotes, numbers, titles, timelines, credits) is a text card you render yourself at 1920x1080 or 1080x1920. Only mood, atmosphere, metaphors and scenes with no real identifiable person are drawn by Videosly's image model from a caption ending "no text" (to confirm in a run). Never let the image model draw words or fake a real person or event.

Build: upload each Wikipedia and card image with videosly_upload_media (start with filename, mimeType and size, PUT the bytes to the returned URL, finalise with uploadId to get lib:<id>). Uploading still images this way is untested; if it is refused, ask me to upload them at app.videosly.ai > Media Library > My Media > Images and find them with videosly_find_media. Never paste the signed upload URL into the chat. When fetching from Wikimedia, use a generic User-Agent with no personal email and at most one request per second. Then one videosly_generate_video call with a unique idempotencyKey, the narration segments in order, lib:<id> pictures and drawn captions in the guide's fields, the voice and captions. If mixing them is refused, generate all drawn and swap in the lib: pictures with replace_picture in one videosly_edit_video call. One cloned-voice project at a time. Poll videosly_get_video at pollAfterSec; retry a failed project once, unchanged.

Review with videosly_open_video and videosly_get_scene. After any edit, videosly_render_video once. Give me the project link, player link and MP4 link, the sources and the image credits. I handle sign-in, keys, consent, terms and billing myself. Do not publish, schedule or delete anything.
```

## Example

"Topic: The Great Stink of 1858, 75 seconds, landscape. Voice: C." The plan has 17 pictures: a Punch cartoon from July 1858, portraits of Disraeli and Bazalgette, the sewer network map and an engraving of the Crossness opening from Commons; title, temperature, quote, timeline, stat and name cards; and drawn pictures of a hazy river, a misty street, wet curtains in an empty room, a quill on blank paper and a tunnel under construction. [Full worked example](../examples/the-great-stink-1858.md)

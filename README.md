# Wikipedia Documentary Videos in a Cloned Voice

Give the agent **a documentary topic and a voice choice**. It researches the story, writes the narration and plans one picture per beat. Real people, places, documents and anything with words on it come from Wikipedia and Wikimedia Commons or from text cards the agent renders on your computer. Mood and atmosphere pictures are drawn by Videosly's built-in image model. CloneVoice supplies the narrator. Videosly puts it all together in one editable, captioned project and renders the MP4.

Works with Claude, ChatGPT, Gemini, Grok or any LLM client that has browser automation and the Videosly MCP.

**Version 0.1.0, draft of 2026-12-11. Not yet run end to end.** The CloneVoice voice ID, the Videosly upload route for clips and the stall guard come from real runs of the sibling repos on 2026-12-04 ([what earlier runs confirmed](docs/tested-run.md)). Uploading still images, mixing uploaded and drawn pictures in one generate call, and the scripts in this repo have not been run yet. Those steps are marked **(to confirm in a run)**.

## Quick start

1. Use a chat that has the **Videosly MCP** connected, **browser automation** (for app.clonevoice.ai) and, ideally, a **local shell with Python 3.9+** for the scripts. Videosly documents MCP as an All-Access feature. Client setup: [ChatGPT](CHATGPT_SETUP.md) · [Claude](CLAUDE.md) · [Gemini](GEMINI.md) · [Grok and others](GROK_SETUP.md) · [Codex and generic agents](AGENTS.md).
2. Install the two script dependencies once: `pip install -r requirements.txt` (`requests`, `Pillow`).
3. Paste the [short prompt](PROMPT_COMPACT.md) and add a topic, or leave the topic out and pick from the agent's suggestions. Example: "The Great Stink of 1858, 60 seconds, landscape."
4. Answer one stage at a time: topic, length and ratio, script and picture plan, then the voice question (A, B or C below). Write **start** when the plan is right.
5. Get back the Videosly project link, the player link and the MP4 link, plus the sources and image credits. Ask for changes in the same chat.

Defaults: about 60 seconds, 16:9, English, captions on, no music.

### The voice question

The agent asks once, with three choices:

- **(A) Clone a voice.** You upload an MP3 or WAV of a natural-sounding voice. The agent opens app.clonevoice.ai in the browser; you attach the file and tick the terms box; the agent clones it and uses `clonevoice:<numeric id>`. Clone only your own voice or a voice you have written permission to use.
- **(B) Use a voice you already cloned.** Name it as it appears in CloneVoice **My Voices**. The agent reads its numeric `id` in the browser and uses `clonevoice:<numeric id>`.
- **(C) Use a Videosly system voice.** The agent lists voices with `videosly_find_options {"kind":"voices"}` and uses the value it returns.

## How the apps connect

| Part | Agent's route | What it adds to the video |
|---|---|---|
| Wikipedia and Wikimedia Commons | `wiki_images.py` calls the public Commons API (≤ 1 request a second, generic User-Agent, no personal email) | Real photos, paintings, documents, maps and cartoons. Public domain, CC0, CC BY and CC BY-SA only. Author, licence and source URL go to `credits.json` and the video description. |
| Local scripts | Python on your computer, or the chat's own code tool | `make_cards.py` renders text cards at the exact canvas size, `plan_check.py` checks the plan, `upload_to_videosly.py` sends files to Videosly's upload URL. |
| Videosly MCP | `videosly_*` tools | Uploads each local picture to the media library (`lib:<id>`), creates one project from narration plus pictures, polls, opens, edits and renders the MP4. Uploading stills and mixing them with drawn pictures in one call are **(to confirm in a run)**. |
| Videosly image model | Inside the same `videosly_generate_video` call **(to confirm in a run)** | Draws the abstract pictures from a caption the agent writes **(to confirm in a run)**. Never used for words, real faces or real event photos. |
| CloneVoice | Browser at app.clonevoice.ai, connected to Videosly | The narrator for choices A and B, as `clonevoice:<numeric id>` from the clone's result block in My Voices (not the `uuid`). Connecting CloneVoice inside Videosly is a one-time user step **(to confirm in app)**. |

You handle passwords, sign-in, API keys, connector authorisation, terms boxes and billing. The agent never types credentials. Nothing is published, scheduled or deleted by this workflow.

## Picture routing at a glance

| The picture has to show | Route | Made by | Example |
|---|---|---|---|
| A real named person, place, event photo, document, newspaper, map, flag, artwork or historic logo | `wikipedia` | `wiki_images.py`, uploaded as `lib:<id>` | 1858 Punch cartoon of "Father Thames" |
| Words: a date, name tag, quote, number, headline, list, timeline, letter, chapter or end title, credits | `card` | `make_cards.py`, uploaded as `lib:<id>` | "JUNE 1858 · London, England" |
| Mood, atmosphere, a metaphor, silhouettes, objects, landscapes, an unphotographed moment with no identifiable real face | `videosly` | Videosly's image model, from a caption | Yellow haze over a Victorian river at dawn |

A real person with no free image gets a name card, never a drawn face. Aim for one picture every 4–8 seconds in short videos and a mix of roughly 40–60 % `wikipedia`, 15–30 % `card` and 20–40 % `videosly`. Full rules: [picture routing](docs/picture-routing.md).

## Files

| File | Use |
|---|---|
| [README.md](README.md) | This overview |
| [PLAYBOOK.md](PLAYBOOK.md) | Full recipe: intake → research → script → picture plan → voice → pictures → upload → generate → review → render → deliver |
| [SYSTEM_PROMPT.md](SYSTEM_PROMPT.md) | Instructions for a configured assistant (custom GPT, Gem, Project, Grok) |
| [PROMPT_COMPACT.md](PROMPT_COMPACT.md) | Short paste-in prompt for a single chat |
| [CHATGPT_SETUP.md](CHATGPT_SETUP.md) | ChatGPT: custom GPT or project, Videosly MCP connector, browser (Agent or Atlas) |
| [CLAUDE.md](CLAUDE.md) | Claude Code and Claude desktop instructions |
| [AGENTS.md](AGENTS.md) | Codex and generic agents |
| [GEMINI.md](GEMINI.md) | Gemini CLI, Antigravity and the Gemini app |
| [GROK_SETUP.md](GROK_SETUP.md) | Grok, and notes for any other LLM |
| [CHANGELOG.md](CHANGELOG.md) | Version history and untested parts |
| [.gitignore](.gitignore) | Keeps `output/`, audio files and secrets out of git |
| [requirements.txt](requirements.txt) | Script dependencies: `requests`, `Pillow` |
| [docs/tested-run.md](docs/tested-run.md) | What earlier runs of the sibling repos confirmed, and what this repo has not run yet |
| [docs/picture-routing.md](docs/picture-routing.md) | Decision rules and examples: Wikipedia vs text card vs Videosly-drawn |
| [docs/troubleshooting.md](docs/troubleshooting.md) | Problem → fix table |
| [docs/community-entry.md](docs/community-entry.md) | Shareable community page copy |
| [examples/README.md](examples/README.md) | Worked example index |
| [examples/the-great-stink-1858.md](examples/the-great-stink-1858.md) | Worked example: 60–90 s, 16:9, beat table with a route per picture |
| [Agent skill](skills/clonevoice-videosly-wikipedia-documentary-videos/SKILL.md) | Installable skill: `clonevoice-videosly-wikipedia-documentary-videos` |
| [research-and-script.md](skills/clonevoice-videosly-wikipedia-documentary-videos/references/research-and-script.md) | Topic ideas in 3 sections, fact check, word budget, stage gates |
| [picture-plan.md](skills/clonevoice-videosly-wikipedia-documentary-videos/references/picture-plan.md) | Beat sheet format, routing rules, captions for Videosly drawing |
| [wikipedia-images.md](skills/clonevoice-videosly-wikipedia-documentary-videos/references/wikipedia-images.md) | Commons search, licence filter, attribution, size checks, `wiki_images.py` |
| [text-cards.md](skills/clonevoice-videosly-wikipedia-documentary-videos/references/text-cards.md) | Card types, `make_cards.py`, style rules |
| [voice-choice.md](skills/clonevoice-videosly-wikipedia-documentary-videos/references/voice-choice.md) | The A/B/C voice question, CloneVoice browser flow, system voice lookup |
| [clonevoice-browser-flow.md](skills/clonevoice-videosly-wikipedia-documentary-videos/references/clonevoice-browser-flow.md) | Cloning or finding a voice at app.clonevoice.ai |
| [videosly-mcp-flow.md](skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-mcp-flow.md) | Upload, generate with `lib:` and drawn pictures, poll, open, edit, render, deliver |
| [videosly-browser-fallback.md](skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-browser-fallback.md) | Media library upload, voice picker and connection screens when MCP lacks a step |
| [stall-recovery.md](skills/clonevoice-videosly-wikipedia-documentary-videos/references/stall-recovery.md) | Keeping a cloned-voice project from hanging |
| [wiki_images.py](skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/wiki_images.py) | Search, download, licence filter and credits for Commons images |
| [make_cards.py](skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/make_cards.py) | Renders text cards from the plan |
| [upload_to_videosly.py](skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/upload_to_videosly.py) | The PUT step of `videosly_upload_media` |
| [plan_check.py](skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/plan_check.py) | Validates `plan.json` before upload and generation |
| [plan.example.json](skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/plan.example.json) | Example plan used by all scripts |

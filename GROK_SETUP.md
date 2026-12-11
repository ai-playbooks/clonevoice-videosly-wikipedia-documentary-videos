# Grok setup (and any other LLM)

Nothing in this repo has been run in Grok yet. Every Grok-specific step below is **(to confirm in a run)**.

## What any client needs

The workflow works in any LLM client that gives the agent these three tools in one conversation:

1. **The Videosly MCP**, connected and authorised by you, with the server address from Videosly's in-account MCP tutorial. Videosly lists MCP with All-Access. [Videosly setup help](https://videosly.ai/knowledge-base/getting-started/)
2. **Browser automation** for app.clonevoice.ai (voice answers A and B) and the [Videosly browser fallback](skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-browser-fallback.md). Not needed if you pick a Videosly system voice (answer C) and the MCP handles every step.
3. **A shell or code tool with Python 3.9+** for the scripts. `wiki_images.py` and `upload_to_videosly.py` also need network access. Without it, run them on your own computer (`pip install -r requirements.txt`, then `python3 ...`) and use the browser Media Library upload.

## Grok

- **Videosly MCP.** Check whether your Grok app or plan lets you add a custom remote MCP server. If it does, add Videosly there and authorise it yourself. If it does not, use Grok through a client that supports custom MCP servers and Grok models, or use another client from the list below.
- **Browser.** Check whether your Grok client can operate a browser. If not, pick voice answer C, or do the CloneVoice steps yourself and give the agent the numeric voice `id` from the clone's result block in My Voices.
- **Scripts.** If Grok's code tool cannot reach the internet, run `wiki_images.py` and the upload on your own computer.
- **Optional: saved instructions.** Use [SYSTEM_PROMPT.md](SYSTEM_PROMPT.md) as custom instructions or a project prompt if your Grok client offers one.

## Other clients

| Client | Instructions |
|---|---|
| ChatGPT | [CHATGPT_SETUP.md](CHATGPT_SETUP.md) |
| Claude desktop, claude.ai, Claude Code | [CLAUDE.md](CLAUDE.md) |
| Gemini CLI, Antigravity, Gemini app | [GEMINI.md](GEMINI.md) |
| Codex CLI and other coding agents | [AGENTS.md](AGENTS.md) |

## How to start

1. Check the tools. Paste: "Check that you can call videosly_get_guide and videosly_get_usage, and tell me whether videosly_upload_media, videosly_generate_video and videosly_edit_video are available. Also tell me whether you can operate a browser and run Python with network access." These reads create nothing.
2. Paste the [compact prompt](PROMPT_COMPACT.md) with your topic on the first line, or leave it blank for 15 ideas.
3. Answer one stage at a time. Pick A, B or C at the voice question. Write **start** when the plan is right.
4. You get the project link, the player link, the MP4 link, the sources and the picture credits.

You handle sign-in, keys, connector authorisation, terms boxes and billing. The agent never types a password or key and never publishes, schedules or deletes anything.

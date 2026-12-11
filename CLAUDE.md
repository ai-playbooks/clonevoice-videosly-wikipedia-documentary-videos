# Claude workflow instructions

## For the user: what Claude needs

| Need | What it is for | In Claude |
|---|---|---|
| Videosly MCP | Upload pictures, generate, edit and render | Claude desktop or claude.ai: add Videosly as a custom connector with the server address from Videosly's in-account MCP tutorial and authorise it yourself. Claude Code: add the same address as an HTTP MCP server (`claude mcp add`). Videosly lists MCP with All-Access. [Videosly setup help](https://videosly.ai/knowledge-base/getting-started/) |
| Browser automation | CloneVoice at app.clonevoice.ai (voice answers A and B) and the Videosly browser fallback | Claude in Chrome, or the browser built into Claude desktop. Claude Code can use Claude in Chrome where your version supports it **(to confirm in a run)**. |
| A shell with Python 3.9+ | The four scripts in [`skills/.../scripts/`](skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/) | Claude Code or Claude desktop with a local shell. Run `pip install -r requirements.txt` once. On claude.ai without a local shell, Claude's code tool may have no internet access: run `wiki_images.py` and the upload on your own computer, or use the [browser Media Library upload](skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-browser-fallback.md#upload-pictures-in-the-media-library). |

The sibling repos' runs (2026-12-04) had a browser and the Videosly MCP in one conversation. This repo's own steps have not been run yet: see [docs/tested-run.md](docs/tested-run.md).

**Install the skill (optional).** Copy `skills/clonevoice-videosly-wikipedia-documentary-videos/` into your skills folder (`~/.claude/skills/` for Claude Code), or upload it as a skill in Claude desktop.

**How to start.** Paste the [compact prompt](PROMPT_COMPACT.md) with your topic on the first line, or just say "make a Wikipedia documentary about <topic>" when the skill is installed. Answer one stage at a time, pick A, B or C at the voice question, and write **start** when the plan is right.

## For Claude: how to run it

For a production request, follow [PLAYBOOK.md](PLAYBOOK.md) or the packaged [skill](skills/clonevoice-videosly-wikipedia-documentary-videos/SKILL.md) and its references. A request to review or edit these files is a documentation task: keep the work in the files and create no project.

- Check first that this conversation has working Videosly MCP tools, browser control (if the voice answer is A or B) and a shell. Say which is missing before stage 1 ends.
- Keep the stage gates: one stage per reply, wait for the user. Build only after **start**.
- Route every picture by [docs/picture-routing.md](docs/picture-routing.md). Real people, places and documents come from Wikimedia Commons with a free licence and a recorded credit. Anything with words is a card rendered by `make_cards.py`. Only mood and metaphor go to Videosly's image model.
- Run the scripts from the folder that holds `output/`. Look at every downloaded picture and the card contact sheet before upload. `plan_check.py` must pass.
- Clone or look up the voice by browser at app.clonevoice.ai. The user attaches the file and ticks the terms box. Use the numeric `id`, never the `uuid`.
- Read the live Videosly schema before every write. Steps marked **(to confirm in a run)** may behave differently; report what actually happened.
- The user handles passwords, keys, connector authorisation, consent, terms and billing. Never type a credential. No publishing, scheduling or deletion.

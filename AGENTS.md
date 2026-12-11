# Agent instructions (Codex and generic agents)

## For the user: what the agent needs

| Need | What it is for | Typical setup |
|---|---|---|
| Videosly MCP | Upload pictures, generate, edit and render | Add Videosly as a remote MCP server in your agent's config, with the address from Videosly's in-account MCP tutorial. In Codex CLI that is an entry under `mcp_servers` in `~/.codex/config.toml` **(to confirm in a run)**. You do the authorisation. Videosly lists MCP with All-Access. [Videosly setup help](https://videosly.ai/knowledge-base/getting-started/) |
| Browser automation | CloneVoice at app.clonevoice.ai (voice answers A and B) and the Videosly browser fallback | A browser MCP or browser tool your agent supports. Codex CLI has none built in; add one, or pick answer C (a Videosly system voice) and do the browser steps yourself. |
| A shell with Python 3.9+ and network access | The four scripts | Codex CLI and most coding agents have this. Run `pip install -r requirements.txt` once. `wiki_images.py` and `upload_to_videosly.py` need network access; allow it in your sandbox settings. |

Nothing in this repo has been run in Codex yet. The facts reused from the sibling repos' runs are in [docs/tested-run.md](docs/tested-run.md).

**How to start.** Open the agent in this repo folder (or any folder with `output/`), paste the [compact prompt](PROMPT_COMPACT.md) with your topic on the first line, and answer one stage at a time. Write **start** when the plan is right.

## For the agent

For a production request, follow [PLAYBOOK.md](PLAYBOOK.md) and the [skill](skills/clonevoice-videosly-wikipedia-documentary-videos/SKILL.md) with its references. A request to review or edit these files is a documentation task: keep the work in the files and create no project.

- At the start, report which of the three needs this session has. Without a browser, offer answer C or ask the user to do the CloneVoice steps and give you the numeric voice `id`.
- Keep the stage gates: one stage per reply, wait for the user. Build only after **start**.
- Route pictures by [docs/picture-routing.md](docs/picture-routing.md). Keep `output/<slug>/plan.json` current after every step so a new session can resume.
- Use only free-licensed Commons files with recorded credits. Respect the Commons API limits in the scripts (1 request per second, generic User-Agent, no personal email).
- Read the live Videosly schema before every write. Report the actual result of any step marked **(to confirm in a run)**.
- Never print a signed upload URL in full. Never type passwords, keys or codes. No publishing, scheduling or deletion.

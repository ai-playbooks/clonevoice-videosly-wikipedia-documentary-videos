# Run the workflow in ChatGPT

This workflow has not been run in ChatGPT yet. The sibling repos' runs (2026-12-04) had a browser and the Videosly MCP in one conversation. Everything ChatGPT-specific below is **(to confirm in a run)**.

## What ChatGPT needs

| Need | What it is for | In ChatGPT |
|---|---|---|
| Videosly MCP connector | Upload pictures, generate, edit and render the project | Add Videosly as a custom connector (app) using the server address from Videosly's in-account MCP tutorial, and authorise it yourself. Custom MCP connectors depend on your plan and workspace settings; some need developer mode switched on by you or your admin. Videosly lists MCP with All-Access. [OpenAI connected apps guide](https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt) · [Videosly setup help](https://videosly.ai/knowledge-base/getting-started/) |
| Browser automation | CloneVoice at app.clonevoice.ai (answers A and B to the voice question) and the Videosly browser fallback | ChatGPT agent mode or the ChatGPT Atlas browser. Whether a connector and the agent's browser work **in the same conversation** in your account is **(to confirm in a run)**. |
| A code tool for the Python scripts | `wiki_images.py`, `make_cards.py`, `plan_check.py`, `upload_to_videosly.py` | ChatGPT's code tool (Python) can run `make_cards.py` and `plan_check.py` on uploaded script files. It usually has no internet access, so `wiki_images.py` and the upload PUT may fail there. If they do, run them on your own computer (`python3 ...`, after `pip install -r requirements.txt`) or use the [browser Media Library upload](skills/clonevoice-videosly-wikipedia-documentary-videos/references/videosly-browser-fallback.md#upload-pictures-in-the-media-library). |

If you choose the Videosly system voice (answer C), the browser is only needed for the Videosly fallback steps.

## Set up once

1. Connect Videosly as above. Do the sign-in and authorisation yourself.
2. Check the tools. Paste: "Check that you can call videosly_get_guide and videosly_get_usage in this chat, and tell me whether videosly_upload_media, videosly_generate_video and videosly_edit_video are available. Also tell me whether you can operate a browser and run Python here." These reads do not create a project. If they fail, reconnect before starting. [Videosly reconnection help](https://videosly.ai/knowledge-base/troubleshooting/)
3. Optional: make a custom GPT or a project with [SYSTEM_PROMPT.md](SYSTEM_PROMPT.md) as its instructions. Add [PLAYBOOK.md](PLAYBOOK.md), the files in [`skills/.../references/`](skills/clonevoice-videosly-wikipedia-documentary-videos/references/) and the four scripts as knowledge files. Whether a custom GPT can use your custom connector depends on your plan **(to confirm in a run)**; a project chat with the connector switched on is the simpler choice.

## How to start

1. Open a new chat with the Videosly connector on (and agent mode, if you want answer A or B).
2. Paste the [compact prompt](PROMPT_COMPACT.md). Put your topic on its first line, or leave it blank for 15 suggestions. Example: "Topic: The Great Stink of 1858, 75 seconds, landscape."
3. Answer one stage at a time. At the voice question, pick A, B or C. For A, attach your MP3 or WAV in the open CloneVoice form and tick its terms box yourself when the agent asks.
4. Write **start** when the script and picture plan are right.
5. If a script cannot run in ChatGPT, the agent tells you the exact command to run on your computer and which files to send back or upload.
6. You get the project link, the player link, the MP4 link, the sources and the picture credits.

You handle sign-in, keys, connector authorisation, terms boxes and billing. The agent never types a password or key.

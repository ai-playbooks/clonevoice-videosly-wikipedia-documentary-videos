# Worked examples

| Example | What it shows |
|---|---|
| [The Great Stink of 1858](the-great-stink-1858.md) | A 75-second, 16:9 history documentary: checked story notes with sources, a 166-word narration, a 17-picture plan with one route per picture (6 Commons files, 6 text cards, 5 drawn by Videosly), the exact Commons titles with sizes and licences, card specs, drawn-picture captions, a complete `videosly_generate_video` sketch and the credits block for the description. |

The Commons titles, sizes and licences in the example were checked through the Commons API on 2026-12-11, and the facts against the English Wikipedia articles the same day. No upload, generate or render was run for it. Replace the placeholder `lib:` ids, voice id and caption preset with values from your own run, and rename the `caption` and `cue` fields to the names the live Videosly guide gives.

The short [plan.example.json](../skills/clonevoice-videosly-wikipedia-documentary-videos/scripts/plan.example.json) used by the scripts is a separate, shorter cut of the same story.

To add an example: one Markdown file per video with the user brief, story notes with sources, the narration, the picture plan table, the Commons files with licences, card specs, captions and the generate sketch. Mark anything not run as **(to confirm in a run)**.

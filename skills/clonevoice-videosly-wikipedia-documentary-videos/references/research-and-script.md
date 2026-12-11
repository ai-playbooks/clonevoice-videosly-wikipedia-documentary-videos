# Research and script

Purpose: run the stage gates, offer topics, research the story, check the facts and write a narration script that fits the word budget.

## Stage gates

Do one stage per reply. Show the result, end with one line `Next: <what happens next> (reply "next" or tell me changes)`, then stop and wait. If the user asks for changes, redo the same stage. If the user already supplied a later input (a topic, a length, a finished script, a voice), skip the stages it covers and say so.

| # | Stage | The user gives | You deliver, then stop |
|---|---|---|---|
| 1 | Topics | nothing, or a niche hint | 15 ideas in 3 sections |
| 2 | Length and shape | a topic number or their own topic | duration and aspect ratio menu |
| 3 | Story, script, plan | the length and ratio | verified story notes with sources, the clean script, the picture plan table |
| 4 | Voice | approval of stage 3 | the A/B/C voice question ([voice-choice.md](voice-choice.md)) |
| 5 | Build | the word **start** (or a clear approval) | the finished Videosly project; only short milestone lines in between, unless blocked |
| 6 | Delivery and revisions | change requests | links, sources, credits; then changes on the same project |

Save stage results as you go: story notes and sources in `output/<slug>/research.md`, the approved script in `output/<slug>/script.md`, and the plan in `output/<slug>/plan.json`. A new chat can resume from these files.

## Stage 1: topic ideas

Give 5 ideas in each of three sections, one line each: `N. Title: one-line hook (the question the viewer wants answered)`.

1. **Recent news.** Real events from recent weeks or months: investigations, spy cases, corporate scandals, disasters, discoveries. Search the web for each one before listing it and drop any you cannot confirm from a reliable outlet. Stick to reported facts.
2. **Historical.** Turning points, disasters, inventions, wars and how they started, famous trials, strange true episodes.
3. **Mysteries, UFOs, spies and heists.** Unsolved cases, declassified sightings and inquiries, Cold War espionage, famous robberies.

A strong topic has a date, a place you can show, named people, a turning point and an open question. For this skill, also prefer topics whose Wikipedia article has several free images (photos, documents, maps, period cartoons): those become the evidence pictures. A quick `wiki_images.py article "<title>"` tells you ([wikipedia-images.md](wikipedia-images.md)).

Title patterns that work: "The Day That [Consequence]", "How [Small Event] Started [Big Thing]", "The [Crime] Nobody Solved", "Why [Place] Really [Fell / Changed]". Accept the user's own topic without argument, unless it breaks the rules at the end of this page.

## Stage 2: length and shape

Offer: **30 s**, **60 s** (default), **3 min**, **5 min**, **10 min**, or a custom length. Offer **16:9** (default) or **9:16**. Check the choice against `limits.video.max_duration_sec` from `videosly_get_usage` and say so if it does not fit. Do not write the script until the length is confirmed.

## Stage 3: research

Run 4 to 8 searches. Start from the Wikipedia article, then follow its citations and at least one other reliable source (encyclopaedias, museums, national archives, universities, major newspapers). Useful searches: `<topic> timeline`, `<topic> causes`, `<key person> biography`, `<topic> deaths` or `cost`, `<topic> map`, `<topic> controversy`.

Write the story notes:

- a summary in 6 to 10 lines;
- a dated timeline: date | event | place;
- key people: name, role, side, life dates;
- numbers (deaths, money, distances, counts), each with its source;
- disputed or uncertain points: where sources differ, say both, and keep the disputed detail out of the narration or attribute it ("officials said", "reports claimed");
- sources as a list of links.

Fact check: every date, name, number and quote that will be spoken or put on a card must match at least one reliable source (the Wikipedia article plus its citations is the minimum). Quotes must be verbatim with a named source; if you cannot find the exact words, paraphrase in narration and do not make a quote card. If web search is unavailable, say so plainly, write from knowledge, and mark every fact "verify" before any build.

## Stage 3: the script

Write the narration as one clean block the user can read through: no beat markers, no timestamps, no stage directions, no chapter headings read aloud.

- **Cold open.** The first 5 to 10 seconds drop into the most striking moment or question. Then go back and tell it in order.
- **Sentences of 6 to 16 words.** One idea each. Concrete nouns: dates, places, names, numbers.
- **Picture hooks.** Every few seconds give the eye something to show: a date (date card), a person (Wikipedia portrait or name tag), a place (photo or map), a number (stat card), a document (document card or scan), a mood (Videosly-drawn picture). The picture plan follows these words; they become the cue words.
- **Neutral tone.** Factual, calm, no hype words. Show both sides of a disputed point.
- **Ending.** Answer the opening question and end on one memorable line. No "like and subscribe" unless asked.
- **Spoken form.** Write abbreviations and odd numbers the way they should be read ("the Metropolitan Board of Works", "two million pounds"). Plain years as digits are fine. Pronunciation of names and numbers by the chosen voice is **(to confirm in a run)**: listen to it in the player at review.

### Word budget

Plan at about 140 words a minute. Cloned CloneVoice voices read about 2.2 words a second (about 130 a minute) in Videosly tests, so a clone makes the same script slightly longer. Aim near the lower figure if the user is likely to choose A or B.

| Length | Words at 140/min | Words at 130/min (clone) |
|---|---|---|
| 30 s | 70 | 65 |
| 60 s | 140 | 130 |
| 3 min | 420 | 390 |
| 5 min | 700 | 650 |
| 10 min | 1,400 | 1,300 |

Stay within 10 % of the target. `plan_check.py` prints both estimates against `targetSeconds` in `plan.json` and warns when either runs more than 10 % over. After generation, check the actual duration; if it runs over `limits.video.max_duration_sec`, trim the narration and get the new wording approved.

### Splitting into segments

Split the approved script into segments for `plan.json`: one segment per sentence or short idea, each with its own pictures. Segments that should read as one continuous thought share a `passage` number. Do not change any words while splitting. [Picture plan](picture-plan.md)

## What stage 3 shows the user

1. **Story notes** (short version: summary, timeline, disputed points, sources).
2. **The script** in a blockquote, with its word count and estimated length at 140 and 130 words a minute.
3. **The picture plan table** from [picture-plan.md](picture-plan.md): beat, narration, route, what the picture is, source or caption.

Then stop and wait for approval or changes.

## Rules for every topic

- Violence stays non-graphic: aftermath, objects, maps, silhouettes, no blood or wounds.
- No defamation of living people. Recent-news topics report what reliable outlets reported, attributed, with dates. Do not name private individuals who are not public figures in the story.
- No invented quotes, numbers or scenes presented as fact. A reconstruction drawn by Videosly is mood, not evidence, and the narration must not claim it shows the real moment.

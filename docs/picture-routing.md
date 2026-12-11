# Picture routing

Every picture in the plan gets exactly one route: `wikipedia`, `card` or `videosly`. This page gives the rules and 15 worked examples. The short version for the agent is in [picture-plan.md](../skills/clonevoice-videosly-wikipedia-documentary-videos/references/picture-plan.md); licence and download rules are in [wikipedia-images.md](../skills/clonevoice-videosly-wikipedia-documentary-videos/references/wikipedia-images.md); card types are in [text-cards.md](../skills/clonevoice-videosly-wikipedia-documentary-videos/references/text-cards.md).

## The three routes

| Route | What it is | Who makes it | How it reaches Videosly |
|---|---|---|---|
| `wikipedia` | Real evidence: a real person, place, event photo, document, newspaper, map, flag, artwork, or the logo or seal of a historic organisation | `wiki_images.py` downloads a free-licensed Wikimedia Commons file and records its credit | Uploaded, used as `lib:<id>` |
| `card` | Any picture whose job is to show words: date, name tag, quote, statistic, headline, list, timeline, letter text, chapter title, end title, source credits | `make_cards.py` renders it on the user's computer with exact spelling | Uploaded, used as `lib:<id>` |
| `videosly` | Mood, atmosphere, metaphor, objects, landscapes, weather, generic people from behind or in silhouette, reconstructions of unphotographed moments with no identifiable real face | Videosly's built-in image model draws it from a caption | Caption only, no media id |

## Decision order

Ask these questions in order for each beat. The first "yes" decides.

1. **Must the viewer read something?** A date, name, number, quote, headline or list. → `card`. Image models misspell and invent letters; a card is rendered letter for letter.
2. **Is it a specific real person, place, document, artwork, map or event?** → `wikipedia`, if Commons has a free file that shows it. If not:
   - a real person with no free image → `card` (name tag with role and years);
   - a real document with no free scan → `card` (`document` type: a typed transcription, clearly not a facsimile);
   - a real place with no free photo → a free map, or a `map-label` card;
   - a real event with no free photo → a `videosly` reconstruction **only** if it shows no identifiable real person and is not presented as the real photograph (see below).
3. **Otherwise** it is mood or metaphor → `videosly`.

## Hard rules

- **Never draw words.** No caption asks for signs, headlines, letters, labels, logos, banners, book covers or screens with writing. End every caption with "no text".
- **Never draw a real identifiable person.** Not as a portrait, not in a scene, not "in the style of" a known photo.
- **Never fake evidence.** A drawn picture never stands in for a real event photograph, document or newspaper. A reconstruction shows a detail, an empty place or figures from behind, and is never labelled "photo", "archive" or "footage" on a card or in narration.
- **Free licences only.** Public domain, CC0, CC BY, CC BY-SA. No fair use, no NC or ND, no "all rights reserved", no watermarks. Record author, licence and source URL.
- **Modern logos and brand marks** are not needed as evidence and are often non-free. Use a `card` with the organisation's name in plain type. Historic seals, coats of arms and flags on Commons with a free licence are fine.
- **Living people** in recent news: use only freely licensed photos, keep the narration to reported facts, and prefer a name card if no free photo exists.

## Rhythm and mix

- About one picture per 4 to 8 seconds for videos of 60 to 180 seconds; one per 6 to 12 seconds for longer ones. Hold any card at least 2 to 3 seconds.
- Avoid the same route three times in a row when the story allows. Break a run of portraits with a card or a mood picture.
- Target mix (guidance, not law): 40 to 60 % `wikipedia`, 15 to 30 % `card`, 20 to 40 % `videosly`. Number-heavy stories run more cards; stories with few free images run more mood pictures, never fake evidence.
- Open on something strong: a real cartoon, photo or a title card. Close on a name card, an end title or a real image of the result.

## 15 worked examples

The narration lines are examples of beats, not a script. Facts in your own video still need your own sources. Commons titles change: search with the query, then pick a file that passes the licence and size checks.

| # | Beat (narration) | Route | Why | What the agent prepares |
|---|---|---|---|---|
| 1 | "In the summer of **1858**, London could not breathe." | `card` | The viewer must read a year | `{"type": "title", "text": "THE GREAT STINK", "sub": "London, 1858"}` |
| 2 | "**Punch** drew Death rowing on the river." | `wikipedia` | A real, named artwork from the time | Query `silent highwayman Punch 1858`; public domain cartoon |
| 3 | "Its chief engineer, Joseph **Bazalgette**, had the plan." | `wikipedia` | A real person with a free portrait | Query `Joseph Bazalgette portrait`; check the licence on the Commons file, not the article |
| 4 | "Disraeli called the river a **Stygian** pool, reeking with ineffable and intolerable horrors." | `card` | A verbatim quote must be read exactly | `{"type": "quote", "text": "a Stygian pool, reeking with ineffable and intolerable horrors", "who": "Benjamin Disraeli", "year": "1858"}`; the quote is in the story notes with its source |
| 5 | "**Eighty-two** miles of main sewers." | `card` | A number is the point of the beat | `{"type": "stat", "value": "82 miles", "label": "of main intercepting sewers"}`. A free map that shows the network can carry this beat instead (the [worked example](../examples/the-great-stink-1858.md) does that); then the number is spoken, not shown |
| 6 | "The **telegram** offered Mexico an alliance with Germany." | `wikipedia` | A real document; a free scan exists for many government documents | Query `Zimmermann Telegram decoded`; if the scan is unreadable at 1080 px, follow it with a `document` card that transcribes one line and underlines the key phrase |
| 7 | "The papers carried the news the next **morning**." | `wikipedia` | A real newspaper page is evidence; never draw a headline | Query the paper, date and event (for example `Titanic newspaper front page 1912`); pre-1929 US and long-expired scans are often public domain. If no free scan exists: a `card` with the headline transcribed and the paper's name and date |
| 8 | "A man calling himself Dan **Cooper** bought a ticket." | `wikipedia` | A real person whose only image is an FBI composite sketch; US federal works are public domain | Query `D. B. Cooper FBI composite sketch`; never draw him, even though his face is unknown |
| 9 | "The **executive** named in the filing has not commented." | `card` | A living person in recent news with no free photo on Commons (the article's portrait is a non-free upload) | `{"type": "name", "name": "<exact name from the source>", "role": "<role as reported>"}`; reported facts only |
| 10 | "Nobody saw him **jump**." | `videosly` | Mood for an unphotographed moment; no person needed | "Dark rain clouds over a forested mountain ridge at night, seen from far above, cinematic illustration, muted greens, no text" |
| 11 | "He lowered the rear **stairs** into the storm." | `videosly` | Reconstruction of an unphotographed moment, shown as a detail with no face | "The open rear stairway of a 1960s jet airliner in flight at night, rain streaking past, no people visible, cinematic, no text". Never labelled as a real photo |
| 12 | "Thousands of soldiers waited on the **beaches**." | `wikipedia` | A real event with free photographs; a real photo beats a drawn one | Query `Dunkirk evacuation 1940 troops beach`; many wartime official photos are public domain on Commons, but check each file's tag |
| 13 | "On the radar **screens**, objects appeared over the capital." | `videosly` | An object as atmosphere; no real image is needed for the generic idea | "A round radar screen glowing green in a dark 1950s control room, empty chair, cinematic, no text" (no readable symbols on the screen) |
| 14 | "Inside the **vault**, the thieves found what they came for." | `videosly` | A generic object that stands for the place; the real vault has no free photo | "A heavy round steel vault door standing ajar in a dim basement corridor, cinematic illustration, cold light, no text". The narration names the place; the picture stays generic and is not claimed to be it |
| 15 | "Bill tabled in **June**, law by August." | `card` | A sequence of dates reads best as a timeline | `{"type": "timeline", "points": [{"date": "15 June 1858", "text": "Bill tabled"}, {"date": "Late July 1858", "text": "Debated"}, {"date": "2 August 1858", "text": "Becomes law"}]}` (a timeline card needs three to six points) |

## Common borderline calls

- **A map with labels** is real evidence → `wikipedia`. Check that the labels are readable at 1920 px; if not, add a `map-label` card.
- **A real place today** (a building that still stands) → `wikipedia` with a free modern photo, and say "today" in the narration or a card if the photo is modern.
- **Generic crowds of the period** (soldiers, workers, passengers) → `videosly` only when no free real photo of that event exists and faces are not visible. Prefer the real photo.
- **An artwork made long after the event** (a 1900 painting of a 1600 battle) → `wikipedia` is fine, but do not call it a picture "from the time".
- **A scanned book page or report** → `wikipedia` for the scan, plus a `document` card if the viewer must read a line.
- **Chapter title, end title, credits** → always `card`.

If a beat has no good picture on any route, change the beat (a different detail of the story), not the rules.

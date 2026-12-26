# Spanish flashcards

Offline Spanish flashcards for iPhone, with sets made by Claude: topic sets on request, and a drill-day set after every chat session of the Spanish Fluency Map.

Open the GitHub Pages link in Safari → Share → **Add to Home Screen**. After the first load it works offline.

- `index.html` — the app (screens, timing, answer history, spacing)
- `sets.js` — the card sets, oldest first; `check_sets.py` checks them; how to make one: `SETS.md`
- `audio.js`, `audio/` — Lima voice clips (text → mp3), written by `make_audio.py`; a card without one uses the phone's voice
- `sw.js` — offline cache; bump `VERSION` when the app changes so phones fetch the new copy
- `manifest.webmanifest`, `icon-*.png` — home-screen app name and icon
- `gen_grid.py` — generates the "Pronoun combos — full grid" set (conjugations written out by hand); its output was pasted into the `grid` set in `sets.js`
- `fsrs.js` — the FSRS scheduler (ts-fsrs 5.4.1, MIT), kept here so spacing works offline

## How it works

- **Today** (Start on the home screen): cards due today across every set, then up to *New cards a day* new ones, newest set first. The answer side has four answer zones: bottom left = wrong (Again); bottom right in three bands, shaky (Hard), okay (Good, or Hard if slower than 6 s) and automatic at the bottom (Easy, or Good if slower than 6 s). A miss comes back 3 cards later, a shaky one 6 later; new cards repeat on the day until they graduate.
- **Practise a set**: any set, any number of cards, weakest first; these answers are graded too. The menu is one list in sections (session sets newest first with the older ones folded, right-or-wrong sets, topic sets, everything); a row shows a short title, the full title, and the card count, and a tap starts the set with the Cards limit chosen above the list. The end-of-set screen runs the same cards again with the other side in front (recognition first, then production).
- **Right or wrong** (in the picker, under the drill-day sets): a Spanish sentence with what it is meant to say; tap Correct (left) or Incorrect (right). The answer side shows the verdict, the corrected sentence and why; Next moves on. The wrong sentences carry errors Matt has made. These cards are not in Today or All sets and are not spaced; a misjudged card never comes back in that session: a different sentence on the same error comes three cards later, and a session is one pass.
- Answer history, the schedule, stars and archive are keyed by the card's Spanish text, which must be unique across all sets. Rewording a card starts it afresh.
- **Adding a set**: `SETS.md`.
- **Top right of the card:** star, and just below it the flag. A flag (pronunciation, translation, breakdown note, something else, with an optional note) stays open until Claude fixes the card and lists the flag's id in `fixed.js`.
- **Say it back** (answer side, microphone beside the archive corner): tap, say the card, tap again (it stops by itself at 15 s). The Lima clip plays (the phone's voice if the card has none), then your recording; the second button plays the pair again. For shadowing rhythm and intonation. The recording stays in memory for that card only: nothing is saved or sent. Settings > Say it back turns it off. Safari may ask for the microphone each time the app opens.
- **Theme** (Settings > Look): Auto follows the phone's light or dark mode; Day and Night fix it. Night dims and desaturates the card colours.
- **Reports to Claude** (Settings): once connected with a key, the app sends the open flags and a backup of everything it keeps to the Spanish map's server, when a set ends, a card is flagged, and the app opens or closes. The key is typed in on the phone and is never in this repo, which is public.
- **Copy last 7 days for Claude** (Settings) copies misses, shaky cards and open flags to paste at the start of a session: the fallback when reports are off.

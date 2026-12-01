# Spanish flashcards

Offline Spanish flashcards for iPhone: enclitics (*dímelo*), proclitics (*te dijeron*), and también / tampoco / tan / tanto.

Open the GitHub Pages link in Safari → Share → **Add to Home Screen**. After the first load it works offline.

- `index.html` — the whole app (cards, audio, timing, answer history)
- `sw.js` — offline cache; bump `VERSION` when the app changes so phones fetch the new copy
- `manifest.webmanifest`, `icon-*.png` — home-screen app name and icon
- `gen_grid.py` — generates the "Pronoun combos — full grid" set (conjugations written out by hand); paste its output into `GRID` in `index.html`
- `fsrs.js` — the FSRS scheduler (ts-fsrs 5.4.1, MIT), kept here so spacing works offline

## How it works

- **Today** (Start on the home screen): cards due today across every set, then up to *New cards a day* new ones, newest set first. Answers are graded for FSRS: wrong = Again, shaky or slower than 6 s = Hard, right = Good. A miss comes back 3 cards later, a shaky one 6 later; new cards repeat on the day until they graduate.
- **Practise a set**: any set, any number of cards, weakest first; these answers are graded too.
- Answer history, the schedule, stars and archive are keyed by the card's Spanish text, which must be unique across all sets. Rewording a card starts it afresh.
- **Adding a set** (after each session): add an array of `[spanish, note, english]` rows and a line at the end of `SETINFO` in `index.html`, then bump `VERSION` in `sw.js`.
- **Copy last 7 days for Claude** (Settings) copies misses and shaky cards to paste at the start of a session.

# Spanish flashcards

Offline Spanish flashcards for iPhone: enclitics (*dímelo*), proclitics (*te dijeron*), and también / tampoco / tan / tanto.

Open the GitHub Pages link in Safari → Share → **Add to Home Screen**. After the first load it works offline.

- `index.html` — the whole app (cards, audio, timing, answer history)
- `sw.js` — offline cache; bump `VERSION` when the app changes so phones fetch the new copy
- `manifest.webmanifest`, `icon-*.png` — home-screen app name and icon
- `gen_grid.py` — generates the "Pronoun combos — full grid" set (conjugations written out by hand); paste its output into `GRID` in `index.html`

# Making a card set

Two kinds of set, both written by Claude into `sets.js` (Matt's decisions, 2 Dec 2026, logged in the Spanish Fluency Map repo, `docs/_decisions.md`):

- **Topic set** (`type: "topic"`): when Matt asks for one ("make me a set on X"). In the shape of the existing sets.
- **Drill-day set** (`type: "drill"`): made at the **end of every chat session** in `C:\dev\spanish-fluency-map`, without his asking, right after that session's drill set (`tutor/drills-<id>` in the map's database). It carries the session's new words, the points it taught or drilled, and its misses.

Matt works a set Spanish-first for recognition, then English-first for production (the end-of-set screen swaps). So every card must work both ways: the English must point to one Spanish answer.

## A card

`[Spanish, breakdown note, English, optional [[Spanish, English], ...], optional [other way, other way]]`

- **Spanish**: the card's identity (its history, schedule and voice clip). Unique across all sets; never reword a live card's Spanish, add a new card instead.
- **Note**: the breakdown shown on the answer side (`di + me + lo`, `se (= le) → to him · lo → it · yo · past (dar)`).
- **English**: natural English. Add context in it when two cards would otherwise share an English answer.
- **Alternatives**: other example sentences for the same pattern, rotated each time the card comes up. Optional.
- **Other ways to say it** (Matt, 9 Dec 2026: "otherwise I'm little more than a script"): one or two other Spanish sentences that say the same thing, shown under the card's Spanish on the answer side as "Also said", each tappable for its clip. Any of them is a right answer when English is in front. Give them wherever real alternatives exist in everyday Latin American and Lima speech, most common first, and none where the card has one natural wording: no padding with stiff options. Each must pass the same rules as the card (taught grammar only, usage grades, known words), so a common way that needs untaught grammar waits until that grammar is taught. They belong to the card's own sentence, not its alternative examples. With other ways and no alternatives, the fourth field is `[]`. `make_audio.py` voices them like any other text. Which ones Lima speakers favour is Claude's judgement unless Matt's partner has settled it: say so when unsure. Every new set gets them, and the older sets are backfilled newest first (his decision, 9 Dec 2026).

## Right-or-wrong sets

A third kind (`type: "judge"`, Matt's request, 13 Dec 2026): each card shows one Spanish sentence and what it is meant to say, and he taps **Correct** (left) or **Incorrect** (right). The answer side gives the verdict, the corrected sentence with the changed words marked, and one line of why. His choices that day: the fix and the why always show, and these sets are opened from the picker only (never in Today or All sets, never spaced, never in Copy for Claude). The cards always come mixed, and a session is one pass.

**A misjudged card never comes back in the same session** (his rule, 13 Dec 2026: "obviously I'm going to remember whether something was right or wrong a few sentences later"). Instead a different sentence on the same error, one he has not seen in that session, comes three cards later. So every error needs several sentences: at least two wrong and two right where it matters, so the follow-up can't be guessed from the first.

- A card: `[sentence shown, why, what it is meant to say (English), the corrected sentence, or "" when the sentence shown is right, the error it is about]`. The last field is a short tag shared by every sentence on that error (`para`, `lelo`, `cito`); the follow-up after a miss is drawn from it.
- The wrong sentences carry errors he has actually made (his answers in the map's evidence: chat sessions and drills), in new sentences of the same structure, one error per sentence. About half the cards are correct sentences on the same structures, so the answer can't be guessed.
- Only mark a sentence wrong when it is wrong for the meaning given, never when it is merely a less common way to say it.
- The correct sentences and the fixes follow every rule under "What may go on a card", and are never a drill answer, a rule example or a yardstick sentence.
- Key: `j-YYYY-MM-DD`. The sentence shown must be unique across all sets. Only the correct sentence of a card is voiced (`make_audio.py`); a wrong sentence is never spoken.
- The builder for the first one: `C:\dev\spanish-fluency-map\changes\2026-12-13-judge-sets\make_set.py`.

## What may go on a card

The map's rules apply to cards as to every other practice material (`C:\dev\spanish-fluency-map\CLAUDE.md`):

- Only grammar a session has taught: every point a card relies on has a `taught` day in `tutor/points`, and the verb forms come from taught points (`TENSE_FORMS` in the map's `src/app.js`).
- No Kiara or Isabella: use other names (Rosa, Elena) or a role (*mi pareja*, *mi hija*, *mi suegra*). `check_sets.py` refuses the two names.
- *acá* for "here"; Latin American Spanish; Lima usage where it is natural.
- Slang or strongly local expressions need a grade in `meta/usage`; leave out any graded `understand` (cards are drilled English-first too, which would have him produce them).
- Every other word in a sentence should be one he knows (his sweep answers, as the map's drill builders check).

**Drill-day sets use new sentences.** Never a drill item's sentence or answer, a rule's example (`tutor/rules`), or one of the 40 yardstick sentences: the drills stay a real test (his choice).

**A new pattern starts bare** (Matt, 6 Dec 2026, on *tanto tú como yo*): the first time a set brings in a frame he hasn't met, give it a card of the frame alone (*tanto tú como yo*, "both you and I"), with no alternatives, placed before the cards that use it in sentences.

## Size and naming

- Topic set: 20 to 40 cards unless he asks otherwise. Key: a short word (`subj`, `restaurant`). Title: what it covers.
- Drill-day set: about 10 to 25 cards, one per new word (in a short sentence) plus a few per point taught, drilled or missed. Key: `d-YYYY-MM-DD` (add `-2` for a second session that day). Title (`t`): what it covers (`Se + indirect object, 4 new words`); the date shows in the menu. Every set also takes a short title `s` of two to four words (`Accidental se`), which the menu shows above the full title; without one the full title is cut to one line.
- Never change a set's key: his history per set is stored under it.

## Publishing

1. Add the set at the end of `window.SETS_DATA` in `sets.js` (one card per line), with `date` = today.
2. `python check_sets.py` must print OK.
3. Bump `VERSION` in `sw.js`, test locally (`python -m http.server 8781` in this folder, open `http://127.0.0.1:8781/`), commit and push `main`. The set is live with the phone's voice. Matt asked for drill-day sets every session, so that push is part of the routine; a topic set is pushed when he asked for it.
4. Voice it: `python make_audio.py todo`, then (sandbox off) `pwsh -File C:\dev\spanish-fluency-map\changes\2026-11-13-card-audio\record_when_free.ps1 -Work C:\dev\spanish-flash\work -MaxUsedMB 3500` in the background (the default 1200 MB waits forever while his usual apps are open), then `python make_audio.py build`, bump `VERSION` again, commit and push. Texts that fail four takes keep the phone's voice.

## Flagged cards

Matt flags a card from its top-right corner; the app reports the open flags, and the map's session brief lists them (as Copy for Claude does) as `[flag <id>] <card Spanish> (shown: <example>): <reason>: "<note>"`. Fix them at the start of the next session, before anything else:

- **pronunciation**: `python make_audio.py retake "<text>"` (the text shown, which may be an alternative example), then record (step 4 above, with `-Takes 8`) and `python make_audio.py build`. Listen to the new clip before pushing; if the model can't say it right, reword the card or leave it on the phone's voice, and tell him.
- **translation, breakdown note**: correct the English or the note in `sets.js`. The Spanish is the card's identity: if the Spanish itself is wrong, add a corrected card and leave the old one (tell him to archive it).
- **something else**: read his note and act on it, or ask.

Then add each handled flag's id to `window.FLAGS_DONE` in `fixed.js` (that clears it on his phone), run `check_sets.py`, bump `VERSION`, commit and push. Fixing flags is part of the session routine, like a drill-day set. Tell him in the session what changed on each card.

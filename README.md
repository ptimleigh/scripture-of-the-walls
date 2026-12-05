# Scripture of the Walls: reader, audiobook & spoiler-safe wiki

A static web app (plain HTML/CSS/JS, no build tooling, no dependencies) for reading and listening to *Scripture of the Walls*, with a companion wiki that only reveals what the reader has already reached.

## Run it

```bash
python3 -m http.server 8000     # any static server works
# open http://localhost:8000
```

To publish: upload the folder to any static host (GitHub Pages, Netlify, Cloudflare Pages…). There is nothing to compile.

## How it works

| Part | What it does |
|---|---|
| **Reader** | Chapters, adjustable text/theme, remembers your place. Names, places and terms are tappable and open a short card. |
| **Spoiler shield** | The app tracks the furthest paragraph the reader has reached (scrolling or listening). Wiki facts, timeline events and "previously" recaps unlock only once that passage is reached, even mid-chapter. Readers can turn it off in Settings. |
| **Focus mode** | One sentence at a time (tap, swipe, or arrow keys). Terms still open wiki cards, the narrator can read along and the display follows it. Facts from a paragraph unlock only when its last sentence is reached. |
| **Narration** | Uses the device's built-in text-to-speech, paragraph by paragraph, with highlighting, speed, sleep timer and auto-advance. Names are spoken using the `say` respelling in the wiki. |
| **Wiki / Timeline** | Searchable, filterable, cross-linked. |

## Updating content

1. **Chapters**: put text in `content/chapters/NN.md` (blank line between paragraphs; `## Title` for the chapter title; `* * *` for scene breaks).
2. **Wiki**: edit `content/wiki.json`. Each entry has `layers`; each layer has a `cue`, an exact phrase from the chapter where that fact is first revealed. The app shows the layer only after the reader reaches that paragraph.
3. Run `python3 tools/build.py`. It regenerates `data/*.json` and **checks** that every cue exists that no entry would link before it's introduced, and that no wiki or timeline text **names something the reader hasn't met yet** (`LEAK` warnings: fix every one).
4. Commit `content/` and `data/`.

`pron` is the respelling shown to readers; `say` is what the narrator voice is fed. **Both are first guesses and need your ear.**

## Adding recorded audio later

Drop an mp3 into `audio/` and describe it in `data/audio.json`. Any chapter listed there uses the recording instead of text-to-speech, with the same highlighting and controls:

```json
{ "1": { "src": "audio/ch01.mp3", "marks": { "1": 0, "2": 12.4, "3": 21.9 } } }
```

`marks` maps paragraph index (the block number in `data/book.json`) to the start time in seconds.

## Notes

- Progress and settings live in the browser's `localStorage`: no accounts, no server. A paywall later would need a small backend; chapters could stay in `content/` for free tiers while paid ones are served from there.
- Browser text-to-speech quality and voices vary by device, and most phones stop speaking when the screen locks. Recordings fix both.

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

1. **Chapters**: put text in `content/chapters/NN.md` (blank line between paragraphs; `## Title` for the chapter title; `* * *` for scene breaks; `_italics_` for emphasis, shown on the page but not changing the voice).
2. **Wiki**: edit `content/wiki.json`. Each entry has `layers`; each layer has a `cue`, an exact phrase from the chapter where that fact is first revealed. The app shows the layer only after the reader reaches that paragraph.
3. Run `python3 tools/build.py`. It regenerates `data/*.json` and **checks** that every cue exists that no entry would link before it's introduced, and that no wiki or timeline text **names something the reader hasn't met yet** (`LEAK` warnings: fix every one).
4. Commit `content/` and `data/`.

`pron` is the respelling shown to readers; `say` is what the narrator voice is fed. **Both are first guesses and need your ear.**

## Bible mode

In Settings, Bible mode treats each chapter file as a "book" (named after its title) and each story segment as a numbered chapter, with each verse one complete idea (visual only; the narrator doesn't read the numbers). Sentences are grouped automatically: roughly 20 words per verse, tiny sentences ("he said.") stay with their neighbour, and a verse never crosses a paragraph. A new Bible chapter starts at every `* * *` scene break, plus any phrases listed under `split` in `content/bible.json`; `break` and `join` there force a verse to start or continue at a sentence containing a phrase. Verse numbers restart in each chapter. `tools/build.py` resolves the phrases and warns if one no longer matches after an edit.

## Recorded narration (free Kokoro voice)

Narration is pre-rendered per paragraph with the free, open-source Kokoro voice (`af_heart`) and played from `audio/chNN/pNNNN.mp3`; `data/audio.json` maps each paragraph to its clip, a hash of the text it was made from, and where each sentence starts (so Focus mode follows the voice).

```
python3 -m venv venv && venv/bin/pip install kokoro-onnx soundfile regex     # once; ffmpeg must be installed
# download kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0)
python3 tools/build.py
venv/bin/python tools/render_audio.py --model kokoro-v1.0.onnx --voices voices-v1.0.bin [--chapters 2 3]
```

It is incremental and resumable: only paragraphs whose text (or name pronunciation) changed are re-rendered. If you edit a paragraph and don't re-render, the app notices the text no longer matches the clip and reads that paragraph with the device voice instead, never stale audio. Readers can turn recordings off in Settings.

Later, hand-recorded or paid-voice mp3s can replace any clip: keep the same manifest shape (`f`, `th`, `s` sentence start times in seconds).

## Notes

- Progress and settings live in the browser's `localStorage`: no accounts, no server. A paywall later would need a small backend; chapters could stay in `content/` for free tiers while paid ones are served from there.
- Browser text-to-speech quality and voices vary by device, and most phones stop speaking when the screen locks. Recordings fix both.

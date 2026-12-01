# BD-Maker

**A reference-first comic workshop: GitHub for story and continuity, Google Drive for images.**

## First page: Tito — The Fine Print

Tito is in insurance class. A falling coffee cup gives away the first hint of his secret; a tram emergency gives him a reason to leave.

![Tito — The Fine Print, introductory comic page](docs/sample-page.jpg)

[Read the PDF](https://drive.google.com/file/d/1pwEHeUr5yjfWghS65b10Vo75qdIJBoiV/view) · [Full-resolution PNG](https://drive.google.com/file/d/1h4RM7FueyEshKW6TuUJK2nTp0N-zzEkN/view) · [Story folder](https://drive.google.com/drive/folders/19NbCbYqU_LeorTjjI4y2-NLKB93J-QgV) · [Tito's reference folder](https://drive.google.com/drive/folders/140WMP0MTiWHvOeqa3eW7cJhdDsux7MSq)

**Review sample, not approved canon.** The short-haired restaurant photo is the visual basis. The portrait, outfit and superhero concept await your approval. AI generation can drift; this workflow keeps inputs locked and requires visual review rather than promising perfect likeness.

## What's implemented

- Versioned character bibles, wardrobe rules, reference-image hashes and explicit approval state.
- Page scripts that pin an exact character version, with individual panel directions and editable lettering.
- A CLI that validates continuity data, prepares reference-conditioned generation packets and composes PNG/JPEG/PDF pages.
- Google Drive storage with an ID/path index and a source archive for the sample.
- GitHub Actions validation and **20 tests**, including changed references, unknown characters/costumes, draft approval gates, geometry, text overflow and rendering.
- `AGENTS.md` so future assistants follow the same character rules.

This is a working file-based production system, **not** a hosted app or unattended image-generation service. Image generation and Drive operations use the assistant's connected tools. The local CLI needs no API keys.

## Setup / verify

Python 3.11 or newer:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m bdmaker validate
python -m unittest discover -s tests -v
```

On Windows, activate with `.venv\Scripts\activate` instead. Validation works on a fresh clone without downloading private photos; it checks available files and all metadata locks. Tests use synthetic images.

## Rebuild the sample

First restore Drive assets as described in [the storage guide](docs/DRIVE.md). This is necessary on a fresh clone because full-resolution images are deliberately not in Git.

```bash
python -m bdmaker validate --require-assets
python -m bdmaker packet stories/the-fine-print/pages/001.json \
  --allow-draft --output exports/the-fine-print/reference-packet.json
python -m bdmaker render stories/the-fine-print/pages/001.json \
  --allow-draft --output exports/the-fine-print/tito-page-001
```

The renderer writes `.png`, `.jpg` and `.pdf`. Its current house template is 1800 × 2546. The PDF is an A4-sized **reading copy**, not a bleed/CMYK press-ready file. Lettering is generated locally with bundled fonts, never left to an image model.

`--allow-draft` is intentional: this first sample has not received user likeness approval. Without that flag the tool refuses unapproved character/page data. Rendering existing artwork is repeatable; generating new artwork is not pixel-deterministic.

## Ask for the next page

> Create page 2 of The Fine Print using Tito's approved character version. He reaches the runaway tram but must protect the passengers without revealing his identity. Keep his face, hair, beard, watch and costume unchanged.

Before doing that, approve or revise the current Tito portrait. We then create an approved character version and use it for subsequent pages. New pages reuse the original photo **and** the identity anchor; they never guess Tito's face from his name.

## Repository map

```text
AGENTS.md                     Rules for future assistants
characters/tito/              Versioned identity + readable character bible
stories/the-fine-print/       Script, generation record, page layout / dialogue
schemas/                      Character and page JSON schemas
storage/drive-index.json      Exact Drive file IDs, local paths, checksums
bdmaker/                      Validation, prompt packets, lettering and export CLI
tests/                        Offline tests using synthetic reference images
vendor/fonts/                 Bundled DejaVu fonts + license
docs/                         Architecture, Drive guide, lightweight page preview
assets/                       Full-resolution generated art (ignored; Drive)
google_drive/                 Downloaded original references (ignored; Drive)
exports/                      Rendered pages and archives (ignored; Drive)
```

See [Architecture](docs/ARCHITECTURE.md), [Drive workflow](docs/DRIVE.md), [Tito's character bible](characters/tito/CHARACTER-BIBLE.md) and [the script](stories/the-fine-print/script.md).

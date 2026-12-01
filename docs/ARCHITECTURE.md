# Reference-first comic architecture

## Responsibilities

```text
GOOGLE DRIVE                         GIT / GITHUB
Original photographs ────┐           Character versions + checksums
Comic identity anchors ──┼──────────► Page cast locks
Story art archives ──────┘           Scripts + panel art directions
                                      │
                            validate + reference packet
                                      │
                       Agent / image tool (human-directed)
                                      │
                            Separate unlettered panels
                                      │
                       Local composition + exact lettering
                                      │
                           Human likeness / page review
                                      │
                       PNG + JPEG + PDF + source archive
                                      │
                       Drive uploads + indexed returned IDs
```

This is a working local production pipeline, not a hosted app or an automatic AI/Drive integration. The agent uses the connected Drive and image tools; Python handles integrity checks, prompt packets and deterministic lettering/composition. GitHub CI needs neither personal photos nor credentials.

## What is canonical?

- `characters/tito/v1.json`: identity traits, forbidden changes, two explicit costumes, reference paths and SHA-256 checksums. This first version is a **draft proposal**, not user-approved canon.
- `stories/the-fine-print/pages/001.json`: ordered panels, artwork hashes, pinned character file/hash, dimensions, editable lettering, and review state.
- `storage/drive-index.json`: Drive IDs and destinations, separate from immutable character files so uploading or relocating an asset never forces a face redesign.
- `stories/the-fine-print/generation.json`: reference provenance and generation/edit history. The canonical prompt packet is a reusable specification, not a claim that a rerun will reproduce the same pixels.
- `AGENTS.md`: instructions future agents must follow.

Character versions are immutable once a page pins them. Any correction creates `v2.json`; keep v1 so old pages remain reconstructable. A future user approval creates a new approved version with the approver recorded. Update only pages deliberately migrated to that version. Do not edit a pinned file just to mark it approved.

## Identity discipline

1. Choose one time-specific hairstyle and beard from the photos. Do not average conflicting looks.
2. Create a comic portrait and ask the user to approve the likeness. Add approved profile/full-body references later when needed; don't invent them as approved now.
3. Feed the SAME primary photo and portrait anchor into every panel. A name or text description alone is insufficient. Never chain only the immediately preceding panel; that compounds drift.
4. Freeze costume, watch wrist, emblem, palette and physical traits. Lighting and expressions may change; identity may not.
5. Generate without text. Keep narration, dialogue and alert text as editable JSON.
6. Review each panel against the photo and anchor, not just against its neighbors. Correct only the failing panel. Repeat the visual check after an edit.
7. Preserve the actual source images and finished artwork, not only prompts or a seed.

No generative tool guarantees identical likeness in every pose. Checksums ensure the *same inputs*, not that an output resembles the person. Approval is therefore a required human gate; automated tests do not certify likeness. The sample remains draft until the user confirms Tito's appearance.

## Lifecycle

`draft script → reference-locked draft → unlettered art → composition → visual review → user approval → archived release`

- `validate` checks JSON shape, pinned versions/hashes, available asset hashes, panel bounds/overlap, cast/costumes and lettering bounds.
- Missing external assets are tolerated in metadata-only CI. `--require-assets` requires all local source/reference images.
- `packet` requires reference images and verifies them. Art can be absent with `sha256: null` while planning a new panel. It never generates images or makes network calls.
- `render` requires all artwork and reference checksums. It rejects unapproved pages/characters unless `--allow-draft` is explicitly used.
- Text wrapping is measured with bundled fonts; overflowing dialogue fails rather than silently clipping.
- This first renderer uses one 1800 × 2546 house template. PNG/JPEG and an approximately A4 reading PDF are supported. RGB/no bleed: **not a press-ready CMYK deliverable**.

## Storage and privacy

Original photos stay in the existing Tito folder, unmodified. Downloaded originals and full-resolution generated assets are ignored by Git. Only the small finished sample JPEG is intentionally tracked so GitHub can show the result. Inspect repository visibility before sharing it publicly; the comic is based on a real person.

Drive inherits the existing folders' permissions. No public links or permission changes are created by this workflow. File URLs/IDs are not authentication credentials, but should still be shared deliberately. No access tokens, signed URLs or secrets belong in Git.

## Extending it

Add one character folder per stable ID and one story folder per title. Copy the sample page JSON, pin the appropriate character version, assign new panel paths, and set not-yet-generated art hashes to null. Use the JSON schemas as templates. Create a new layout/renderer template if canvas geometry changes. Additional AI backends can consume the same packets; do not weaken the reference/approval rules to accommodate them.

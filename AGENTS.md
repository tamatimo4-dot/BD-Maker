# BD-Maker production rules

Read README.md, docs/ARCHITECTURE.md and the story/character JSON before generating.

1. Drive stores original photos, character art, panel art, exports and source archives.
   Git stores scripts, schemas, immutable character versions, page layouts and asset indexes.
2. NEVER invent a face when references are missing. Retrieve exact Drive files using
   `storage/drive-index.json`, save to the indexed paths, and verify SHA-256.
3. `characters/<id>/vN.json` is immutable once referenced by a page. Changes create vN+1.
   Page cast entries pin the entire character file's SHA-256, not just a name.
4. Generate a packet with `python -m bdmaker packet <page.json> --output <file>`.
   Every panel gets the same primary photo, style/identity anchor and immutable traits.
   Pass these actual image files to the image-generation tool; a prompt alone is not enough.
   Draft canon requires explicit `--allow-draft`. Never silently substitute new references.
5. Generate each panel separately, WITHOUT lettering. Add exact script text with the renderer.
   The sample's art prompts and reference provenance are in its generation record.
6. Compare EVERY new panel to the original photo AND anchor, not only the previous panel.
   Do not promote generated art to approved canon without the user's explicit likeness approval.
   Picking a page is not approval of a redesigned character.
7. Inspect face/hair/beard/build, watch wrist, costume/emblem, hands, props, lighting,
   reading order, text, safe areas and narrative continuity. Fix failing panels in isolation.
8. User approval belongs in a new approved character version and in the page review field.
   Never claim perfect identity guarantees or pixel-identical regeneration from prompts/seeds.
9. Do not commit raw photos, archives, full-res art, credentials or signed download URLs.
   The small sample JPEG is an intentional repository preview. No Drive permission changes.
10. Before Drive writes, inspect destination and reuse known file IDs; never blindly duplicate,
    overwrite originals, move existing folders or delete rejected art. Record returned IDs.
11. Validate, run tests, render, visually inspect, upload, then update drive-index.json.
    Report any upload failure accurately. There is no automatic background Drive sync.

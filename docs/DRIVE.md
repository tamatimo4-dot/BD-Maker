# Drive storage and recovery

## Actual folder structure

```text
User's comic root (1dLLaAKPMmcplht_Rl5eLCLcPesop-Icg)
├── Characters (existing)
│   └── Brother, called Tito (existing)
│       ├── ETON3471.JPG, EVNR8959.JPG, HSHM6898.JPG (originals, untouched)
│       └── Comic references (created)
│           ├── Tito v1 — draft identity portrait.png
│           ├── Tito v1 — character bible.md
│           └── Tito v1 — character manifest.json
└── Stories (created)
    └── The Fine Print — Tito (created)
        ├── Tito — The Fine Print — Page 01.png
        ├── Tito — The Fine Print — Page 01.pdf
        ├── The Fine Print — script.md
        └── The Fine Print — source archive v1.zip
```

`storage/drive-index.json` contains returned IDs, local paths and SHA-256 hashes. Folder permissions were not changed. File additions do not move or modify the original photos.

## Recover a fresh checkout

1. Use the connected Drive tool to download the indexed source archive. Check its SHA-256 against the current index before extracting it.
2. Inspect the ZIP's paths. Extract only its `assets/` subtree into the checkout (the archive also contains a backup of production source). Never overwrite newer repository files with older archive copies. Reject absolute paths, `..` traversal and symlinks in an untrusted archive.
3. Download the original `ETON3471.JPG` from its indexed file ID to `google_drive/ETON3471.JPG`. Do not use a web thumbnail or recompressed copy: its checksum will differ. Originals are intentionally NOT duplicated inside the story archive.
4. Run `python -m bdmaker validate --require-assets`. Any absent or altered reference/art file fails explicitly.
5. Run the `render` command in README. Drafts need `--allow-draft`.

The character portrait is also uploaded individually, so it can be retrieved without the story archive. Individual panel PNGs are stored inside the source ZIP; the index gives each archive member path and hash. The archive contains the actual generated art, not just prompts.

The first generation used an RGB/EXIF-normalized PNG derivative of the original photo. For future generation the packet can supply the original JPEG directly. If recreating that derivative for provenance, use Pillow's `ImageOps.exif_transpose(...).convert('RGB')` and save as PNG; the original JPEG's hash remains authoritative.

## Add a story / character safely

- Read `AGENTS.md` and the current index first. Search only inside the specified folders, handling pagination.
- List a destination before creating a child folder. Reuse existing IDs. Do not blindly retry uncertain writes; inspect the destination first.
- A character change creates a new version. A revised page gets a new named archive/export or deliberately replaces the known file ID after confirming that replacement is intended.
- Prefer `upload_file` with a workspace path for new content, not `create_file` (which creates an empty placeholder). Keep files under the connector's 100 MB limit; split larger archives.
- Upload source art, scripts, exports and reference anchors to their appropriate folders. Do not overwrite original photos.
- Update the index only with returned IDs and hashes of the exact uploaded bytes. Keep generated portrait storage IDs in the mutable index rather than editing a pinned character file.
- If an upload fails, report the failure and keep the local artifact. Do not mark it synced until verified.
- Never make files public, widen permissions, or delete older references as a side effect of creating a comic.

## No background sync

Drive and Git are intentionally separate. The Python CLI does not download, upload, auto-watch or authenticate to Drive. The assistant uses the connected Drive tools to perform these operations and records them in the index. Outside Arena, you can download/upload manually with the same checksums; no OAuth credentials need to enter this repository.

## Git policy

Keep original photos, panel PNGs, high-resolution exports, ZIPs and temporary files out of Git. The single finished `docs/sample-page.jpg` is an intentional lightweight preview. Fonts are bundled with their upstream license. Generated art is not assigned a blanket software license by this repository.

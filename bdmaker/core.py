"""Validation and reference packets. No network access, API keys or image generation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_path(root: Path, value: str) -> Path:
    path = (root / value).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"Path escapes repository: {value}")
    return path


def schema_check(data, kind: str, root: Path = ROOT):
    schema = load(root / "schemas" / f"{kind}.schema.json")
    errors = sorted(Draft202012Validator(schema).iter_errors(data), key=lambda e: str(e.path))
    if errors:
        raise ValueError("; ".join(f"{list(e.path)}: {e.message}" for e in errors))


def check_asset(asset: dict, root: Path, required=False):
    path = safe_path(root, asset["path"])
    if not path.is_file():
        if required:
            raise ValueError(f"Missing asset: {asset['path']}. Retrieve it from Drive first.")
        return
    if asset["sha256"] is None and not required:
        return  # A draft panel can be planned before its art has been generated.
    if sha256(path) != asset["sha256"]:
        raise ValueError(f"Asset checksum mismatch or unregistered art: {asset['path']}")


def check_character(char: dict, root: Path = ROOT, require_assets=False):
    schema_check(char, "character", root)
    roles = [ref["role"] for ref in char["references"]]
    if "primary_photo" not in roles or "identity_anchor" not in roles:
        raise ValueError("Character needs a primary_photo and identity_anchor")
    for ref in char["references"]:
        check_asset(ref, root, require_assets)
    if char["status"] == "approved" and not char["approved_by"]:
        raise ValueError("Approved character requires approved_by")


def check_page(page: dict, root: Path = ROOT, require_assets=False, require_approved=False):
    schema_check(page, "page", root)
    characters = {}
    for pin in page["cast"]:
        path = safe_path(root, pin["file"])
        if sha256(path) != pin["sha256"]:
            raise ValueError(f"Character lock changed: {pin['file']}. Create a new version, don't edit canon.")
        char = load(path)
        check_character(char, root, require_assets)
        if pin["id"] != char["id"] or pin["version"] != char["version"]:
            raise ValueError("Character ID/version mismatch")
        if pin["id"] in characters:
            raise ValueError("Duplicate cast ID")
        if require_approved and char["status"] != "approved":
            raise ValueError("Draft character: use --allow-draft only for a review sample")
        characters[char["id"]] = char
    if require_approved and page["review"]["status"] != "approved":
        raise ValueError("Page is not approved: use --allow-draft for a review sample")
    if page["review"]["status"] == "approved":
        if not page["review"]["approved_by"] or not all(page["review"]["checks"].values()):
            raise ValueError("Approved page requires a reviewer and all review checks")
    ids, boxes = set(), []
    width, height = page["canvas"]
    for panel in page["panels"]:
        if panel["id"] in ids:
            raise ValueError("Duplicate panel ID")
        ids.add(panel["id"])
        if not set(panel["characters"]).issubset(characters):
            raise ValueError("Panel has an unpinned character")
        if set(panel["costumes"]) != set(panel["characters"]):
            raise ValueError("Costumes must match panel cast")
        for ident in panel["characters"]:
            if panel["costumes"][ident] not in characters[ident]["costumes"]:
                raise ValueError("Unknown costume")
        if page["review"]["status"] == "approved" and panel["art"]["sha256"] is None:
            raise ValueError("Approved page has unregistered art")
        x, y, w, h = panel["box"]
        if x < 0 or y < 0 or x + w > width or y + h > height:
            raise ValueError("Panel outside canvas")
        for ox, oy, ow, oh in boxes:
            if x < ox + ow and ox < x + w and y < oy + oh and oy < y + h:
                raise ValueError("Overlapping panels")
        boxes.append(panel["box"])
        for layer in panel["lettering"]:
            lx, ly, lw, lh = layer["box"]
            if lx < 0 or ly < 0 or lx + lw > w or ly + lh > h:
                raise ValueError("Lettering outside panel")
            if "tail" in layer and not (0 <= layer["tail"][0] <= w and 0 <= layer["tail"][1] <= h):
                raise ValueError("Speech tail outside panel")
        check_asset(panel["art"], root, require_assets)
    return characters


def validate_repository(root: Path = ROOT, require_assets=False):
    files = []
    for path in sorted((root / "characters").glob("*/v*.json")):
        check_character(load(path), root, require_assets)
        files.append(path)
    for path in sorted((root / "stories").glob("*/pages/*.json")):
        check_page(load(path), root, require_assets)
        files.append(path)
    if not files:
        raise ValueError("No comic manifests found")
    return files


def build_packet(page: dict, root: Path = ROOT, allow_draft=False):
    # Art need not exist yet: packets are used BEFORE panel generation.
    chars = check_page(page, root, require_approved=not allow_draft)
    for char in chars.values():
        check_character(char, root, require_assets=True)
    packets = []
    for panel in page["panels"]:
        refs, identity = [], []
        for ident in panel["characters"]:
            char = chars[ident]
            refs.extend(char["references"])
            identity.append(f"{char['name']} v{char['version']}: " + "; ".join(char["immutable_traits"]))
            costume = panel["costumes"].get(ident)
            if costume not in char["costumes"]:
                raise ValueError(f"Unknown costume {costume!r} for {ident}")
            identity.append("Costume: " + char["costumes"][costume])
            identity.append("Never: " + "; ".join(char["do_not_change"]))
        packets.append({
            "panel_id": panel["id"], "output": panel["art"]["path"],
            "reference_images": list(dict.fromkeys(ref["path"] for ref in refs)),
            "reference_hashes": {ref["path"]: ref["sha256"] for ref in refs},
            "prompt": "\n".join([
                "ONE standalone illustration. No panels within it, no text, no speech bubbles.",
                page["style"], *identity, panel["art_direction"],
                "Preserve the supplied person's likeness. No unrequested redesign."
            ]),
            "lettering_added_later": panel["lettering"],
        })
    return {"story": page["story_id"], "page": page["number"], "draft": allow_draft,
            "cast_locks": page["cast"], "panels": packets}

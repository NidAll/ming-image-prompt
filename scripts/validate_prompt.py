#!/usr/bin/env python3
"""Validate a Ming-Image structured JSON prompt against the official schema rules."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

COORD_RE = re.compile(
    r"^cx:\s*([0-9]+(?:\.[0-9]+)?),\s*cy:\s*([0-9]+(?:\.[0-9]+)?),\s*w:\s*([0-9]+(?:\.[0-9]+)?),\s*h:\s*([0-9]+(?:\.[0-9]+)?)$"
)
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
QUOTED_RE = re.compile(r'"([^"]+)"')

EXPECTED_TOP_KEYS = {"canvas_settings", "layers"}
EXPECTED_CANVAS_KEYS = {"aspect_ratio", "ambient_lighting", "image_style"}
EXPECTED_LAYER_KEYS = {"description", "coordinates", "hierarchy_and_relation", "color_specs"}


def validate_prompt(data: dict) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return ["Top-level JSON must be an object."], warnings

    if set(data.keys()) != EXPECTED_TOP_KEYS:
        errors.append(f"Top-level keys must be exactly {sorted(EXPECTED_TOP_KEYS)}, got {sorted(data.keys())}")

    cs = data.get("canvas_settings")
    if not isinstance(cs, dict):
        errors.append("canvas_settings must be an object.")
    else:
        if set(cs.keys()) != EXPECTED_CANVAS_KEYS:
            errors.append(f"canvas_settings keys must be exactly {sorted(EXPECTED_CANVAS_KEYS)}, got {sorted(cs.keys())}")
        for k in EXPECTED_CANVAS_KEYS:
            if k in cs and (not isinstance(cs[k], str) or not cs[k].strip()):
                errors.append(f"canvas_settings.{k} must be a non-empty string.")

    layers = data.get("layers")
    if not isinstance(layers, list) or not layers:
        errors.append("layers must be a non-empty array.")
        return errors, warnings

    quoted_counts: Counter[str] = Counter()
    for idx, layer in enumerate(layers):
        prefix = f"layers[{idx}]"
        if not isinstance(layer, dict):
            errors.append(f"{prefix} must be an object.")
            continue
        if set(layer.keys()) != EXPECTED_LAYER_KEYS:
            errors.append(f"{prefix} keys must be exactly {sorted(EXPECTED_LAYER_KEYS)}, got {sorted(layer.keys())}")

        desc = layer.get("description")
        if not isinstance(desc, str) or not desc.strip():
            errors.append(f"{prefix}.description must be a non-empty string.")
        else:
            for q in QUOTED_RE.findall(desc):
                quoted_counts[q] += 1

        hier = layer.get("hierarchy_and_relation")
        if not isinstance(hier, str) or not hier.strip():
            errors.append(f"{prefix}.hierarchy_and_relation must be a non-empty string.")
        else:
            bad_quotes = QUOTED_RE.findall(hier)
            if bad_quotes:
                errors.append(f"{prefix}.hierarchy_and_relation must not contain quoted text: {bad_quotes}")

        coord = layer.get("coordinates")
        if not isinstance(coord, str):
            errors.append(f"{prefix}.coordinates must be a string, got {type(coord).__name__}.")
        else:
            m = COORD_RE.match(coord.strip())
            if not m:
                errors.append(f'{prefix}.coordinates invalid format: {coord!r} (expected "cx: 0.500, cy: 0.500, w: 1.000, h: 1.000")')
            else:
                cx, cy, w, h = (float(v) for v in m.groups())
                eps = 1e-4
                if w <= 0 or h <= 0:
                    errors.append(f"{prefix}.coordinates width and height must be > 0.")
                if cx - w / 2 < -eps or cx + w / 2 > 1.0 + eps or cy - h / 2 < -eps or cy + h / 2 > 1.0 + eps:
                    errors.append(f"{prefix}.coordinates bbox exceeds [0, 1] canvas bounds: ({cx}, {cy}, {w}, {h})")

        colors = layer.get("color_specs")
        if not isinstance(colors, list) or not colors:
            errors.append(f"{prefix}.color_specs must be a non-empty array of hex colors.")
        else:
            for c in colors:
                if not isinstance(c, str) or not HEX_RE.match(c):
                    errors.append(f"{prefix}.color_specs contains invalid hex color: {c!r}")

    for text, count in quoted_counts.items():
        if count > 1:
            warnings.append(f'Quoted string "{text}" appears {count} times across layer descriptions (verify intentional duplicate).')

    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("Usage: python3 validate_prompt.py <prompt.json | ->", file=sys.stderr)
        return 2
    raw = sys.stdin.read() if args[0] == "-" else Path(args[0]).read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"INVALID JSON: {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_prompt(data)
    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(f"VALID Ming-Image JSON prompt ({len(data['layers'])} layers).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

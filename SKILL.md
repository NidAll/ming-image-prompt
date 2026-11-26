---
name: ming-image-prompt
description: >-
  Expands any image, graphic design, UI/UX, poster, infographic, or fine-art idea
  into Ming-Image's official Figma-style structured JSON prompt format (`canvas_settings`
  + back-to-front `layers` with string `coordinates`, `hierarchy_and_relation`, and hex
  `color_specs`). Use whenever the user asks to write, rewrite, enhance, or validate a
  prompt for Ming-Image, Ming-Image-0.1-Design, or Ming-Image-0.2-Design.
---

# Ming-Image Structured JSON Prompt Skill

Converts a user's request into one precise, high-resolution, Figma-style JSON prompt adhering strictly to the official `inclusionAI/Ming-Image` rewriter specification ([official_rewriter_system_prompt.txt](./references/official_rewriter_system_prompt.txt)).

## Output Contract

When producing a Ming-Image prompt, return **one valid JSON object** (no stray prose inside the JSON block) following every rule below:

### 1. Exact Schema
- **Top-level keys (exact 2):**
  - `canvas_settings` — exact 3 string keys: `aspect_ratio`, `ambient_lighting`, `image_style`.
  - `layers` — ordered array of visible semantic groups from **background (index 0) to topmost overlay**.
- **Per-layer keys (exact 4):**
  - `description` (string): concrete composition, typography, materials, texture, lighting, pose, and camera/brush treatment without literary filler.
  - `coordinates` (string): **must be one string**, never an object or array, in exact format:
    `"cx: 0.500, cy: 0.500, w: 1.000, h: 1.000"`
    Values are normalized to `[0, 1]`; each bounding box encloses its complete owned object and stays inside the canvas (`cx - w/2 >= 0`, `cx + w/2 <= 1`, `cy - h/2 >= 0`, `cy + h/2 <= 1`).
  - `hierarchy_and_relation` (string): strictly ownership, alignment, containment, stacking, and occlusion. **Never put quoted rendered text here.**
  - `color_specs` (array of strings): hex color codes (`#RRGGBB`) used by that layer.

### 2. Semantic Layering Rules
- One layer = one selectable visible semantic group (background, full person, coherent object, panel, card, row, or text block).
- Prefer the fewest layers that cleanly preserve the layout. Keep people and objects intact.
- **Never** create invisible parents, guides, placeholders, empty layers, duplicate summaries, or multiple owners for one element.
- For structured multi-card / UI / infographic layouts:
  - Infer the grid first; use one complete layer per card stating its row and column.
  - A compact secondary table may be one layer only if every header and cell is listed; otherwise use a visible shared frame, one header layer, and one layer per body row.
  - Enumerate sequences, schedules, spans, gaps, and vacant tracks in visual order. Do not mistake ordinary alignment for a table.

### 3. Exact-Once Rendered Text Rule
- Preserve every user-supplied rendered string **character-for-character** as one contiguous string.
- Unless multiple visible copies are explicitly requested, each rendered string must appear **exactly once** across all `description` fields and **zero times** in `hierarchy_and_relation`.
- Quote a string **only** where describing its visible rendering; refer to it elsewhere with unquoted semantic wording (e.g., "the headline block above").
- Enumerate all intended copy explicitly; invent extra copy sparingly; never hide copy behind `"other text"`, `"remaining labels"`, or `"etc."`.
- For **pure zero-text art/paintings**, do not mention pixel dimensions or negative phrases like `"no signature"` that can trigger faint corner markings; keep `aspect_ratio` concise (e.g., `"3:4"` or `"16:9"`).

### 4. Resolution Guidance (ComfyUI Multiples of 32)
When stating pixel dimensions in `aspect_ratio`, prefer exact multiples of `32` to avoid patch padding:
- `1:1`: `1024 × 1024 px` (fast) or `1536 × 1536 px` / `2048 × 2048 px` (dense micro-text)
- `3:4`: `864 × 1152 px` (~1 MP) or `1152 × 1536 px`
- `4:3`: `1152 × 864 px`
- `16:9` / wide: `1344 × 768 px` (~1 MP) or `1600 × 896 px` / `1792 × 1024 px` (dense infographics)

## Silent Self-Check & Optional Validation

Before returning the prompt, silently verify:
1. Exact top-level, `canvas_settings`, and `layers` keys.
2. String `coordinates` format and in-bounds geometry (`[0, 1]`).
3. Back-to-front Z-order with no invisible wrappers or duplicate owners.
4. Exact-once quoted text across `description` fields and zero quoted strings in `hierarchy_and_relation`.
5. Valid `#RRGGBB` hex colors in every `color_specs` array.

When writing prompts to disk or testing programmatically, validate with:

```bash
python3 scripts/validate_prompt.py path/to/prompt.json
```

See [examples/editorial_poster.json](./examples/editorial_poster.json) for a reference prompt that passes every check.

# Ming-Image Structured JSON Prompt Skill

An Agent Skill that expands any graphic design, editorial poster, technical document, UI/UX mockup, packaging, infographic, or fine-art idea into **Ming-Image's official Figma-style structured JSON prompt format** (`canvas_settings` + back-to-front `layers` with normalized string `coordinates`, `hierarchy_and_relation`, and hex `color_specs`).

Built directly from the official `inclusionAI/Ming-Image` rewriter specification for **Ming-Image**, **Ming-Image-0.1-Design**, and **Ming-Image-0.2-Design**, and bundled with a zero-dependency Python schema validator (`scripts/validate_prompt.py`).

---

## Sample Outputs

All six images below were generated in **Ming-Image-0.2-Design** directly from JSON prompts produced by `/ming-image-prompt`:

| Dense Technical Spec Sheet (`3:4`) | Dark Hardware Synth Landing UI (`16:9`) | Vintage Botanical Plate (`3:4`) |
| :---: | :---: | :---: |
| ![Helvetia Aerospace Spec Sheet](assets/samples/helvetia_aerospace_doc.jpg) | ![Polysynth Landing UI](assets/samples/polysynth_ui.jpg) | ![Nocturnal Moths Plate](assets/samples/nocturnal_moths_plate.jpg) |

| Retro Vinyl Sleeve + Obi (`1:1`) | Luxury Product Campaign (`3:4`) | Zero-Text Surreal Fine Art (`16:9`) |
| :---: | :---: | :---: |
| ![Midnight Monorail Vinyl LP](assets/samples/midnight_monorail_lp.jpg) | ![Kumo Botanicals Matcha Ad](assets/samples/kumo_botanicals_ad.jpg) | ![Porcelain Teacup Island](assets/samples/porcelain_teacup_island.jpg) |

---

## What This Skill Enforces

- **Exact Official Schema:** Exactly two top-level keys (`canvas_settings` with `aspect_ratio`, `ambient_lighting`, `image_style`; and `layers` ordered back-to-front with `description`, `coordinates`, `hierarchy_and_relation`, `color_specs`).
- **Normalized String Coordinates:** Strict `"cx: 0.500, cy: 0.500, w: 1.000, h: 1.000"` string format with in-bounds `[0, 1]` geometry checks.
- **Semantic Layering:** One layer per visible semantic group (background, card, table row, subject, text block) — no invisible wrappers, placeholders, or duplicate owners.
- **Exact-Once Rendered Text Rule:** User-supplied text is preserved character-for-character, appears **exactly once** across all `description` fields, and **zero times** inside `hierarchy_and_relation`.
- **Clean Zero-Text Fine Art:** Omits pixel dimensions and negative phrases (like `"no signature"`) on pure zero-text artworks to prevent faint corner text artifacts.
- **ComfyUI Resolution Guidance:** Prefers exact multiples of `32` (`1024×1024`, `864×1152`, `1152×1536`, `1344×768`, `1600×896`) to avoid patch padding.

---

## Installation

### Option 1: Install via `skills` CLI (recommended)

```bash
npx skills add NidAll/ming-image-prompt
```

### Option 2: Clone globally for Antigravity / Claude Code / Codex / Cursor

```bash
git clone https://github.com/NidAll/ming-image-prompt.git ~/.agents/skills/ming-image-prompt
```

If your agent reads skills from another global directory, symlink it there:

```bash
# Antigravity
mkdir -p ~/.gemini/config/skills
ln -s ~/.agents/skills/ming-image-prompt ~/.gemini/config/skills/ming-image-prompt

# Claude Code
mkdir -p ~/.claude/skills
ln -s ~/.agents/skills/ming-image-prompt ~/.claude/skills/ming-image-prompt
```

---

## Usage

Trigger the skill directly in your coding agent or chat session:

```text
/ming-image-prompt create a 3:4 Swiss typographic exhibition poster for a brutalist architecture museum
```

```text
/ming-image-prompt prepare a dense, organized aerospace telemetry specification document with KPI cards and a 5-row validation table
```

```text
/ming-image-prompt rewrite this idea as a pure zero-text oil painting: lantern-bearer crossing a misty stone bridge at dusk
```

Paste the resulting JSON directly into your Ming-Image prompt box (for example, in ComfyUI with [comfyui_ming_native](https://github.com/NidAll/comfyui_ming_native)).

---

## Prompt Schema Validator

Validate any generated JSON prompt offline using Python 3 (standard library only):

```bash
# Validate a file
python3 scripts/validate_prompt.py examples/editorial_poster.json

# Validate from stdin
cat prompt.json | python3 scripts/validate_prompt.py -
```

The validator checks:
1. Exact top-level, `canvas_settings`, and per-layer keys
2. Strict string `coordinates` syntax and `[0, 1]` bounding-box bounds
3. Zero quoted strings leaked into `hierarchy_and_relation`
4. Valid `#RGB` / `#RRGGBB` hex colors in `color_specs`
5. Duplicate quoted-string warnings across `description` fields

---

## Repository Structure

```text
ming-image-prompt/
├── SKILL.md                                       # Agent Skill instructions & output contract
├── references/
│   └── official_rewriter_system_prompt.txt        # Official inclusionAI/Ming-Image rewriter prompt
├── examples/
│   └── editorial_poster.json                      # Validated multi-layer reference prompt
├── scripts/
│   └── validate_prompt.py                         # Zero-dependency JSON schema & geometry validator
└── assets/
    └── samples/                                   # Sample renders generated from skill prompts
```

---

## Related Projects & Attribution

- **ComfyUI Node Pack:** [NidAll/comfyui_ming_native](https://github.com/NidAll/comfyui_ming_native) — Native ComfyUI speed pack for Ming-Image 0.1 & 0.2 Design (W4A8 MoE text encoder + NextDiT optimizations).
- **Upstream Model & Specification:** Prompt specification derived from [inclusionAI/Ming-Image](https://github.com/inclusionAI/Ming-Image).

## License

MIT License — see [LICENSE](LICENSE). The reference prompt in `references/official_rewriter_system_prompt.txt` originates from `inclusionAI/Ming-Image`.

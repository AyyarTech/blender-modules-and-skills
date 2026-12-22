# Blender Car Modeling

**Version:** 1.0.0
**Skill name:** `blender-car-modeling`

A practical Blender skill for building an original, editable vehicle from reference photos, multiple views, drawings, or a written brief. It guides the work from image analysis and camera calibration through body and cabin modeling, materials, UVs, PBR maps, lighting, rendering, and quality review.

The skill also covers explicitly requested vehicle mesh repair and OBJ comparison. It includes focused reference guides, reusable Blender Python scripts, and a shot manifest for rendering existing scene cameras.

## Included showcase renders

### Exterior hero

![Vehicle exterior hero render](assets/renders/Hero.png)

### Cabin

![Vehicle cabin render](assets/renders/Cabin.png)

### Interior reference

![Honda Civic Mk5 interior reference render](assets/renders/honda-civic-mk5-interior.png)

## Installation

Copy the `blender-car-modeling` folder into your Codex skills directory. The folder name is the skill name and must match the name in `SKILL.md` frontmatter.

## Contents

- `SKILL.md` — main workflow and behavior
- `references/` — modeling, photo matching, materials, tools, review, and delivery guidance
- `scripts/` — Blender Python helpers for modeling, comparison, baking, audits, and rendering
- `assets/shots.json` — example shot manifest for the studio render helper
- `assets/renders/` — two Honda Civic Mk5 showcase renders

## Requirements

Use a current Blender version for the included Python helpers. Review each helper's command-line usage and the relevant reference guide before running it. The skill does not bundle Blender or vehicle project files.

## License

No license has been specified yet. Ask the author before redistributing or adapting this skill.

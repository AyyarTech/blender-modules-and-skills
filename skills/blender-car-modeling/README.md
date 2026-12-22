# Blender Car Modeling

**Version:** 1.0.0
**Skill name:** `blender-car-modeling`

A practical Blender skill for building an original, editable vehicle from reference photos, multiple views, drawings, or a written brief. It guides the work from image analysis and camera calibration through body and cabin modeling, materials, UVs, PBR maps, lighting, rendering, and quality review.

The skill also covers explicitly requested vehicle mesh repair and OBJ comparison. It includes focused reference guides, reusable Blender Python scripts, and a shot manifest for rendering existing scene cameras.

## Included showcase renders

### Blueprint input and results

این بلوپرینت رو دادم و خروجی شد این رندرها:

![Honda Civic Mk5 blueprint](assets/renders/bluprint.jpg)

### Exterior hero

![Vehicle exterior hero render](assets/renders/Hero.png)

### Cabin

![Vehicle cabin render](assets/renders/Cabin.png)

### Interior

![3D vehicle interior render](assets/renders/honda-civic-mk5-interior.png)

## Installation

For agents that discover skills from `.agent`, copy the `blender-car-modeling` folder into your project's `.agent/skills/` directory. This layout can be used with agents such as ZCode, Qoder, Codex, Claude, and other compatible agents. Keep the folder name `blender-car-modeling`; it must match the name in the `SKILL.md` frontmatter. If your agent uses a different skill discovery path, use that agent's configured skills directory.

## Contents

- `SKILL.md` — main workflow and behavior
- `references/` — modeling, photo matching, materials, tools, review, and delivery guidance
- `scripts/` — Blender Python helpers for modeling, comparison, baking, audits, and rendering
- `assets/shots.json` — example shot manifest for the studio render helper
- `assets/renders/` — Honda Civic Mk5 blueprint and showcase renders

## Requirements

Use a current Blender version for the included Python helpers. Review each helper's command-line usage and the relevant reference guide before running it. The skill does not bundle Blender or vehicle project files.

## License

No license has been specified yet. Ask the author before redistributing or adapting this skill.

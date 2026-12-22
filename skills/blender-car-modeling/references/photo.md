# Recover proportions from photos

## Establish evidence

Inventory each picture by ID, original pixel dimensions, crop, viewing direction, possible reflection, visible trim and conflicting evidence. Inspect high-resolution crops of corners, glazing, center caps, tail lamps, cabin controls and seals. Keep an evidence table with feature, image, pixel landmark, confidence, decision and fallback. One primary image defines the variant. A donor photo of another trim can support layout hypotheses only. Distinguish shadows, seams, highlight bands and printed trim by following their behavior over multiple views.

Set meters, +X nose, +Y vehicle left, +Z up. Front axle X=0, rear X=−wheelbase, ground Z=0. Left/right are the occupants’ directions. A left-side elevation viewed from +Y has the nose on screen left. A screen mirror does not establish steering side. Cross-check text, wiper sweep and fuel filler. Keep orientation-preserving transforms for the root.

Choose a supplied or verified dimension for scale. If all dimensions are unknown, use a provisional wheelbase, e.g. one unit for ratios, record it as hypothetical, and rescale the whole construction before setting physical bevels, grain and camera clipping. Never present an assumed tire diameter as manufacturer data. Separate loaded radius from rim diameter. Check length = front overhang + wheelbase + rear overhang. Resolve rounding in writing.

## Side drawing or near-orthographic view

- Work in original image pixels, origin top left. For a resized preview map coordinates back by the actual width and height ratios and crop offsets. Each elevation on a sheet may have a different scale. Level the wheel-center axis. Detect perspective by convergence, ellipse axes and apparent wheel sizes. Reject direct elevation measurement if perspective is significant.
- For nose left, scale s = wheelbase / (rear_u − front_u), X = (front_u − u)s, Z = (ground_v − v)s. Reverse the longitudinal sign for nose right. Fit ground through contact patches. Compare the independent roof-height, length and tire-diameter estimates with available dimensions. With inconsistent drawings keep measured anchors fixed and log local discrepancies.
- At each X station trace rocker, maximum width, shoulder, glass base, rail, crown and their Z values. Infer Y from aligned top/front/rear outlines or explicit priors. End views show a projected envelope, not the width of every section. For an unknown roof width, test two taper ratios and choose the one explaining pillars and glass in other views. Keep the same rail count, order and longitudinal breakpoints at adjoining panels.
- When a top view is absent, mark plan curvature, lamp wrap and rear corner depth as uncertain. Do not copy the side outline into a constant-width extrusion. Curve the quarter panels toward both ends and compare headlamp positions in three-quarter views.

## Perspective or a single phone photo

1. Preserve original aspect, horizon and crop. Diagnose barrel distortion from lines known to be straight. Use a corrected working projection when justified and compare in the same projection. Keep the original unchanged. If a car occupies only a crop, account for the principal point or use a manual camera shift.
2. Start with a sparse rig of wheels, sill, center plane, axle planes, extremities, cowl corners and roof arch. Estimate yaw from visible front-to-side proportions and vanishing directions, pitch from the horizon, roll from verticals. When two orthogonal vanishing points v and w are reliable and the optical center c is known, f² = −(v−c)·(w−c) in square pixels. Reject a nonpositive value. Avoid using curved trim or sloping beltlines as parallel lines.
3. For weak evidence try several focal lengths, for example 28, 50 and 85 mm on a 36 mm horizontal sensor. Move camera distance to restore framing each time. Align hub centers first, then tire ellipses, ground, near/far corners, and windshield base. A single projected wheel ellipse cannot determine camera pose and full body shape by itself.
4. Use pose.py only if at least six well-spread, noncoplanar candidate landmarks exist. Their 3D positions come from your provisional rig or documented dimensions. They are hypotheses. Use consistent physical landmarks across views. Never pair an occluded far wheel with an imaginary observed pixel. With few anchors skip the solver and iterate manual camera matches. Keep the best camera and alternate plausible dimensions.
5. Freeze each camera while fitting geometry. Keep intrinsics consistent across images only when capture information supports that. Review a new oblique view and the opposite side to detect flat cheats. If possible hold back a full view or a few meaningful points from fitting. Report errors on observed landmarks separately from fitted or inferred ones. No hidden surface is certified by a single photo.


## Worked sheet example

A cropped side view begins at (60,70) in a 1536 by 1024 board. At half-size preview, its front and rear hub pixels are (94,116.5) and (370.5,116.5). In board coordinates add the crop origin after undoing the preview scale. The points become (248,303) and (801,303). A printed 2.572 m wheelbase gives 2.572/553 m per pixel. Bumper tips at u=78 and u=945 imply 4.0324 m from that same calibration, about 38 mm short of the printed 4.070 m. Keep the hub spacing, correct overhangs explicitly and note the inconsistency. Do not apply this pixel scale to the other views. If the front elevation spans 345 px for a printed 1.700 m body width, its width scale is 1.700/345 m per pixel. Use a separate camera for that elevation. These values illustrate a discrepancy on one sheet and must be replaced for each project.

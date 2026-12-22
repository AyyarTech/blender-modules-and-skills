# Review gates and failure isolation

## Shape review

Keep the original image, the best previous iteration, and a fixed camera for each comparison. Render the car alone against transparent film using a neutral opaque override when assessing the outline. Keep the studio floor, guides and reference images out of the mask. Compare at the exact original pixel frame or record the crop transform. Do not independently scale the silhouette in X and Y.

Record the visible pixel distances for wheel centers, arch extremes, roof apex, beltline, pillar feet, windshield rake, lamp corners and bumper tips. For a rough target, derive tolerance from annotation ambiguity at the reference resolution. A 3 px blurry edge cannot support a subpixel accuracy claim. Report per-view maximum and RMS plus the worst landmark. Scale residuals by projected vehicle length for cross-image comparison. Where masks are reliable, compare silhouette overlap with intersection over union and inspect local errors visually. A high global score can hide a wrong lamp or pillar.

For dimensions, measure evaluated meshes in world space with the vehicle root in reference pose. Report body-only width separately from mirrors. Distinguish overhang with plate from bumper skin. Use hub axes for track and wheelbase, tire contact for ground, and sheet metal for roof height unless another convention is specified. Measure before and after subdivision. When endpoints retract, adjust supports or extrapolate control points then measure again. Preserve locked anchors.

| Observation | Diagnose and act |
|---|---|
| Whole view shifted or rotated | Verify image orientation, crop, optical center, background fit and camera transform before editing. |
| Near end too large and far end too small | Test focal length and camera distance together. Recheck near/far wheel size ratio. |
| Side view fits but front view bulges | Revisit station widths, crown and side-glass taper. Keep the wheelbase fixed. |
| Contact points align yet panel silhouette fails | Measure the evaluated surface. Inspect shrinkage, missing sections, loaded radius and arch offsets. |
| Reflections wave along doors | Hide trim, use a long light strip, inspect edge spacing and tangent continuity, move poles off the highlight. |
| Black areas or inverted marks | Check normals, negative determinant, duplicate skins, transparency, transmission and UV orientation. |
| Driver controls disappear | Check obstruction by wheel, glass stack, clip plane, light visibility, unassigned material slots and exposure. |
| A camera change moves a part | Check parent type, world transform and constraints before and after frame changes. Restore the rigid vehicle hierarchy. |

Iterate until visible discrepancies are below the evidence-supported tolerance or limited by a documented ambiguity. Preserve unresolved failures, distinguish speculation from verified work and avoid an arbitrary promise of perfect reconstruction.

## Delivery review

- Inspect the evaluated wireframe and shaded result. Check normals, duplicated surfaces, nonmanifold edges, material IDs, UV stretching, bevel clipping and seams on both sides. Classify open sheet edges separately from accidental holes. Test motion at intermediate poses only when the assembly supports it. A static panel pivot does not establish a working hinge.
- The bundled audit measures evaluated mesh objects without hide_render, including meshes in hidden collections. Use the vehicle alone for counts, excluding floor, guides and alternatives on a review copy. It omits generated collection instances, curves and non-mesh objects. Convert duplicates if complete evaluated budgets are required. Bounds are in Blender units, tiny faces use a local area threshold of 1e-12, and opposing corners use a dot product below −0.05. It does not certify collision, watertightness, complete UVs or photorealism.
- Save a named master with live construction modifiers and a single movable root. Keep supporting paths, design tables, procedural shaders and images. Confirm the file opens with no missing resources. Verify camera-only guides stay out of beauty shots.
- For a complete car deliver both three-quarter angles, side, front, rear, top, centered cockpit, driver and seats where relevant. Include wire review and source overlays. Check final resolution for aliasing, moiré, highlight clipping and legibility. Package a per-system count, observed versus inferred feature list and known limitations with the asset.
- A camera test, chassis blockout, isolated tire test and procedural materials test are partial milestones. Never use them as evidence of a finished car. A photo match cannot demonstrate the topology of an unseen original.

## Correction example for a newly authored cage

If the front and rear hub stations are fixed, compute residual length and assign front/rear corrections from the observed overhangs. When only total length is known, splitting the residual is a provisional choice. Smoothly ramp each correction from zero at the nearest axle to full at the corresponding tip. For a width error change the affected rails, keeping wheel centers and mirror supports separate. For a roof error above belt height b, a first trial is z_new = b + (z − b)(target_peak − b)/(measured_peak − b). Inspect pillar tangents and replace any kink with a smooth transition. Re-evaluate the modified cage. Reproject seals, end caps and attached moldings after the outer shape changes. These corrections apply to independent design work with dimension evidence.

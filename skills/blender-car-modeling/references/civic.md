# Civic three-door case study

The supplied 1991-labeled drawing and metric brief refer to the fifth generation. Exact trim was unresolved. Use the brief's dimensions only for this case. The [Blender OBJ importer guide](https://docs.blender.org/manual/en/4.1/files/import_export/obj.html) explains group splitting and unavailable parent transforms.

The header names 3ds Max Wavefront OBJ Exporter v0.94b. The file contains 143 groups, 16 MTL definitions, 314986 position records, 59678 texture coordinates, 293972 normals and 305303 faces. Of these 296921 are quads, 6086 triangles and 2296 larger polygons. Nominal triangulation gives 608520 triangles. There are 137 records with repeated position indices. Blender 5.3.1 imported 305236 faces and 608310 triangles. Do not equate repeated-index count with removed faces.

Nominal triangle costs include 191280 for interior_* groups, 15936 per rim, 11706 per tire, 18100 per front wiper, 18924 for the float shell and 4540 for hood. Repeated counts and mirrored bounds support reuse as a hypothesis. The disproportionate wiper cost is worth revisiting for distant views. Names starting wheel_fl appear on four corners. Classify using actual centers. The dor group covers two doors. Split it before setting pivots.

In V1 raw (x,y,z) in apparent centimeters became (−y,−x,z) before calibration to put the steering wheel on vehicle left. This reflects the mesh. Reverse winding, retain the correct loop data and unmirror plates independently. The uncalibrated height 1340.48 mm and wheelbase 2580.58 mm conflict with targets 1288 and 2572. Anchor both axles and endpoints, preserve tire radius 288.3 mm, reduce height above the wheel region and map body and mirror width independently. Use 691 mm rear overhang with 807 mm front to close the 4070 mm total. The imported paint had full transmission. Restore opacity and verify corner normals if the render remains black.

The drawing-calibrated V1 reconstruction used 159 source-derived meshes plus nine drawing-based details. Reprojected moldings, side repeaters and filler reveal are independent geometry. That variant has 168 mesh objects and 858789 evaluated triangles. The extra sampling supports curved edges at the cost of density. It is an editable mesh reconstruction, with no recovery of the original modifier stack.


## Corrective pass for exact OBJ matching

The reference changed to the original mesh itself. Treat V1 as a negative example for this task. Its transverse reflection swapped the driver and filler sides. Independent plate mirroring disguised that error. The height constraint reduced the roof by 52.48 mm. The nine additions, resampling, wheel relocation, corner repairs and recoloring prevented source identity.

For V2, reassemble the 16 bilateral splits into their original groups. Discard added samples by the saved generation order, invert V1's per-axis maps and wheel translations, then round in source units to the recorded precision. Check the result against the independent source vertex table. All 314986 positions matched. Restore source face and corner arrays from the reference template. Use the proper rotation (−y,x,z) with centimeter conversion and −1.22596 m X offset. Measured extent is 4.07360 × 1.90466 × 1.34048 m. Keep original MTL import semantics for exact comparison.

On the first V2 check, a camera and an assembly empty shared the Cabin label. Repositioning the camera moved 59 parts vertically by 26.24 mm. Use a typed object reference. Eight groups had differing signed-zero bits with identical numeric positions, so preserve the source sign when comparing byte digests. The reopened correction matched all 143 evaluated groups, 305236 faces and 608310 triangles in Blender 5.3.1. Raw OBJ counts remain a separate result.

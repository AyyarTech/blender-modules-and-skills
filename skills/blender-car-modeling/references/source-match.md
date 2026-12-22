# Match an existing OBJ precisely

1. Preserve the previous working file. In a separate Blender process import the untouched OBJ and its sibling MTL. Record importer version, scale, forward and up axes, smoothing, grouping and any transform after import. Keep split settings identical in both runs. Preserve source files with malformed or repeated corners. The reference for the comparison is Blender's imported result.
2. Resolve identity using original group names, face boundaries, material slot order and world coordinates. Put the source name in the object's source custom property when renaming. Choose an asymmetric landmark such as the steering column, filler flap or wiper pivot. Check this and lettering from both sides. A coordinate swap can hide a reflection even when the bounds are right. Require positive determinant for any new rigid alignment.
3. For an existing reconstruction, trace per-vertex provenance first. Undo each transformation in reverse order. For known monotone station maps invert their knot pairs. Undo hub repositioning as a rigid transform of the whole module. Remove generated detail only if absent from the source. When source correspondence is lost, explicitly restore the affected data from the baseline and disclose it. Never claim independent modeling for a source transfer.
4. Preserve exported normals, UV corners, material assignments, smoothing and shared/open edges. Keep quality repairs and PBR reinterpretations separate. Bind assembly parents by direct object reference and check their type. Inspect parent inverse and evaluated world transforms after moving studio equipment.
5. Run the following in a disposable background process. The script resets the in-memory scene after snapshotting the candidate. It writes only a JSON report. Provide a new output path.

```powershell
blender -b --factory-startup Candidate.blend --python-exit-code 1 -P scripts/compare_obj.py -- original.obj result.json frame.json
```

The optional frame JSON accepts an import dictionary passed to wm.obj_import, an absolute rotation_z_deg overriding the imported orientation, and absolute translation in BU. Omit the last two to keep native import transforms. For example, the Civic case used the following frame.

```json
{"import":{"forward_axis":"NEGATIVE_Y","up_axis":"Z","global_scale":0.01,"use_split_groups":true},"rotation_z_deg":90,"translation":[-1.22596,0,0]}
```

The strict mode expects one scene mesh per imported group. It compares evaluated vertices in local and world space, transform matrices, ordered edges, polygon sizes, loop indices, smoothing, UVs, corner normals, material indices, names and basic Principled input defaults. Byte digests can distinguish signed zero and element reordering. Diagnose these separately from positional errors. A failure may indicate reordered equivalent geometry. This check does not compare shader links, texture files, animation, lighting or arbitrary custom attributes. For intentionally split assemblies use a separate reference-equivalent export or document an explicit remapping before comparison.

6. Render source and result from identical cameras with the same environment, seed, resolution, sample count and visibility masks. Include a roof-off cabin review. Check alpha silhouette and RGB errors separately. Stochastic noise does not establish a geometric mismatch. Save both panels and a report. Flag any residual difference and its scope.

## Optional adaptation for an explicitly modified source

For a mesh-assisted fit, use piecewise monotone station mapping when a global scale misses axle anchors. Inspect curvature around every slope change. For adaptive sampling, propagate splits through opposite edges of quads. Cache samples per undirected edge. A tangent-constrained midpoint between p and q is (p+q)/2 + (t0−t1)/8 where each tangent is the chord projected onto the respective tangent plane. Clamp deviation, retain linear samples at creases, and interpolate per-loop UVs independently across seams. Inspect adjacent non-quads and reject folded faces. More samples alone do not recover detail.

## Historical guidance and raw counts

For explicit mesh work only, use python scripts/obj_stats.py input.obj raw.json on one-record-per-line polygon files. Keep the nominal sum of n−2 distinct from Blender's tessellation. Review [the Civic study](civic.md) only for the historical example of matching supplied geometry. Its measured sections and mesh-dependent recovery procedure do not belong in a fresh image build.

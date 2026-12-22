# Material production in Blender 5.3 Cycles

Continue from the independently authored surfaces. Follow [cabin-pbr.md](cabin-pbr.md) for part-specific shading. Build the full material set yourself within the user's scope. Do not require texture maps from the user. Prioritize procedural graphs for surfaces without trustworthy scans. Record inferred finishes and real-world pattern size. A glossy photograph includes illumination and reflections. Do not treat it as a measured albedo, normal or depth field.

## Select geometry and scales

1. Model panel returns, arch lips, vents, handles, lamp layers, tread silhouette, stitching visible in silhouette and hardware as geometry. Preserve real gaps. Inspect highlights on a low-roughness neutral shader before adding grain.
2. Use tangent normals for directional microstructure and baked bevels. Use scalar Bump for subpixel grain. Use actual displacement only where the relief must alter a silhouette or cast shadows, e.g. close tread blocks or raised lettering. Displacing every painted panel distorts reflection lines.
3. Use meters and unit object scales for a new master. If the geometry is in centimeters with object scale .01, account for local texture coordinates and transformed distances. Confirm height with a measured test coupon under grazing light. Avoid changing the rig to fix mapping.
4. Lay out continuous UVs along the rolling direction for tires, warp/weft axes on seats, and the brushing direction on wheels. Keep lettering unmirrored. Assign a separate unique non-overlapping atlas for baking. Preserve the source UV by explicitly naming the UV Map on every source texture and tangent normal before changing active render UV. Leave repeated or mirrored islands only in the tiling UV set.
5. Size maps from projected surface coverage in the nearest delivered shot. Check with a checker texture, edge stretching, seam visibility, mirrored tangent sign and mip padding. At 2048 px start with 16 px dilation and enough gap for both islands. Discontinuous displacement along a UV seam can tear a tire. Match border heights or move the seam to the bead.

## Connect maps

| Role | Decode | Route |
|---|---|---|
| Base color and emissive artwork | sRGB for ordinary color PNG/JPEG | Principled Base Color and Emission Color. Keep exposure separate. Use a correctly transformed source for linear EXRs. |
| Roughness or gloss | Non-Color | Roughness or 1 minus gloss. Test a constant patch. |
| Packed ORM | Non-Color | R = AO, G = roughness, B = metallic. Verify the publisher layout. Other packs can differ. Keep AO for export and avoid doubling contact shadows in Cycles. |
| Metallic | Non-Color | Bare metal high, dielectric low. Use fractional values only for true mixtures or filtered boundaries. |
| Normal | Non-Color | Tangent Normal Map on the same UV as the bake. Blender uses +Y. Invert only green for a confirmed DirectX map, exactly once. |
| Height or bump | Non-Color, preferably 16-bit or float | Bump Height for shading. For real relief use Displacement Height → active Material Output Displacement. |
| Clear coat | Scalar weight, roughness and optional separate normal | Keep base flakes below the clear layer. Control orange peel independently from metal grain. |
| Opacity | Non-Color white = opaque | Use a separate grayscale mask. Extract alpha explicitly if embedded. Avoid treating opacity as glass transmission. |
| Transmission and absorption | Physical IOR, tint and thickness | Use properly oriented closed glazing for refraction. Use volume absorption only on a closed shell. Verify double reflections, tint and line of sight. |

### Executable graph helper

Run inside Blender Python after adding this skill's scripts directory to sys.path. The following paths and numbers illustrate actual inputs to replace. For a surface without a given map omit the key. The helper loads unique image IDs per role and packs them by default. It accepts ordinary single image files, sRGB color and emission art, scalar grayscale maps, RGB normal and ORM. Prepare UDIMs, custom OCIO transforms and alpha extraction separately.

```python
import vehicle_pbr as vp
m = vp.surface("Tread", {"color":(.021,.022,.024), "roughness":.57},
    {"normal":tex/"rubber_gl.png", "height":tex/"tread.exr",
     "roughness":tex/"rubber_r.png"},
    uv="TreadUV", repeat=(1,1), normal_y="GL", strength=.75,
    method="DISPLACEMENT", height_mm=5, midlevel=1)
vp.assign(tread, m, slot=0)
```

Here white is the original outer radius, black cuts inward 5 mm. Use this only for a verified height field and sufficient geometry. Choose the correct number of repeats for the entire tire. Ground contact and bounding radius must remain correct. The helper appends or replaces one existing slot. Check polygon indices explicitly, especially when adding a second material. Keep per-object overrides in mind. Recover from an invalid map by checking the actual path, channel and UV before retrying.

### Relief decision and verification

- BUMP combines an optional tangent normal with a scalar height through Bump.Normal. A normal-only material needs no Bump node. If a surface has a coarse height and a finer grain, feed the two distinct scales through displacement and normal or bump respectively. Never apply the same small-scale signal twice.
- DISPLACEMENT changes the surface in Cycles. With world mapping, offset in meters is (height − midlevel) × height_mm / 1000. For signed heights centered at 0 use midlevel 0 and a documented unit conversion. For BOTH, Blender also produces residual bump. Check the result for overemphasis. Use the explicit bump key for independent fine relief.
- On a copy of the affected patch, preview with a fixed uniform Simple subdivision if shape must remain unchanged. Use enough divisions to resolve the smallest displaced feature by several edges. Increase one level, compare the silhouette at final magnification and stop at convergence or choose local geometry. Keep expensive subdivision local. Use adaptive subdivision only if supported in the active setup and tested in final render. Material displacement alone does not generate portable collision or FBX geometry.
- Test with normal strength zero, then enabled, then compare relief on/off under a raking light. Watch for inverted stitching, cracks, doubled wrinkles, fireflies or intersecting surfaces. Compare full resolution and a reduced view. Bump and tangent normals do not change the silhouette. Dependency graph mesh bounds exclude shader-only displacement.

## Procedural fallback and use by part

Use car_parts.finish for quick physical-scale Noise → roughness and Bump. Build layered masks for the final shot. For fabric use two crossing waves and low-amplitude yarn grain with a continuous insert mask and sheen. Leather uses fine cellular relief plus gentle roughness variation. Rubber uses dark gray diffuse response, separate sidewall sheen and larger worn tread blocks. Restrict metal flake to the binder under coat. Use a distinct normal for coat where evidenced. Keep labels and instrument markings on their own UV set. For glass, paint and interior compare identical lighting at different roughness. Test values at the deliverable resolution rather than relying on the node editor.

Keep maps, author, license, source or generation recipe, units, UV set, tangent convention, scale, strength and changes in the project manifest. For an external map verify reuse rights. Avoid embedding a third-party asset in a reusable skill.

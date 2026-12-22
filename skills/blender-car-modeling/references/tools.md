# Running the helpers

Resolve paths from the skill folder. Run scripts in a dedicated project working directory. Commands below assume the skill folder is the shell working directory and refer to project paths through a variable. Use fresh output names on each pass. Execute scripts yourself. Blender includes its Python interpreter. Only the optional pinhole solver uses external Python with NumPy and OpenCV. Use manual fitting if unavailable.

## From a side elevation

Write a trace JSON beside the reference. Example values below describe a hypothetical small layout. Replace every observation, scale and row with data for the target. A production cage needs enough stations for all break lines.

```json
{"mode":"side","image":"side.png","scale_evidence":"wheelbase supplied, tracks estimated",
 "front":[240,310],"rear":[740,310],"ground":370,"wheelbase":2.5,
 "front_track":1.45,"rear_track":1.44,"tire_width":0.18,
 "marks":[["Cowl",345,205]],
 "rails":[[90,[0.58,328],[0.68,266],[0.48,258],[0,255]],
          [240,[0.79,330],[0.84,232],[0.68,214],[0,209]],
          [500,[0.79,330],[0.81,209],[0.58,128],[0,118]],
          [740,[0.8,330],[0.84,208],[0.59,141],[0,127]],
          [875,[0.6,320],[0.7,240],[0.49,209],[0,198]]]}
```

Each row starts with horizontal pixel u, then [half-width in meters, pixel v] from lower side to centerline. Last Y must be zero. Marks are optional center-plane sightlines. The four wheel envelopes are hidden from render. Replace them with actual wheels, trim real arches, cap ends and remove temporary guides from final renders. Do not render the image background as car geometry. Use `scripts/loft.py` only for an already measured metric station table, with increasing X and [Y,Z] in meters.

```powershell
$work = 'D:/your-project'
blender -b --factory-startup --python-exit-code 1 -P scripts/photo_stage.py -- "$work/trace.json" "$work/stage.blend"
```

## From a perspective photograph

Prepare pins.json with image filename and points having name, xyz in provisional vehicle coordinates, uv in original pixels and optional boolean holdout. Supply f_px only if known. Example point record is `{"name":"Hub.FL","xyz":[0,0.73,0.29],"uv":[248,310],"holdout":false}`. Use six or more noncoplanar fit points plus independent checks. The solver assumes square pixels, zero skew, a centered optical axis and no distortion. When focal length is unknown it searches 0.42–4 times the image width. Inspect boundary warnings, high residuals, unrealistic poses and ambiguous answers. Fit RMS is conditional on the provisional 3D anchors. Revise mislabeled points or fall back to manual camera matching.

```powershell
python scripts/pose.py "$work/pins.json" "$work/pose.json"
blender -b --factory-startup --python-exit-code 1 -P scripts/photo_stage.py -- "$work/pose.json" "$work/pose-stage.blend"
```

photo_stage resets its own background process. For several photos keep one construction scene. Create each camera in a separate temporary file and append only the newly calculated camera and packed reference with a unique ID, or set camera_world and lens directly in the master. Preserve image aspect for each shot. A perspective stage has pins and camera only. Continue with new curves and meshes.

## Build parts in Blender Python

Add the absolute path of this skill's scripts directory to sys.path, then import car_parts. The following illustrates a front wheel spin module. Obtain radius, width and bead from evidence. Build rim, shoulder relief, sidewall, tread and lug details after the profile is confirmed.

```python
import bpy, car_parts as cp
c = bpy.context.scene.collection
root = cp.module("Vehicle", c)
spin = cp.module("HubSpin.FL", c, root, (0, front_track/2, radius))
rubber = cp.finish("Sidewall", (.019,.020,.023), .58, grain_mm=1.1)
w = tire_width / 2
profile = [(-.82*w,bead),(-w,.85*radius),(-.86*w,.97*radius),
           (-.7*w,radius),(.7*w,radius),(.86*w,.97*radius),(w,.85*radius),(.82*w,bead)]
tire = cp.revolve("Tire.FL", profile, c, spin, rubber, segments=96)
```

- cp.patch joins same-size cross sections with quads. Pass reverse=True for inward winding. wrap=True joins the last row to the first. Keep profile endpoints distinct. Pivot coordinates are parent-local.
- cp.cast_skin takes world points, a world direction, maximum ray length and signed stand-off in meters. It samples one evaluated surface. For curved trim, transform world hits into the trim parent's local frame and use cp.trim with a round radius or cp.patch with custom sections. Branch across door gaps. Inspect sharp normal jumps.
- cp.finish accepts linear RGB, roughness and optional metal, coat, sheen, grain_mm, relief_mm and glass. It creates a new procedural graph. Unit object scale is required for physical grain dimensions. Add stitch, weave and layout masks separately.
- New helper meshes have no unwrapper or texture atlas. Build loop UVs for printed surfaces and decals. For game delivery unwrap the required meshes and bake procedural channels to a separate export copy.

## Verify the built geometry

Write checks.json with points of the same form as pins.json. Add object and either an evaluated vertex index or local point coordinates. Omitting both tests the object's origin. Example `{"name":"wheel center","object":"HubSpin.FL","uv":[248,310]}`. Set size to [original width, original height] and use the matching active camera. Inspect projected visibility. A hidden point can project onto the right pixel. Pins used to solve the camera are valid for testing camera transfer only.

```powershell
blender -b --factory-startup "$work/master.blend" --python-exit-code 1 -P scripts/reproject.py -- "$work/checks.json" "$work/residuals.json"
blender -b --factory-startup "$work/master.blend" --python-exit-code 1 -P scripts/audit.py -- "$work/mesh.json"
```

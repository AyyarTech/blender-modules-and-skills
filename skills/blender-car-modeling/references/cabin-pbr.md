# Cabin, material and lighting pass

## Build the volume before detail

1. Block the actual inside of the roof, floor, sills, wheel tubs, A/B/C pillar trim, rear shelf, transmission tunnel and door thickness. Subtract this packaging from the available exterior shell volume. Check legroom, seat travel, headliner clearance and sight lines in a side section. Keep inward-facing surfaces accessible to cabin cameras.
2. Place the driver's hip and eye reference, rail direction, front bulkhead, pedal line, wheel center and instrument center. Project a ray from the eye through the upper steering opening to the gauges. Adjust the camera within plausible seating positions before changing geometry. Establish steering side from source evidence. Keep it reversible if unknown.
3. Build a tapered cushion from successive rounded profiles across its depth. Form the seatback from stacked cross sections and add bolster loops and relief at the lower back. Keep headrest, posts, recline hardware, rails, belt guides, buckles and rear bench independent. Conform seams to the real upholstery. Avoid per-face color tests on sparse meshes. They create stair steps. Use local continuous masks or UV boundaries and piping paths.
4. Loft a dashboard from transverse sections constrained by the glass base and firewall. Add a separately curved instrument hood, recessed cluster, vent tunnels and slats, glovebox, climate controls, audio panel and textured lower fascia. Follow the actual layout. Use a dark cavity behind every vent. Place switches on support surfaces. Test silhouettes from both front seats.
5. Revolve or sweep the steering rim around its tilted column axis. Make tapered spokes, hub, horn pad and stalks. Build shifter, boot folds, console, parking brake, pedals and storage. Give the door card an inset, pull handle, storage recess, window control or crank, seal and latch. Add mirror, visors and headliner. Check rear seating and cargo coverage for the body style. When information is missing use restrained period-compatible forms and list assumptions.

## Surface recipes

Use cp.finish or build equivalent Principled graphs. Values are starting points, scene-linear color for sockets. Match the reference under neutral light before creative grading. Keep object scale applied to new surfaces. Separate the material families even when the photo color looks identical.

| Surface | Shader and detail |
|---|---|
| Solid body paint | Dielectric base, saturated tint, base roughness .23–.4, coat .8–1, coat roughness .07–.16. Use a subtle undercoat only when supported. |
| Metallic finish | Mix a flake response and tinted binder below a clear coat. Filter subpixel grain. Preserve large continuous highlight bands. Check roof and hood at grazing incidence. |
| Glass | Closed dielectric shell, IOR around 1.5, roughness .02–.09 and transmission near one for clear glass. Use restrained absorption and sufficient transmission bounces. Single-sheet previews may use a documented transparent blend. Check the cabin through every glazing layer. |
| Tires and seals | Dark gray rubber with visible response above black. Start around .5–.7 roughness. Make the tread profile in geometry when visible in silhouette. Contrast sidewall, tread and flexible weather strip. |
| Wheel and hardware | Separate coated alloy, bright trim, machined faces and brake rotor. Bare metal uses metallic one. Align brushing around the rotor. Keep valve, lug recess and shadow well readable. |
| Dashboard and hard trim | Fine grain through Bump with low amplitude. Start around .45–.62 roughness for top pad and .3–.45 for switch plastic. Keep transmission zero on opaque materials. |
| Leather wheel | Smaller grain, softened highlights, anisotropic wear from contact only where supported. Add a real seam path along the inner rim if visible. |
| Seats, carpet and liner | Mix two crossed Wave patterns, fine Noise and a restrained sheen. Use a textile-scale mapping, a coarser roughness field and separate insert mask. Increase pattern period or reduce contrast when moiré appears. Maintain density across bolsters and headrests. |
| Lamps and instrumentation | Recess reflectors, bulbs and dials behind clear covers. Check reflections with emission disabled. Add subtle illumination to markings. Avoid a glowing flat rectangle. |

For a local mask on a paired seat mesh, derive distance to the nearest seat center in local coordinates. Normalize by insert half-width, soften with a ColorRamp and add a narrow contrasting edge. On curved bolsters use an unwrapped textile island or a path following the seam. Place graphical instruments and switch legends on dedicated UV layers. If the photo does not establish values, avoid presenting a made-up odometer, speed, trim designation or station as observed fact. Keep proposed graphics switchable, preserve the unmarked version and describe them in delivery notes.

Create procedural materials first. If more realism benefits from downloaded PBR maps and their use is authorized, verify license and source, store the attribution, inspect the maps and use a consistent physical repeat length. Use sRGB for color and Non-Color for numerical maps. Check roughness versus gloss and Normal Map convention. Connect height through Bump. Pack images and reopen offline. Test missing-image nodes and confirm material indices on actual faces.

## Make the cabin readable

- Use an exterior rig with a curved backdrop, a large side/top key, long narrow reflection strip and softer fill. Keep tires grounded. Verify the roof highlight and tire sidewall in the same exposure. Avoid a bright rectangle obscuring quarter glass.
- Set separate inside cameras for a centered view between seats, a driver view through the wheel, and a reverse seat view. Establish lens from reference. For illustration try 18–24 mm for the wide interior and 28–40 mm for the driver on a 36 mm horizontal sensor. Move the camera before widening excessively. Check near clipping, the gauge line and whether the seatback cuts the frame.
- Light the cabin through openings, then add soft, low-power fill above the console and at foot level for review. Keep it out of exterior renders. Preserve shadows under controls and between cushion and backrest. Compare a neutral clay render to the PBR result if surfaces vanish.
- Save camera markers and keyframe light visibility or use separate scenes. Verify each active camera, lens, aspect and light state after reopening. Bind the vehicle to an Empty. Do not select a parent via a camera's display name.

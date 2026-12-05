# THE SILENT ARM

**Chart the dark. Relight the colonies.**

[![make.fun · best-space-exploration-game-20261204-1200](https://make.fun/badge/best-space-exploration-game-20261204-1200.svg)](https://make.fun/bounty/best-space-exploration-game-20261204-1200)
[![rank](https://make.fun/badge/best-space-exploration-game-20261204-1200/unaykuhy/the-silent-arm-entry/rank.svg)](https://make.fun/bounty/best-space-exploration-game-20261204-1200)
[![reward](https://make.fun/badge/best-space-exploration-game-20261204-1200/unaykuhy/the-silent-arm-entry/reward.svg)](https://make.fun/bounty/best-space-exploration-game-20261204-1200)

[Enter THE SILENT ARM in the make.fun space exploration bounty](https://make.fun/bounty/best-space-exploration-game-20261204-1200).

Forty years after the Silence severed every long-range signal between the ten human colonies of the Lantern Arm, KIAN takes his patched skiff, Wren, into the dark. He is a 29-year-old male Wayfinder and former cartographer who lost his family when the Silence fell. Quiet, stubborn, and warm in his private logs, he charts a route between people who have forgotten how to hear one another.

## Play the Tier 1 build

An offline 3D chase-camera exploration game with three playable colony orbits: Kilnmoon, Lowlight Deep, and Dawnline. Deliver the coolant, scan native signals, align the two photon relays, and choose what the first constellation becomes. Wren, Squall, Anvil, and Argus retain their locked fleet ratings. The ten-colony atlas, all twenty inhabitants, the remaining fleet, and three rovers are accessible through the onboard archives and hangar.

From any working directory, run Node 22 with the absolute path to `serve.ts`, then open `http://127.0.0.1:4173`. The game makes no external requests and uses an original WebGL renderer with no third-party libraries. A WebGL-capable browser is required.

```sh
node /absolute/path/to/the-silent-arm/serve.ts
```

W/S thrust and brake; A/D yaw; arrow keys pitch or yaw; Space/Ctrl translate vertically; Shift boosts. R scans, C couples an airlock approach, E docks, X salvages nearby orbital canisters, and F uses the current ship's ability. M opens the atlas, H the hangar, J the discovery codex, and Escape pauses. Dock to service resources, exchange ore, certify ships, or deploy the selected rover. The flight recorder saves locally; Continue restores it.

Build the static package with `MAKEFUN_OUTPUT_DIR=/absolute/output/path node /absolute/path/to/the-silent-arm/main.ts`. The packager resolves source paths from its own location, uses only Node standard libraries, validates delivery caps, and writes the game, four actual gameplay captures, and canonical dossier outside this checkout.

`tools/playtest.py` drives a fresh 1280×720 Chromium session through the complete three-colony route using ordinary clicks and keys. Set `SILENT_ARM_CHROME` and optionally `SILENT_ARM_URL` for a different local browser or server. It checks mission rewards, both relay solutions and rejection, all four ships, all three rovers, the ending, pause, ship and rover save/resume, browser/WebGL errors, and external requests. Flight captures show all six resources, mission, dialogue, log, local radar, galaxy minimap, spacecraft, and a colony orbit together. `tools/capture_panels.py` captures the actual 02 / ATLAS and 04 / HANGAR tabs using ordinary input, without injected scene state: ten colonies with routes and spacecraft position; four certified ships with locked ratings and all three rover designs. Both panels fit a 1280×720 frame without scrolling.

## Blender art production

All visual assets are authored in this repository with Blender 4.5.0 Python scripts. The visual direction is **Cartographer's Night**: ink-blue space, lantern-gold instruments, parchment logs, detailed spacecraft, luminous worlds, and readable silhouettes. The game uses a 3D chase camera, keyboard and mouse, static offline browser delivery, and synthesized Web Audio engines, scan tones, and relay chords.

### Source and render inventory

- `blender/atelier.py`: reusable geometry, procedural materials, lighting, cameras, and render setup.
- `blender/fleet.py`: ten distinct spacecraft, with chase and three-quarter hero render cameras.
- `blender/worlds.py`: ten colony planets, ten inhabited surface sites, and their native life.
- `blender/people.py`: Kian's portrait and cockpit silhouette, and ten colony representatives.
- `blender/space.py`: nebula starfield, Lantern Arm cartography, and three rover designs.
- `blender/*.blend`: editable Blender scenes saved by each production script.
- `game/assets/ships/`: transparent spacecraft PNGs for both camera angles.
- `game/assets/worlds/`: planets and surface sites; native creatures appear in their own worlds.
- `game/assets/portraits/`: Kian and the ten colony peoples.
- `game/assets/space/`: background and galaxy-map PNGs.
- `game/assets/rovers/`: Strider, Skimmer, and Burrower PNGs.

Only files actually rendered are deliverables. The session report records completion and any remaining assets. PNGs are source art for session two; they are not eligible gameplay screenshots by themselves.

### Fleet: SPD / HUL / CRG / FUE / SCN

| Ship | Stats | Design and ability |
| --- | --- | --- |
| Wren | 5 / 4 / 4 / 5 / 4 | Patched skiff; one free repair per trip |
| Anvil | 3 / 9 / 10 / 5 / 2 | Steel box freighter; asteroid collisions become ore |
| Shade | 7 / 2 / 2 / 6 / 6 | Black droplet; cloak for 12 seconds |
| Argus | 3 / 5 / 4 / 5 / 10 | Long lens barrel; Deep Scan |
| Dromedary | 3 / 6 / 7 / 10 / 4 | Humped tanker; carries two rovers |
| Layar | 2–9 / 3 / 5 / infinite / 6 | Solar wings and outrigger; consumes no fuel |
| Tessera | 6 / 5 / 5 / 6 / 7 | Modular tessellation; three drones |
| Sawtooth | 5 / 10 / 4 / 3 / 3 | Serrated salvager; asteroid cutter |
| Mothlight | 6 / 4 / 3 / 6 / 6 | Curved leaf wings; self repair |
| Squall | 10 / 3 / 4 / 4 / 3 | Swept wings; dash for 15 seconds |

Lattice Bazaar sells the finest modules but has no signature ship. There is no Patchwork ship. Rovers are Strider (legs and climbing), Skimmer (hover), and Burrower (drill).

### Ten colonies and ten native peoples

| Colony | Human or settler culture | Palette | Native people |
| --- | --- | --- | --- |
| Kilnmoon | Smith guilds; Anvil | Furnace orange | Emberborn, lava beings |
| Lowlight Deep | Whispering cave dwellers; Shade | Cyan | Glowmind, collective luminous algae |
| Dawnline | Watcher astronomers; Argus | White and gold | Sunmoths, light beings |
| Dustmere | Caravans and archaeologists; Dromedary | Saffron | Sand Singers, sand spirits |
| Kelana Deep | Star-song wayfinders; Pacific and Southeast Asian navigation traditions; Layar | Turquoise and coral | Deep Singers, immense ocean beings |
| Orrery Concord | Courteous mechanical Tenders; Tessera | Silver and lime | Old Machines, First Choir machine spirits |
| Rustwake | Boisterous salvagers and former miners; Sawtooth | Rust and teal | Scrapborn, debris robots |
| Verdance | Gardener-scientists; Mothlight | Emerald | Treefolk, walking trees |
| Stormcrown | Sky-sailors; Squall | Violet and brass | Cloud Riders, storm beings |
| Lattice Bazaar | Brokers, craftspeople, and smugglers | Magenta and cyan | Drift Ghosts, shadows of the station builders |

### Locked game design for session two

The Ring of Need contains ten crises with distinct interactions: Kilnmoon's timed furnace emergency; Lowlight's darkness and stealth; Dawnline's cracked mirrors; Dustmere's failed wells; Kelana's three guide-star navigation puzzle; the choice to awaken Orrery's Core Tender; combat against Rustwake's Scrap Choir; Verdance's blight; Stormcrown's sinking districts; and Lattice's fractured hull.

Six contract types: Deliver, Survey, Rescue, Salvage, Escort, and Relic Hunt. Three acts lead to three endings: **Relight the Choir**, **Keep the Lanterns**, or **Let the Silence Rest**.

The title screen and log feature Kian's ink-blue flight suit, lantern-gold piping, star-map visor, and cheek scar. During flight only his cockpit silhouette and helmet light are visible. The hero gameplay frame must show the player ship or rover, planets or sites, resource numbers, and discovery log together. All game text is English.

Delivery caps are enforced by `main.ts`: three or four actual gameplay screenshots, each at most 256 KiB; `game/` within 993 entries and 48 MiB; and `index.html` within 1 MiB. The original starter kit was inspected without modification or copying. The authored dossier formatter was checked byte-for-byte against its reference builder. The initialized freshness record and license are preserved.

### Session three visual verification

Each replacement below was opened and inspected individually after rendering. All are **OK** for smooth surfaces, readable forward-facing labels, and a space-colony context. Portraits were compared with the other colony representatives and the ten native silhouettes. Existing Session 2 planets, native life, fleet renders, and space art were retained.

| Portrait in `game/assets/portraits/` | Verified distinguishing features | Site in `game/assets/worlds/` | Verified architecture |
| --- | --- | --- | --- |
| `kian.png` | Adult pilot, ink/gold pressure suit, cheek scar, star-map helmet | — | — |
| `kilnmoon.png` | Broad smith, heat radiator cuirass, welding optic | `kilnmoon-site.png` | Cylindrical vacuum foundry and induction array |
| `lowlight.png` | Slender cave sensor operator, oxygen loop, photon probe | `lowlight-site.png` | Eroded ice vault and sealed capsule laboratories |
| `dawnline.png` | White ceramic mantle, chest spectrometer, telemetry rods | `dawnline-site.png` | Heliostat circles and observatory dome |
| `dustmere.png` | Survey cartridges, isotope counter, breathing loop | `dustmere-site.png` | Sealed expedition crawlers and excavation instruments |
| `kelana.png` | Heavy pressure collar, paired hydrophones, star-song insignia | `kelana-site.png` | Crescent pressure habitats over an alien ocean |
| `orrery.png` | Ceramic mechanical Tender, optical face, segmented breastplate | `orrery-site.png` | Radial memory archive and suspended data core |
| `rustwake.png` | Asymmetric salvage armor, reinforced shoulder, ocular filter | `rustwake-site.png` | Orbital shipbreaking ribs and salvage gantry |
| `verdance.png` | Sterile chest plate, alien culture ampoules, filtration line | `verdance-site.png` | Orbital quarantine reactors inside containment meridians |
| `stormcrown.png` | Thruster pack, crossing arrest harness, altitude instrument | `stormcrown-site.png` | Independent aerostats over a gas-giant limb |
| `lattice.png` | Signal mantle, optical conduits, wrist console | `lattice-site.png` | Broken torus exchange, suspended pods, maglev links |

The final portrait entry point is `blender/session3_people.py`; the final site entry point is `blender/session3_sites.py`. Both overwrite the original PNG paths and save editable Blender scenes. `blender/export_flight.py` evaluates the original fleet/rover scenes and exports smooth real-time geometry to binary compressed mesh assets. No generated text manifests or render logs are committed.

Tier 1 ends after the three relays. The remaining seven colony crises and six fleet abilities are future playable content; their art and lore are already available. At the end of Session 3 the three rover designs shared one magnetic-deck drive model, and the VM's software renderer measured about 5–7 frames per second. Session 4 replaces those drives and measures the renderer again below. Hardware acceleration still requires a machine with a GPU device.

### Reproduce the artwork

Session two corrections are authored in `blender/revision.py`, `revise_worlds.py`,
`revise_people.py`, `revise_life.py`, `revise_sites.py`, `revise_fleet.py`, and
`revise_space.py`. These scripts supersede the corresponding session one render
entry points. Run them with Blender's background mode using the command below,
substituting the desired script. `revise_people.py -- cockpit` renders the seated
pilot. Each revised PNG retains its existing asset path and has an editable
`.blend` scene. Planet sizes use a common camera scale; geography and orbital
systems are authored separately for each world. Faces have independent anatomy,
ages, hair designs, and complete arms and hands. Native life and colony terrain
use smooth sculpted surfaces. No external models or textures are used.

Run a script from the repository root with Blender's background mode, for example:

```sh
/home/hatch/workspace/tools/blender/blender-4.5.0-linux-x64/blender -b -t 4 --python blender/fleet.py
```

Scripts accept optional names after `--` to render selected subjects. All materials, geometry, poses, and scene data are authored inline. No downloaded models, images, fonts, libraries, or external textures are required.

### Session four navigation and flight review

Atlas and Hangar are actual in-game tab captures, with all ten colony labels, routes, spacecraft position, four Tier 1 ships and three rovers. Flight captures retain Kilnmoon and Lowlight while showing nonzero velocity and ion exhaust. The heading-up radar tracks eighteen orbital contacts. Fleet export now retains identification lettering, evaluated corner normals and more surface geometry from the hero scenes; locked ship ratings are unchanged. The initial SwiftShader baseline on this VM measured 4.25 FPS at 960×540 render resolution. Full mission play reached all three relays and four spacecraft; final rover validation is repeated after the performance work.

`blender/session4_kian.py` builds Kian from the existing individual face and pressure garment, adding a fitted pelvis, articulated thighs, shins, knee bellows, ankle seals, magnetic boots and traction soles. Both standing and seated cockpit renders show the complete figure from helmet to boot, with directional blue starlight, warm instrument bounce, cheek scar and forward-facing KIAN lettering. Both final PNGs were opened individually and verified.

`blender/session4_starlight.py` relights the ten planet and ten colony-site scenes with a hard blue stellar key, a faint warm rim, deep shadows and a dark environment. The PNGs for Kilnmoon, Lowlight, Dawnline, Dustmere, Kelana, Orrery, Rustwake, Verdance, Stormcrown and Lattice were each opened after rendering; their individual geography, ring geometry, colony architecture and forward-facing labels were retained. `blender/session4_starfield.py` adds a visible three-arm distant spiral and dense stars of varied magnitude to the authored nebula background. Its final PNG was opened and checked separately.

Session 4 batches static orbital architecture and debris, indexes repeated vertices, separates inexpensive solid shading from metallic spacecraft shading, avoids rendering behind open panels, and adapts software render resolution. A fresh 1280×720 Chromium flight deck measured 13 FPS (median 83.3 ms; 95th percentile 100 ms) at an adaptive 640×360 WebGL buffer; the HUD stays at full viewport resolution. The earlier Session 4 baseline was 4.25 FPS at 960×540, so these measurements use different buffer sizes. Chromium reports ANGLE Vulkan SwiftShader; the VM exposes no `/dev/dri` or NVIDIA device, so hardware performance is unverified.

`blender/export_rover_rigs.py` exports six Strider leg joints, Skimmer hover geometry, and ten Burrower road wheels plus the drill spindle. Their live controls now differ: Strider follows a raised magnetic survey collar with a tripod gait; Skimmer banks, retains lateral momentum and trims altitude; Burrower turns slowly on differential tracks and seals a regolith core after four seconds of drilling. `tools/rover_performance.py` validates their movement with ordinary input and reads the game’s own saved recorder: 27, 58 and 19 m/s respectively, nonzero turn/gait phases, Skimmer altitude/drift, and a real +1 ore core sample. Its three vehicle captures and drill capture were opened separately. The full `tools/playtest.py` run passed all Tier 1 missions, wrong/right puzzle solutions, ending, four ships, three rovers, pause and ship/rover save/resume, with no external requests or browser/WebGL errors. Resume now changes the live state only after its ship and rover meshes finish loading. Locked spacecraft ratings remain unchanged.

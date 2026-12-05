# THE SILENT ARM

**Chart the dark. Relight the colonies.**

Forty years after the Silence severed every long-range signal between the ten human colonies of the Lantern Arm, KIAN takes his patched skiff, Wren, into the dark. He is a 29-year-old male Wayfinder and former cartographer who lost his family when the Silence fell. Quiet, stubborn, and warm in his private logs, he charts a route between people who have forgotten how to hear one another.

## Session one: Blender art production

All visual assets are authored in this repository with Blender 4.5.0 Python scripts. The visual direction is **Cartographer's Night**: ink-blue space, lantern-gold instruments, parchment logs, detailed spacecraft, luminous worlds, and readable silhouettes. This session produces art, not game code or submission screenshots. The eventual game uses a 3D chase camera, keyboard and mouse, and static offline browser delivery. Audio will be synthesized with Web Audio in session two.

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

Session two must use the supplied, unchanged starter-kit `vendor/makefun-game.ts`, author root `main.ts` for Node 22 standard-library-only packaging, and build an offline static game. It must capture three or four actual gameplay screenshots, each at most 256 KiB, long side at most 1280 pixels and short side at least 480 pixels. Keep `game/` within 993 files and 48 MiB, and `index.html` within 1 MiB. Aim for more than 90% authored reproducible source. Never alter the initialized freshness record or license.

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

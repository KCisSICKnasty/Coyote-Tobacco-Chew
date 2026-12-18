<!-- Workspace copy. Canonical: F:\Claude\Resource Library\ASSET-SOURCES-200.md -->
<!-- Do not edit here; edit the canonical file and re-copy. -->

# Standard External Asset-Sourcing Catalog (200 repositories)

Canonical copy: `F:\Claude\Resource Library\ASSET-SOURCES-200.md`
Machine-readable: `F:\Claude\Resource Library\asset-sources-200.json`
Supersedes: `ASSET-SOURCES-100.md` (rows 1-100 are unchanged, 101-200 appended)
Applies to: Radhorses, Bad Blood, Harm City, Coyote Tobacco Chew, Ambitious, and any other FO4 project.

## 0. How to use this document
This is a **lead list, not a license grant**. The `License` column records what the source
advertises, not a verified grant for your specific file. Before any asset enters a shipped build:
1. Confirm the exact asset's license tag on its own page (not the site's homepage).
2. Record it in that project's `LICENSE_LEDGER.csv` (one row per file/asset, with URL, author,
   license, SHA-256 of the converted output, and the mod it went into).
3. Anything not `CC0` / `CC-BY` / `MIT` / `Public domain` / `Royalty-free` in writing is
   **unresolved** and must not ship.
4. `blocked` rows (BBC RemArc, Tabletop Audio, Daz Genesis EULA) are non-commercial or
   EULA-restricted - reference material only.
5. Licensed-as-a-tool entries (Rigify, MakeHuman, MPFB2, GIMP, Krita, Mutagen, Spriggit) do not
   license their *outputs* away; outputs are yours as stated, the binaries are not redistributable.

## 1. Mandatory pipeline (A3: retrieve -> reason -> propose -> gate -> act)
1. **Retrieve**: check `F:\Claude\Sources\` and `F:\Claude\Resource Library\` first.
2. **Reason**: is the asset actually needed, and would a `RobCo Patcher` / `SPID` / `KID` / `BOS`
   ini route do it cheaper than new geometry?
3. **Propose**: name the source row, the license, the conversion path and the runtime cost.
4. **Gate**: license check + geometry/format check + dependency check (no new master without the
   AGENTS.md approval rule, except the named preapproved frameworks).
5. **Act**: download, convert headless, hash, ledger, pack.

## 2. Headless conversion commands (this machine)
Resolve every tool through `py -3 D:\Claude\resolve_tools.py --tool <key>`.

- **Mesh**: `blender.exe --background --python <script>` with PyNifly
  (`F:\Claude\io_scene_nifly\`), then `nif_bounds.py`, then `Elric.exe`. One collision object per
  mesh, BSXFlags set, no >64k vertex streams.
- **Texture**: `cc0_to_fo4_dds.py` (wraps texconv): albedo `BC7_UNORM`, `_n.dds`/`_s.dds`
  `BC5_UNORM`, power-of-two only, full mips.
- **Audio**: `ffmpeg.exe -ar 48000 -ac 1 -af "highpass=f=80,loudnorm=I=-16:TP=-3:LRA=7"` -> 16-bit
  PCM mono WAV -> `xWMAEncode.exe` (.xwm), `FaceFXWrapper.exe` (.lip), `.fuz` = LIP+XWM.
  Audio BA2 uncompressed: `Archive2.exe -f=General -compression=None`.
- **Packing**: BA2 version 8 (AE); `7z a -tzip -mx=9 -mm=Deflate -mfb=258 -mpass=15`, `-mx=0` for
  BA2/DDS.

## 3. SHA-256 discipline
Every converted output gets `Get-FileHash -Algorithm SHA256` recorded in `LICENSE_LEDGER.csv` and,
for project assets, in `F:\Claude\Resource Library` via `build_index.py`. No hash, no ship.

## 4. Verification status key
- `claimed` - the site states the license; not yet checked against the individual file.
- `per-asset` - the site mixes licenses; each file must be checked.
- `unverified` - plausible but not confirmed; do not ship until checked.
- `review` - known redistribution/evaluation limits.
- `blocked` - non-commercial or EULA-restricted; reference only.

## 5. The 200 repositories


### A. 3D models, architecture, props & scanned assets

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 1 | [Poly Haven (3D Models)](https://polyhaven.com/models) | CC0 | claimed | Photogrammetry props, furniture, tools, rocks, industrial clutter, PBR maps. Pull FBX/GLTF or blend; convert to NIF in Blender + PyNifly. |
| 2 | [AmbientCG (3D Assets & Scans)](https://ambientcg.com) | CC0 | claimed | Terrain chunks, debris piles, modular surfaces. OBJ/GLTF. |
| 3 | [Smithsonian 3D Digitization](https://3d.si.edu) | CC0 | claimed | Museum scans: artifacts, fossils, skulls, weapons, instruments. Large meshes - decimate before NIF. |
| 4 | [Sketchfab (downloadable CC0 / CC-BY filter)](https://sketchfab.com/3d-models) | Per-asset CC0/CC-BY | per-asset | Filter Downloadable + CC0 or CC-BY. Record author + exact license per model; many uploads are mislabeled. |
| 5 | [Quaternius](https://quaternius.com) | CC0 | claimed | Low/mid-poly modular packs: vehicles, animals, weapons, survival gear, buildings. Good for blockouts and LOD. |
| 6 | [Kenney](https://kenney.nl/assets) | CC0 | claimed | Modular kits, sci-fi/retro-futuristic props, pipes, UI icons. Clean UVs, tiny polycounts. |
| 7 | [ShareTextures](https://sharetextures.com) | CC0 | claimed | Architectural elements + 3D models with clean UVs. |
| 8 | [BlenderKit (free tier)](https://www.blenderkit.com) | Free tier: CC0 / royalty-free | per-asset | Free tier assets mix CC0 and royalty-free; check the asset badge before use. |
| 9 | [NASA 3D Resources](https://nasa3d.arc.nasa.gov) | Public domain | claimed | Spacecraft, rovers, dishes, aerospace hardware. US Gov work - safe for Creations. |
| 10 | [NIH 3D Print Exchange](https://3d.nih.gov) | Public domain | claimed | Anatomical models, skeletons, skulls, lab equipment. Print-oriented meshes: retopo required. |
| 11 | [Thingiverse (CC0 / public domain filter)](https://www.thingiverse.com) | Per-asset | per-asset | Hardware parts, gears, brackets, housings. Filter strictly to CC0/PD - default Thingiverse license is NOT reusable. |
| 12 | [Free3D (free / CC0 section)](https://free3d.com) | Per-asset | per-asset | Vehicles, crates, barrels, fencing, street furniture. Licenses vary wildly; log each. |
| 13 | [TurboSquid (free royalty-free filter)](https://www.turbosquid.com/Search/3D-Models/free) | Per-asset royalty-free | per-asset | Base meshes for vehicles, weapons, machinery, trim. Royalty-free = use in a product, not redistribute the mesh. |
| 14 | [CGTrader (free royalty-free filter)](https://www.cgtrader.com/free-3d-models) | Per-asset royalty-free | per-asset | Low-poly game-ready props, attachments, ruins. |
| 15 | [Clara.io public library](https://clara.io/library) | CC0 / CC-BY | per-asset | Base meshes for mechanical parts, bottles, cans, clutter. |
| 16 | [ArchDaily / BIMobject free manufacturer models](https://www.bimobject.com) | Manufacturer terms | per-asset | HVAC, panels, doors, windows, fixtures. CAD-derived; heavy cleanup + decimate. Never assume redistribution rights. |
| 17 | [OpenGameArt 3D models](https://opengameart.org/art-search-advanced?field_art_type_tid%5B%5D=10) | CC0 / CC-BY / GPL | per-asset | Retro weapons, crates, chems, ruin kits. GPL assets are a licensing trap for a closed mod - prefer CC0. |
| 18 | [Archive3D](https://archive3d.net) | Free, per-asset | per-asset | Ornaments, furniture, lamps, trim. Often no explicit license text - treat as unresolved. |
| 19 | [Trimble 3D Warehouse (free models)](https://3dwarehouse.sketchup.com) | Trimble terms | per-asset | Architectural facades, rowhomes, bridges, silos. Terms restrict redistribution of the model itself; use as reference/blockout. |
| 20 | [3DAssets.one](https://3dassets.one) | Aggregator | n/a | Meta-search over Poly Haven / AmbientCG / ShareTextures. Follow the source's own license. |

### B. Character, creature & quadruped rigs, skeletons & animations

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 21 | [Mixamo](https://www.mixamo.com) | Royalty-free (Adobe account) | claimed | Humanoid auto-rig + locomotion/combat/idle/death clips. Retarget to skeleton.nif; bake at 30fps, convert HKX via D:/Fallout 4 BWIS. |
| 22 | [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu) | Free for research/any use | claimed | 2,600+ BVH actions: walk, limp, brawl, carry, mount. Retarget in Blender. |
| 23 | [SFU Motion Capture Database](https://mocap.cs.sfu.ca) | Free (academic terms) | per-asset | Parkour, martial arts, quadruped motion, uneven terrain. |
| 24 | [ACCAD Open Motion Data (Ohio State)](https://accad.osu.edu/research/motion-lab/mocap-system-and-data) | Free (academic terms) | per-asset | Facial + full-body performance capture. Verify commercial-use wording. |
| 25 | [Rigify (Blender built-in)](https://docs.blender.org/manual/en/latest/addons/rigging/rigify) | GPL (tool) / output yours | claimed | Quadruped (horse/wolf/cat), human, bird, spine/tail meta-rigs. Tool is GPL; the rigs you build are yours. |
| 26 | [Blender Studio free rigs (Rain, Snow, Cloud, Ellie)](https://studio.blender.org/characters) | CC-BY | claimed | Production character rigs for weight-painting and deformation tests. Attribution required. |
| 27 | [True-Bones / free quadruped BVH packs](https://truebones.gumroad.com) | Royalty-free (per pack) | unverified | Horse/canine walk-trot-gallop-rear-kick cycles. Confirm the individual pack license before shipping. |
| 28 | [ActorCore free motions (Reallusion)](https://actorcore.reallusion.com) | Free packs, per-asset | per-asset | Military tactical, ghoul shambles, conversational idles. Requires account; check redistribution wording. |
| 29 | [Microsoft Rocketbox avatar library](https://github.com/microsoft/Microsoft-Rocketbox) | MIT | claimed | Rigged humanoids: civilians, medical, military, workers. Clean license, good base bodies. |
| 30 | [MakeHuman](http://www.makehumancommunity.org) | CC0 output (AGPL tool) | claimed | Parametric human base mesh + skeleton. Output CC0; the app is AGPL. |
| 31 | [MPFB2 (MakeHuman plugin for Blender)](https://static.makehumancommunity.org/mpfb.html) | CC0 output (AGPL tool) | claimed | Blender-native human/mutant base + rig, skin/teeth/eyes/clothing proxies. Best current human base for custom NPC archetypes. |
| 32 | [MB-Lab](https://github.com/animate1978/MB-Lab) | CC0 output (AGPL tool) | per-asset | Parametric humanoid with blendshapes and muscle rigs. Unmaintained; output license has been debated - verify before Creations use. |
| 33 | [Blender open movie rigs (Sintel, Spring, Charge)](https://studio.blender.org/films) | CC-BY | claimed | Creatures, weapons, props. Attribution required. |
| 34 | [Picaut / GameDev.tv free quadruped base rigs](https://www.youtube.com/@PierrickPicaut) | Tutorial assets, per-pack | unverified | Armature templates for weight-transfer practice. Not a licensed asset library - do not ship without a stated grant. |
| 35 | [Nexus FO4 Modder's Resource rigs & animation kits](https://www.nexusmods.com/fallout4/search/?gsearch=modder%27s+resource) | Per-mod permissions | unverified | Skeleton/animation templates built for FO4 Havok. Every mod needs its own permission check (see D:/Claude/Links..., section 12/20-24). |

### C. PBR textures, materials, decals & HDRIs

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 36 | [Poly Haven textures & HDRIs](https://polyhaven.com/textures) | CC0 | claimed | Up to 8K/16K PBR sets + HDRIs for _e.dds cubemaps. Convert via texconv -m 0. |
| 37 | [AmbientCG materials](https://ambientcg.com) | CC0 | claimed | 2,000+ seamless PBR: rust, concrete, asphalt, brick, leather, bone, gore, fabric. BC7 albedo / BC5 normal. |
| 38 | [TextureCan](https://texturecan.com) | CC0 | claimed | Weathered industrial, post-apoc concrete, peeling paint, rusted metal. |
| 39 | [3DTextures.me](https://3dtextures.me) | CC0 | claimed | Wood planks, cobblestone, ruined walls with height/normal/roughness. |
| 40 | [CGBookcase](https://cgbookcase.com) | CC0 | claimed | High-res PBR with clean albedo + normal. |
| 41 | [LotPixel free tier](https://lotpixel.com) | Free tier, per-asset | per-asset | Photoreal surface scans, decals, terrain. |
| 42 | [Textures.com free daily credits](https://www.textures.com) | Free credits, restricted | review | Decals, grime, bullet holes, graffiti, signage. Their terms restrict redistributing textures as textures - do NOT ship raw source maps; bake or heavily derive, and read the current EULA. |
| 43 | [Public Domain Review / LoC digital archives](https://publicdomainreview.org) | Public domain | claimed | 1940s-50s posters, newspapers, ads, industrial labels. Great for signage decals. |
| 44 | [Wikimedia Commons vintage ads & maps](https://commons.wikimedia.org) | CC0 / PD | per-asset | Historical Baltimore/Maryland maps, labels, propaganda posters. Verify each file's tag - Commons hosts non-free content too. |
| 45 | [OpenFootage](https://www.openfootage.net) | Free, per-asset | per-asset | HDRIs, fire/smoke/explosion sprite sheets, seamless textures. |
| 46 | [WithPoly free CC0 library](https://withpoly.com/browse/textures) | CC0 | claimed | Procedural seamless: cracked earth, irradiated slag, rusted steel. |
| 47 | [Quixel Megascans (Fab free starter packs)](https://www.fab.com) | Free tier, per-asset | per-asset | Photoreal surface scans, decals, foliage atlases. Fab free-tier terms apply; keep the receipt. |
| 48 | [Substance 3D Community Assets](https://substance3d.adobe.com/community-assets) | CC0 / CC-BY per asset | per-asset | .sbsar rust/dirt/edge-wear/fabric generators. Needs Substance Player (free) - not a headless path; bake to maps first. |
| 49 | [Krita free brush & texture bundles](https://krita.org/en/resources) | CC0 brushes | claimed | Grunge/rust/splatter/stencil brushes for hand-painted _d.dds and _s.dds. |
| 50 | [GIMP / MyPaint texture & pattern packs](https://www.gimp.org) | GPL tool / CC0 assets | per-asset | Seamless noise, wear, metal grain overlays. |
| 51 | [NASA Visible Earth](https://visibleearth.nasa.gov) | Public domain | claimed | Satellite land-cover + DEM imagery for worldspace terrain. |
| 52 | [USGS National Map / EarthExplorer](https://earthexplorer.usgs.gov) | Public domain | claimed | 1m LiDAR elevation tiles - the right source for a real Baltimore/Harm City heightmap. |
| 53 | [Terrain.party / Tangram Heightmapper](https://tangrams.github.io/heightmapper) | Free | claimed | Quick global heightmap exports. Good for blockouts, not final texel density. |
| 54 | [Brusheezy / DeviantArt CC0 grunge & blood decals](https://www.brusheezy.com) | Per-asset | per-asset | Alpha-masked grime, cracks, stains, signs. DeviantArt CC0 filter only. |
| 55 | [Filter Forge free library](https://www.filterforge.com/filters) | Free filter outputs | per-asset | Procedural brick, rusted grate, hazard stripes, circuit boards. |

### D. SFX, foley, creatures & ambience

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 56 | [Sonniss GameAudioGDC bundles (2015-2024)](https://sonniss.com/gameaudiogdc) | Royalty-free, commercial-safe | claimed | The backbone SFX library: weapons, footsteps, horses, gore, metal, machinery, weather. Keep the bundle year + EULA. |
| 57 | [Freesound (CC0 filter)](https://freesound.org/search/?f=license:%22Creative+Commons+0%22) | CC0 | per-asset | Hooves, whinnies, servo hums, Geiger clicks, foley. Filter to CC0 only; CC-BY needs attribution in the mod page. |
| 58 | [BBC Sound Effects archive](https://sound-effects.bbcrewind.co.uk) | RemArc - NON-commercial | blocked | 33,000 archival sounds. RemArc licence forbids commercial use - usable only for private/dev reference, never in a Creations release. Treat as blocked for shipped content. |
| 59 | [Adobe Audition free SFX library](https://www.adobe.com/products/audition/offers/audition_dlc.html) | Royalty-free | claimed | Foley, impacts, horror, sci-fi, weapons, ambience, vehicles. |
| 60 | [99Sounds](https://99sounds.org) | Royalty-free | claimed | Post-apocalyptic, industrial, glitch, dark atmospheres, foley packs. |
| 61 | [ZapSplat free tier](https://www.zapsplat.com) | Free w/ attribution | per-asset | Weapons, reloads, creature growls, footsteps, UI. Free tier requires credit; paid tier does not. |
| 62 | [Kenney audio packs](https://kenney.nl/assets?q=audio) | CC0 | claimed | UI clicks, Pip-Boy/terminal beeps, impacts, inventory foley. |
| 63 | [OpenGameArt sound effects](https://opengameart.org/art-search-advanced?field_art_type_tid%5B%5D=13) | CC0 / CC-BY | per-asset | Retro sci-fi, melee, explosion, creature SFX. |
| 64 | [Pixabay sound effects](https://pixabay.com/sound-effects) | Pixabay licence (no attribution) | per-asset | Horses, galloping, saddle creaks, wind, distant gunfire. Pixabay licence forbids reselling unmodified files - fine inside a mod. |
| 65 | [Mixkit free sound effects](https://mixkit.co/free-sound-effects) | Mixkit free licence | per-asset | Cinematic impacts, horror stingers, mechanical doors, nature. |
| 66 | [NASA audio & space sounds](https://www.nasa.gov/audio-and-ringtones) | Public domain | claimed | Radio transmissions, telemetry, rocket rumbles, static. |
| 67 | [SoundBible (PD / CC-BY filter)](https://soundbible.com) | PD / CC-BY per file | per-asset | Animal calls, alarms, sirens, retro electronics. |
| 68 | [Archive.org old-time radio & SFX](https://archive.org/details/oldtimeradio) | Public domain (verify per item) | per-asset | 1940s-50s broadcasts, air-raid sirens, vintage foley. Verify each item's date; archive.org hosts in-copyright uploads. |
| 69 | [Boom Library free monthly / starter packs](https://www.boomlibrary.com/free-sound-effects) | Royalty-free | claimed | Professional creature, weapon, destruction samples. |
| 70 | [Krotos free sound packs](https://www.krotosaudio.com/free-sound-effects) | Royalty-free | claimed | Weapon mechanics, gore, monster vocal layers. |
| 71 | [Ghosthack free sample packs](https://www.ghosthack.de/free-samples) | Royalty-free | claimed | Dark cinematic risers, dystopian drones, mechanical hits. |
| 72 | [Cymatics free SFX & foley](https://cymatics.fm/pages/free-download-vault) | Royalty-free | claimed | Foley textures, vinyl/radio crackle, impacts. |
| 73 | [Vadi Sound Library free packs](https://vadisound.com) | Royalty-free | per-asset | Doors, metal creaks, chains, industrial room tones. |
| 74 | [Bluezone Corporation free packs](https://www.bluezone-corporation.com/free-sound-effects) | Royalty-free | claimed | Sci-fi terminals, robots, servos, mutant textures. |
| 75 | [Pro Sound Effects free starter library](https://www.prosoundeffects.com/free-sound-effects) | Royalty-free | claimed | Broadcast foley, footsteps, outdoor ambience. |
| 76 | [Soundly free tier](https://www.soundly.com) | Free tier, account | per-asset | Cloud SFX with 48kHz WAV export. Free tier terms limit some commercial use - check current wording. |
| 77 | [FreeToUseSounds](https://freetousesounds.com) | Royalty-free | per-asset | Field recordings: rain, streets, tunnels, subways, harbors. |
| 78 | [GameDev Market free monthly audio](https://www.gamedevmarket.net) | Per-pack | per-asset | Rotating royalty-free RPG/shooter packs. |
| 79 | [Chosic free SFX](https://www.chosic.com/free-sound-effects) | CC0 / free | per-asset | Interface, horror, environmental clips. |
| 80 | [SampleSwap free library](https://sampleswap.org) | Per-sample | per-asset | Radio static, analog synths, mechanical loops, vintage voice. Licenses are per-upload; check each. |

### E. Music, ambient drones & radio tracks

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 81 | [Incompetech (Kevin MacLeod)](https://incompetech.com/music/royalty-free) | CC-BY | claimed | Dark ambient, suspense, noir detective beds. Attribution required in the mod description. |
| 82 | [Free Music Archive](https://freemusicarchive.org) | CC0 / CC-BY per track | per-asset | 1920s-50s jazz, blues, swing, dark ambient instrumentals. |
| 83 | [Musopen](https://musopen.org) | Public domain / CC0 | claimed | Classical recordings + sheet music, zero claims. Best safe source for a classical radio station. |
| 84 | [LoC National Jukebox](https://www.loc.gov/collections/national-jukebox) | Public domain (pre-1925) | claimed | Historic acoustic recordings for custom radio stations. |
| 85 | [Archive.org 78rpm collection](https://archive.org/details/78rpm) | Public domain (verify date) | per-asset | Vintage 78rpm digitizations. Confirm pre-1925 publication before shipping. |
| 86 | [Bensound / Uppbeat / Pixabay Music](https://www.bensound.com) | Mixed: CC-BY / free tier | per-asset | Ambient exploration beds, tense combat underscores. Bensound free tier has attribution + usage limits; Uppbeat free tier needs a credit code. |
| 87 | [Karl Casey / White Bat Audio](https://whitebataudio.com) | Copyright-free (per track) | per-asset | Darksynth, industrial, dystopian ambient. Confirm the track page's terms. |
| 88 | [Scott Buckley](https://www.scottbuckley.com.au) | CC-BY | claimed | Orchestral, cinematic, atmospheric exploration. |
| 89 | [Cryo Chamber free samplers](https://cryochamber.bandcamp.com) | Free sampler, per-track terms | per-asset | Dystopian/wasteland ambient drones for interiors and dungeons. Bandcamp free downloads are not automatically licensed for embedding. |
| 90 | [Tabletop Audio](https://tabletopaudio.com) | CC-BY-NC-SA (non-commercial) | blocked | 10-minute seamless ambiences. Non-commercial licence - reference only, never in a Creations release. |

### F. FO4 modder's resources & frameworks

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 91 | [Nexus FO4 Modder's Resources category](https://www.nexusmods.com/fallout4/search/?gsearch=modder%27s+resource) | Per-mod permissions | unverified | Clutter, architecture, weapons, creatures. Each mod needs its own permission check; blanket statements count, silence does not. |
| 92 | [F4SE](https://f4se.silverlock.org) | Open source (zlib-ish) | claimed | Script extender headers + native Papyrus extensions. Runtime-version pinned. |
| 93 | [Address Library for F4SE Plugins](https://www.nexusmods.com/fallout4/mods/47327) | Open permission | claimed | Version-independent offset DB for native DLL plugins. Already a preapproved requirement (AGENTS.md). |
| 94 | [CommonLibF4 / CommonLibF4-NG](https://github.com/ianpatt/commonlibf4) | MIT | claimed | C++ engine structs/hooks for native plugins. |
| 95 | [Spell Perk Item Distributor (SPID)](https://www.nexusmods.com/fallout4/mods/48365) | Open permission | claimed | INI-driven outfit/perk/spell/item distribution. Preapproved requirement. Use this instead of NPC_ record patches wherever it can express the change. |
| 96 | [Keyword Item Distributor (KID)](https://www.nexusmods.com/fallout4/mods/55728) | Open permission | claimed | INI keyword injection, no plugin override. |
| 97 | [Base Object Swapper (BOS)](https://www.nexusmods.com/fallout4/mods/67528) | Open permission | claimed | INI object replacement without breaking precombines. Preapproved requirement. |
| 98 | [RobCo Patcher](https://www.nexusmods.com/fallout4/mods/69798) | Open permission | claimed | INI runtime record edits (NPC_, RACE, WEAP, LVLI) without .esp conflicts. Preapproved requirement. |
| 99 | [Leveled List Object Swapper (LLOS)](https://www.nexusmods.com/fallout4/mods/75720) | Open permission | unverified | Conflict-free LVLI injection via config. NOT in the preapproved requirement list - ask before making it a master. |
| 100 | [Bethesda CK base scripts & material templates](https://www.creationkit.com) | Bethesda EULA (use in-game only) | claimed | Fallout 4\Tools + Data\Scripts\Source\Base, .flg flags, .bgsm templates. Reference only - do not redistribute Bethesda files. |

### G. Museum photogrammetry, architecture, vehicles & 3D models

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 101 | [Scan the World](https://www.myminifactory.com/scantheworld) | CC0 / open per model | per-asset | Classical sculptures, busts, reliefs, monuments. Check each object page - the project mixes CC0 with CC-BY-NC uploads. |
| 102 | [British Museum 3D scans (Sketchfab)](https://sketchfab.com/britishmuseum) | CC0 / CC-BY per model | per-asset | Armor, relics, stonework, artifacts. Downloadable-flagged models only. |
| 103 | [Virtual Curation Laboratory (VCU)](https://vcuarchaeology3d.wordpress.com) | CC0 / educational per model | per-asset | Colonial and 19th/20th-century household objects, bottles, tools, military relics. |
| 104 | [OpenHeritage3D](https://openheritage3d.org) | CC-BY per dataset | per-asset | LiDAR and photogrammetry of historic buildings, stonework, arches, ruins. Attribution required; huge meshes - retopo before NIF. |
| 105 | [CyArk Open Heritage](https://cyark.org) | Typically CC-BY-NC-SA | review | Architectural scans and structural datasets. Non-commercial terms on most releases - reference/blockout only unless a dataset says otherwise. |
| 106 | [poly.pizza (Google Poly archive)](https://poly.pizza) | CC-BY / CC0 per model | per-asset | Low-poly props, vehicles, trees, clutter. The archive preserves the original CC-BY credits - keep them. |
| 107 | [KayKit (Kay Lousberg)](https://kaylousberg.itch.io) | CC0 | claimed | Modular dungeon, skeleton, medieval/industrial props and characters. Excellent blockout and LOD source. |
| 108 | [Synty / Kenney / CraftPix free starter packs](https://www.craftpix.net) | Per-pack licence | per-asset | Synty free packs are NOT CC0 - they carry a limited game-use licence. Read each pack's terms. |
| 109 | [Open3DModel](https://open3dmodel.com) | Per-model, often unstated | unverified | Vehicles, lamps, hydrants, fences, furnishings. Site licence text is thin; treat as unresolved until the model page states terms. |
| 110 | [CadNav](https://www.cadnav.com) | Per-model, attribution | unverified | Industrial machinery, pipes, valves, vehicles, mechanical components. Attribution usually required; commercial use unclear. |
| 111 | [GrabCAD community library](https://grabcad.com/library) | Per-model | per-asset | CAD/STEP/STL engines, gears, hardware, robotics. Many uploads carry no explicit licence - do not ship those. |
| 112 | [TraceParts free CAD library](https://www.traceparts.com) | Free for design use | review | Valves, gauges, pressure tanks, electrical boxes, machinery. Manufacturer CAD terms usually permit design reference, not redistribution of the model. |
| 113 | [McMaster-Carr CAD downloads](https://www.mcmaster.com) | McMaster terms | review | Exact real-world fasteners, hinges, latches, pipes, springs. Great for hard-surface greebles; their terms restrict redistributing the CAD itself. |
| 114 | [Sweet Home 3D free models](https://www.sweethome3d.com/freeModels.jsp) | CC-BY / Free Art Licence per model | per-asset | Furniture, appliances, plumbing, interior clutter. Check each model's stated licence. |
| 115 | [DIMENSIVA free 3D models](https://dimensiva.com) | Per-model | unverified | Modern and mid-century furniture, lighting, decor. |
| 116 | [DesignConnected freebies](https://www.designconnected.com) | Per-model | unverified | High-detail furniture and interior props. |
| 117 | [3D Sky free section](https://3dsky.org) | Per-model, usually attribution + no resale | per-asset | Architectural trim, doors, windows, radiators, clutter. Their free-model terms usually bar redistribution of the model itself. |
| 118 | [Chocofur free models & shaders](https://chocofur.com) | Per-model | per-asset | Interior furniture, plants, household clutter. |
| 119 | [Maxtree free plant & foliage packs](https://maxtree.org) | Free packs: render-use licence | review | Trees, shrubs, weeds, deadwood. Free packs are typically licensed for rendered output, not game-asset redistribution - rebuild from the renders or buy a game licence. |
| 120 | [XFrog free sample plants](https://xfrog.com/category/samples.html) | Samples for evaluation | review | Botanical trees, bushes, vines. Sample files are evaluation material; not a redistribution grant. |
| 121 | [Botaniq / Graswald free starter packs](https://polygonic.xyz) | Per-pack | per-asset | Grass clumps, weeds, ivy, ground cover. |
| 122 | [Renderpeople free 3D people](https://renderpeople.com/free-3d-people) | Free samples: evaluation | review | Photoreal scanned humans. Free samples are for evaluation/compositing, not shipping as game characters. |
| 123 | [3D Scan Store free samples](https://www.3dscanstore.com) | Free samples: evaluation | review | Head, hand, skull scans. Sculpt reference only under the sample terms. |
| 124 | [JangaFX free VDB smoke & fire](https://jangafx.com/software/embergen/download/free-vdb-animations) | Royalty-free VDB | per-asset | Volumetric fire/explosion/smoke caches. Render to flipbook sprites for FO4; do not ship the VDB. |
| 125 | [itch.io CC0 3D assets tag](https://itch.io/game-assets/free/tag-cc0/tag-3d) | CC0 per asset | per-asset | Indie props, weapons, creatures, tilesets. Tag means CC0, but confirm on the asset page. |

### H. Character, creature & quadruped rigs, mocap

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 126 | [P2Design (Pierrick Picaut) free rigs](https://www.p2design-academy.com) | Per-pack | per-asset | Blender character and creature rigs for IK/FK study. |
| 127 | [CGDive free Rigify / game-rig templates](https://cgdive.com) | Per-download | unverified | Single-hierarchy game skeletons built for Blender-to-engine export. Confirm the download's licence text. |
| 128 | [Mixamo Fuse / Adobe free rigged characters](https://www.mixamo.com) | Adobe terms, per-asset | unverified | Humanoid base meshes with facial/finger weights. Fuse is discontinued; existing downloads still fall under Adobe's terms. |
| 129 | [Daz Studio Genesis base figures](https://www.daz3d.com) | Daz EULA - interactive licence required | blocked | Genesis 8/9 bases. The standard EULA does NOT cover distributing the figure in a game; a separate interactive licence is required. Do not ship. |
| 130 | [VRoid Studio](https://vroid.com/en/studio) | Output yours; per-upload terms for VRM | per-asset | Rigged humanoid VRM/FBX with clean UVs. VRoid-created models are yours, but downloaded VRM avatars carry their own terms. |
| 131 | [Human Generator free trial / community bases](https://humgen3d.com) | Trial output restricted | review | Parametric human topology references. Trial-licence output usually cannot ship. |
| 132 | [OpenSim / Stanford musculoskeletal models](https://simtk.org/projects/opensim) | CC-BY 4.0 (per model) | claimed | Anatomical human and equine/canine bone-joint rigs. Excellent proportion reference for quadrupeds. |
| 133 | [DeepMotion / Rokoko free mocap samples](https://www.rokoko.com) | Per-clip | per-asset | Combat, locomotion, creature animation FBX/BVH. |
| 134 | [MoCap Online free demo packs](https://mocaponline.com) | Demo clips: evaluation | review | Rifle, pistol, melee, zombie, idle loops. Demo clips are previews, not a shipping licence. |
| 135 | [kubold free animset clips](https://www.kubold.com) | Per-pack | per-asset | Movement and combat animation samples. |
| 136 | [Biped / CAT motion libraries](https://www.3dmax3d.com) | Per-library | unverified | .bip/.fbx walk, run, jump, quadruped gaits. Licences vary by vendor. |
| 137 | [Blender open movie creature & prop rigs](https://studio.blender.org/films) | CC-BY | claimed | Robots, drones, organic creature rigs from Tears of Steel, Cosmos Laundromat, Wing It. |
| 138 | [Sketchfab rigged quadrupeds](https://sketchfab.com/3d-models?features=downloadable&q=rigged%20horse) | Per-model CC0/CC-BY | per-asset | Equine, canine, mutant creature armatures for weight transfer. Verify the rig actually has a skeleton before planning retarget. |
| 139 | [Auto-Rig Pro / Rigify community animal presets](https://github.com) | Per-repo | unverified | Horse, dog, bird, insect metarig templates. Community repos vary wildly in licence - check the repo LICENSE. |
| 140 | [Unity Asset Store / Fab free starter rigs](https://assetstore.unity.com) | Per-asset EULA | per-asset | Rigged humanoid/quadruped bases exportable via FBX/GLTF. Unity EULA permits use in games, not redistribution of the raw asset. |

### I. PBR textures, heightmaps, fonts & UI decals

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 141 | [FreePBR](https://freepbr.com) | Free, per-set | claimed | Seamless metal, rust, concrete, stone, fabric, wood with albedo/normal/roughness/metallic. |
| 142 | [ShareTextures PBR materials](https://sharetextures.com/textures) | CC0 | claimed | Seamless textures with clean OpenGL/DirectX normal maps. |
| 143 | [Julio Sillet CC0 packs](https://juliosillet.gumroad.com) | CC0 | claimed | Hand-sculpted and procedural bricks, bones, flesh, rusted steel, tiles. |
| 144 | [Screaming Brain Studios](https://screamingbrainstudios.com) | CC0 | claimed | Terrain textures, grunge overlays, particle sprites, UI borders. |
| 145 | [AmbientCG archive / CC0Textures mirrors](https://ambientcg.com) | CC0 | claimed | Bulk CC0 material archives (AmbientCG is Lennart Demes' project). |
| 146 | [Duion CC0 texture library](https://duion.com/art/textures) | CC0 | claimed | Industrial walls, floors, doors, pipes, sci-fi panels. |
| 147 | [Poliigon free texture & brush starter](https://www.poliigon.com) | Free tier: no redistribution as textures | review | High-res architectural surfaces and smudges. Fine baked into your own maps; do not ship the source maps. |
| 148 | [Arroway free samples](https://www.arroway-textures.ch) | Samples: evaluation | review | Architectural wood, concrete, stone diffuse/bump. Sample-resolution files. |
| 149 | [MatCaps library (nidorx)](https://github.com/nidorx/matcaps) | CC0 / MIT repo | per-asset | Spherical reflection maps convertible to `_e.dds` cubemaps. Matcaps originate from multiple authors - the repo README lists sources. |
| 150 | [Poly Haven HDRIs / skydomes](https://polyhaven.com/hdris) | CC0 | claimed | Equirectangular sky and interior probes for `_e.dds` cubemap generation. |
| 151 | [OpenTopography](https://opentopography.org) | Per-dataset (mostly CC-BY) | per-asset | High-res LiDAR point clouds and DEM rasters for worldspace terrain. |
| 152 | [Copernicus DEM (30m global)](https://dataspace.copernicus.eu) | Free, attribution (ESA) | claimed | Global elevation rasters for distant LOD terrain rings. |
| 153 | [Baltimore open GIS / iMAP](https://data.baltimorecity.gov) | Public domain | claimed | Street grids, building footprints, harbor shorelines, elevation. Tailor-made for Harm City. |
| 154 | [OpenStreetMap / Geofabrik extracts](https://download.geofabrik.de) | ODbL (share-alike + attribution) | review | Road networks, rail, waterways, landmarks. ODbL share-alike applies to derived databases - using it as a layout reference is safer than shipping derived data. |
| 155 | [Google Fonts](https://fonts.google.com) | OFL / Apache 2.0 | claimed | 1,600+ open typefaces: Art Deco, stencil, typewriter, monospace terminal fonts. Convert TTF for SWF/Pip-Boy embedding per font licence. |
| 156 | [Font Squirrel](https://www.fontsquirrel.com) | Per-font, commercial-free filter | per-asset | Retro 1950s display, distressed stencil, industrial label fonts. Use the '100% free' filter. |
| 157 | [The League of Moveable Type](https://www.theleagueofmoveabletype.com) | OFL | claimed | Classic Americana and vintage poster faces. |
| 158 | [Game-Icons.net](https://game-icons.net) | CC-BY 3.0 | claimed | 4,000+ SVG/PNG icons: weapons, skulls, radiation, horses, factions, status effects. Attribution required. |
| 159 | [Tabler / Lucide / Phosphor icons](https://tabler.io/icons) | MIT | claimed | Clean vector SVG for terminal UIs, MCM menus, HUD widgets. |
| 160 | [SVG Repo (CC0 filter)](https://www.svgrepo.com) | Per-icon; CC0 filter | per-asset | Emblems, badges, faction logos, signage stencils. |
| 161 | [OpenClipart](https://openclipart.org) | CC0 | claimed | Vector illustrations, retro symbols, warning signs, emblems. |
| 162 | [US Gov hazard & military stencils](https://www.osha.gov) | Public domain | claimed | Radiation trefoils, biohazard, ammo crate markings, warning placards. US Government works are not copyrighted. |
| 163 | [Smithsonian Open Access (2D)](https://www.si.edu/openaccess) | CC0 | claimed | Historical photos, patents, maps, illustrations for paintings, magazines, billboards. |
| 164 | [NYPL Digital Collections](https://digitalcollections.nypl.org) | Public domain (filter) | per-asset | Vintage tobacco labels, mid-century ads, postcards, maps. Use the public-domain filter. |
| 165 | [Internet Archive Book Images](https://www.flickr.com/photos/internetarchivebookimages) | No known copyright restrictions | per-asset | 19th/20th-century engravings, anatomical plates, technical diagrams. Verify per image - the collection includes in-copyright material. |

### J. SFX, foley, voice & audio tools

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 166 | [Wikimedia Commons audio](https://commons.wikimedia.org/wiki/Category:Audio_files) | CC0 / PD / CC-BY per file | per-asset | Animal sounds, machinery, bells, sirens, historical speeches. Commons also hosts non-free files - check the file page. |
| 167 | [Library of Congress Citizen DJ](https://citizen-dj.labs.loc.gov) | Public domain per pack | per-asset | Audio breaks, vintage vocals, historic clips with WAV export. Each pack lists its rights. |
| 168 | [OpenAIR impulse responses](https://www.openair.hosted.york.ac.uk) | CC-BY / CC0 per IR | per-asset | Real room and tunnel impulse responses for authentic reverb. |
| 169 | [EchoThief impulse responses](http://www.echothief.com) | Free, per-IR | per-asset | Caves, stairwells, bunkers, underpasses, pipes. Great for FO4 interior space simulation baked into the asset. |
| 170 | [freesfx.co.uk](https://www.freesfx.co.uk) | Free, attribution | per-asset | Weapons, horses, footsteps, doors, electronics, weather. |
| 171 | [SoundJay](https://www.soundjay.com) | Free, no redistribution as a library | review | Mechanical clicks, switches, doors, footsteps, household foley. Fine inside a mod; do not repackage as an SFX library. |
| 172 | [Partners In Rhyme free SFX](https://www.partnersinrhyme.com/pir/free_music_loops.shtml) | Free / royalty-free, attribution | per-asset | Horror, sci-fi, cartoon/retro foley. |
| 173 | [PacDV free sound effects](https://www.pacdv.com/sounds) | Free, attribution | per-asset | Breathing, groans, footsteps, mechanical, ambience. |
| 174 | [Orange Free Sounds](https://www.orangefreesounds.com) | CC0 / CC-BY per clip | per-asset | Loops, alarms, radio static, creature effects. |
| 175 | [BigSoundBank](https://bigsoundbank.com) | CC0 | claimed | High-definition WAV/BWF foley, no attribution required. One of the cleanest SFX sources. |
| 176 | [Fesliyan Studios](https://www.fesliyanstudios.com) | Free, attribution; no resale | review | Weapon, impact, horror, interface effects. |
| 177 | [Sonniss / GameAudioGDC mirrors](https://sonniss.com/gameaudiogdc) | Royalty-free (official bundles) | per-asset | Use the official Sonniss bundles. Third-party GitHub/torrent mirrors are unverified and may be modified. |
| 178 | [Musopen / Mutopia soundfonts](https://musopen.org) | Public domain / CC0 | claimed | Orchestral and vintage instrument samples. |
| 179 | [Versilian VSCO 2 CE](https://versilian-studios.com/vsco-community-edition) | CC0 | claimed | Open-source orchestral, percussion, metallic resonance samples. |
| 180 | [Philharmonia Orchestra samples](https://www.philharmonia.co.uk/explore/sound_samples) | Free, educational terms | review | Instrument hits, scrapes, bowed metal, eerie strings. Commercial game use is not clearly granted. |
| 181 | [University of Iowa Electronic Music Studios](https://theremin.music.uiowa.edu/MIS.html) | Free, educational | review | Anechoic instrument and percussion recordings. Confirm commercial terms before shipping. |
| 182 | [99Sounds / BPB free percussion kits](https://99sounds.org) | Royalty-free per pack | per-asset | Industrial metal hits, anvil clangs, chains, heavy impacts. |
| 183 | [Spitfire LABS](https://labs.spitfireaudio.com) | Free; EULA covers music, game use unclear | review | Cinematic strings, eerie pads, dystopian textures. Read the LABS EULA before putting it in a game. |
| 184 | [Vital / Surge XT / Dexed](https://surge-synthesizer.github.io) | GPL tools; presets per-pack | per-asset | Free synths with large preset libraries for Pip-Boy tones, laser/plasma weapons, synth drones. Render to WAV, do not ship the plugin. |
| 185 | [Piper / Kokoro / Coqui XTTS TTS](https://github.com/rhasspy/piper) | Per-model: Piper MIT, Kokoro Apache-2.0, Coqui XTTS CPML | per-asset | Local placeholder dialogue. Coqui XTTS is CPML (NON-commercial) - do not ship XTTS output; Piper and Kokoro are fine for temp lines. |
| 186 | [Macaulay Library / Xeno-canto](https://xeno-canto.org) | CC-BY / CC-BY-NC per recording | per-asset | Wildlife bioacoustics. Xeno-canto mixes NC licences - filter to CC-BY/CC0 only for release builds. |
| 187 | [NPS natural sounds gallery](https://www.nps.gov/subjects/sound/gallery.htm) | Public domain | claimed | Wind, rain, thunder, rivers, forests, wildlife field recordings. |
| 188 | [USGS earthquake & volcano audio](https://www.usgs.gov) | Public domain | claimed | Subterranean rumbles and seismic low-frequency booms. |
| 189 | [NOAA PMEL ocean acoustics](https://www.pmel.noaa.gov/acoustics/sounds.html) | Public domain | claimed | Deep-ocean hydrophone rumbles, ice groans, radio whistlers - ideal for Mirelurk/harbor ambience. |
| 190 | [freesound-python + ffmpeg harvester](https://github.com/tiagomoraismorgado/freesound-python) | MIT tool; Freesound API terms | per-asset | Query CC0 Freesound stems and normalize to 48 kHz mono. Use the Freesound API - do NOT use yt-dlp to rip third-party audio; that breaks YouTube ToS and the uploader's rights. |

### K. Open-source modding tools, shaders & frameworks

| # | Repository | License (as published) | Status | Notes |
|---|------------|------------------------|--------|-------|
| 191 | [PyNifly](https://github.com/BadDogSkyrim/PyNifly) | MIT | claimed | Blender add-on for FO4 .nif import/export, skinning, partitions, BSXFlags. Already installed at F:\Claude\io_scene_nifly. |
| 192 | [NifSkope](https://github.com/niftools/nifskope) | BSD-3-Clause (verify LICENSE) | claimed | NIF structure, BSLightingShaderProperty, bhkNPCollisionObject, NiNode inspector. Essential before shipping any NIF. |
| 193 | [BSArchPro / BSArch](https://github.com/TES5Edit/TES5Edit) | MPL-2.0 | claimed | BA2/BSA packer and inspector. Local: D:\xEdit 4.1.5q\BSArch.exe. |
| 194 | [Mutagen](https://github.com/Mutagen-Modding/Mutagen) | GPL-3.0 | claimed | C# strongly-typed Bethesda plugin library for programmatic .esp/.esl synthesis. |
| 195 | [Spriggit](https://github.com/Mutagen-Modding/Spriggit) | GPL-3.0 | claimed | Git-friendly YAML/JSON plugin serializer for version-controlling records. |
| 196 | [Caprica](https://github.com/Orvid/Caprica) | Open source (check LICENSE) | unverified | Fast Papyrus compiler with strict static analysis. |
| 197 | [Champollion](https://github.com/Orvid/Champollion) | Open source (check LICENSE) | unverified | Papyrus .pex bytecode decompiler. |
| 198 | [FallrimTools / ReSaver](https://github.com/MarkDF/FallrimTools) | Open source (check LICENSE) | unverified | Save-game script instance and string-table analyzer. |
| 199 | [Buffout 4 / Crash Logger](https://github.com/andrelo1/buffout4) | Open source (check LICENSE) | unverified | Native F4SE crash-dump symbolicator and memory-allocator fix. Pair with the Address Library. |
| 200 | [CK wiki / UESP modding docs](https://ck.uesp.net) | CC-BY-SA community docs | claimed | Record signatures, Papyrus natives, Havok node flags. Reference only; do not copy text into a shipped mod. |

## 6. Known traps (read before shipping)
- **BBC Sound Effects (#58)**, **Tabletop Audio (#90)**, **Daz Genesis (#129)** are blocked: non-commercial or EULA-restricted.
- **Textures.com (#42)**, **Poliigon free (#147)**, **Maxtree free (#119)**, **Renderpeople free (#122)**, **3D Scan Store (#123)**, **Arroway (#148)**, **McMaster/TraceParts (#112/#113)**: evaluation or design-reference terms - do not redistribute the source asset.
- **Sketchfab (#4/#102/#138)**, **Thingiverse (#11)**, **Free3D (#12)**, **TurboSquid/CGTrader (#13/#14)**, **Freesound (#57)**, **Xeno-canto (#186)**, **Wikimedia (#166)**: per-upload licences. The site banner means nothing.
- **OpenGameArt (#17)** GPL assets force GPL on derivatives. Prefer CC0.
- **Archive.org (#68/#85)** and **Internet Archive Book Images (#165)** host in-copyright uploads. Verify, don't assume.
- **OpenStreetMap (#154)** is ODbL - share-alike. Use as layout reference; shipping derived databases has obligations.
- **Nexus modder's resources (#35/#91)** need a per-mod permission check (Links file sections 12, 20-24).
- **Coqui XTTS (#185)** is CPML non-commercial; use Piper/Kokoro for temp lines. Do not yt-dlp third-party audio (#190).
- **Bethesda CK files (#100)** are reference only, never redistributable.
- **LLOS (#99)** is not in the preapproved requirement list - ask before mastering it.

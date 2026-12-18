---
name: roblox-3d-asset-skill
description: Turn a text description into a Roblox-ready 3D asset - write a sand3d Python program for it, build it in Blender's bpy, export a single-file GLB, check it against Roblox import limits, and add Luau for glow, tweens or animation. Use when asked to make, model or generate a prop, part, machine or object for Roblox with sand3d, to check a GLB before importing it into Roblox Studio, or to write the Luau that brings an imported model to life.
---

# Roblox 3D asset skill

The pipeline: a task file, a sand3d program, a GLB, a check, then Roblox Studio.

```
tasks/<name>.toml -> programs/<name>.py -> output/<name>.glb -> roblox-asset verify -> Studio Importer
```

Every path in this file is relative to the folder that holds this `SKILL.md`, wherever it was
installed (for example `.claude/skills/roblox-3d-asset-skill/`), not to the user's project. Run the
commands below from that folder. `fetch-docs` and `generate` write into it whatever the current folder.

## Setup (once)

1. Python 3.13 or 3.11. sand3d's `bpy` dependency has no wheel for 3.12.
2. `pip install -e ".[blender]"`, from the skill folder.
3. `roblox-asset fetch-docs` downloads the sand3d API reference and assembly guidelines into `prompts/vendor/`.

## Make an asset

1. **Write the task.** Copy `tasks/example_lantern.toml`. Give the size in studs, the parts, what moves, the materials and the triangle budget. If the user's request leaves the size or the parts open, ask before writing the program.
2. **Read the vocabulary.** Read `prompts/system.md`, then `prompts/vendor/sand3d_api.md` and `prompts/vendor/sand3d_guidelines.md` in full. Do not write sand3d from memory: the verbs are `extrude`, `box`, `cut`, `group`, `assembly`, `joint`, `material`, and the signatures matter.
3. **Write the program** in `programs/<name>.py`. It defines `build()` and returns the root. It does not call `s3d.export` and imports nothing but `sand3d`, `math` and `numpy`. `prompts/examples/lantern.py` shows the shape.
4. **Check it:** `roblox-asset check programs/<name>.py`. Fix every error it prints.
5. **Build it:** `roblox-asset build programs/<name>.py -o output/<name>.glb --trace`. Add `--pbr` when the task asks for textures: sand3d makes no UVs or image maps, so this step adds box-projected UVs and generated colour, roughness/metallic and normal maps, chosen by each material's preset (`bark`, `leaf`, `moss`, `rock`, `water` and others).
6. **Verify the GLB:** `roblox-asset verify output/<name>.glb`. It fails on external textures, bad image types and any mesh over 20,000 triangles.
7. **Import:** follow `roblox/roblox_import_guide.md`. Set the Importer's Scale Unit to Meter: sand3d exports in metres.

With no agent in the loop, `roblox-asset generate tasks/<name>.toml --agent claude` asks a model for the program and saves it to `programs/`, then run steps 4 to 6.

## Other inputs

- An OBJ, FBX or glTF from elsewhere: `blender --background --python blender_scripts/import_and_pack.py -- in.fbx output/out.glb`
- A rigged model with actions: `blender --background --python blender_scripts/bake_animation.py -- in.blend output/out.glb`

## Roblox limits to keep in mind

- 20,000 triangles per MeshPart. Split big parts or lower `facets`.
- The Importer makes one MeshPart per glTF primitive, so one per material on each part.
- Texture maps on a SurfaceAppearance cannot change at run time. `Color`, `EmissiveStrength` and `EmissiveTint` can.
- A sand3d joint does not become a Roblox joint. Moving parts arrive as separate MeshParts; animate them in Luau (`roblox/tween_example.lua`) or rig them in Blender first.

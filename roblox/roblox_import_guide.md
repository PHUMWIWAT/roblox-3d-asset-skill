# Importing a GLB into Roblox Studio

Run `roblox-asset verify output/<name>.glb` first. It catches the problems the Importer reports
late or not at all: external textures, unsupported image types and meshes over 20,000 triangles.

## 1. Import

1. In Studio: **File > Import** (or the Import button in the Home tab), pick the GLB.
2. In the Importer, under **File geometry**, set **Scale Unit** to **Meter**. sand3d exports in
   metres and the Importer assumes studs, so without this the model arrives 3.6 times too small.
3. Leave **Merge Meshes** off: the parts must stay separate so scripts can move them.
4. Turn off **Upload to Roblox** while you iterate, so each try does not add a copy to your inventory.
5. Click **Import**.

## 2. What you get

A glTF file imports as a Model containing one Model per glTF mesh, each holding one MeshPart per
primitive. sand3d writes one mesh per part and one primitive per material on it, so a part with two
materials becomes two MeshParts. Their names come from the part names in the program.

Check in the Explorer:

- Every MeshPart has the name you expect.
- Parts with PBR textures have a SurfaceAppearance child.
- The model sits on the ground at the right size: a 1.5-stud lantern should measure 1.5 studs.

## 3. Set it up

- **Anchor** static props: select the model's MeshParts and tick Anchored.
- **Pivot:** set the model's PrimaryPart (the base) so `PivotTo` moves it from its foot.
- **Collision:** set `CanCollide` off and `CanQuery` off on decorative small parts (flame, glass) so
  players do not snag on them.

## 4. Bring it to life

Copy the scripts from this folder:

| Script | Where | What it does |
|---|---|---|
| `glow_example.lua` | LocalScript in StarterPlayerScripts | Pulses `EmissiveStrength` on every SurfaceAppearance in models tagged `Glow` |
| `tween_example.lua` | LocalScript in StarterPlayerScripts | Swings one part of a model tagged `Swing` about a `Hinge` attachment |
| `animation_example.lua` | Script inside a rigged model | Plays the model's published animation on loop |

Add tags in the Properties panel (Tags section) or with the Tag Editor.

## 5. Things that do not carry over

- **sand3d joints.** The GLB stores them in node extras; the Importer ignores them. Move parts with
  `tween_example.lua`, or rig the model in Blender and use `blender_scripts/bake_animation.py`.
- **Texture maps at run time.** `ColorMapContent`, `NormalMapContent` and the other maps on a
  SurfaceAppearance are plugin-only: game scripts cannot swap them. `Color`, `EmissiveStrength` and
  `EmissiveTint` can change at run time.
- **Animation in a live game.** An imported animation plays in Studio. To play it in a published game,
  publish it as an Animation asset and use that id (`animation_example.lua`).

Verify these on your own Studio version: the Importer changes often, and this guide was written
against the Creator Hub docs of December 2026.

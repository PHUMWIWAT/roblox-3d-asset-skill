# roblox-3d-asset-skill

An agent skill that turns a text description into a Roblox asset. The agent writes a short
[sand3d](https://github.com/Sandflow-ai/sand3d) program, sand3d builds it in Blender's `bpy` and
exports a GLB, and a checker holds the GLB to Roblox's import limits. Luau examples then make the
model glow, swing or play its animation in Studio.

```
tasks/lantern.toml -> programs/lantern.py -> output/lantern.glb -> verify -> Roblox Studio
```

## Examples

| Chest | Windmill | Quad bike |
|---|---|---|
| ![Chest opening and closing its lid](docs/previews/chest.gif) | ![Windmill turning its sails](docs/previews/windmill.gif) | ![Quad bike steering and spinning its wheels](docs/previews/quad_bike.gif) |
| [task](tasks/chest.toml) · [program](programs/chest.py) | [task](tasks/windmill.toml) · [program](programs/windmill.py) | [task](tasks/quad_bike.toml) · [program](programs/quad_bike.py) |
| Lid on a hinge, 0 to 110 degrees | Sails on a continuous joint | Wheels spin; front wheels and handlebar steer together |

Nature set, built with `--pbr` for generated colour, roughness and normal maps. The modelling
follows techniques studied in Sandflow's [Sand3D Nature](https://huggingface.co/datasets/Sandflow/sand3d-nature)
dataset (CC BY 4.0): branches that split along splines, leaves placed at the golden angle, and petals in layers.

| Glow mushrooms | Oak tree | Lotus |
|---|---|---|
| ![Glowing mushrooms swaying on a mossy rock](docs/previews/glow_mushrooms.gif) | ![Oak tree swaying in the wind](docs/previews/oak_tree.gif) | ![Lotus opening from a bud on a lily pad](docs/previews/lotus.gif) |
| [task](tasks/glow_mushrooms.toml) · [program](programs/glow_mushrooms.py) | [task](tasks/oak_tree.toml) · [program](programs/oak_tree.py) | [task](tasks/lotus.toml) · [program](programs/lotus.py) |
| Mushrooms sway out of step; caps, gills and spots glow | Trunk sways and the canopy follows | 24 petals in three layers open on one joint; the centre glows |

## Install

```bash
npx skills add PHUMWIWAT/roblox-3d-asset-skill -a claude-code   # or -a codex
```

Then ask your agent for an asset: "make a glowing street lantern for my Roblox map, about 3 studs
tall". On first use it follows the setup in [SKILL.md](SKILL.md): Python 3.13 or 3.11 (sand3d has
no build for 3.12), `pip install -e ".[blender]"` and `roblox-asset fetch-docs`. sand3d brings
Blender as the `bpy` module, so no separate Blender install is needed.

<details>
<summary>Other agents</summary>

| Agent | How to add it |
|---|---|
| Claude Code | `npx skills add PHUMWIWAT/roblox-3d-asset-skill -a claude-code`, or copy the folder into `.claude/skills/` |
| Codex | `npx skills add PHUMWIWAT/roblox-3d-asset-skill -a codex`, or copy it into `.agents/skills/` |
| Antigravity | Copy it into `.agents/skills/` of your project |
| Any chat model | `roblox-asset prompt tasks/x.toml --part system`, then `--part task`; paste both |

</details>

<details>
<summary>Use it without an agent</summary>

Clone and install:

```bash
git clone https://github.com/PHUMWIWAT/roblox-3d-asset-skill.git
cd roblox-3d-asset-skill
python -m venv .venv && .venv/Scripts/activate      # Python 3.13 or 3.11
pip install -e ".[blender]"
roblox-asset fetch-docs
```

`roblox-asset generate` asks a model API for the program, then you build and check it:

```bash
roblox-asset generate tasks/example_lantern.toml --agent claude
roblox-asset build programs/lantern.py -o output/lantern.glb
roblox-asset verify output/lantern.glb
```

| `--agent` | Install | Environment |
|---|---|---|
| `claude` | `pip install -e ".[claude]"` | `ant auth login`, or `ANTHROPIC_API_KEY`; `CLAUDE_MODEL` to change the default `claude-opus-5-5` |
| `openai` | `pip install -e ".[openai]"` | `OPENAI_API_KEY`, `OPENAI_MODEL` |
| `xai` (Grok) | `pip install -e ".[openai]"` | `XAI_API_KEY`, `XAI_MODEL` |
| `generic` | `pip install -e ".[openai]"` | `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` for any OpenAI-compatible server |

Every model gets the same prompt: `prompts/system.md`, the sand3d API reference and assembly rules,
and one worked example.

</details>

<details>
<summary>Commands</summary>

| Command | Does |
|---|---|
| `roblox-asset fetch-docs` | Downloads the sand3d API reference and guidelines (v1.7.0) into `prompts/vendor/` |
| `roblox-asset prompt TASK` | Prints the task prompt; `--part system` prints the system prompt |
| `roblox-asset generate TASK --agent NAME` | Asks a model for the program, writes `programs/<name>.py` |
| `roblox-asset check PROGRAM` | Static check: only `sand3d`, `math` and `numpy` imports, no file access, a `build()` |
| `roblox-asset build PROGRAM -o OUT.glb` | Runs `build()` and exports the GLB; `--trace` writes bounds and joints as JSON; `--pbr` adds UVs and embedded colour, roughness/metallic and normal maps |
| `roblox-asset verify GLB` | Fails on external textures, non PNG/JPEG images and meshes over 20,000 triangles |

The scripts in `blender_scripts/` convert an OBJ, FBX or glTF from elsewhere, or bake a rig's
animations. They need a Blender install.

</details>

<details>
<summary>Render a preview GIF</summary>

`scripts/render_preview.py` builds a program, poses its joints frame by frame and writes a looping
GIF. It needs `ffmpeg` on the path.

```bash
python scripts/render_preview.py programs/chest.py docs/previews/chest.gif --pose lid=0,0,105,105,0
python scripts/render_preview.py programs/windmill.py docs/previews/windmill.gif --spin sails=90 --frames 36
python scripts/render_preview.py programs/lotus.py docs/previews/lotus.gif --pbr --night --pose bloom=0,60,60,0 --glow 0.5,1.2,1.2,0.5 --frames 60 --zoom 1.3
```

| Flag | Does |
|---|---|
| `--pose NAME=V0,V1,...` | Eases a jointed part, or a joint by name, through its values |
| `--spin NAME=DEG` | Turns a continuous joint at constant speed |
| `--orbit DEG` | Turns the camera around the model |
| `--pbr` | Adds the same texture maps as `roblox-asset build --pbr` |
| `--night`, `--glow V0,V1,...` | Dark sky with bloom; scales every emission strength over the loop |
| `--zoom`, `--elevation`, `--azimuth` | Camera distance and angle |

An output ending in `.png` renders one still.

</details>

<details>
<summary>Repo layout and tests</summary>

```
SKILL.md                 the skill the agent reads
prompts/                 system prompt, task template, worked example; vendor/ is fetched
tasks/                   one TOML file per asset
programs/                sand3d programs built from the tasks
src/roblox_asset_skill/  CLI, prompt builder, program check, GLB verifier, PBR maps, model adapters
scripts/                 GIF preview renderer
docs/previews/           the example GIFs
blender_scripts/         import any OBJ/FBX/glTF to GLB; bake rig animations
roblox/                  import guide and Luau examples
tests/                   pytest; the build test needs sand3d
```

```bash
pip install -e ".[dev]"
pytest -q
```

</details>

## License

Copyright 2026 PHUMWIWAT. Apache-2.0, as sand3d. See [LICENSE](LICENSE), [NOTICE](NOTICE) and
[CONTRIBUTING.md](CONTRIBUTING.md).

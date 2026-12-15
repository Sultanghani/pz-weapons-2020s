# Weapons of the 2020s: Project Zomboid (Build 42) weapon modding toolkit

Python tooling and Lua patches I built to customize firearms from a third-party Project Zomboid B42 weapon pack
(Brita's Weapon and Armor B42 port): procedurally rebuilt 3D weapon meshes, new variants with their own stats,
and a shared attachment system.

> **Built with AI assistance (Claude).** I set the design goals, tested every iteration in-game, found and reported
> the bugs, and steered the revisions. Claude wrote most of the code under that direction.

## What it does

| Weapon | Change |
|---|---|
| Colt M4A1 | New 14.5" and 11.5" variants with an M-LOK free-float handguard (URG-I style), handguard length scaled to barrel length, per-variant stats |
| H&K HK416 | New D10 (10.4") and D14.5 variants with an M-LOK handguard, iron sights removed |
| Attachments | One shared set of laser / SOCOM laser items usable on all four rifles: laser on the right rail, laser on top, flashlight on the left, all at once |

## Repository layout

```
tools/hk416/   mesh + texture generators for the HK416 variants (numpy, Pillow)
tools/m4a1/    mesh + texture generators for the M4A1 variants, plus item/mount-list generators
lua/           runtime patches (model switching, stat overrides, mount lists)
docs/NOTES.md  engineering notes and pitfalls found along the way
screenshots/   in-game screenshots
```

## How it works

1. **Mesh generation.** `build_mlok.py`, `build_urgi.py` and friends parse the DirectX `.x` mesh, identify the
   handguard / sight faces by connected components and position, remove them, and generate a new octagonal
   M-LOK tube with a top rail. Barrel length is changed by compressing the hidden barrel section so the
   muzzle device moves back.
2. **Texture painting.** `paint*.py` draws M-LOK slots and rail markings into free UV regions of the original atlas.
3. **Item and mount generation.** `gen_items.py` clones a weapon item definition into a new variant with new stats;
   `gen_mountfix.py` reads the pack's attachment definitions and emits a Lua table so every part that fits the
   base weapon also fits the new variant.
4. **Runtime patching (Lua).** Models and stats are applied through `ScriptManager` / `DoParam` at game boot and on
   equip, instead of overriding the mod's files.

## Usage

```bash
pip install -r requirements.txt
cd tools/hk416
python build_mlok.py H416_orig.x H416_MLOK_L.x     # needs the original mesh (see below)
python paint.py L H416_MLOK_L.png                  # needs tex.png (original atlas)
```

The scripts need the **original** mesh and texture from the weapon pack, which are **not included** here.
Copy them next to the scripts (see the path constants at the top of each script).
`gen_items.py` takes the path to the pack's `M4_PATTERN.txt` as its first argument.

## What is deliberately not in this repo

Project Zomboid's modding policy puts responsibility for third-party material on the modder, and the weapon pack's
author does not allow redistribution. So this repo contains only **my own code and documentation**: no meshes,
textures, item scripts, or generated copies of the pack's data. You need your own installed copy of the pack.
This project is an independent fan modification and is not affiliated with The Indie Stone or the pack's authors.

## Credits

- Project Zomboid: The Indie Stone
- Weapon pack and models: Brita and Arsenal[26] (original), and the B42 community port this was developed against

## License

MIT for the code and docs in this repository (see `LICENSE`). It does not cover any third-party game content.

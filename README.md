# OAKHAVEN: ILHA DE KORVA

**A ilha não deixa ninguém partir.**

Open-world survival game built with Godot 4.8.

## Kaelen — character asset pipeline

The procedural character source lives in `tools/character/create_kaelen.py`.
GitHub Actions runs Blender in headless mode and exports:

- `kaelen.glb` — importable character asset for Godot.
- `kaelen.blend` — editable Blender source file.

To build it, open **Actions → Build Kaelen 3D Character → Run workflow**.
The generated files are published as the `OAKHAVEN-KAELEN-3D` workflow artifact.

This is the first detailed procedural character pass: layered survival clothing,
facial features, hair, backpack, radio, boots, utility gear, procedural materials,
and a humanoid skeleton. The rig is a skeleton foundation; deformation weights,
facial rigging, and production animation are later milestones.

# Home With Friends

A first-person 3D game that mixes tower defense, FPS combat, and round-based zombie survival in the style of Call of Duty Zombies. The player is inside a house, has weapons to defend themselves, and can build and upgrade defenses throughout the home.

## Game type

- First-person 3D
- Hybrid of tower defense, FPS, and round-based zombie survival (Call of Duty Zombies style)
- The player is inside a house and has weapons to defend themselves
- Stronger tower defense layer than traditional Call of Duty Zombies: defenses inside the house can be built and upgraded
- Tower defense mechanics are refined beyond zombies only spawning from fixed points

## Visual direction

- Cartoonish / toon-shaded, Plants vs Zombies-like — not super realistic
- Cartoonish zombies, defenses, and weapons (for example, a big squeaky hammer as a melee weapon)
- Clean shapes, flat colors, and bold silhouettes
- Godot toon shading via simple materials and minimal lighting

## Tooling

### Game engine: Godot with GDScript

- Free and open source
- The project is text files and folders, so an AI agent can read, write, and edit every scene, script, and asset directly
- GDScript reads like Python
- Headless mode for terminal-driven testing and exports

### 3D modeling and rendering: Blender

- Free and scriptable end-to-end via its Python API
- Exports natively into Godot formats for meshes, animations, and materials
- Used for characters, house interior, props, rigging, and animation

## Key technical flag

Tower defense in first person means camera and navigation are critical. Enemies must path through the house toward objectives, and the player must see enough space to place and upgrade defenses. This should be prototyped earliest, because it shapes house layout design.

## Division of labor

The human steers creative direction only and is not involved in programming nitty-gritty. The AI agent builds the game end to end.

## Status

Design and tooling decisions are recorded here. The Godot 4.8 project is scaffolded with a first-person placeholder scene.

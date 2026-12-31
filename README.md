# Window sash

An adjustable wooden window sash for Blender: a frame of small panes with moulded bars, putty and pegged corners.

![A six-pane sash](images/preview.jpg)

- **Any number of panes,** at any size
- **Properly made:** moulded bars inside, sloping putty outside, and pegs through the joints
- **Glass included,** or leave it out
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Window sash.blend`, or append the **Window sash** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Give it materials. These go with it: [Aged pine](https://github.com/StoryUniverseStudio/wood-pine-aged) or [Pine wood](https://github.com/StoryUniverseStudio/wood-pine) for the wood, [Window glass](https://github.com/StoryUniverseStudio/window-glass), and [Limewash](https://github.com/StoryUniverseStudio/limewash) for the putty.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Panes across, Panes high | How many panes |
| Pane width, Pane height | The part you can see through |
| Glass panes | Turn it off for an empty frame |
| Side, Top, Bottom and Bar width, Depth | The sizes of the wood |
| Horns | How far the sides run past the top or bottom |
| Pegs | Wooden pegs through the corners |
| Seed | A different sash for each number |
| Unevenness, Edge wear, Knocks, Dirt | How old and used it is |
| Wood, End grain, Putty, Glass | The materials |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "sash-6-panes:Hero"
```

| Piece | For |
|---|---|
| Sash, 6 panes | The lower half of a 9 over 6 window |
| Sash, 9 panes | The upper half |
| Sash, 4 panes | Small windows |
| Fixed light, 4 panes in a row | Over a door |

Names, sizes and origins match at every level, so you can swap one level for another.

| Level | Faces on Sash, 6 panes |
||---|---|
| Hero | 105,790 |
| Standard | 2,346 |
| Background | 230 |

![Moulded bars and wavy glass, close up](images/close-up.jpg)

![From outside, with putty round the panes](images/outside.jpg)

For a complete window with its frame, see [Sash window](https://github.com/StoryUniverseStudio/sash-window).

Its design is original, in the plain style of about 1800.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pine in these pictures is [Pine wood](https://github.com/StoryUniverseStudio/wood-pine), made from the textures below.

They were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Pine boards | Wood 098 | [ambientCG](https://ambientcg.com/a/Wood098) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-098) | [8K JPG](https://ambientcg.com/get?file=Wood098_8K-JPG.zip) |
| Board ends | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.0:** first version

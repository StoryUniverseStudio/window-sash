# Window sash: notes for AI agents

An adjustable wooden window sash for Blender: a frame of small panes with moulded bars, putty and pegged corners. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Window sash.blend` | The adjustable model. The node group is called `Window sash` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Window sash.blend", link=False) as (src, dst):
    dst.node_groups = ["Window sash"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Window sash", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Panes across": 2, "Panes high": 3, "Pane width": 0.2, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Origin:** the middle of the bottom edge. X runs across, and Z is up.
- **The putty faces +Y,** which is outdoors. The moulding faces -Y.
- **Separate closed pieces in one mesh:** the frame, bars, pegs, putty and each pane.
- **Attributes:** `wear`, `cavity` and `grime`, on points, 0 to 1.
- **Materials:** four slots, `Wood`, `End grain`, `Putty` and `Glass`. The files hold plain placeholders on purpose.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `window-sash/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.

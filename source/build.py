"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

Edit the shape in window_sash.py, or the ready-made sizes below. Don't edit the ready-made files by hand.
"""
import bpy, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE)); sys.path.insert(0, HERE)
import window_sash as model

NAME = 'Window sash'
MATERIALS = {'Wood': ((.42, .28, .16), 0, .6), 'End grain': ((.30, .19, .10), 0, .7), 'Putty': ((.55, .52, .45), 0, .8), 'Glass': ((.75, .85, .82), 0, .05)}   # socket: (base colour, metallic, roughness), plain placeholders only   # socket: (base colour, metallic, roughness), plain placeholders only
DEFAULT = {}
ALL = ('Hero', 'Standard', 'Background')
READY_MADE = [   # name, settings, levels
    ('Sash, 6 panes', dict(), ALL),
    ('Sash, 9 panes', dict(Panes_high=3, Top_width=.045, Bottom_width=.032), ALL),
    ('Sash, 4 panes', dict(Panes_across=2), ALL),
    ('Fixed light, 4 panes in a row', dict(Panes_across=4, Panes_high=1, Bottom_width=.045, Top_width=.045), ALL),
]
FILES = [(l, l, lambda n: True) for l in ALL]   # file suffix, level, which ready-made pieces


HOLES = {}   # name: how many holes Hero has, so one can't go missing at Standard


def check(me, name):   # every separate piece has to be closed, and the right way out
    n, e = len(me.vertices), np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); lab = np.arange(n)
    while True:   # finds the separate pieces
        old = lab.copy(); low = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); np.minimum.at(lab, lab[e[:, 0]], low); np.minimum.at(lab, lab[e[:, 1]], low); lab = lab[lab]
        if (lab == old).all(): break
    ids, lab = np.unique(lab, return_inverse=True); le = np.empty(len(me.loops), int); me.loops.foreach_get('edge_index', le); gaps = int((np.bincount(le, minlength=len(me.edges)) != 2).sum())
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); mid = np.stack([np.bincount(lab, co[:, k]) for k in range(3)], 1) / np.bincount(lab)[:, None]; co = co - mid[lab]
    vol = np.bincount(lab[t[:, 0]], (co[t[:, 0]] * np.cross(co[t[:, 1]], co[t[:, 2]])).sum(1) / 6, minlength=len(ids)); holes = len(ids) - (n - len(me.edges) + len(me.polygons)) // 2
    if gaps or (vol <= 0).any(): sys.exit(f'{name} is not closed: {gaps} gaps, and {int((vol <= 0).sum())} pieces inside out')
    return len(ids), holes, vol.sum() * 1e6


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.unit_settings.length_unit = 'MILLIMETERS'; mats = {}
    for n, (c, metal, rough) in MATERIALS.items():
        m = bpy.data.materials.new(n); m.use_nodes = True; m.diffuse_color = (*c, 1); b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; mats[n] = m
    return s, mats


def save(suffix=''):
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f'{NAME}{suffix}.blend'), compress=True, relative_remap=True)


sockets = lambda mats: {n.replace(' ', '_'): m for n, m in mats.items()}
s, mats = fresh(); g = model.build(); g.asset_mark()
o = model.new(NAME, g, s.collection, Detail='Standard', **sockets(mats), **DEFAULT); o.asset_mark(); save()
for suffix, level, wanted in FILES:
    s, mats = fresh(); g = model.build(); col = bpy.data.collections.new('Window sashes'); s.collection.children.link(col); y = 0
    for i, (n, settings, levels) in enumerate(READY_MADE):
        if level not in levels or not wanted(n): continue
        k = {'Seed': i + 1, **settings}; o = model.new(n, g, col, Detail=level, **sockets(mats), **k); bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        order = [next((i for i, x in enumerate(mats.values()) if x == m), 0) for m in me.materials]; idx = [order[p.material_index] if order else 0 for p in me.polygons]
        o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); me.name = n; me.materials.clear(); [me.materials.append(m) for m in mats.values()]
        me.polygons.foreach_set('material_index', idx); me.uv_layers.active = me.uv_layers['UVMap']; me.update()
        pieces, holes, vol = check(me, n)
        o.location = (0, y, 0); y += max(o.dimensions.y, .02) + .03; o.asset_mark()
        print('BAKED', level, n, len(me.polygons), 'faces', [round(v * 1000, 1) for v in o.dimensions], 'mm,', pieces, 'pieces,', holes, 'holes,', f'volume {vol:.2f} cm3', 'INVALID' if me.validate() else 'ok')
        if level != 'Background' and HOLES.setdefault(n, holes) != holes: sys.exit(f'{n} has a different number of holes at {level}')
    for x in list(bpy.data.node_groups): bpy.data.node_groups.remove(x)
    save(f' - {suffix}')

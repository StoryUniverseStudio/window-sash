"""Builds the Window sash node group: a wooden frame of small glass panes, with moulded bars, putty and pegs. Imported by build.py."""
import bpy, math
from mathutils import Vector

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def build():
    g, I, S = group('Window sash')
    p = I.new_panel('Panes'); S(p, 'Panes across', 'Int', 3, 1, 12); S(p, 'Panes high', 'Int', 2, 1, 12); S(p, 'Pane width', 'Float', .197, .05, 1.2, 'DISTANCE', 'The part you can see through'); S(p, 'Pane height', 'Float', .248, .05, 2., 'DISTANCE', 'The part you can see through'); S(p, 'Glass panes', 'Bool', True)
    p = I.new_panel('Frame'); S(p, 'Side width', 'Float', .045, .02, .2, 'DISTANCE'); S(p, 'Top width', 'Float', .032, .02, .2, 'DISTANCE'); S(p, 'Bottom width', 'Float', .070, .02, .3, 'DISTANCE'); S(p, 'Bar width', 'Float', .018, .012, .06, 'DISTANCE', 'The thin bars between panes'); S(p, 'Depth', 'Float', .034, .022, .08, 'DISTANCE'); S(p, 'Horns', 'Float', 0., 0, .2, 'DISTANCE', 'How far the sides run past the top'); S(p, 'Pegs', 'Bool', True, tip='The wooden pins that hold the corners together')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different sash for each number'); S(p, 'Unevenness', 'Float', .5, 0, 1, 'FACTOR', 'Planed by hand'); S(p, 'Edge wear', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Knocks', 'Float', .4, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .5, 0, 1, 'FACTOR', 'In the corners of the glass and the joints')
    p = I.new_panel('Materials'); [S(p, n, 'Material') for n in ('Wood', 'End grain', 'Putty', 'Glass')]
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); fl = lambda v: m('FLOOR', v); eq = lambda a, b: m('COMPARE', a, b, .25)
    n, k, pw, ph, bw, D = (gi[x] for x in ('Panes across', 'Panes high', 'Pane width', 'Pane height', 'Bar width', 'Depth')); w = mul(bw, .5); f = mul(w, .36); y0 = gi['Bottom width']; see_w = add(mul(n, pw), mul(sub(n, 1.), bw)); see_h = add(mul(k, ph), mul(sub(k, 1.), bw)); y1 = add(y0, see_h); H = add(y1, gi['Top width']); G = mul(D, .36); deep = mn(mul(sub(w, f), 1.25), mul(D, .35)); lap = sub(w, f); KEYS = 16
    def rint(i, seed, a=0., b=1.):   # a random number for each bar
        r = q.N('FunctionNodeRandomValue', data_type='FLOAT'); s = [x for x in r.inputs if x.type == 'VALUE']; s[0].default_value = a; s[1].default_value = b; q.L(add(mul(i, 1.), seed), r.inputs['ID']); q.L(gi['Seed'], r.inputs['Seed']); return [x for x in r.outputs if x.type == 'VALUE'][0]
    def section(back):   # corners of the bar: up the right side, moulded, then down the left. The room side is +z. `back` is where a square left side ends, or None for a bar with glass on both sides
        arc = [(add(f, mul(sub(w, f), math.cos(a))), add(sub(D, deep), mul(sub(deep, .0012), math.sin(a)))) for a in (0., .42, .85, 1.25)]; right = [(f, 0.), (w, G), *arc, (f, sub(D, .0012)), (sub(f, .0002), D)]
        if back is None: return right + [(mul(x, -1.), z) for x, z in right[::-1]]
        c = .0016; at = lambda v: add(back, v); return right + [(at(c), D), (at(c * .3), sub(D, c * .3)), (at(0.), sub(D, c)), (at(0.), mul(D, .66)), (at(0.), mul(D, .33)), (at(0.), c), (at(c * .3), c * .3), (at(c), 0.)]
    def bars(count, a0, a1, back, put, seed, thin):   # `put` turns a place across, along and through the bar into a place on the sash
        rings = add(pick(lvl, cl(m('ROUND', div(sub(a1, a0), .0035)), 4., 420.), cl(m('ROUND', div(sub(a1, a0), .06)), 1., 40.), 1.), 0.); fine = pick(lvl, 5., 1., 1.); around = mul(fine, float(KEYS)); cy = q.N('GeometryNodeMeshCylinder', fill_type='NGON'); q.L(around, cy.inputs['Vertices']); q.L(rings, cy.inputs['Side Segments'])
        ln = q.N('GeometryNodeMeshLine'); q.put(count, ln.inputs['Count']); pts, C = q.keep(ln.outputs[0], dict(i=q.index())); geo, K = q.keep(cy.outputs[0], dict(v=q.index())); ins = q.N('GeometryNodeInstanceOnPoints'); q.L(pts, ins.inputs['Points']); q.L(geo, ins.inputs['Instance']); re = q.N('GeometryNodeRealizeInstances'); q.L(ins.outputs[0], re.inputs[0]); i = C['i']; ring = fl(div(add(K['v'], .01), around)); s0 = sub(K['v'], mul(ring, around)); s = div(s0, fine); lo = fl(add(s, .001)); mixd = sub(s, lo); hi = m('FLOORED_MODULO', add(lo, 1.), float(KEYS))
        keys = section(back); look = lambda j, a: pick(j, *(p[a] for p in keys)); px, pz = (add(mul(look(lo, a), sub(1., mixd)), mul(look(hi, a), mixd)) for a in (0, 1)); t = div(ring, rings); a = add(a0, mul(sub(a1, a0), t)); mark = (.6, .1, 0., 0., 0., 0., .4, 1.) + ((1., .4, 0., 0., 0., 0., .1, .6) if back is None else (.6, 1., .6, 0., 0., .6, 1., .6)); rub = add(mul(pick(lo, *mark), sub(1., mixd)), mul(pick(hi, *mark), mixd)); quirk = eq(s, 6.)
        z = add(mul(D, .5), mul(sub(pz, mul(D, .5)), 1. - thin)); own = add(rint(i, seed), 0.); geo, F = q.keep(re.outputs[0], dict(i=i, s=s, s0=s0, a=a, t=t, px=px, pz=pz, rub=rub, quirk=quirk, own=own)); geo = q.move(geo, put(F['i'], F['px'], F['a'], mul(z, 1.)))
        here = sep(q.here()); nr = sep(q.normal()); geo, N3 = q.keep(geo, dict(x=nr[0], y=nr[1], z=nr[2], hx=here[0], hy=here[1], hz=here[2])); at = (N3['hx'], N3['hy'], N3['hz']); wood = q.gt(F['pz'], add(G, .0005)); off = mul(F['own'], 9.)
        wave = mul(noise(tuple(add(v, off) for v in at), 26., 3., seed), gi['Unevenness'], .00035, pick(lvl, 1., 1., 0.)); dent = mul(cl(mul(sub(noise(at, 21., 2., seed + 3.), .62), 2.4)), F['rub'], gi['Knocks'], -.0021, hero); rough = mul(noise((at[0], at[1], at[2]), 210., 3., seed + 5.), .00010, hero); inner = mul(q.gt(F['t'], .0005), q.lt(F['t'], .9995)); push = mul(add(wave, dent, rough), inner); geo = q.move(geo, xyz(*(add(v, mul(push, N3[e])) for v, e in zip(at, 'xyz'))))
        cap = add(q.lt(q.on_face(F['t']), 1e-5), q.gt(q.on_face(F['t']), 1. - 1e-5)); fs = q.on_face(F['s']); last = q.gt(F['s0'], sub(around, 1.5)); first = q.lt(F['s0'], .5); wrap = mul(q.gt(q.on_face(first), .4), q.gt(q.on_face(last), .4)); putty = mul(sub(1., wrap), sub(1., mn(cap, 1.)), mn(add(mul(q.gt(fs, 0.), q.lt(fs, 1.)), mul(q.gt(fs, 14.), 1. if back is None else 0.)), 1.))
        left = q.gt(F['s'], 7.5); end = mul(f, -1.) if back is None else add(back, .0016); V = q.sw(left, sub(F['pz'], F['px']), sub(mul(D, 2.), add(F['pz'], F['px']))); V = q.sw(mul(wrap, first), V, add(sub(mul(D, 2.), end), sub(f, end))); U = add(F['a'], mul(F['own'], 7.)); V = add(V, mul(F['own'], 5.)); c = mn(cap, 1.)
        joint = add(q.gauss(div(sub(F['a'], add(a0, lap)), .0025)), q.gauss(div(sub(F['a'], sub(a1, lap)), .0025))); patch = cl(add(.55, mul(noise(at, 38., 4., 11.), .7)))
        vals = dict(wear=mul(F['rub'], gi['Edge wear'], patch), cavity=cl(mul(gi['Dirt'], add(mul(F['quirk'], .7), mul(joint, 0. if seed == 10 else .8)))), grime=cl(mul(gi['Dirt'], add(.12, mul(joint, .5), mul(q.gauss(div(sub(at[1], y0), .012)), .4)), patch)))
        return q.paint(q.paint(q.paint(dress(geo, xyz(q.sw(c, U, add(.225, F['px'])), q.sw(c, V, add(.20, F['pz'])), 0.), **vals), 'Wood'), 'End grain', c), 'Putty', putty)
    def dress(geo, uv, **vals):
        geo = q.store(geo, 'UVMap', uv, 'FLOAT2', 'CORNER')
        for name in ('wear', 'cavity', 'grime'): geo = q.store(geo, name, add(mul(sep(q.here())[0], 0.), vals.get(name, 0.)))
        return geo
    side = add(mul(see_w, .5), w); back = lambda wide: sub(w, wide); flip = lambda i: sub(1., mul(i, 2.)); mid_x = lambda col: add(mul(see_w, -.5), mul(col, add(pw, bw)), mul(pw, .5)); bar_y = lambda row: add(y0, mul(add(row, 1.), ph), mul(add(row, .5), bw)); half = mul(H, .5)
    def upright(i, x, a, z): s = flip(i); return xyz(mul(s, add(mul(side, -1.), x)), a, z)
    # the right side is the left one turned over, so it runs the other way
    parts = [bars(2., mul(gi['Horns'], 0.), add(H, gi['Horns']), back(gi['Side width']), lambda i, x, a, z: xyz(mul(flip(i), add(mul(side, -1.), x)), q.sw(i, a, sub(add(H, gi['Horns']), a)), z), 10, 0.)]
    reach = add(mul(see_w, .5), lap); parts.append(bars(1., mul(reach, -1.), reach, back(gi['Bottom width']), lambda i, x, a, z: xyz(mul(a, -1.), add(sub(y0, w), x), z), 20, .010)); parts.append(bars(1., mul(reach, -1.), reach, back(gi['Top width']), lambda i, x, a, z: xyz(a, sub(add(y1, w), x), z), 30, .010))
    parts.append(bars(sub(n, 1.), sub(y0, lap), add(y1, lap), None, lambda i, x, a, z: xyz(add(mid_x(i), mul(add(pw, bw), .5), x), a, z), 40, .018)); long = add(mul(pw, .5), lap); parts.append(bars(mul(n, sub(k, 1.)), mul(long, -1.), long, None, lambda i, x, a, z: xyz(sub(mid_x(sub(i, mul(fl(div(add(i, .01), n)), n))), a), add(bar_y(fl(div(add(i, .01), n))), x), z), 50, .026))
    # panes, let 4 mm into the wood all round
    cu = q.N('GeometryNodeMeshCube'); cu.inputs[0].default_value = (1., 1., 1.); q.L(pick(lvl, 26., 9., 2.), cu.inputs[1]); q.L(pick(lvl, 32., 11., 2.), cu.inputs[2]); cu.inputs[3].default_value = 2; ln = q.N('GeometryNodeMeshLine'); q.L(mul(n, k, gi['Glass panes']), ln.inputs['Count']); pts, C = q.keep(ln.outputs[0], dict(i=q.index())); ins = q.N('GeometryNodeInstanceOnPoints'); q.L(pts, ins.inputs['Points']); geo, P = q.keep(cu.outputs[0], dict(x=sep(q.here())[0], y=sep(q.here())[1], z=sep(q.here())[2])); q.L(geo, ins.inputs['Instance']); re = q.N('GeometryNodeRealizeInstances'); q.L(ins.outputs[0], re.inputs[0])
    i = C['i']; row = fl(div(add(i, .01), n)); col = sub(i, mul(row, n)); X = mul(P['x'], add(pw, .008)); Y = mul(P['y'], add(ph, .008)); tilt = add(mul(P['x'], rint(i, 71, -.0011, .0011)), mul(P['y'], rint(i, 72, -.0011, .0011))); lie = add(G, .0011, mul(P['z'], .0018), tilt); edge = mn(sub(mul(pw, .5), q.ab(X)), sub(mul(ph, .5), q.ab(Y))); low = cl(sub(.55, P['y'])); geo, E = q.keep(re.outputs[0], dict(edge=edge, u=add(X, rint(i, 73, 0., 9.)), v=add(Y, rint(i, 74, 0., 9.)), low=low))
    geo = q.move(geo, xyz(add(mid_x(col), X), add(y0, mul(ph, .5), mul(row, add(ph, bw)), Y), lie)); parts.append(q.paint(dress(geo, xyz(E['u'], E['v'], 0.), grime=cl(mul(gi['Dirt'], add(.18, mul(q.gauss(div(mx(E['edge'], 0.), .016)), add(.5, E['low'])))))), 'Glass'))
    # pegs through the four corners
    cy = q.N('GeometryNodeMeshCylinder', fill_type='NGON'); q.L(pick(lvl, 28., 10., 6.), cy.inputs['Vertices']); cy.inputs['Radius'].default_value = .0044; q.L(add(D, .0009), cy.inputs['Depth']); ln = q.N('GeometryNodeMeshLine'); q.L(mul(gi['Pegs'], 4.), ln.inputs['Count']); ix = sub(q.index(), mul(fl(mul(add(q.index(), .01), .5)), 2.)); iy = fl(mul(add(q.index(), .01), .5)); pts = q.move(ln.outputs[0], xyz(mul(flip(ix), add(mul(see_w, .5), mul(gi['Side width'], .52))), q.sw(iy, mul(y0, .5), add(y1, mul(gi['Top width'], .5))), mul(D, .5))); ins = q.N('GeometryNodeInstanceOnPoints'); q.L(pts, ins.inputs['Points']); q.L(cy.outputs[0], ins.inputs['Instance']); re = q.N('GeometryNodeRealizeInstances'); q.L(ins.outputs[0], re.inputs[0]); h = sep(q.here()); parts.append(q.paint(dress(re.outputs[0], xyz(add(.225, mul(sub(h[0], mul(m('SIGN', h[0]), add(mul(see_w, .5), mul(gi['Side width'], .52)))), 1.)), add(.225, mul(h[1], .02)), 0.), cavity=.35, grime=.3), 'End grain'))
    geo = join(q, *parts); h = sep(q.here()); geo = q.move(geo, xyz(h[0], sub(mul(D, .5), h[2]), h[1])); q.finish(geo, q.gt(D, 0.), .62); menu.default_value = 'Hero'; return g

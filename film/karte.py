"""Eroeffnungsfilm: vernetzte Karte, Kameraflug hinein, herum und hinaus.
Aufruf: Blender -b --python karte.py -- art=wm|mlb hoch=0|1 (still=t1,t2 | film=a-b) B=breite SA=samples ziel=ordner"""
import bpy, json, math, os, sys
from mathutils import Vector, Matrix
A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:]); G = lambda k, d: type(d)(A.get(k, d))
HIER = os.path.dirname(os.path.abspath(__file__)); ART = G('art', 'wm'); HOCH = G('hoch', 0); WM = ART == 'wm'; FPS = 25; ENDE = 10.
D = json.load(open(f'{HIER}/{ART}.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def lin(h): h = h.lstrip('#'); f = lambda c: c/12.92 if c <= .04045 else ((c + .055)/1.055)**2.4; return (*[f(int(h[i:i + 2], 16)/255) for i in (0, 2, 4)], 1)
def mat(name, farbe, rau=.4, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(farbe); b.inputs['Roughness'].default_value = rau
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m
def rasen():
    """gemaehte Bahnen, Halme als Rauschen in Farbe und Relief"""
    m = mat('rasen', '#3f8a35', .75, Specular_IOR_Level=.25); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = nt.nodes['Principled BSDF']
    c = N('ShaderNodeTexCoord'); r = N('ShaderNodeMapping'); r.inputs['Rotation'].default_value = (0, 0, math.radians(38)); L(c.outputs['Object'], r.inputs[0])
    s = N('ShaderNodeSeparateXYZ'); L(r.outputs[0], s.inputs[0]); w = N('ShaderNodeMath'); w.operation = 'SINE'; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 15.; L(s.outputs[0], mu.inputs[0]); L(mu.outputs[0], w.inputs[0])
    ra = N('ShaderNodeValToRGB'); e = ra.color_ramp.elements; e[0].position = .46; e[0].color = lin('#2f7a2c'); e[1].position = .54; e[1].color = lin('#57a544'); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; L(w.outputs[0], mr.inputs[0]); L(mr.outputs[0], ra.inputs[0])
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 260; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .75; L(c.outputs['Object'], n.inputs['Vector'])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs['Factor'].default_value = .75; L(ra.outputs[0], mx.inputs['A']); L(n.outputs['Color'], mx.inputs['B']); hs = N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.05; L(mx.outputs['Result'], hs.inputs['Color']); 
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 70; n2.inputs['Detail'].default_value = 8; n2.inputs['Roughness'].default_value = .8; L(c.outputs['Object'], n2.inputs['Vector']); r2 = N('ShaderNodeMapRange'); r2.inputs[1].default_value = .35; r2.inputs[2].default_value = .65; r2.inputs[3].default_value = .62; r2.inputs[4].default_value = 1.3; L(n2.outputs['Fac'], r2.inputs[0]); L(r2.outputs[0], hs.inputs['Value'])
    ge = N('ShaderNodeNewGeometry'); sz = N('ShaderNodeSeparateXYZ'); L(ge.outputs['True Normal'], sz.inputs[0]); st = N('ShaderNodeMapRange'); st.inputs[1].default_value = .35; st.inputs[2].default_value = .6; L(sz.outputs[2], st.inputs[0])
    er = N('ShaderNodeValToRGB'); er.color_ramp.elements[0].position = .35; er.color_ramp.elements[0].color = lin('#5b3218'); er.color_ramp.elements[1].position = .65; er.color_ramp.elements[1].color = lin('#9a5a2c'); L(n2.outputs['Fac'], er.inputs[0])
    m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; L(st.outputs[0], m2.inputs['Factor']); L(er.outputs[0], m2.inputs['A']); L(hs.outputs[0], m2.inputs['B']); L(m2.outputs['Result'], b.inputs['Base Color'])
    bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .9; bu.inputs['Distance'].default_value = .02; L(n.outputs['Fac'], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); return m
def licht(name, farbe, kraft):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(farbe); b.inputs['Emission Color'].default_value = lin(farbe); b.inputs['Emission Strength'].default_value = kraft; b.inputs['Roughness'].default_value = .3; return m
def obj(name, data, m=None):
    o = bpy.data.objects.new(name, data); S.collection.objects.link(o)
    if m: data.materials.append(m)
    return o
WURZEL = obj('karte', None)
def platte(name, ringe, dicke, m, z=0., kante=.006):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = dicke/2 - kante; cu.bevel_depth = kante; cu.bevel_resolution = 3
    for p in ringe: s = cu.splines.new('POLY'); s.points.add(len(p) - 1); s.points.foreach_set('co', [w for x, y in p for w in (x, y, 0, 1)]); s.use_cyclic_u = True
    o = obj(name, cu, m); o.location.z = z - dicke/2; o.parent = WURZEL; return o
def linie(name, pts, r, m, zyk=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True; s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); s.points.foreach_set('co', [w for p in pts for w in (*p, 1)]); s.use_cyclic_u = zyk
    o = obj(name, cu, m); o.parent = WURZEL; return o
O = {k: Vector((*v, 0)) for k, v in D['orte'].items()}
HG = '#F4F2EC' if WM else '#E9EEF5'
if WM:
    F = {'us': mat('us', '#1747d8', .38, Specular_IOR_Level=.3, Coat_Weight=.18, Coat_Roughness=.12), 'ca': mat('ca', '#e5352b', .38, Specular_IOR_Level=.3, Coat_Weight=.18, Coat_Roughness=.12), 'mx': mat('mx', '#0c8f4f', .38, Specular_IOR_Level=.3, Coat_Weight=.18, Coat_Roughness=.12)}
    HO = {'us': .17, 'ca': .13, 'mx': .13}
else: F = {'us': rasen(), 'ca': mat('ca', '#0d2c66', .4, Specular_IOR_Level=.3, Coat_Weight=.15)}; HO = {'us': .17, 'ca': .10}
for k, ps in D['laender'].items():
    for i, p in enumerate(ps): platte(f'{k}{i}', p, HO[k], F[k], 0 if k == 'us' else (-.02 if WM else -.05))
if WM: BAHN = [licht('b0', '#b5e655', .55), licht('b1', '#8fe8d9', .55), licht('b2', '#ffffff', .7), licht('b3', '#f2e84b', .55)]
else:
    BAHN = [licht('b0', '#ffffff', .6), licht('b1', '#d50f35', .45), licht('b2', '#ffffff', .6), licht('b3', '#ffc72c', .5), licht('b4', '#0b2a63', .1)]
    kr = mat('kreide', '#f4f6f2', .9)
    for g in D['grenzen']:
        if all(p[1] < 2 for p in g): linie('grenze', [(x, y, .0015) for x, y in g], .0022, kr)
# Orte: WM Zylinder, MLB Base auf Sandkreis
weiss = mat('weiss', '#ffffff', .35, Coat_Weight=.4); sand = mat('sand', '#b5652f', .9); dunkel = mat('dunkel', '#101014', .3, Coat_Weight=.5)
def dreh(name, r, h, m, ort, n=48, z=0., rot=0., kante=.004):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = h/2; cu.bevel_depth = kante; cu.bevel_resolution = 3; s = cu.splines.new('POLY'); s.points.add(n - 1)
    for i in range(n): a = 2*math.pi*i/n + rot; s.points[i].co = (r*math.cos(a), r*math.sin(a), 0, 1)
    s.use_cyclic_u = True; o = obj(name, cu, m); o.location = (ort.x, ort.y, z + h/2 + kante); o.parent = WURZEL; return o
for k in D['stadien']:
    if WM: dreh('ring', .044, .012, dunkel, O[k]); dreh('pin', .030, .03, weiss, O[k])
    else: dreh('sand', .058, .0005, sand, O[k], kante=.0015); dreh('base', .030, .014, weiss, O[k], 4, .002, math.radians(0), .004)
if WM:
    for k in O:
        if k not in D['stadien']: dreh('camp', .013, .012, weiss, O[k], 24)
# Reisen als Boegen, wachsen in der Reihenfolge der Saison
wege = []
for i, (a, b, t) in enumerate(D['wege']):
    p, q = O[a], O[b]; d = (q - p).length; h = .10 + .20*d; n = 40; seit = Vector((-(q - p).y, (q - p).x, 0))*(.05 if i % 2 else -.05)
    pts = [p.lerp(q, u/n) + seit*4*(u/n)*(1 - u/n) + Vector((0, 0, .02 + h*4*(u/n)*(1 - u/n))) for u in range(n + 1)]
    o = linie('weg', [tuple(x) for x in pts], .0042 if WM else .0021, BAHN[(i*7) % 4] if WM else BAHN[(i*7) % 5]); wege.append((o.data, t))
# Boden, Licht
bo = mat('boden', HG, .55, Specular_IOR_Level=.3); me = bpy.data.meshes.new('boden'); g = 60; me.from_pydata([(-g, -g, -.42), (g, -g, -.42), (g, g, -.42), (-g, g, -.42)], [], [(0, 1, 2, 3)]); obj('boden', me, bo).is_shadow_catcher = True
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[0].default_value = lin(HG); bg.inputs[1].default_value = .66
_n = nt.nodes.new; _l = nt.links.new; lp = _n('ShaderNodeLightPath'); b2 = _n('ShaderNodeBackground'); b2.inputs[0].default_value = lin(HG); b2.inputs[1].default_value = 1.; mxs = _n('ShaderNodeMixShader'); _l(lp.outputs['Is Camera Ray'], mxs.inputs[0]); _l(bg.outputs[0], mxs.inputs[1]); _l(b2.outputs[0], mxs.inputs[2]); _l(mxs.outputs[0], nt.nodes['World Output'].inputs[0])
def flaeche(ort, ziel, gr, kraft, farbe='#ffffff'):
    l = bpy.data.lights.new('f', 'AREA'); l.size = gr; l.energy = kraft; l.color = lin(farbe)[:3]; o = obj('f', l); o.location = ort; o.visible_glossy = False; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
flaeche((-4, 5, 6), (0, 0, 0), 3.2, 330, '#fff4e2'); flaeche((6, -2, 4), (0, 0, 0), 5, 90, '#dfeaff')
# Zeit
def weich(t, a, b): q = max(0, min(1, (t - a)/(b - a))); return q*q*q*(q*(q*6 - 15) + 10)
def bahn(ks, t):
    """monotone kubische Bahn durch (zeit, werte...)"""
    ts = [k[0] for k in ks]; t = max(ts[0], min(ts[-1], t)); i = next((i for i in range(len(ts) - 1) if t <= ts[i + 1]), len(ts) - 2); out = []
    h = [ts[j + 1] - ts[j] for j in range(len(ts) - 1)]; u = (t - ts[i])/h[i]
    for c in range(1, len(ks[0])):
        y = [k[c] for k in ks]; d = [(y[j + 1] - y[j])/h[j] for j in range(len(h))]; m = [0]*len(y)
        for j in range(1, len(y) - 1):
            if d[j - 1]*d[j] > 0: w1, w2 = 2*h[j] + h[j - 1], h[j] + 2*h[j - 1]; m[j] = (w1 + w2)/(w1/d[j - 1] + w2/d[j])
        out.append((2*u**3 - 3*u*u + 1)*y[i] + (u**3 - 2*u*u + u)*h[i]*m[i] + (3*u*u - 2*u**3)*y[i + 1] + (u**3 - u*u)*h[i]*m[i + 1])
    return out
zi = O['NYNJ'] if WM else O['NYY']; ka = bpy.data.cameras.new('k'); K = obj('k', ka); S.camera = K; ka.sensor_fit = 'HORIZONTAL'; ka.dof.use_dof = True
mx = 0. ; my = -.15 if WM else .15
#        zeit  ziel x,y,z            abstand hoehenwinkel drehung  brennweite  kartendrehung kartenkippung
if not HOCH: ZUG = [(0,   mx, my, 0,            7.9, 64, -10,  42),
       (3.0, mx + .15, my, 0,        6.7, 48,  5,  42),
       (5.0, zi.x - .10, zi.y - .02, .08, 1.0, 18, 42,  32),
       (6.4, zi.x - .45, zi.y - .15, .10, 1.7, 26, 120, 32),
       (10., 0, (.62 if WM else .85), 0, (8.9 if WM else 7.6), (31 if WM else 27), 356, 40)]
else: ZUG = [(0,   mx + .15, my, 0,      7.6, 66, -8, 42),
       (3.0, mx + .1, my, 0,        6.9, 54, 5,  42),
       (5.0, zi.x - .10, zi.y - .02, .12, 1.1, 24, 42, 34),
       (6.4, zi.x - .45, zi.y - .15, .15, 1.9, 32, 120, 34),
       (10., .22, .75, 0,           7.9, 40, 356, 42)]
def stelle(t):
    x, y, z, ab, hw, dr, mm = bahn(ZUG, t); hw, dr = math.radians(hw), math.radians(dr); zi_ = Vector((x, y, z)); p = zi_ + Vector((math.sin(dr)*math.cos(hw), -math.cos(dr)*math.cos(hw), math.sin(hw)))*ab
    K.location = p; K.rotation_euler = (zi_ - p).to_track_quat('-Z', 'Y').to_euler(); ka.lens = mm; ka.dof.focus_distance = ab; ka.dof.aperture_fstop = .8 if ab < 2.5 else .8 + (ab - 2.5)*.6; ka.clip_start = .01; ka.clip_end = 300
    for cu, t0 in wege: cu.bevel_factor_end = max(0.0001, weich(t, .25 + 3.0*t0, 1.05 + 3.0*t0)); 
r = S.render; b = G('B', 960 if not HOCH else 540); r.resolution_x = b; r.resolution_y = int(round(b*(16/9 if HOCH else 9/16)/2))*2; r.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for x in pr.devices: x.use = x.type != 'CPU'
c = S.cycles; c.device = 'GPU'; c.samples = G('SA', 48); c.use_adaptive_sampling = True; c.adaptive_threshold = G('schw', .06); c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.sample_clamp_indirect = 5; c.caustics_reflective = c.caustics_refractive = False
r.use_persistent_data = True; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; r.image_settings.file_format = 'PNG'; r.film_transparent = False; r.image_settings.color_mode = 'RGB'; r.use_motion_blur = bool(G('mb', 0)); r.motion_blur_shutter = .4
Z = A['ziel']; os.makedirs(Z, exist_ok=True); import time
def rechne(t, datei): T = time.time(); stelle(t); r.filepath = datei; bpy.ops.render.render(write_still=True); print('BILD', os.path.basename(datei), f'{time.time() - T:.1f}s', flush=True)
if 'still' in A:
    for t in A['still'].split(','): rechne(float(t), f"{Z}/{ART}_{'h' if HOCH else 'q'}_{float(t):05.2f}.png")
else:
    a, e = map(int, A['film'].split('-'))
    for i in range(a, e):
        f = f"{Z}/{i:04d}.png"
        if not os.path.exists(f): rechne(i/FPS, f)

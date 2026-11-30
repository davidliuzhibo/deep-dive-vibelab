"""深海潜航 0.8.0 (PICO 1130: 「操作台要仿真并重新设计」): the pilot desk's deck as a made thing — a slab of anodised
aluminium with eased edges and a rubber rim, three screens let into it behind machined bezels with glass and bolts, a
name plate over each screen, and a strip of six status windows along the near edge.

blender -b --factory-startup -P tools/build_console.py -- <textures dir> <out.glb>

In the desk's own frame (core.CabinLayout: x across, y up through the deck, z toward the player; the deck 1.2 x 0.05 x
0.42 m about its middle). Blender's y is -z of the desk, its z the desk's y. The screens' places are CabinLayout's."""
import bpy, bmesh, math, os, sys
a = sys.argv[sys.argv.index("--") + 1:]
tex, out = a[0], a[1]
W, T, D = 1.2, 0.05, 0.42
TOP = T / 2
SCREENS = [(-0.415, 0.0, 0.34, 0.29), (0.0, 0.0, 0.46, 0.29), (0.415, 0.0, 0.34, 0.29)]   # x, z toward the player, w, h
ANN = ["探照灯", "跟踪", "拍照", "采样", "电量低", "上浮"]
ANN_W, ANN_H, ANN_STEP, ANN_Z = 0.058, 0.022, 0.07, 0.181

bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, color=None, image=None, rough_image=None, metal=0.0, rough=0.5, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    if image:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(tex, image))
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        if emit > 0:
            m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    else:
        b.inputs["Base Color"].default_value = (*color, 1)
        if emit > 0:
            b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emit
    if rough_image:
        r = m.node_tree.nodes.new("ShaderNodeTexImage"); r.image = bpy.data.images.load(os.path.join(tex, rough_image)); r.image.colorspace_settings.name = "Non-Color"
        m.node_tree.links.new(r.outputs[0], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

M_AL = mat("anodised", image="anodised.jpg", rough_image="anodised_rough.jpg", metal=0.75, emit=0.10)
M_BEZEL = mat("machined", image="machined.jpg", metal=1.0, rough=0.3, emit=0.06)
M_RUBBER = mat("rubber", color=(0.018, 0.018, 0.02), rough=0.88)
M_GLASS = mat("glass", color=(0.008, 0.012, 0.016), rough=0.05, metal=0.0)
M_BOLT = mat("bolt", color=(0.42, 0.44, 0.46), metal=1.0, rough=0.35)

def P(x, y_up, z_toward):
    return (x, -z_toward, y_up)

def box(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0, uvscale=2.5, flat_uv=None):
    """A box in the desk's frame: x across, y up, z toward the player."""
    bm = bmesh.new()
    v = [bm.verts.new(P(x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES", profile=0.5)
    uv = bm.loops.layers.uv.new("UV")
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            c = l.vert.co
            if flat_uv is not None and n.z > 0.9:
                l[uv].uv = ((c.x - x0) / (x1 - x0), 1 - (-c.y - z0) / (z1 - z0)) if flat_uv else (0, 0)
            elif abs(n.z) > 0.6: l[uv].uv = (c.x * uvscale, c.y * uvscale)
            elif abs(n.x) > abs(n.y): l[uv].uv = (c.y * uvscale, c.z * uvscale)
            else: l[uv].uv = (c.x * uvscale, c.z * uvscale)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m)
    for p in me.polygons: p.use_smooth = False
    return ob

def hexbolt(name, x, z, y0, h=0.003, r=0.0048):
    bm = bmesh.new()
    lo = [bm.verts.new(P(x + r * math.cos(k * math.pi / 3), y0, z + r * math.sin(k * math.pi / 3))) for k in range(6)]
    hi = [bm.verts.new(P(x + r * math.cos(k * math.pi / 3), y0 + h, z + r * math.sin(k * math.pi / 3))) for k in range(6)]
    bm.faces.new(hi)
    for k in range(6): bm.faces.new([lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(M_BOLT)

# The slab and its rubber rim.
box("deck", -W / 2, W / 2, -TOP, TOP, -D / 2, D / 2, M_AL, bevel=0.006)
box("rim_front", -W / 2 - 0.014, W / 2 + 0.014, -0.017, 0.017, D / 2 - 0.004, D / 2 + 0.014, M_RUBBER, bevel=0.005)
box("rim_back", -W / 2 - 0.014, W / 2 + 0.014, -0.017, 0.017, -D / 2 - 0.014, -D / 2 + 0.004, M_RUBBER, bevel=0.005)
box("rim_left", -W / 2 - 0.014, -W / 2 + 0.004, -0.017, 0.017, -D / 2, D / 2, M_RUBBER, bevel=0.005)
box("rim_right", W / 2 - 0.004, W / 2 + 0.014, -0.017, 0.017, -D / 2, D / 2, M_RUBBER, bevel=0.005)
# The screens: glass let into the deck, a machined bezel round each, a bolt at each corner.
for k, (x, z, w, h) in enumerate(SCREENS):
    g = 0.004                       # the glass shows this far round the picture
    b = 0.013                       # the bezel's width
    box(f"glass{k}", x - w / 2 - g, x + w / 2 + g, TOP - 0.001, TOP + 0.004, z - h / 2 - g, z + h / 2 + g, M_GLASS)
    x0, x1, z0, z1 = x - w / 2 - g, x + w / 2 + g, z - h / 2 - g, z + h / 2 + g
    y0, y1 = TOP - 0.001, TOP + 0.011
    box(f"bezel{k}_n", x0 - b, x1 + b, y0, y1, z0 - b, z0, M_BEZEL, bevel=0.002, uvscale=6)
    box(f"bezel{k}_s", x0 - b, x1 + b, y0, y1, z1, z1 + b, M_BEZEL, bevel=0.002, uvscale=6)
    box(f"bezel{k}_w", x0 - b, x0, y0, y1, z0, z1, M_BEZEL, bevel=0.002, uvscale=6)
    box(f"bezel{k}_e", x1, x1 + b, y0, y1, z0, z1, M_BEZEL, bevel=0.002, uvscale=6)
    for sx in (-1, 1):
        for sz in (-1, 1):
            hexbolt(f"bolt{k}{sx}{sz}", x + sx * (w / 2 + g + b / 2), z + sz * (h / 2 + g + b / 2), y1)
    # Its name on a plate over it (the far strip of the deck).
    t = mat(f"title{k}", image=f"title_{k}.png", rough=0.6, emit=0.85)
    box(f"title{k}", x - 0.085, x + 0.085, TOP - 0.001, TOP + 0.0012, -0.199, -0.1775, t, flat_uv=True)
# The status windows along the near edge (dark; the game lights each when it is true: render.Cockpit).
for k, name in enumerate(ANN):
    x = (k - (len(ANN) - 1) / 2) * ANN_STEP
    t = mat(f"ann{k}", image=f"ann_off_{k}.png", rough=0.4, emit=0.9)
    box(f"ann{k}", x - ANN_W / 2, x + ANN_W / 2, TOP - 0.001, TOP + 0.0014, ANN_Z - ANN_H / 2, ANN_Z + ANN_H / 2, t, flat_uv=True)
box("ann_frame", -0.225, 0.225, TOP - 0.001, TOP + 0.0008, ANN_Z - 0.0155, ANN_Z + 0.0155, M_BEZEL, uvscale=6)
# Bolts along the deck's far and near edges.
for k in range(9):
    for z in (-D / 2 + 0.012, D / 2 - 0.012):
        if z > 0 and abs(-0.56 + 1.12 * k / 8) < 0.24: continue
        hexbolt(f"edge{k}{z > 0}", -0.56 + 1.12 * k / 8, z, TOP, h=0.0025, r=0.004)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_image_format="AUTO", export_jpeg_quality=88)
print("wrote", out)

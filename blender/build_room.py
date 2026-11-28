"""
Constrói o quarto isométrico (neon suave, livros, gatos, plantas e anime) do portfólio no Blender, salva quarto.blend e exporta room.glb.

Uso (dentro do Blender):  Scripting > Abrir este arquivo > Run Script
Uso (terminal):           blender --background --python build_room.py
                          (ou: python build_room.py  com o pacote `bpy` instalado)

Objetos importantes (o site procura por esses nomes):
  CRT_Screen   -> tela do computador (hover/click abre o desktop estilo XP)
  CRT_Body     -> carcaça do monitor (também ativa o hover)
  Poster_*     -> pôsteres; troque as imagens em ./textures
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "textures")
OUT_BLEND = os.path.join(HERE, "quarto.blend")
OUT_GLB = os.path.join(HERE, "..", "web", "assets", "room.glb")

random.seed(42)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col_root = scene.collection

W, D, H, T = 5.0, 5.0, 3.0, 0.2  # largura (x), profundidade (y), altura, espessura das paredes

# ---------------------------------------------------------------- materiais
_mats = {}


def mat(name, color, rough=0.6, metal=0.0, emit=None, strength=0.0, alpha=1.0, image=None):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    if image:
        img = bpy.data.images.load(os.path.join(TEX, image))
        img.pack()
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = img
        nt.links.new(tn.outputs["Color"], b.inputs["Base Color"])
        if emit:  # pôster levemente iluminado = textura também na emissão
            nt.links.new(tn.outputs["Color"], b.inputs["Emission Color"])
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    _mats[name] = m
    return m


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


M = {
    "wall": mat("Wall", srgb("#8b8894"), 0.9),
    "floor": mat("Floor", srgb("#8e8b93"), 0.45),
    "dark": mat("DarkWood", srgb("#1f1d26"), 0.5),
    "black": mat("BlackMetal", srgb("#141418"), 0.35, 0.6),
    "white": mat("WhitePaint", srgb("#e4e1e8"), 0.5),
    "sheet": mat("Sheets", srgb("#ebe8ee"), 0.9),
    "purple": mat("PurpleVelvet", srgb("#6a22b0"), 0.8),
    "purple2": mat("PurpleDark", srgb("#3a1866"), 0.8),
    "pillow": mat("PillowGrey", srgb("#2f2e3a"), 0.9),
    "blanket": mat("Blanket", (1, 1, 1), 0.9, image="blanket.png"),
    "teal": mat("RugTeal", srgb("#13838a"), 1.0),
    "pink": mat("ChairPink", srgb("#d2a4b0"), 0.8),
    "wood": mat("LightWood", srgb("#c49a6c"), 0.6),
    "beige": mat("CRTBeige", srgb("#ddd7c9"), 0.5),
    "glass": mat("Glass", srgb("#a8b8d8"), 0.05, alpha=0.1),
    "mirror": mat("Mirror", srgb("#202a3a"), 0.05, 1.0),
    "plant": mat("Leaves", srgb("#2f8a3a"), 0.7),
    "plant2": mat("Leaves2", srgb("#4fae4a"), 0.7),
    "pot": mat("Pot", srgb("#ece8f0"), 0.4),
    "pot_terra": mat("PotTerracotta", srgb("#b8673f"), 0.8),
    "vase": mat("VaseGreen", srgb("#3c6e4c"), 0.2),
    "flower": mat("FlowerRed", srgb("#c3203a"), 0.7),
    "boxes": mat("StorageBox", srgb("#cfc3e6"), 0.7),
    "cloth": mat("Clothes", srgb("#a2588a"), 0.9),
    "cloth2": mat("Clothes2", srgb("#5c4a8a"), 0.9),
    "chrome": mat("Chrome", srgb("#c8c8d0"), 0.1, 1.0),
    "cat_black": mat("Cat_Black", srgb("#17171b"), 0.85),
    "cat_white": mat("Cat_White", srgb("#f3f1ee"), 0.85),
    "cat_cream": mat("Cat_Cream", srgb("#eadcc2"), 0.85),
    "cat_point": mat("Cat_SiamesePoint", srgb("#4a3327"), 0.85),
    "cat_nose": mat("Cat_Nose", srgb("#e59aa5"), 0.6),
    "eye_green": mat("Cat_EyeGreen", srgb("#a6d94a"), 0.2, emit=srgb("#a6d94a"), strength=0.3),
    "eye_blue": mat("Cat_EyeBlue", srgb("#4aa6ff"), 0.2, emit=srgb("#4aa6ff"), strength=0.3),
    "screen": mat("CRT_Screen_Mat", (1, 1, 1), 0.2, emit=(1, 1, 1), strength=1.0, image="wallpaper_xp.png"),
    "led_g": mat("LED_Green", (0, 0, 0), emit=srgb("#5dff86"), strength=2.2),
    "led_p": mat("LED_Purple", (0, 0, 0), emit=srgb("#b76bff"), strength=2.2),
    "led_b": mat("LED_Blue", (0, 0, 0), emit=srgb("#4f84ff"), strength=2.0),
    "led_o": mat("LED_Orange", (0, 0, 0), emit=srgb("#ff9a4a"), strength=2.0),
    "led_pk": mat("LED_Pink", (0, 0, 0), emit=srgb("#ff6fe0"), strength=2.0),
    "warm": mat("WarmLight", (0, 0, 0), emit=srgb("#ffc77a"), strength=3),
}

# ---------------------------------------------------------------- helpers
_cols = {}


def coll(name):
    if name not in _cols:
        c = bpy.data.collections.new(name)
        col_root.children.link(c)
        _cols[name] = c
    return _cols[name]


def link(obj, group):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll(group).objects.link(obj)
    return obj


def box(name, x0, y0, z0, x1, y1, z1, material, group="Room", bevel=0.0):
    """Caixa definida pelos cantos mínimo/máximo (em metros)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object
    o.name = name
    o.scale = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel > 0:
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = 3
        md.limit_method = "ANGLE"
        bpy.ops.object.shade_smooth_by_angle() if hasattr(bpy.ops.object, "shade_smooth_by_angle") else None
    return link(o, group)


def cyl(name, x, y, z0, z1, r, material, group="Room", verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return link(o, group)


def sphere(name, loc, scale, material, group="Room"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return link(o, group)


def quad(name, p0, p1, p2, p3, material, group="Decor"):
    """Plano com UV 0..1: p0=inf-esq, p1=inf-dir, p2=sup-dir, p3=sup-esq (anti-horário visto de frente)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new("UVMap")
    for loop, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = c
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(material)
    coll(group).objects.link(o)
    return o


def poster_left(name, img, y0, z0, w, h, glow=0.35):
    """Pôster na parede esquerda (x=0), voltado para +x."""
    m = mat("Mat_" + name, (1, 1, 1), 0.7, emit=(1, 1, 1), strength=glow, image=img)
    x = 0.012
    quad(name, (x, y0, z0), (x, y0 + w, z0), (x, y0 + w, z0 + h), (x, y0, z0 + h), m)


def poster_back(name, img, x0, z0, w, h, glow=0.35):
    """Pôster na parede do fundo (y=D), voltado para -y."""
    m = mat("Mat_" + name, (1, 1, 1), 0.7, emit=(1, 1, 1), strength=glow, image=img)
    y = D - 0.012
    quad(name, (x0, y, z0), (x0 + w, y, z0), (x0 + w, y, z0 + h), (x0, y, z0 + h), m)


# ---------------------------------------------------------------- extras v2
book_cols = [srgb(c) for c in ("#ece9e2", "#22222a", "#c9363f", "#3a6fc4", "#e9b93c", "#7a46c4", "#2f9e6a", "#ef84b0", "#e0742f", "#5a3b2b")]
book_mats = [mat(f"Book_{i}", c, 0.7) for i, c in enumerate(book_cols)]

def sphere_r(name, loc, scale, rot, material, group):
    """Esfera com escala e rotação (transformação fica no objeto; join() aplica)."""
    from mathutils import Matrix, Euler
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    o.matrix_world = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1))
    return link(o, group)


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.name = name
    return o


def plant(name, x, y, z, s=1.0, group="Plants", pot=None):
    parts = [cyl(name + "_Pot", x, y, z, z + 0.14 * s, 0.08 * s, pot or M["pot"], group)]
    n = 9
    for i in range(n):
        a = i / n * math.tau + random.uniform(-0.2, 0.2)
        tilt = random.uniform(0.35, 0.8)
        L = random.uniform(0.11, 0.17) * s
        cx = x + math.cos(a) * math.sin(tilt) * L * 0.8
        cy = y + math.sin(a) * math.sin(tilt) * L * 0.8
        cz = z + 0.13 * s + math.cos(tilt) * L
        parts.append(sphere_r(name + f"_Leaf{i}", (cx, cy, cz), (0.022 * s, 0.05 * s, L * 0.75),
                              (-tilt * math.sin(a), tilt * math.cos(a), 0),
                              M["plant"] if i % 3 else M["plant2"], group))
    return join(parts, name)


def books_row(prefix, x0, x1, y0, y1, z, hmin=0.18, hmax=0.27, gap_chance=0.04):
    """Fileira de livros (mangás) de x0 a x1; devolve os objetos criados."""
    out, x = [], x0
    while x < x1 - 0.03:
        bw = random.uniform(0.022, 0.04); bh = random.uniform(hmin, hmax)
        if x + bw > x1:
            break
        out.append(box(f"{prefix}_{x:.3f}", x, y0, z, x + bw, y1, z + bh, random.choice(book_mats), "Books"))
        x += bw + 0.002
        if random.random() < gap_chance:
            x += 0.08
    return out


def book_stack(prefix, x, y, z, n, rot=0.0):
    out = []
    for i in range(n):
        w_, d_ = random.uniform(0.15, 0.22), random.uniform(0.11, 0.15)
        h_ = random.uniform(0.025, 0.04)
        o = box(f"{prefix}_{i}", x - w_ / 2, y - d_ / 2, z, x + w_ / 2, y + d_ / 2, z + h_, random.choice(book_mats), "Books")
        o.rotation_euler = (0, 0, rot + random.uniform(-0.25, 0.25))
        out.append(o)
        z += h_
    return out, z


def cat(name, x, y, z, rot, pose, kind):
    """Gato low-poly. kind: 'tux' (frajola) ou 'siamese'. pose: 'sit', 'loaf', 'curl'."""
    if kind == "tux":
        main, chest, face, ear, leg, paw, tail, eye = M["cat_black"], M["cat_white"], M["cat_white"], M["cat_black"], M["cat_black"], M["cat_white"], M["cat_black"], M["eye_green"]
    else:
        main, chest, face, ear, leg, paw, tail, eye = M["cat_cream"], M["cat_cream"], M["cat_point"], M["cat_point"], M["cat_point"], M["cat_point"], M["cat_point"], M["eye_blue"]
    g, P = "Cats", []
    S = lambda n, l, s, m, r=(0, 0, 0): P.append(sphere_r(f"{name}_{n}", l, s, r, m, g))

    def ears(hx, hz):
        for k, sy in enumerate((-1, 1)):
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.03, depth=0.065, location=(hx, sy * 0.045, hz), rotation=(-sy * 0.3, 0, 0))
            o = bpy.context.active_object; o.name = f"{name}_Ear{k}"; o.data.materials.append(ear); P.append(link(o, g))

    def head(hx, hz, closed=False):
        S("Head", (hx, 0, hz), (0.075, 0.082, 0.07), main if kind == "tux" else main)
        if kind == "tux":
            S("Muzzle", (hx + 0.052, 0, hz - 0.02), (0.032, 0.046, 0.03), face)
            S("Blaze", (hx + 0.06, 0, hz + 0.02), (0.012, 0.012, 0.03), face)
        else:
            S("Mask", (hx + 0.035, 0, hz - 0.005), (0.048, 0.062, 0.055), face)
        S("Nose", (hx + 0.083, 0, hz - 0.008), (0.008, 0.011, 0.007), M["cat_nose"])
        for k, sy in enumerate((-1, 1)):
            if closed:
                S(f"Eye{k}", (hx + 0.07, sy * 0.032, hz + 0.012), (0.006, 0.018, 0.004), M["black"])
            else:
                S(f"Eye{k}", (hx + 0.066, sy * 0.032, hz + 0.012), (0.012, 0.017, 0.019), eye)
                S(f"Pupil{k}", (hx + 0.076, sy * 0.033, hz + 0.012), (0.004, 0.005, 0.014), M["black"])
        ears(hx - 0.01, hz + 0.065)

    if pose == "sit":
        S("Body", (0, 0, 0.13), (0.1, 0.085, 0.13), main)
        S("Haunch", (-0.03, 0, 0.07), (0.12, 0.1, 0.08), main)
        S("Chest", (0.055, 0, 0.15), (0.055, 0.06, 0.09), chest)
        for k, sy in enumerate((-1, 1)):
            S(f"Leg{k}", (0.07, sy * 0.035, 0.07), (0.022, 0.022, 0.07), leg)
            S(f"Paw{k}", (0.088, sy * 0.035, 0.014), (0.03, 0.022, 0.015), paw)
        S("Tail", (-0.04, 0.1, 0.02), (0.14, 0.022, 0.02), tail, (0, 0, 0.6))
        head(0.035, 0.3)
    elif pose == "loaf":
        S("Body", (0, 0, 0.085), (0.17, 0.095, 0.085), main)
        S("Chest", (0.12, 0, 0.075), (0.055, 0.07, 0.06), chest)
        for k, sy in enumerate((-1, 1)):
            S(f"Paw{k}", (0.17, sy * 0.03, 0.015), (0.03, 0.022, 0.015), paw)
        S("Tail", (-0.02, 0.1, 0.022), (0.16, 0.022, 0.02), tail, (0, 0, 0.15))
        head(0.16, 0.165, closed=True)
    else:  # curl
        S("Body", (0, 0, 0.07), (0.14, 0.125, 0.07), main)
        if kind == "tux":
            S("Patch", (0.07, 0.07, 0.075), (0.05, 0.05, 0.05), chest)
        S("Tail", (0.03, -0.115, 0.035), (0.14, 0.026, 0.026), tail, (0, 0, -0.35))
        S("HeadC", (0.08, 0.07, 0.1), (0.065, 0.072, 0.06), main)
        if kind == "tux":
            S("Muzzle", (0.12, 0.1, 0.09), (0.03, 0.04, 0.026), face)
        else:
            S("Mask", (0.11, 0.09, 0.095), (0.045, 0.055, 0.048), face)
        for k, (ex, ey) in enumerate(((0.06, 0.12), (0.11, 0.06))):
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.027, depth=0.06, location=(ex, ey, 0.16), rotation=(0, 0, 0))
            o = bpy.context.active_object; o.name = f"{name}_Ear{k}"; o.data.materials.append(ear); P.append(link(o, g))
    o = join(P, name)
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    o.location = (x, y, z)
    o.rotation_euler = (0, 0, rot)
    o.scale = (1.45, 1.45, 1.45)  # um pouco maior que o real, pra aparecer bem na vista isométrica
    return o


# ---------------------------------------------------------------- estrutura
box("Floor", -T, 0, -T, W, D + T, 0, M["floor"], "Structure")
box("Wall_Left", -T, 0, 0, 0, D + T, H, M["wall"], "Structure")
box("Wall_Back", 0, D, 0, W, D + T, H, M["wall"], "Structure")
box("Baseboard_Left", 0, 0, 0, 0.015, D, 0.08, M["white"], "Structure")
box("Baseboard_Back", 0, D - 0.015, 0, W, D, 0.08, M["white"], "Structure")

# fitas de LED no teto, mais discretas (verde -> roxo, como na referência)
s = 0.025
box("LED_Top_Left", 0, 0, H - 0.1, s, D, H - 0.1 + s, M["led_g"], "LEDs")
box("LED_Top_Back_A", 0, D - s, H - 0.1, W * 0.5, D, H - 0.1 + s, M["led_g"], "LEDs")
box("LED_Top_Back_B", W * 0.5, D - s, H - 0.1, W, D, H - 0.1 + s, M["led_p"], "LEDs")

# ---------------------------------------------------------------- cama (cabeceira na parede esquerda)
g = "Bed"
bx0, bx1, by0, by1 = 0.0, 2.15, 0.3, 2.0
box("Bed_Frame", bx0, by0, 0.08, bx1, by1, 0.32, M["dark"], g, 0.02)
box("Bed_Headboard", 0.0, by0 - 0.03, 0.08, 0.08, by1 + 0.03, 0.95, M["purple2"], g, 0.03)
box("Bed_Mattress", 0.08, by0 + 0.03, 0.32, bx1 - 0.03, by1 - 0.03, 0.55, M["sheet"], g, 0.05)
box("Bed_Duvet", 0.7, by0 - 0.02, 0.5, bx1 + 0.03, by1 + 0.02, 0.66, M["purple"], g, 0.06)
_bl = box("Bed_Blanket", 1.15, by0 - 0.03, 0.62, bx1 + 0.04, by1 + 0.03, 0.69, M["blanket"], g, 0.04)
bpy.context.view_layer.objects.active = _bl
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.cube_project(cube_size=1.2); bpy.ops.object.mode_set(mode="OBJECT")
for i, (yy, m_) in enumerate([(by0 + 0.4, M["purple"]), (by1 - 0.4, M["pillow"])]):
    box(f"Bed_Pillow{i}", 0.12, yy - 0.34, 0.55, 0.42, yy + 0.34, 0.86, m_, g, 0.08)
box("Bed_Pillow_Front", 0.38, by0 + 0.25, 0.55, 0.55, by1 - 0.25, 0.78, M["pillow"], g, 0.07)
box("LED_Bed_Side", bx0 + 0.05, by0 - 0.02, 0.03, bx1, by0, 0.05, M["led_o"], "LEDs")
box("LED_Bed_Foot", bx1, by0, 0.03, bx1 + 0.02, by1, 0.05, M["led_p"], "LEDs")

# pelúcias genéricas
plush = [("Plush_Ghost", srgb("#5b2a9a"), by0 + 0.35, 0.13), ("Plush_Chick", srgb("#f2cf3a"), by0 + 0.72, 0.12),
         ("Plush_Bear", srgb("#e8e0cf"), by0 + 1.08, 0.17), ("Plush_Fox", srgb("#b8743d"), by1 - 0.28, 0.13)]
for name, c, yy, r in plush:
    m_ = mat("Mat_" + name, c, 0.95)
    P = [sphere(name + "_Body", (0.64, yy, 0.66 + r), (r, r, r * 1.05), m_, "Plushies")]
    for k, dy in enumerate((-1, 1)):
        P.append(sphere(name + f"_Ear{k}", (0.62, yy + dy * r * 0.6, 0.66 + r * 1.95), (0.04, 0.04, 0.06), m_, "Plushies"))
        P.append(sphere(name + f"_Eye{k}", (0.64 + r * 0.95, yy + dy * 0.05, 0.66 + r * 1.25), (0.012, 0.018, 0.022), M["black"], "Plushies"))
    join(P, name)

# ---------------------------------------------------------------- criado-mudo, abajur, espelho redondo
box("Nightstand", 0.02, 2.15, 0.0, 0.5, 2.7, 0.55, M["dark"], "Furniture", 0.015)
for i, z in enumerate((0.15, 0.37)):
    box(f"Nightstand_Drawer{i}", 0.5, 2.2, z - 0.08, 0.51, 2.65, z + 0.08, M["black"], "Furniture")
cyl("Lamp_Base", 0.17, 2.3, 0.55, 0.58, 0.05, M["black"], "Decor")
cyl("Lamp_Glow", 0.17, 2.3, 0.58, 0.8, 0.035, M["led_pk"], "Decor")
plant("Plant_Nightstand", 0.36, 2.55, 0.55, 0.7)
bs, _ = book_stack("Nightstand_Books", 0.3, 2.33, 0.55, 3, 0.3)
bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.02, location=(0.03, 2.75, 1.8), rotation=(0, math.pi / 2, 0))
o = bpy.context.active_object; o.name = "Mirror_Ring"; o.data.materials.append(M["led_b"]); link(o, "Decor")
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.31, depth=0.01, location=(0.01, 2.75, 1.8), rotation=(0, math.pi / 2, 0))
o = bpy.context.active_object; o.name = "Mirror_Glass"; o.data.materials.append(M["mirror"]); link(o, "Decor")

# ---------------------------------------------------------------- guarda-roupa de portas de vidro (canto, encostado na parede esquerda)
g = "Wardrobe"
wx0, wx1, wy0, wy1, wh = 0.0, 0.62, 3.5, D, 2.75
box("Wardrobe_Back", wx0, wy0, 0, wx0 + 0.03, wy1, wh, M["dark"], g)
for i, y in enumerate((wy0, wy1 - 0.04)):
    box(f"Wardrobe_Side{i}", wx0, y, 0, wx1, y + 0.04, wh, M["dark"], g)
box("Wardrobe_Top", wx0, wy0, wh - 0.04, wx1, wy1, wh, M["dark"], g)
box("Wardrobe_Bottom", wx0, wy0, 0, wx1, wy1, 0.06, M["dark"], g)
box("Wardrobe_Divider", wx0, 4.2, 0.06, wx1 - 0.02, 4.23, wh - 0.04, M["white"], g)
for i in range(5):  # gavetas brancas (lado esquerdo)
    z = 0.08 + i * 0.2
    box(f"Wardrobe_Drawer{i}", 0.05, wy0 + 0.06, z, wx1 - 0.04, 4.18, z + 0.18, M["white"], g, 0.008)
for i in range(4):  # prateleiras com caixas
    z = 1.15 + i * 0.38
    box(f"Wardrobe_Shelf{i}", 0.03, wy0 + 0.04, z, wx1 - 0.04, 4.2, z + 0.025, M["white"], g)
    box(f"Wardrobe_Box{i}", 0.08, wy0 + 0.12, z + 0.025, 0.5, 4.1, z + 0.22, M["boxes"], g, 0.01)
box("Wardrobe_Rail", 0.3, 4.23, 2.3, 0.32, wy1 - 0.04, 2.32, M["chrome"], g)
for i in range(7):  # roupas penduradas (lado direito)
    y = 4.28 + i * 0.095
    box(f"Wardrobe_Cloth{i}", 0.12, y, 1.25 + random.random() * 0.3, 0.52, y + 0.075, 2.28,
        M["cloth"] if i % 3 else M["cloth2"], g, 0.02)
box("Wardrobe_Glass_A", wx1 - 0.03, wy0 + 0.04, 0.06, wx1 - 0.02, 4.3, wh - 0.04, M["glass"], g)
box("Wardrobe_Glass_B", wx1 - 0.015, 4.2, 0.06, wx1 - 0.005, wy1 - 0.04, wh - 0.04, M["glass"], g)
box("LED_Wardrobe", wx1, wy0 - 0.02, 0.0, wx1 + 0.015, wy0, wh, M["led_p"], "LEDs")
plant("Plant_Wardrobe_Top", 0.3, 3.75, wh, 0.8)
bs2, _ = book_stack("Wardrobe_Books", 0.3, 4.5, wh, 4, 0.1)

# planta pendurada (cipó) acima do guarda-roupa / na parede
P = [cyl("HangingPlant_Pot", 0.13, 3.3, 2.45, 2.6, 0.1, M["pot"], "Plants")]
for vine in range(4):
    vy = 3.3 + (vine - 1.5) * 0.06
    for i in range(9 + vine * 2):
        P.append(sphere_r(f"HangingPlant_{vine}_{i}", (0.1 + 0.02 * math.sin(i), vy + 0.03 * math.sin(i * 1.7 + vine), 2.5 - i * 0.075),
                          (0.02, 0.04, 0.03), (0, 0, random.uniform(0, 3)), M["plant"] if i % 2 else M["plant2"], "Plants"))
join(P, "HangingPlant")

# ---------------------------------------------------------------- estante cheia de livros (parede do fundo)
g = "Shelf"
sx0, sx1, sy0, sy1, sh = 0.75, 2.5, D - 0.4, D, 2.7
for x in (sx0, (sx0 + sx1) / 2 - 0.02, sx1 - 0.04):
    box(f"Shelf_Post_{x:.2f}", x, sy0, 0, x + 0.04, sy1, sh, M["black"], g)
fig_mats = [mat(f"Figure_{i}", srgb(c), 0.4) for i, c in enumerate(("#ff3355", "#ffffff", "#9b5cff", "#ffd23f", "#33e0a1", "#222230"))]
levels = [0.06, 0.45, 0.84, 1.23, 1.62, 2.01, 2.4, 2.7]
all_books = bs + bs2
mid = (sx0 + sx1) / 2
for li, z in enumerate(levels):
    box(f"Shelf_Board{li}", sx0, sy0, z - 0.025, sx1, sy1, z, M["black"], g)
    if li == len(levels) - 1:
        break
    for half, (a, b) in enumerate(((sx0 + 0.045, mid - 0.025), (mid + 0.025, sx1 - 0.045))):
        top_row = li >= 5
        if top_row and half == (li % 2):  # bonecos + plantas nas prateleiras de cima
            x = a + 0.06
            while x < b - 0.08:
                if random.random() < 0.35:
                    plant(f"Plant_Shelf_{li}_{x:.2f}", x + 0.04, sy0 + 0.2, z, 0.55); x += 0.18
                else:
                    m_ = random.choice(fig_mats)
                    cyl(f"Fig_Base_{li}_{x:.2f}", x + 0.05, sy0 + 0.2, z, z + 0.02, 0.045, M["black"], "Figures", 16)
                    cyl(f"Fig_Body_{li}_{x:.2f}", x + 0.05, sy0 + 0.2, z + 0.02, z + 0.13, 0.028, m_, "Figures", 16)
                    sphere(f"Fig_Head_{li}_{x:.2f}", (x + 0.05, sy0 + 0.2, z + 0.19), (0.05, 0.05, 0.05), m_, "Figures")
                    x += 0.15
        else:
            all_books += books_row(f"Book_{li}_{half}", a, b, sy0 + 0.05, sy1 - 0.03, z)
cyl("Candle", sx0 + 0.15, sy0 + 0.15, levels[5], levels[5] + 0.07, 0.035, M["warm"], "Decor")

# ---------------------------------------------------------------- mesa + computador CRT
g = "Desk"
dx0, dx1, dy0, dy1, dz = 3.05, 4.7, D - 0.68, D - 0.02, 0.76
box("Desk_Top", dx0, dy0, dz - 0.04, dx1, dy1, dz, M["wood"], g, 0.008)
box("LED_Desk_Front", dx0, dy0 - 0.01, dz - 0.03, dx1, dy0, dz - 0.015, M["led_g"], "LEDs")
for lx in (dx0 + 0.03, dx1 - 0.06):
    for ly in (dy0 + 0.03, dy1 - 0.06):
        box(f"Desk_Leg_{lx:.2f}_{ly:.2f}", lx, ly, 0, lx + 0.03, ly + 0.03, dz - 0.04, M["black"], g)

g = "Computer"
cx, cy = 3.95, D - 0.3
box("PC_Case", cx - 0.26, cy - 0.22, dz, cx + 0.26, cy + 0.18, dz + 0.1, M["beige"], g, 0.008)
box("PC_Drive", cx - 0.18, cy - 0.221, dz + 0.035, cx + 0.05, cy - 0.215, dz + 0.06, M["black"], g)
box("CRT_Body", cx - 0.24, cy - 0.2, dz + 0.1, cx + 0.24, cy + 0.12, dz + 0.5, M["beige"], g, 0.02)
box("CRT_Back", cx - 0.17, cy + 0.12, dz + 0.15, cx + 0.17, cy + 0.3, dz + 0.45, M["beige"], g, 0.03)
box("CRT_Bezel", cx - 0.2, cy - 0.205, dz + 0.14, cx + 0.2, cy - 0.2, dz + 0.46, M["black"], g)
sy = cy - 0.207
quad("CRT_Screen", (cx - 0.18, sy, dz + 0.16), (cx + 0.18, sy, dz + 0.16), (cx + 0.18, sy, dz + 0.44), (cx - 0.18, sy, dz + 0.44), M["screen"], g)
K = [box("Keyboard", cx - 0.22, dy0 + 0.06, dz, cx + 0.22, dy0 + 0.22, dz + 0.025, M["beige"], g, 0.005)]
for r_ in range(4):
    for c_ in range(12):
        kx = cx - 0.2 + c_ * 0.034; ky = dy0 + 0.075 + r_ * 0.036
        K.append(box(f"Key_{r_}_{c_}", kx, ky, dz + 0.025, kx + 0.028, ky + 0.028, dz + 0.035, M["white"], g))
join(K, "Keyboard")
sphere("Mouse", (cx + 0.36, dy0 + 0.15, dz + 0.015), (0.03, 0.05, 0.018), M["beige"], g)
sphere("Desk_Orb", (dx0 + 0.18, dy1 - 0.2, dz + 0.07), (0.065, 0.065, 0.065), M["led_b"], "Decor")
plant("Plant_Desk", dx1 - 0.14, dy1 - 0.15, dz, 0.85)
bs3, _ = book_stack("Desk_Books", dx0 + 0.2, dy0 + 0.22, dz, 4, 0.2)
all_books += bs3

# cadeira rosa
g = "Chair"
chx, chy = 3.85, 3.72
box("Chair_Seat", chx - 0.24, chy - 0.24, 0.45, chx + 0.24, chy + 0.22, 0.53, M["pink"], g, 0.05)
box("Chair_Back", chx - 0.25, chy - 0.32, 0.5, chx + 0.25, chy - 0.22, 0.98, M["pink"], g, 0.06)
for lx, ly in ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.18), (0.2, 0.18)):
    box(f"Chair_Leg_{lx}_{ly}", chx + lx - 0.015, chy + ly - 0.015, 0, chx + lx + 0.015, chy + ly + 0.015, 0.45, M["wood"], g)

# ---------------------------------------------------------------- chão: tapete, lixeira, banquinho, flores, plantas, livros
box("TrashBin", 4.3, D - 0.42, 0, 4.6, D - 0.12, 0.32, M["white"], "Decor", 0.01)
cyl("Rug", 2.55, 2.95, 0.0, 0.012, 1.3, M["teal"], "Decor", 64)
cyl("Stool", 2.45, 0.55, 0.03, 0.42, 0.2, M["black"], "Decor")
cyl("Stool_Ring", 2.45, 0.55, 0.0, 0.04, 0.21, M["chrome"], "Decor")
cyl("Vase", 2.95, 0.45, 0.0, 0.18, 0.05, M["vase"], "Decor")
for i in range(6):
    a = i / 6 * math.tau
    sphere(f"Flower_{i}", (2.95 + math.cos(a) * 0.06, 0.45 + math.sin(a) * 0.06, 0.28 + random.random() * 0.06), (0.04, 0.04, 0.03), M["flower"], "Plants")
plant("Plant_Floor_Big", 4.65, 3.3, 0.0, 2.2, pot=M["pot_terra"])
plant("Plant_Floor_Bed", 2.35, 2.25, 0.0, 1.2, pot=M["pot_terra"])
fs, _ = book_stack("Floor_Books", 2.6, 4.2, 0.0, 6, 0.4)
all_books += fs
fs2, _ = book_stack("Floor_Books2", 4.6, 2.6, 0.0, 4, -0.3)
all_books += fs2
all_books.sort(key=lambda o: abs(o.rotation_euler.z) > 0)
join(all_books, "Books")

# ---------------------------------------------------------------- os 4 gatos: 3 frajolas + 1 siamesa
cat("Cat_Tux_Bed", 1.55, 1.2, 0.69, math.radians(290), "loaf", "tux")
cat("Cat_Tux_Rug", 2.7, 2.6, 0.012, math.radians(-50), "sit", "tux")
cat("Cat_Tux_Shelf", 1.2, D - 0.2, levels[-1], math.radians(160), "curl", "tux")
cat("Cat_Siamese", 2.45, 0.55, 0.42, math.radians(-40), "sit", "siamese")

# ---------------------------------------------------------------- pôsteres (arte original, tema anime)
poster_left("Poster_Samurai", "poster_samurai.png", 0.3, 1.4, 0.68, 0.95)
poster_left("Poster_AnimeGroup", "poster_anime_group.png", 1.06, 1.3, 0.8, 1.12)
poster_left("Poster_Neko", "poster_neko.png", 1.95, 1.75, 0.5, 0.7)
for i, (y, z) in enumerate(((0.33, 1.0), (0.66, 1.0), (1.12, 0.95), (1.5, 0.95))):
    poster_left(f"Poster_Photo{i}", f"photo_{i}.png", y, z, 0.27, 0.32, 0.15)
poster_back("Poster_NightCity", "poster_wide_city.png", 3.2, 1.95, 1.3, 0.85)
poster_back("Poster_Manga", "poster_manga.png", 2.75, 0.95, 0.55, 0.77)
poster_back("Poster_Code", "poster_code.png", 4.3, 0.95, 0.55, 0.77)

# ---------------------------------------------------------------- luzes e câmera (só para render no Blender)
def light(name, kind, loc, color, energy, size=0.5):
    ld = bpy.data.lights.new(name, kind)
    ld.color = color; ld.energy = energy
    if kind == "AREA":
        ld.size = size
    o = bpy.data.objects.new(name, ld); o.location = loc
    coll("Lights").objects.link(o)
    return o

light("Light_Purple", "POINT", (2.0, 1.5, 2.4), (0.8, 0.6, 1.0), 220)
light("Light_Green", "POINT", (4.2, 4.2, 2.4), (0.6, 1.0, 0.7), 120)
light("Light_Blue", "POINT", (0.6, 3.2, 1.6), (0.3, 0.45, 1.0), 120)
light("Light_Fill", "AREA", (4.5, -1.5, 4.0), (0.95, 0.93, 1.0), 450, 3.0)

cam_data = bpy.data.cameras.new("Camera")
cam_data.type = "ORTHO"; cam_data.ortho_scale = 9.0
cam = bpy.data.objects.new("Camera", cam_data)
cam.location = (11.0, -6.0, 9.0)
coll("Lights").objects.link(cam)
direction = Vector((2.3, 2.6, 1.0)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
world = bpy.data.worlds.new("World"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.01, 0.012, 1)
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scene.render.resolution_x = scene.render.resolution_y = 1400

# ---------------------------------------------------------------- salvar + exportar
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_apply=True,
                          export_lights=False, export_cameras=False, export_yup=True)
print("Salvo:", OUT_BLEND, "\nExportado:", OUT_GLB)

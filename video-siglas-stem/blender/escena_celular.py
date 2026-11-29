"""Escena 3D del episodio «¿Cuál de las cuatro? · El celular» (Aceleradores STEM · MESCyT).

Todo se construye por código: celular sin marca con vista despiezada, pedestal de vidrio,
banda de luz de la campaña, anillo de cuenta atrás y luces de estudio.

Uso (fotograma fijo de un plano):
  blender -b -P blender/escena_celular.py -- --plano s --formato 16x9 --muestras 64 --escala 50 --salida out/blender/s.png
Planos: gancho · cuenta · s · t · e · m · cuatro
Formatos: 16x9 (1920×1080) · 9x16 (1080×1920)
--gpu activa OptiX/CUDA (para el render final en la GPU alquilada).
"""
import argparse
import math
import random
import sys

import bmesh
import bpy
from mathutils import Vector

# ───────────────────────── argumentos ─────────────────────────
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--plano', default='gancho')
ap.add_argument('--formato', default='16x9')
ap.add_argument('--muestras', type=int, default=64)
ap.add_argument('--escala', type=int, default=100, help='porcentaje de resolución')
ap.add_argument('--salida', default='out/blender/prueba.png')
ap.add_argument('--gpu', action='store_true')
ap.add_argument('--guardar', default='', help='ruta .blend para guardar la escena')
A = ap.parse_args(argv)

# ───────────────────────── marca ─────────────────────────
def srgb(h):
    """#RRGGBB → RGBA lineal."""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [(v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return (*lin, 1.0)

AZUL = srgb('#243A75')
FONDO_A = srgb('#1B3C8B')
FONDO_B = srgb('#0E1D4D')
ROJO = srgb('#FF5A5F')
CIAN = srgb('#7FE3FF')
BLANCO = (1, 1, 1, 1)

# ───────────────────────── utilidades ─────────────────────────
bpy.ops.wm.read_factory_settings(use_empty=True)
escena = bpy.context.scene
col = escena.collection


def pon(nodo, nombres, valor):
    """Asigna una entrada de nodo probando varios nombres (cambian entre versiones de Blender)."""
    for n in ([nombres] if isinstance(nombres, str) else nombres):
        if n in nodo.inputs:
            nodo.inputs[n].default_value = valor
            return True
    return False


def material(nombre, base=(0.8, 0.8, 0.8, 1), metal=0.0, rug=0.5, trans=0.0, ior=1.45, emision=None, fuerza=0.0, barniz=0.0, alfa=1.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    pon(p, 'Base Color', base)
    pon(p, 'Metallic', metal)
    pon(p, 'Roughness', rug)
    pon(p, ['Transmission Weight', 'Transmission'], trans)
    pon(p, 'IOR', ior)
    pon(p, ['Coat Weight', 'Clearcoat'], barniz)
    pon(p, 'Alpha', alfa)
    if emision is not None:
        pon(p, ['Emission Color', 'Emission'], emision)
        pon(p, 'Emission Strength', fuerza)
    return m


def emisor(nombre, color, fuerza):
    """Material de emisión pura (luces, trazos, anillos)."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = color
    e.inputs['Strength'].default_value = fuerza
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def suaviza(ob, angulo=40):
    for p in ob.data.polygons:
        p.use_smooth = True
    if hasattr(ob.data, 'use_auto_smooth'):
        ob.data.use_auto_smooth = True
        ob.data.auto_smooth_angle = math.radians(angulo)


def caja_redonda(nombre, w, d, h, radio, mat, bisel=0.006, seg=20, padre=None, pos=(0, 0, 0)):
    """Placa con las cuatro esquinas redondeadas (vista de frente, plano XZ) y un bisel fino en los cantos."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= d
        v.co.z *= h
    if radio > 0:
        aristas = [e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) > d * 0.5]
        bmesh.ops.bevel(bm, geom=aristas, offset=radio, segments=seg, profile=0.5, affect='EDGES')
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nombre, me)
    col.objects.link(ob)
    if bisel > 0:
        b = ob.modifiers.new('bisel', 'BEVEL')
        b.width = bisel
        b.segments = 4
        b.limit_method = 'ANGLE'
        b.angle_limit = math.radians(50)
        b.harden_normals = False
    suaviza(ob, 50)
    ob.data.materials.append(mat)
    ob.location = pos
    if padre:
        ob.parent = padre
    return ob


def cilindro(nombre, r, alto, mat, pos=(0, 0, 0), rot=(0, 0, 0), verts=96, padre=None, bisel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=alto)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nombre, me)
    col.objects.link(ob)
    if bisel > 0:
        b = ob.modifiers.new('bisel', 'BEVEL')
        b.width = bisel
        b.segments = 5
        b.limit_method = 'ANGLE'
    suaviza(ob, 50)
    ob.data.materials.append(mat)
    ob.location = pos
    ob.rotation_euler = rot
    if padre:
        ob.parent = padre
    return ob


def toro(nombre, R, r, mat, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, seg=160):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=20, location=pos, rotation=rot)
    ob = bpy.context.object
    ob.name = nombre
    suaviza(ob, 80)
    ob.data.materials.append(mat)
    if padre:
        ob.parent = padre
    return ob


def tubo(nombre, puntos, grosor, mat, padre=None, ciclico=False):
    """Curva poligonal con sección circular (trazos de circuito, bordes de la banda, anillos parciales)."""
    cu = bpy.data.curves.new(nombre, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = grosor
    cu.bevel_resolution = 4
    sp = cu.splines.new('POLY')
    sp.points.add(len(puntos) - 1)
    for p, q in zip(sp.points, puntos):
        p.co = (*q, 1)
    sp.use_cyclic_u = ciclico
    ob = bpy.data.objects.new(nombre, cu)
    col.objects.link(ob)
    ob.data.materials.append(mat)
    if padre:
        ob.parent = padre
    return ob


def vacio(nombre, pos=(0, 0, 0), padre=None):
    ob = bpy.data.objects.new(nombre, None)
    col.objects.link(ob)
    ob.location = pos
    if padre:
        ob.parent = padre
    return ob


# ───────────────────────── estado de cada plano ─────────────────────────
# giro: rotación del celular sobre Z (0 = pantalla hacia la cámara, 180 = espalda hacia la cámara)
# abre: separación de la vista despiezada (0 cerrado · 1 abierto)
PLANOS = {
    'gancho': dict(giro=-22, incl=-14, alto=0.55, abre=0, anillo=False, bateria=0, pantalla=0.15, placa=0, malla=False),
    'cuenta': dict(giro=24, incl=0, alto=0.16, abre=0, anillo=True, bateria=0, pantalla=0.15, placa=0, malla=False),
    's': dict(giro=150, incl=0, alto=0.30, abre=1, anillo=False, bateria=1, pantalla=0.0, placa=0.06, malla=False),
    't': dict(giro=-20, incl=0, alto=0.30, abre=0, anillo=False, bateria=0, pantalla=1.0, placa=0, malla=False),
    'e': dict(giro=150, incl=0, alto=0.30, abre=1, anillo=False, bateria=0.05, pantalla=0.0, placa=1, malla=False),
    'm': dict(giro=205, incl=0, alto=0.30, abre=0, anillo=False, bateria=0, pantalla=0.0, placa=0, malla=True),
    'cuatro': dict(giro=150, incl=0, alto=0.30, abre=1, anillo=False, bateria=1, pantalla=1.0, placa=1, malla=True),
}
E = PLANOS[A.plano]
random.seed(7)

# ───────────────────────── materiales ─────────────────────────
M_MARCO = material('marco', base=srgb('#16264F'), metal=1.0, rug=0.26)
M_TAPA = material('tapa', base=srgb('#1A2C5C'), metal=0.0, rug=0.32, barniz=0.6)
M_CRISTAL = material('cristal', base=(0.01, 0.012, 0.02, 1), rug=0.04, barniz=1.0)
M_LENTE = material('lente', base=(0.005, 0.006, 0.012, 1), rug=0.02, barniz=1.0)
M_ARO = material('aro', base=srgb('#0E1A3A'), metal=1.0, rug=0.18)
M_INTERIOR = material('interior', base=(0.015, 0.02, 0.035, 1), metal=0.6, rug=0.45)
M_PLACA = material('placa', base=srgb('#0B2A4A'), rug=0.5, barniz=0.3)
M_CHIP = material('chip', base=(0.02, 0.02, 0.025, 1), metal=0.3, rug=0.35)
M_COBRE = material('cobre', base=(0.95, 0.55, 0.22, 1), metal=1.0, rug=0.3)
M_VIDRIO = material('vidrio', base=(0.86, 0.93, 1.0, 1), rug=0.03, trans=1.0, ior=1.45)
M_SUELO = material('suelo', base=srgb('#0B173D'), rug=0.3, metal=0.0, barniz=0.25)

# ───────────────────────── celular ─────────────────────────
W, D, H = 0.72, 0.085, 1.50  # ancho, grosor, alto (≈ 10× el tamaño real)
RADIO = 0.105

raiz = vacio('celular_raiz')
cel = vacio('celular', padre=raiz)

sep = 0.42 * E['abre']  # separación entre capas al despiezar

# marco de aluminio (cuerpo hueco: bloque exterior menos el hueco interior)
marco = caja_redonda('marco', W, D, H, RADIO, M_MARCO, bisel=0.012, padre=cel)
hueco = caja_redonda('hueco', W - 0.05, D * 2, H - 0.05, RADIO - 0.022, M_INTERIOR, bisel=0)
hueco.hide_render = True
hueco.hide_viewport = True
hueco.display_type = 'WIRE'
bo = marco.modifiers.new('hueco', 'BOOLEAN')
bo.object = hueco
bo.operation = 'DIFFERENCE'
bo.solver = 'EXACT'
marco.modifiers.move(len(marco.modifiers) - 1, 0)
hueco.parent = cel

# fondo interior (bandeja que se ve al abrir)
bandeja = caja_redonda('bandeja', W - 0.052, 0.012, H - 0.052, RADIO - 0.024, M_INTERIOR, bisel=0, padre=cel, pos=(0, -0.012, 0))

# pantalla (cara −Y): cristal + panel emisor
pantalla_g = vacio('pantalla_g', padre=cel, pos=(0, -D / 2 - 0.004 - sep * 0.9, 0))
cristal = caja_redonda('cristal', W - 0.022, 0.012, H - 0.022, RADIO - 0.01, M_CRISTAL, bisel=0.004, padre=pantalla_g)

# interfaz abstracta de la pantalla: fichas de colores sin texto ni marcas
M_UI_FONDO = emisor('ui_fondo', srgb('#132B6B'), 1.4 * E['pantalla'] + 0.02)
panel = caja_redonda('panel', W - 0.07, 0.002, H - 0.07, RADIO - 0.03, M_UI_FONDO, bisel=0, padre=pantalla_g, pos=(0, -0.0072, 0))
if E['pantalla'] > 0.5:
    colores = [BLANCO, CIAN, ROJO, srgb('#3D6BFF'), srgb('#9FB8FF')]
    cols, filas = 4, 6
    paso = (W - 0.16) / cols
    for f in range(filas):
        for c in range(cols):
            if f == 0 and c > 1:
                continue
            m_ic = emisor(f'ui_{f}_{c}', colores[(f * 3 + c * 2) % len(colores)], 3.2)
            x = -(W - 0.16) / 2 + paso * (c + 0.5)
            z = (H - 0.42) / 2 - paso * 1.12 * f
            caja_redonda(f'icono_{f}_{c}', paso * 0.68, 0.002, paso * 0.68, paso * 0.17, m_ic, bisel=0, seg=8, padre=pantalla_g, pos=(x, -0.0088, z - 0.05))
    # tarjeta ancha superior
    caja_redonda('tarjeta', (W - 0.16), 0.002, 0.16, 0.035, emisor('ui_tarjeta', srgb('#DCE6FF'), 2.6), bisel=0, seg=8, padre=pantalla_g, pos=(0, -0.0088, H / 2 - 0.16))

# tapa trasera (cara +Y) con el módulo de cámara
tapa_g = vacio('tapa_g', padre=cel, pos=(0.62 * E['abre'], D / 2 + 0.004 + sep * 1.1, 0))
tapa_g.rotation_euler = (0, 0, math.radians(-24 * E['abre']))
tapa = caja_redonda('tapa', W - 0.022, 0.012, H - 0.022, RADIO - 0.01, M_TAPA, bisel=0.004, padre=tapa_g)
isla = caja_redonda('isla', 0.30, 0.022, 0.30, 0.07, M_MARCO, bisel=0.006, padre=tapa_g, pos=(-W / 2 + 0.215, 0.012, H / 2 - 0.215))
LENTES = [(-W / 2 + 0.145, H / 2 - 0.145), (-W / 2 + 0.285, H / 2 - 0.145), (-W / 2 + 0.215, H / 2 - 0.285)]
for i, (x, z) in enumerate(LENTES):
    cilindro(f'aro_{i}', 0.062, 0.03, M_ARO, pos=(x, 0.026, z), rot=(math.pi / 2, 0, 0), padre=tapa_g, bisel=0.006)
    cilindro(f'lente_{i}', 0.048, 0.008, M_LENTE, pos=(x, 0.0415, z), rot=(math.pi / 2, 0, 0), padre=tapa_g)
    cilindro(f'iris_{i}', 0.02, 0.003, emisor(f'iris_{i}', CIAN, 1.5 + 22 * (1 if (E['malla'] and i == 0) else 0)), pos=(x, 0.046, z), rot=(math.pi / 2, 0, 0), padre=tapa_g)

# interior: batería y placa de circuitos (se ven al separar la tapa)
interior_g = vacio('interior_g', padre=cel, pos=(0, 0.004, 0))
M_BAT = material('bateria', base=(0.03, 0.035, 0.05, 1), metal=0.4, rug=0.38)
bateria = caja_redonda('bateria', W - 0.19, 0.03, H * 0.52, 0.03, M_BAT, bisel=0.004, seg=8, padre=interior_g, pos=(0.035, 0.012, -H * 0.17))
if E['bateria'] > 0:
    M_ENERGIA = emisor('energia', srgb('#39C8FF'), 4.5 * E['bateria'])
    M_ENERGIA2 = emisor('energia2', srgb('#3D6BFF'), 7.0 * E['bateria'])
    # celdas de energía sobre la batería
    n = 5
    alto_c = H * 0.52 - 0.08
    for k in range(n):
        z = -H * 0.17 - alto_c / 2 + alto_c * (k + 0.5) / n
        caja_redonda(f'celda_{k}', W - 0.27, 0.003, alto_c / n - 0.028, 0.018, M_ENERGIA if k < 4 else M_ENERGIA2, bisel=0, seg=6, padre=interior_g, pos=(0.035, 0.029, z))
    # partículas de energía que suben
    M_CHISPA = emisor('chispa', CIAN, 30.0 * E['bateria'])
    for k in range(70):
        x = 0.035 + random.uniform(-0.26, 0.26)
        z = -H * 0.17 + random.uniform(-0.42, 0.62)
        y = 0.06 + random.uniform(0.0, 0.34) * E['abre']
        bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.004, 0.011), segments=10, ring_count=6, location=(x, y, z))
        s = bpy.context.object
        s.data.materials.append(M_CHISPA)
        s.parent = interior_g

placa = caja_redonda('placa', W - 0.13, 0.014, H * 0.30, 0.03, M_PLACA, bisel=0.003, seg=8, padre=interior_g, pos=(0.0, 0.006, H * 0.285))
placa_l = caja_redonda('placa_l', 0.11, 0.014, H * 0.52, 0.02, M_PLACA, bisel=0.003, seg=8, padre=interior_g, pos=(-W / 2 + 0.105, 0.006, -H * 0.17))
# chips
CHIPS = [(0.14, 0.33, 0.17, 0.17), (-0.10, 0.36, 0.13, 0.10), (0.16, 0.14, 0.11, 0.08), (-0.06, 0.16, 0.20, 0.09), (-0.26, 0.20, 0.07, 0.07)]
for i, (x, zr, cw, ch) in enumerate(CHIPS):
    caja_redonda(f'chip_{i}', cw, 0.016, ch, 0.008, M_CHIP, bisel=0.002, seg=4, padre=interior_g, pos=(x, 0.02, H * zr))
    # patillas de cobre
    caja_redonda(f'pat_{i}', cw + 0.012, 0.004, ch * 0.72, 0.002, M_COBRE, bisel=0, seg=2, padre=interior_g, pos=(x, 0.014, H * zr))
# pistas del circuito: recorridos ortogonales que se encienden
M_PISTA = emisor('pista', CIAN, 0.25 + 16.0 * E['placa'])
M_PISTA_R = emisor('pista_r', ROJO, 0.2 + 12.0 * E['placa'])
yp = 0.0142
for k in range(26):
    x0 = random.uniform(-0.27, 0.27)
    z0 = H * random.uniform(0.15, 0.42)
    pts = [(x0, yp, z0)]
    x, z = x0, z0
    for _ in range(random.randint(2, 4)):
        if random.random() < 0.5:
            x = max(-0.28, min(0.28, x + random.choice([-1, 1]) * random.uniform(0.05, 0.18)))
        else:
            z = max(H * 0.145, min(H * 0.425, z + random.choice([-1, 1]) * random.uniform(0.04, 0.12)))
        pts.append((x, yp, z))
    tubo(f'pista_{k}', pts, 0.0024, M_PISTA_R if k % 6 == 0 else M_PISTA, padre=interior_g)
    cilindro(f'nodo_{k}', 0.007, 0.004, M_PISTA_R if k % 6 == 0 else M_PISTA, pos=pts[-1], rot=(math.pi / 2, 0, 0), padre=interior_g, verts=16)
# pistas que bajan por la placa lateral
for k in range(4):
    x = -W / 2 + 0.075 + k * 0.02
    tubo(f'pista_l_{k}', [(x, yp, H * 0.14), (x, yp, -H * 0.40 + k * 0.05)], 0.0022, M_PISTA, padre=interior_g)

# malla de cálculo proyectada por la cámara (plano M)
if E['malla']:
    lx, lz = LENTES[0]
    origen = Vector((lx + 0.62 * E['abre'], D / 2 + 0.06 + sep * 1.1, lz))
    n = 22
    bm = bmesh.new()
    ancho, alto = 1.5, 1.05
    dist = 1.15
    vs = [[None] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = i / n - 0.5, j / n - 0.5
            x = lx - 0.55 + u * ancho
            z = lz - 0.05 + v * alto
            y = origen.y + dist + 0.22 * math.sin(u * 5.2) * math.cos(v * 4.4) + 0.5 * (u * u + v * v)
            vs[i][j] = bm.verts.new((x, y, z))
    for i in range(n):
        for j in range(n):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new('malla')
    bm.to_mesh(me)
    bm.free()
    malla = bpy.data.objects.new('malla', me)
    col.objects.link(malla)
    malla.parent = cel
    wf = malla.modifiers.new('alambre', 'WIREFRAME')
    wf.thickness = 0.0045
    malla.data.materials.append(emisor('malla_m', CIAN, 6.0))
    # rayos del lente a las esquinas de la malla
    M_RAYO = emisor('rayo', CIAN, 2.2)
    for (i, j) in [(0, 0), (n, 0), (0, n), (n, n), (n // 2, n // 2)]:
        v = me.vertices[i * (n + 1) + j].co
        tubo(f'rayo_{i}_{j}', [tuple(origen), tuple(v)], 0.0018, M_RAYO, padre=cel)
    # puntos de medida
    M_PUNTO = emisor('punto', BLANCO, 18.0)
    for (i, j) in [(4, 5), (9, 14), (15, 7), (17, 17), (6, 18)]:
        v = me.vertices[i * (n + 1) + j].co
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, segments=14, ring_count=8, location=tuple(v))
        s = bpy.context.object
        s.data.materials.append(M_PUNTO if (i + j) % 2 else emisor(f'punto_r{i}', ROJO, 18.0))
        s.parent = cel

# posición y giro del celular
BASE_Z = 0.14  # cara superior del pedestal
raiz.location = (0, 0, BASE_Z + E['alto'] + H / 2)
raiz.rotation_euler = (math.radians(E['incl']), 0, math.radians(E['giro']))

# ───────────────────────── pedestal ─────────────────────────
ped = cilindro('pedestal', 0.86, 0.14, M_VIDRIO, pos=(0, 0, 0.07), bisel=0.018, verts=128)
toro('aro_ped', 0.80, 0.008, emisor('aro_ped', CIAN, 14.0), pos=(0, 0, 0.012))
toro('aro_ped2', 0.86, 0.004, emisor('aro_ped2', ROJO, 9.0), pos=(0, 0, 0.142))
# halo de luz bajo el celular
cilindro('halo', 0.42, 0.002, emisor('halo', srgb('#6FA8FF'), 2.6 + 3.0 * (1 if A.plano == 'gancho' else 0)), pos=(0, 0, 0.1415), verts=96)

# anillo de cuenta atrás (¾ blanco + ¼ rojo)
if E['anillo']:
    R = 1.02
    cz = BASE_Z + E['alto'] + H / 2
    def arco(a0, a1, pasos=120):
        return [(R * math.sin(a0 + (a1 - a0) * k / pasos), 0, cz + R * math.cos(a0 + (a1 - a0) * k / pasos)) for k in range(pasos + 1)]
    tubo('anillo_blanco', arco(0, math.tau * 0.74), 0.014, emisor('anillo_b', BLANCO, 14.0))
    tubo('anillo_rojo', arco(math.tau * 0.76, math.tau * 0.995), 0.014, emisor('anillo_r', ROJO, 16.0))
    tubo('anillo_guia', arco(0, math.tau, 200), 0.004, emisor('anillo_g', srgb('#5C7FD6'), 1.6), ciclico=True)

# ───────────────────────── suelo ─────────────────────────
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
suelo = bpy.context.object
suelo.name = 'suelo'
suelo.data.materials.append(M_SUELO)

# ───────────────────────── banda de luz (elemento gráfico de la campaña) ─────────────────────────
def banda(nombre, y, z0, amplitud, ancho, fase, fuerza, largo=16.0, n=160):
    """Cinta ancha y ondulada, translúcida y luminosa, con una línea roja fina en el borde superior."""
    bm = bmesh.new()
    arriba, abajo = [], []
    for i in range(n + 1):
        u = i / n
        x = -largo / 2 + largo * u
        zc = z0 + amplitud * math.sin(u * math.tau * 1.15 + fase)
        yy = y + 0.9 * math.sin(u * math.tau * 0.8 + fase * 0.7)
        giro = 0.35 * math.cos(u * math.tau * 1.15 + fase)
        arriba.append(bm.verts.new((x, yy + giro * ancho / 2, zc + ancho / 2)))
        abajo.append(bm.verts.new((x, yy - giro * ancho / 2, zc - ancho / 2)))
    uv = bm.loops.layers.uv.new('uv')
    for i in range(n):
        f = bm.faces.new((abajo[i], abajo[i + 1], arriba[i + 1], arriba[i]))
        for lp, (uu, vv) in zip(f.loops, [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)]):
            lp[uv].uv = (uu, vv)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nombre, me)
    col.objects.link(ob)
    sub = ob.modifiers.new('sub', 'SUBSURF')
    sub.levels = sub.render_levels = 2
    suaviza(ob, 180)

    # material: vidrio azul con emisión más intensa hacia los bordes (como en la gráfica)
    m = bpy.data.materials.new(nombre + '_mat')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    pon(p, 'Base Color', srgb('#1F4FC4'))
    pon(p, 'Roughness', 0.08)
    pon(p, 'Metallic', 0.0)
    pon(p, ['Coat Weight', 'Clearcoat'], 1.0)
    pon(p, ['Transmission Weight', 'Transmission'], 0.55)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sepx = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sepx.inputs[0])
    # perfil a lo ancho: 0 en el centro, 1 en los bordes
    mat1 = nt.nodes.new('ShaderNodeMath'); mat1.operation = 'SUBTRACT'; mat1.inputs[1].default_value = 0.5
    nt.links.new(sepx.outputs['Y'], mat1.inputs[0])
    mat2 = nt.nodes.new('ShaderNodeMath'); mat2.operation = 'ABSOLUTE'
    nt.links.new(mat1.outputs[0], mat2.inputs[0])
    mat3 = nt.nodes.new('ShaderNodeMath'); mat3.operation = 'MULTIPLY'; mat3.inputs[1].default_value = 2.0
    nt.links.new(mat2.outputs[0], mat3.inputs[0])
    rampa = nt.nodes.new('ShaderNodeValToRGB')
    cr = rampa.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = srgb('#102A7A')
    cr.elements[1].position = 1.0
    cr.elements[1].color = CIAN
    e = cr.elements.new(0.62); e.color = srgb('#2A5BE0')
    e = cr.elements.new(0.9); e.color = srgb('#5FC8FF')
    nt.links.new(mat3.outputs[0], rampa.inputs[0])
    # brillo que recorre la cinta a lo largo
    onda = nt.nodes.new('ShaderNodeTexWave')
    onda.inputs['Scale'].default_value = 1.6
    onda.inputs['Distortion'].default_value = 2.2
    onda.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['UV'], onda.inputs['Vector'])
    pot = nt.nodes.new('ShaderNodeMath'); pot.operation = 'POWER'; pot.inputs[1].default_value = 2.2
    nt.links.new(mat3.outputs[0], pot.inputs[0])
    mez = nt.nodes.new('ShaderNodeMath'); mez.operation = 'MULTIPLY_ADD'
    mez.inputs[1].default_value = fuerza * 2.6
    mez.inputs[2].default_value = fuerza * 0.35
    nt.links.new(pot.outputs[0], mez.inputs[0])
    mez2 = nt.nodes.new('ShaderNodeMath'); mez2.operation = 'MULTIPLY_ADD'
    mez2.inputs[1].default_value = fuerza * 0.9
    nt.links.new(onda.outputs['Fac'], mez2.inputs[0])
    nt.links.new(mez.outputs[0], mez2.inputs[2])
    for nom in ('Emission Color', 'Emission'):
        if nom in p.inputs:
            nt.links.new(rampa.outputs['Color'], p.inputs[nom])
            break
    nt.links.new(mez2.outputs[0], p.inputs['Emission Strength'])
    ob.data.materials.append(m)

    # bordes: línea roja fina arriba y cian abajo
    tubo(nombre + '_roja', [tuple(v.co + Vector((0, -0.01, 0.012))) for v in list(me.vertices)[0::2]], 0.012, emisor(nombre + '_r', ROJO, fuerza * 9.0))
    tubo(nombre + '_cian', [tuple(v.co + Vector((0, -0.01, -0.012))) for v in list(me.vertices)[1::2]], 0.016, emisor(nombre + '_c', CIAN, fuerza * 7.0))
    return ob


banda('banda', y=9.0, z0=1.9, amplitud=0.7, ancho=1.5, fase=0.6, fuerza=0.22, largo=34.0)
banda('banda2', y=14.0, z0=4.4, amplitud=0.5, ancho=0.8, fase=2.4, fuerza=0.1, largo=44.0)

# ───────────────────────── mundo y luces ─────────────────────────
mundo = bpy.data.worlds.new('mundo')
escena.world = mundo
mundo.use_nodes = True
nt = mundo.node_tree
nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord')
sx = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Generated'], sx.inputs[0])
rw = nt.nodes.new('ShaderNodeValToRGB')
rw.color_ramp.elements[0].position = 0.38
rw.color_ramp.elements[0].color = FONDO_B
rw.color_ramp.elements[1].position = 0.78
rw.color_ramp.elements[1].color = FONDO_A
nt.links.new(sx.outputs['Z'], rw.inputs[0])
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs['Strength'].default_value = 0.85
nt.links.new(rw.outputs['Color'], bg.inputs['Color'])
ow = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], ow.inputs[0])


def luz_area(nombre, pos, hacia, tam, potencia, color=(1, 1, 1)):
    d = bpy.data.lights.new(nombre, 'AREA')
    d.shape = 'RECTANGLE'
    d.size, d.size_y = tam
    d.energy = potencia
    d.color = color
    ob = bpy.data.objects.new(nombre, d)
    col.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    ob.visible_camera = False
    return ob


centro = (0, 0, BASE_Z + E['alto'] + H / 2)
luz_area('principal', (-2.6, -3.4, 3.6), centro, (2.6, 3.4), 520)
luz_area('relleno', (3.2, -2.6, 1.6), centro, (2.2, 3.0), 150, color=(0.72, 0.84, 1.0))
luz_area('contra_cian', (2.4, 2.8, 2.6), centro, (0.7, 3.2), 620, color=(0.45, 0.85, 1.0))
luz_area('contra_roja', (-3.4, 2.6, 2.6), centro, (0.5, 2.6), 300, color=(1.0, 0.36, 0.38))
luz_area('cenital', (0, 0.3, 4.6), centro, (2.4, 2.4), 240)

# ───────────────────────── cámara ─────────────────────────
cam_d = bpy.data.cameras.new('camara')
cam = bpy.data.objects.new('camara', cam_d)
col.objects.link(cam)
escena.camera = cam
cam_d.lens = 85
cam_d.sensor_width = 36
mira = Vector((0, 0, BASE_Z + 0.15 + H / 2 + 0.08))
if A.formato == '16x9':
    escena.render.resolution_x, escena.render.resolution_y = 1920, 1080
    cam.location = (-1.6, -11.5, 1.9)
    cam_d.shift_x = -0.17  # el celular queda en la mitad derecha; la izquierda se reserva para el texto
    cam_d.shift_y = 0.02
else:
    escena.render.resolution_x, escena.render.resolution_y = 1080, 1920
    cam_d.sensor_fit = 'VERTICAL'
    cam_d.sensor_height = 36
    cam.location = (-1.2, -12.5, 2.0)
    cam_d.shift_y = 0.1  # el celular queda en la mitad inferior; arriba va el texto
if A.plano == 'm':
    mira = mira + Vector((-0.25, 0, 0.1))
cam.rotation_euler = (mira - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
cam_d.dof.use_dof = True
cam_d.dof.focus_distance = (Vector(centro) - Vector(cam.location)).length
cam_d.dof.aperture_fstop = 5.6
escena.render.resolution_percentage = A.escala

# ───────────────────────── render ─────────────────────────
escena.render.engine = 'CYCLES'
cy = escena.cycles
cy.samples = A.muestras
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.02
cy.max_bounces = 12
cy.transmission_bounces = 12
cy.glossy_bounces = 8
cy.caustics_reflective = False
cy.caustics_refractive = False
cy.sample_clamp_indirect = 8.0
try:
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
except Exception as err:  # la compilación puede venir sin OIDN
    print('sin denoiser:', err)
    cy.use_denoising = False
if A.gpu:
    pref = bpy.context.preferences.addons['cycles'].preferences
    for tipo in ('OPTIX', 'CUDA'):
        try:
            pref.compute_device_type = tipo
            pref.get_devices()
            if any(d.type == tipo for d in pref.devices):
                for d in pref.devices:
                    d.use = d.type == tipo
                cy.device = 'GPU'
                print('GPU:', tipo)
                break
        except Exception as err:
            print('no', tipo, err)

vs = escena.view_settings
try:
    vs.view_transform = 'AgX'
    vs.look = 'AgX - Medium High Contrast'
except Exception:
    vs.view_transform = 'Filmic'
    try:
        vs.look = 'Medium High Contrast'
    except Exception:
        pass
escena.render.image_settings.file_format = 'PNG'
escena.render.image_settings.color_mode = 'RGB'
escena.render.film_transparent = False

# resplandor (bloom) en composición
escena.use_nodes = True
ct = escena.node_tree
ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers')
gl = ct.nodes.new('CompositorNodeGlare')
gl.glare_type = 'FOG_GLOW'
gl.quality = 'HIGH'
gl.threshold = 1.4
gl.size = 8
gl.mix = -0.35
out = ct.nodes.new('CompositorNodeComposite')
ct.links.new(rl.outputs['Image'], gl.inputs['Image'])
ct.links.new(gl.outputs['Image'], out.inputs['Image'])

if A.guardar:
    bpy.ops.wm.save_as_mainfile(filepath=A.guardar)
escena.render.filepath = A.salida
bpy.ops.render.render(write_still=True)
print('listo:', A.salida)

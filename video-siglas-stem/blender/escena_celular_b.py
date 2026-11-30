"""Escena 3D del episodio «¿Cuál de las cuatro? · El celular» (Aceleradores STEM · MESCyT).

Versión 2: fiel a los cuadros de referencia del storyboard (estudio azul suave, bloque de vidrio esmerilado,
celular despiezado en tres capas en abanico y cinta de vidrio que lo rodea por detrás).

Uso (fotograma fijo de un plano):
  blender -b -P blender/escena_celular.py -- --plano e --formato 16x9 --muestras 64 --escala 50 --salida out/blender/e.png
Planos: gancho · cuenta · s · t · e · m · cuatro      Formatos: 16x9 · 9x16      --gpu: OptiX/CUDA
"""
import argparse
import math
import random
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--plano', default='e')
ap.add_argument('--formato', default='16x9')
ap.add_argument('--muestras', type=int, default=64)
ap.add_argument('--escala', type=int, default=100)
ap.add_argument('--salida', default='out/blender/prueba.png')
ap.add_argument('--gpu', action='store_true')
ap.add_argument('--guardar', default='')
A = ap.parse_args(argv)


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[(v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c], 1.0)


ROJO = srgb('#FF4A52')
CIAN = srgb('#59E6FF')
BLANCO = (1, 1, 1, 1)

bpy.ops.wm.read_factory_settings(use_empty=True)
escena = bpy.context.scene
col = escena.collection
random.seed(11)


# ───────────────────────── utilidades ─────────────────────────
def pon(nodo, nombres, valor):
    for n in ([nombres] if isinstance(nombres, str) else nombres):
        if n in nodo.inputs:
            nodo.inputs[n].default_value = valor
            return True
    return False


def material(nombre, base, metal=0.0, rug=0.5, trans=0.0, ior=1.45, emision=None, fuerza=0.0, barniz=0.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    pon(p, 'Base Color', base)
    pon(p, 'Metallic', metal)
    pon(p, 'Roughness', rug)
    pon(p, ['Transmission Weight', 'Transmission'], trans)
    pon(p, 'IOR', ior)
    pon(p, ['Coat Weight', 'Clearcoat'], barniz)
    if emision is not None:
        pon(p, ['Emission Color', 'Emission'], emision)
        pon(p, 'Emission Strength', fuerza)
    return m


def emisor(nombre, color, fuerza):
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


def suaviza(ob, angulo=50):
    for p in ob.data.polygons:
        p.use_smooth = True
    if hasattr(ob.data, 'use_auto_smooth'):
        ob.data.use_auto_smooth = True
        ob.data.auto_smooth_angle = math.radians(angulo)
    else:
        try:
            md = ob.modifiers.new('suave', 'NODES')
            md.node_group = None
            ob.modifiers.remove(md)
        except Exception:
            pass


def placa_redonda(nombre, w, d, h, radio, mat, bisel=0.006, seg=20, padre=None, pos=(0, 0, 0), eje='Y'):
    """Bloque con las cuatro esquinas redondeadas. eje='Y': placa vertical (frente en XZ); eje='Z': losa horizontal."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= d
        v.co.z *= h
    if radio > 0:
        if eje == 'Y':
            ar = [e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) > d * 0.5]
        else:
            ar = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > h * 0.5]
        bmesh.ops.bevel(bm, geom=ar, offset=radio, segments=seg, profile=0.5, affect='EDGES')
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nombre, me)
    col.objects.link(ob)
    if bisel > 0:
        b = ob.modifiers.new('bisel', 'BEVEL')
        b.width = bisel
        b.segments = 8
        b.profile = 0.6
        b.limit_method = 'ANGLE'
        b.angle_limit = math.radians(50)
    suaviza(ob)
    ob.data.materials.append(mat)
    ob.location = pos
    if padre:
        ob.parent = padre
    return ob


def resta(ob, cortador):
    bo = ob.modifiers.new('resta', 'BOOLEAN')
    bo.object = cortador
    bo.operation = 'DIFFERENCE'
    bo.solver = 'EXACT'
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    cortador.hide_render = True
    cortador.hide_viewport = True


def cilindro(nombre, r, alto, mat, pos=(0, 0, 0), rot=(0, 0, 0), verts=64, padre=None, bisel=0.0):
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
        b.segments = 4
        b.limit_method = 'ANGLE'
    suaviza(ob)
    ob.data.materials.append(mat)
    ob.location = pos
    ob.rotation_euler = rot
    if padre:
        ob.parent = padre
    return ob


def tubo(nombre, puntos, grosor, mat, padre=None, res=2):
    cu = bpy.data.curves.new(nombre, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = grosor
    cu.bevel_resolution = res
    sp = cu.splines.new('POLY')
    sp.points.add(len(puntos) - 1)
    for p, q in zip(sp.points, puntos):
        p.co = (*q, 1)
    ob = bpy.data.objects.new(nombre, cu)
    col.objects.link(ob)
    ob.data.materials.append(mat)
    if padre:
        ob.parent = padre
    return ob


def vacio(nombre, pos=(0, 0, 0), padre=None, rot=(0, 0, 0)):
    ob = bpy.data.objects.new(nombre, None)
    col.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = rot
    if padre:
        ob.parent = padre
    return ob


# ───────────────────────── planos ─────────────────────────
# abre: 0 celular cerrado · 1 despiezado en abanico.  Encendidos de 0 a 1: placa, bateria, pantalla, malla.
PLANOS = {
    'gancho': dict(abre=0, giro=-28, incl=10, alto=0.75, placa=0, bateria=0, pantalla=0.2, malla=0, anillo=0),
    'cuenta': dict(abre=0, giro=22, incl=4, alto=0.42, placa=0, bateria=0, pantalla=0.2, malla=0, anillo=1),
    's': dict(abre=1, giro=-50, incl=7, alto=0.42, placa=0.12, bateria=1, pantalla=0, malla=0, anillo=0),
    't': dict(abre=0, giro=-26, incl=6, alto=0.42, placa=0, bateria=0, pantalla=1, malla=0, anillo=0),
    'e': dict(abre=1, giro=-50, incl=7, alto=0.42, placa=1, bateria=0.1, pantalla=0, malla=0, anillo=0),
    'm': dict(abre=0, giro=152, incl=6, alto=0.42, placa=0, bateria=0, pantalla=0, malla=1, anillo=0),
    'cuatro': dict(abre=1, giro=-50, incl=7, alto=0.42, placa=1, bateria=1, pantalla=0, malla=0, anillo=0),
}
E = PLANOS[A.plano]

# ───────────────────────── materiales ─────────────────────────
M_MARCO = material('marco', srgb('#1B2F66'), metal=1.0, rug=0.22)
M_TAPA = material('tapa', srgb('#22397A'), metal=0.0, rug=0.38, barniz=0.5)
M_NEGRO = material('negro', (0.004, 0.005, 0.01, 1), rug=0.08, barniz=1.0)
M_LENTE = material('lente', (0.003, 0.004, 0.012, 1), rug=0.02, barniz=1.0)
M_ARO = material('aro', srgb('#101C40'), metal=1.0, rug=0.15)
M_PLACA = material('placa', srgb('#03182B'), rug=0.45, barniz=0.5)
M_CHIP = material('chip', (0.012, 0.016, 0.024, 1), metal=0.2, rug=0.3)
M_CHIP2 = material('chip2', srgb('#27343F'), metal=0.9, rug=0.35)
M_ORO = material('oro', (0.9, 0.62, 0.25, 1), metal=1.0, rug=0.3)
M_BAT = material('bateria', (0.02, 0.025, 0.04, 1), metal=0.5, rug=0.35)

# ───────────────────────── celular ─────────────────────────
W, D, H = 0.72, 0.085, 1.50
RADIO = 0.11
ab = E['abre']
SEP = 0.5 * ab  # separación entre capas

raiz = vacio('celular_raiz')
cel = vacio('celular', padre=raiz)

# 1 · frente: marco de aluminio con el cristal (al despiezar queda solo el aro, como en la referencia)
frente = vacio('frente', padre=cel, pos=(-0.06 * ab, -SEP, 0.02 * ab))
aro = placa_redonda('aro_frente', W, D * 0.62, H, RADIO, M_MARCO, bisel=0.013, padre=frente)
corte = placa_redonda('corte_frente', W - 0.07, D * 2, H - 0.07, RADIO - 0.03, M_MARCO, bisel=0, padre=frente)
resta(aro, corte)
placa_redonda('muesca', 0.2, D * 0.3, 0.05, 0.022, M_NEGRO, bisel=0.003, seg=8, padre=frente, pos=(0, -D * 0.12, H / 2 - 0.058))
if ab < 0.5:
    # pantalla (solo con el celular cerrado)
    placa_redonda('cristal', W - 0.06, 0.012, H - 0.06, RADIO - 0.026, M_NEGRO, bisel=0.003, padre=frente, pos=(0, -D * 0.2, 0))
    brillo = 0.03 + 1.6 * E['pantalla']
    placa_redonda('panel', W - 0.085, 0.002, H - 0.085, RADIO - 0.036, emisor('ui_fondo', srgb('#17348A'), brillo), bisel=0, padre=frente, pos=(0, -D * 0.2 - 0.0072, 0))
    if E['pantalla'] > 0.5:
        colores = [BLANCO, CIAN, ROJO, srgb('#3D6BFF'), srgb('#A9C1FF')]
        cols, filas = 4, 6
        paso = (W - 0.17) / cols
        for f in range(filas):
            for c in range(cols):
                x = -(W - 0.17) / 2 + paso * (c + 0.5)
                z = (H - 0.62) / 2 - paso * 1.12 * f - 0.1
                placa_redonda(f'icono_{f}_{c}', paso * 0.68, 0.002, paso * 0.68, paso * 0.17, emisor(f'ui_{f}_{c}', colores[(f * 3 + c * 2) % 5], 3.0), bisel=0, seg=8, padre=frente, pos=(x, -D * 0.2 - 0.0088, z))
        placa_redonda('tarjeta', W - 0.17, 0.002, 0.2, 0.04, emisor('ui_tarjeta', srgb('#DCE6FF'), 2.4), bisel=0, seg=8, padre=frente, pos=(0, -D * 0.2 - 0.0088, H / 2 - 0.2))

# 2 · placa de circuitos (capa central)
pcb = vacio('pcb', padre=cel, pos=(0, 0, 0))
PW, PH = W - 0.09, H - 0.09
placa = placa_redonda('placa', PW, 0.014, PH, 0.05, M_PLACA, bisel=0.003, seg=10, padre=pcb)
# contorno con recortes, como una placa real
for _i, (_x, _z, _w, _h) in enumerate([(PW / 2, PH * 0.2, 0.07, 0.3), (-PW / 2, -PH * 0.3, 0.06, 0.22), (PW / 2, -PH * 0.38, 0.05, 0.12), (-PW / 2, PH * 0.41, 0.09, 0.08)]):
    resta(placa, placa_redonda(f'recorte_{_i}', _w, 0.1, _h, 0.012, M_PLACA, bisel=0, seg=4, padre=pcb, pos=(_x, 0, _z)))
# canto dorado
placa_redonda('canto', PW + 0.004, 0.004, PH + 0.004, 0.052, M_ORO, bisel=0, seg=10, padre=pcb, pos=(0, 0.004, 0))
yf = -0.0075  # cara frontal de la placa
M_PISTA = emisor('pista', (0.0, 0.62, 1.0, 1), 0.25 + 3.4 * E['placa'])
M_PISTA2 = emisor('pista2', (0.0, 0.28, 1.0, 1), 0.25 + 3.0 * E['placa'])
M_NUCLEO = emisor('nucleo', (0.1, 0.85, 1.0, 1), 0.4 + 9.0 * E['placa'])

ocupado = []


def libre(x, z, w, h, margen=0.012):
    for (a, b, c, d) in ocupado:
        if abs(x - a) < (w + c) / 2 + margen and abs(z - b) < (h + d) / 2 + margen:
            return False
    return abs(x) + w / 2 < PW / 2 - 0.03 and abs(z) + h / 2 < PH / 2 - 0.04


def chip(nombre, x, z, w, h, mat=M_CHIP, alto=0.014, patas=True):
    placa_redonda(nombre, w, alto, h, min(w, h) * 0.08, mat, bisel=0.0015, seg=3, padre=pcb, pos=(x, yf - alto / 2, z))
    if patas:
        placa_redonda(nombre + '_p', w + 0.012, 0.003, h * 0.78, 0.001, M_ORO, bisel=0, seg=1, padre=pcb, pos=(x, yf - 0.0015, z))
        placa_redonda(nombre + '_q', w * 0.78, 0.003, h + 0.012, 0.001, M_ORO, bisel=0, seg=1, padre=pcb, pos=(x, yf - 0.0015, z))
    ocupado.append((x, z, w, h))


# procesador central con núcleo luminoso
CX, CZ, CW = 0.0, 0.02, 0.21
chip('cpu', CX, CZ, CW, CW, alto=0.018, patas=False)
placa_redonda('cpu_marca', CW * 0.5, 0.001, CW * 0.5, 0.008, M_CHIP2, bisel=0, seg=3, padre=pcb, pos=(CX, yf - 0.0185, CZ))


def pines(nombre, cx, cz, w, h, n=18):
    """Filas de pines luminosos alrededor de un chip (lo más brillante de la placa)."""
    for lado in range(4):
        for i in range(n):
            t = (i + 0.5) / n - 0.5
            if lado < 2:
                x, z, pw, ph = cx + t * w * 0.94, cz + (h / 2 + 0.012) * (1 if lado == 0 else -1), w * 0.94 / n * 0.5, 0.02
            else:
                x, z, pw, ph = cx + (w / 2 + 0.012) * (1 if lado == 2 else -1), cz + t * h * 0.94, 0.02, h * 0.94 / n * 0.5
            placa_redonda(f'{nombre}_{lado}_{i}', pw, 0.0016, ph, 0.0005, M_NUCLEO, bisel=0, seg=1, padre=pcb, pos=(x, yf - 0.0008, z))


pines('pin_cpu', CX, CZ, CW, CW, n=34)
# segundo chip grande con sus pines
C2X, C2Z, C2W, C2H = -0.05, -0.36, 0.15, 0.2
chip('chip_b', C2X, C2Z, C2W, C2H, alto=0.016, patas=False)
pines('pin_b', C2X, C2Z, C2W, C2H, n=16)
C3X, C3Z = 0.08, 0.42
chip('chip_c', C3X, C3Z, 0.13, 0.13, alto=0.014, patas=False)
pines('pin_c', C3X, C3Z, 0.13, 0.13, n=14)
# chips secundarios
for k in range(85):
    for _ in range(30):
        w = random.choice([0.025, 0.035, 0.045, 0.06, 0.08])
        h = random.choice([0.02, 0.03, 0.04, 0.055])
        x = random.uniform(-PW / 2, PW / 2)
        z = random.uniform(-PH / 2, PH / 2)
        if libre(x, z, w, h):
            chip(f'chip_{k}', x, z, w, h, mat=M_CHIP if k % 4 else M_CHIP2, alto=random.choice([0.008, 0.012, 0.016]), patas=k % 3 != 0)
            break
# componentes pequeños (resistencias, condensadores)
for k in range(260):
    x = random.uniform(-PW / 2 + 0.03, PW / 2 - 0.03)
    z = random.uniform(-PH / 2 + 0.04, PH / 2 - 0.04)
    if libre(x, z, 0.02, 0.012, margen=0.004):
        placa_redonda(f'smd_{k}', 0.02, 0.006, 0.011, 0.001, M_ORO if k % 3 == 0 else M_CHIP, bisel=0, seg=1, padre=pcb, pos=(x, yf - 0.003, z))
        ocupado.append((x, z, 0.02, 0.012))

# pistas: salen del procesador en haces paralelos (recto → diagonal a 45° → recto), como un abanico ordenado
yp = yf - 0.0012
POR_LADO = 34
paso_p = CW * 0.94 / POR_LADO
k = 0
for lado in range(4):
    for i in range(POR_LADO):
        u = (i - (POR_LADO - 1) / 2) * paso_p
        r = abs(i - (POR_LADO - 1) / 2)  # rango desde el centro del lado
        sg = 1 if u >= 0 else -1
        if lado == 0:
            x, z, dx, dz, tx, tz = CX + u, CZ + CW / 2, 0, 1, sg, 0
        elif lado == 1:
            x, z, dx, dz, tx, tz = CX + u, CZ - CW / 2, 0, -1, sg, 0
        elif lado == 2:
            x, z, dx, dz, tx, tz = CX + CW / 2, CZ + u, 1, 0, 0, sg
        else:
            x, z, dx, dz, tx, tz = CX - CW / 2, CZ + u, -1, 0, 0, sg
        pts = [(x, yp, z)]
        l0 = 0.02 + (POR_LADO / 2 - r) * 0.004
        x, z = x + dx * l0, z + dz * l0
        pts.append((x, yp, z))
        dg = 0.01 + r * 0.0065
        x, z = x + (dx + tx) * dg, z + (dz + tz) * dg
        x = max(-PW / 2 + 0.018, min(PW / 2 - 0.018, x))
        z = max(-PH / 2 + 0.025, min(PH / 2 - 0.025, z))
        pts.append((x, yp, z))
        # tramo largo: los laterales giran hacia arriba o abajo para recorrer la placa
        if lado >= 2:
            l1 = 0.01 + r * 0.002
            x = max(-PW / 2 + 0.018, min(PW / 2 - 0.018, x + dx * l1))
            pts.append((x, yp, z))
            largo = random.uniform(0.15, 0.62)
            z = z + tz * largo
        else:
            largo = random.uniform(0.12, 0.6)
            z = z + dz * largo
        x = max(-PW / 2 + 0.018, min(PW / 2 - 0.018, x))
        z = max(-PH / 2 + 0.025, min(PH / 2 - 0.025, z))
        pts.append((x, yp, z))
        if random.random() < 0.45:
            q = random.uniform(0.02, 0.07)
            x = max(-PW / 2 + 0.018, min(PW / 2 - 0.018, x + random.choice([-1, 1]) * q))
            z = max(-PH / 2 + 0.025, min(PH / 2 - 0.025, z + (dz if lado < 2 else tz) * q))
            pts.append((x, yp, z))
        m = M_PISTA if k % 5 else M_PISTA2
        tubo(f'pista_{k}', pts, 0.00085, m, padre=pcb, res=1)
        cilindro(f'via_{k}', 0.003, 0.003, m, pos=pts[-1], rot=(math.pi / 2, 0, 0), padre=pcb, verts=10)
        k += 1
# pistas secundarias cortas entre componentes
for q in range(110):
    x = random.uniform(-PW / 2 + 0.03, PW / 2 - 0.03)
    z = random.uniform(-PH / 2 + 0.04, PH / 2 - 0.04)
    pts = [(x, yp, z)]
    for _ in range(random.randint(1, 3)):
        if random.random() < 0.5:
            x = max(-PW / 2 + 0.018, min(PW / 2 - 0.018, x + random.choice([-1, 1]) * random.uniform(0.03, 0.12)))
        else:
            z = max(-PH / 2 + 0.025, min(PH / 2 - 0.025, z + random.choice([-1, 1]) * random.uniform(0.03, 0.14)))
        pts.append((x, yp, z))
    tubo(f'pista_s_{q}', pts, 0.0008, M_PISTA2, padre=pcb, res=1)

# 3 · tapa trasera. Al despiezar se ve por DENTRO (vista desde el frente): bandeja con la batería y los módulos
#     de cámara por su cara interior. Las lentes quedan en la cara exterior, que no se ve desde aquí.
tapa = vacio('tapa', padre=cel, pos=(0.05 * ab, SEP * 1.05, -0.02 * ab))
cuerpo = placa_redonda('cuerpo', W, D * 0.62, H, RADIO, M_MARCO, bisel=0.013, padre=tapa)
# botones laterales
placa_redonda('boton_d', 0.014, 0.03, 0.2, 0.004, M_MARCO, bisel=0.003, seg=4, padre=tapa, pos=(W / 2 + 0.004, 0, H * 0.14))
placa_redonda('boton_i1', 0.014, 0.03, 0.11, 0.004, M_MARCO, bisel=0.003, seg=4, padre=tapa, pos=(-W / 2 - 0.004, 0, H * 0.2))
placa_redonda('boton_i2', 0.014, 0.03, 0.11, 0.004, M_MARCO, bisel=0.003, seg=4, padre=tapa, pos=(-W / 2 - 0.004, 0, H * 0.1))
if ab > 0.5:
    M_INT = material('interior', srgb('#0B1730'), metal=0.7, rug=0.42)
    M_ACERO = material('acero', srgb('#B9C6DC'), metal=1.0, rug=0.28)
    hueco = placa_redonda('hueco_tapa', W - 0.05, D * 0.5, H - 0.05, RADIO - 0.022, M_INT, bisel=0, padre=tapa, pos=(0, -D * 0.2, 0))
    resta(cuerpo, hueco)
    yi = D * 0.05  # fondo de la bandeja
    placa_redonda('fondo_tapa', W - 0.052, 0.006, H - 0.052, RADIO - 0.024, M_INT, bisel=0, padre=tapa, pos=(0, yi + 0.003, 0))
    # batería con celdas (se encienden en el plano S)
    bz = -H * 0.16
    bw, bh = W - 0.17, H * 0.5
    placa_redonda('bateria', bw, 0.03, bh, 0.03, M_BAT, bisel=0.004, seg=8, padre=tapa, pos=(0.02, yi - 0.015, bz))
    eb = E['bateria']
    n = 5
    ac = bh - 0.09
    for k in range(n):
        z = bz - ac / 2 + ac * (k + 0.5) / n
        placa_redonda(f'celda_{k}', bw - 0.09, 0.003, ac / n - 0.03, 0.02, emisor(f'energia_{k}', srgb('#39C8FF') if k < 4 else srgb('#3D6BFF'), 5.0 * eb if eb > 0.5 else 0.02), bisel=0, seg=6, padre=tapa, pos=(0.02, yi - 0.0315, z))
    if eb > 0.5:
        M_CH = emisor('chispa', CIAN, 26.0)
        for k in range(60):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.004, 0.01), segments=10, ring_count=6, location=(0.02 + random.uniform(-0.25, 0.25), yi - 0.05 - random.uniform(0, 0.3), bz + random.uniform(-0.4, 0.7)))
            s = bpy.context.object
            s.data.materials.append(M_CH)
            s.parent = tapa
    # módulos de cámara vistos por dentro: carcasas metálicas con su cable plano
    ixm, izm = -W / 2 + 0.225, H / 2 - 0.235
    for i, (x, z) in enumerate([(ixm - 0.075, izm + 0.085), (ixm + 0.075, izm + 0.085), (ixm - 0.075, izm - 0.075)]):
        placa_redonda(f'modulo_{i}', 0.125, 0.034, 0.125, 0.02, M_ACERO, bisel=0.004, seg=6, padre=tapa, pos=(x, yi - 0.017, z))
        placa_redonda(f'modulo_t_{i}', 0.085, 0.004, 0.085, 0.012, M_CHIP, bisel=0, seg=4, padre=tapa, pos=(x, yi - 0.036, z))
        placa_redonda(f'flex_{i}', 0.03, 0.003, 0.16, 0.004, M_ORO, bisel=0, seg=2, padre=tapa, pos=(x + 0.03, yi - 0.004, z - 0.13))
    # bobina de carga y piezas auxiliares
    M_COBRE = material('cobre', (0.85, 0.42, 0.18, 1), metal=1.0, rug=0.35)
    for r in (0.2, 0.18, 0.16, 0.14):
        tubo(f'bobina_{r}', [(0.02 + r * math.cos(a * math.tau / 72), yi - 0.033, bz + r * math.sin(a * math.tau / 72)) for a in range(73)], 0.0045, M_COBRE, padre=tapa, res=2)
    placa_redonda('altavoz', 0.3, 0.03, 0.09, 0.02, M_ACERO, bisel=0.003, seg=4, padre=tapa, pos=(0.1, yi - 0.015, -H / 2 + 0.1))
    placa_redonda('vibrador', 0.16, 0.03, 0.09, 0.02, M_CHIP2, bisel=0.003, seg=4, padre=tapa, pos=(-0.2, yi - 0.015, -H / 2 + 0.1))
    placa_redonda('placa_sup', 0.26, 0.012, 0.3, 0.02, M_PLACA, bisel=0.002, seg=4, padre=tapa, pos=(0.17, yi - 0.006, H / 2 - 0.22))
    for k in range(5):
        placa_redonda(f'chip_sup_{k}', 0.07, 0.012, 0.045, 0.004, M_CHIP, bisel=0.001, seg=2, padre=tapa, pos=(0.12 + 0.1 * (k % 2), yi - 0.018, H / 2 - 0.12 - 0.06 * k * 0.8))
placa_redonda('lomo', W - 0.03, 0.006, H - 0.03, RADIO - 0.014, M_TAPA, bisel=0.002, padre=tapa, pos=(0, D * 0.31, 0))
ix, iz = -W / 2 + 0.225, H / 2 - 0.235
placa_redonda('isla', 0.34, 0.03, 0.36, 0.085, M_TAPA, bisel=0.008, padre=tapa, pos=(ix, D * 0.31 + 0.012, iz))
LENTES = [(ix - 0.075, iz + 0.085), (ix + 0.075, iz + 0.085), (ix - 0.075, iz - 0.075), (ix + 0.075, iz - 0.075)]
for i, (x, z) in enumerate(LENTES[:3]):
    cilindro(f'aro_{i}', 0.066, 0.03, M_ARO, pos=(x, D * 0.31 + 0.03, z), rot=(math.pi / 2, 0, 0), padre=tapa, bisel=0.006)
    cilindro(f'lente_{i}', 0.05, 0.006, M_LENTE, pos=(x, D * 0.31 + 0.046, z), rot=(math.pi / 2, 0, 0), padre=tapa)
    cilindro(f'iris_{i}', 0.022, 0.003, emisor(f'iris_{i}', srgb('#3A6BFF'), 0.6 + 26 * E['malla'] * (1 if i == 0 else 0)), pos=(x, D * 0.31 + 0.05, z), rot=(math.pi / 2, 0, 0), padre=tapa)
cilindro('flash', 0.026, 0.004, emisor('flash', srgb('#FFF3D6'), 1.2), pos=(*[LENTES[3][0]], D * 0.31 + 0.03, LENTES[3][1]), rot=(math.pi / 2, 0, 0), padre=tapa)

# malla de cálculo proyectada por la cámara (plano M)
if E['malla'] > 0.5:
    lx, lz = LENTES[0]
    origen = Vector((lx, D * 0.31 + 0.06, lz))
    n = 22
    bm = bmesh.new()
    vs = [[None] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = i / n - 0.5, j / n - 0.5
            vs[i][j] = bm.verts.new((lx - 0.5 + u * 1.5, origen.y + 1.1 + 0.22 * math.sin(u * 5.2) * math.cos(v * 4.4) + 0.5 * (u * u + v * v), lz - 0.1 + v * 1.05))
    for i in range(n):
        for j in range(n):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new('malla')
    bm.to_mesh(me)
    bm.free()
    malla = bpy.data.objects.new('malla', me)
    col.objects.link(malla)
    malla.parent = tapa
    wf = malla.modifiers.new('alambre', 'WIREFRAME')
    wf.thickness = 0.0045
    malla.data.materials.append(emisor('malla_m', CIAN, 6.0))
    M_RAYO = emisor('rayo', CIAN, 2.0)
    for (i, j) in [(0, 0), (n, 0), (0, n), (n, n)]:
        tubo(f'rayo_{i}_{j}', [tuple(origen), tuple(me.vertices[i * (n + 1) + j].co)], 0.0018, M_RAYO, padre=tapa)
    for (i, j) in [(4, 5), (9, 14), (15, 7), (17, 17), (6, 18)]:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, segments=14, ring_count=8, location=tuple(me.vertices[i * (n + 1) + j].co))
        s = bpy.context.object
        s.data.materials.append(emisor(f'punto_{i}', BLANCO if (i + j) % 2 else ROJO, 18.0))
        s.parent = tapa

# posición del celular: flota sobre el bloque, girado en tres cuartos
LOSA_Z = 0.26
CENTRO = Vector((0.55, 0, LOSA_Z + E['alto'] + H / 2))
raiz.location = CENTRO
raiz.scale = (1.22, 1.22, 1.22)
raiz.rotation_euler = (math.radians(-4), math.radians(E['incl']), math.radians(E['giro']))

# ───────────────────────── bloque de vidrio esmerilado ─────────────────────────
M_LOSA = material('losa', srgb('#D6E8FF'), rug=0.12, trans=0.93, ior=1.25, emision=srgb('#7FB2F5'), fuerza=0.22)
# bloque amplio, girado para que se vean dos caras y una esquina apunte hacia la cámara (cantos suavizados)
losa = placa_redonda('losa', 1.95, 2.6, LOSA_Z, 0.07, M_LOSA, bisel=0.03, seg=24, pos=(0.61, 0.6, LOSA_Z / 2), eje='Z')
losa.rotation_euler = (0, 0, math.radians(-35))

# anillo de cuenta atrás
if E['anillo']:
    Rr = 1.05

    def arco(a0, a1, pasos=140):
        return [(CENTRO.x + Rr * math.sin(a0 + (a1 - a0) * k / pasos), CENTRO.y, CENTRO.z + Rr * math.cos(a0 + (a1 - a0) * k / pasos)) for k in range(pasos + 1)]
    tubo('anillo_b', arco(0, math.tau * 0.74), 0.014, emisor('anillo_b', BLANCO, 12.0), res=4)
    tubo('anillo_r', arco(math.tau * 0.76, math.tau * 0.995), 0.014, emisor('anillo_r', ROJO, 14.0), res=4)

# ───────────────────────── cinta de vidrio (elemento gráfico de la campaña) ─────────────────────────
# Como en la referencia: un aro ancho de vidrio translúcido, inclinado hacia la cámara, que rodea el celular por
# detrás, con vetas finas de luz a lo largo y una línea roja junto al borde; dos ramas salen hacia la derecha.
def mat_cinta(nombre, fuerza=1.0, opacidad=1.0, rojo=0.0):
    """Vidrio luminoso: bandas anchas y suaves a lo ancho (borde inferior cian brillante, cuerpo azul real,
    franja azul profundo, línea roja junto al borde superior), onduladas a lo largo por un ruido suave."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new
    uv = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ')
    L(uv.outputs['UV'], sep.inputs[0])
    # ondulación lenta a lo largo: desplaza las bandas (pocas vetas, anchas y suaves)
    mp = N('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.6, 5.0, 1.0)
    L(uv.outputs['UV'], mp.inputs['Vector'])
    ru = N('ShaderNodeTexNoise')
    ru.inputs['Scale'].default_value = 2.2
    ru.inputs['Detail'].default_value = 1.5
    ru.inputs['Roughness'].default_value = 0.4
    L(mp.outputs['Vector'], ru.inputs['Vector'])
    d1 = N('ShaderNodeMath'); d1.operation = 'SUBTRACT'; d1.inputs[1].default_value = 0.5
    L(ru.outputs['Fac'], d1.inputs[0])
    su = N('ShaderNodeMath'); su.operation = 'MULTIPLY_ADD'; su.inputs[1].default_value = 0.22
    L(d1.outputs[0], su.inputs[0]); L(sep.outputs['Y'], su.inputs[2])
    # vetas finas adicionales, muy estiradas
    mp2 = N('ShaderNodeMapping')
    mp2.inputs['Scale'].default_value = (0.8, 34.0, 1.0)
    L(uv.outputs['UV'], mp2.inputs['Vector'])
    ru2 = N('ShaderNodeTexNoise')
    ru2.inputs['Scale'].default_value = 3.0
    ru2.inputs['Detail'].default_value = 3.0
    L(mp2.outputs['Vector'], ru2.inputs['Vector'])
    fino = N('ShaderNodeValToRGB')
    fino.color_ramp.elements[0].position = 0.56; fino.color_ramp.elements[0].color = (0, 0, 0, 1)
    fino.color_ramp.elements[1].position = 0.68; fino.color_ramp.elements[1].color = (1, 1, 1, 1)
    L(ru2.outputs['Fac'], fino.inputs['Fac'])
    # color a lo ancho
    rp = N('ShaderNodeValToRGB')
    cr = rp.color_ramp
    cr.interpolation = 'EASE'
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.5, 0.85, 1.0, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.75, 0.96, 1.0, 1)
    for pos, c in [(0.13, (0.3, 0.72, 1.0, 1)), (0.3, (0.12, 0.8, 1.0, 1)), (0.44, (0.02, 0.25, 1.0, 1)), (0.56, (0.4, 0.93, 1.0, 1)), (0.66, (0.005, 0.06, 0.6, 1)), (0.84, (0.03, 0.3, 1.0, 1)), (0.95, (0.05, 0.4, 1.0, 1))]:
        e = cr.elements.new(pos); e.color = c
    L(su.outputs[0], rp.inputs['Fac'])
    # luminosidad a lo ancho (las zonas cian brillan, la franja profunda casi no)
    ri = N('ShaderNodeValToRGB')
    ir = ri.color_ramp
    ir.interpolation = 'EASE'
    ir.elements[0].position = 0.0; ir.elements[0].color = (0.75, 0.75, 0.75, 1)
    ir.elements[1].position = 1.0; ir.elements[1].color = (1, 1, 1, 1)
    for pos, v in [(0.13, 0.5), (0.3, 1.0), (0.44, 0.45), (0.56, 1.0), (0.66, 0.22), (0.84, 0.45), (0.95, 0.5)]:
        e = ir.elements.new(pos); e.color = (v, v, v, 1)
    L(su.outputs[0], ri.inputs['Fac'])
    # línea roja fina junto al borde exterior
    r1 = N('ShaderNodeMath'); r1.operation = 'SUBTRACT'; r1.inputs[1].default_value = 0.07
    L(sep.outputs['Y'], r1.inputs[0])
    r2 = N('ShaderNodeMath'); r2.operation = 'ABSOLUTE'
    L(r1.outputs[0], r2.inputs[0])
    r3 = N('ShaderNodeMapRange')
    r3.inputs['From Min'].default_value = 0.01; r3.inputs['From Max'].default_value = 0.024
    r3.inputs['To Min'].default_value = 1.0; r3.inputs['To Max'].default_value = 0.0
    if rojo == 'aro':  # u·π/2 = ángulo alrededor del aro; sin>0 es la mitad del fondo
        ra = N('ShaderNodeMath'); ra.operation = 'MULTIPLY'; ra.inputs[1].default_value = math.pi / 2
        L(sep.outputs['X'], ra.inputs[0])
        rb = N('ShaderNodeMath'); rb.operation = 'SINE'; L(ra.outputs[0], rb.inputs[0])
        rc = N('ShaderNodeMath'); rc.operation = 'MAXIMUM'; rc.inputs[1].default_value = 0.0; L(rb.outputs[0], rc.inputs[0])
        rd = N('ShaderNodeMath'); rd.operation = 'MULTIPLY'; rd.inputs[1].default_value = 0.05; L(rc.outputs[0], rd.inputs[0])
        re_ = N('ShaderNodeMath'); re_.operation = 'SUBTRACT'; L(r2.outputs[0], re_.inputs[0]); L(rd.outputs[0], re_.inputs[1])
    else:
        re_ = N('ShaderNodeMath'); re_.operation = 'SUBTRACT'; re_.inputs[1].default_value = float(rojo); L(r2.outputs[0], re_.inputs[0])
    rf = N('ShaderNodeMath'); rf.operation = 'MAXIMUM'; rf.inputs[1].default_value = 0.0; L(re_.outputs[0], rf.inputs[0])
    L(rf.outputs[0], r3.inputs['Value'])
    veta = N('ShaderNodeMixRGB')
    veta.inputs['Color2'].default_value = (0.7, 0.97, 1.0, 1)
    vf = N('ShaderNodeMath'); vf.operation = 'MULTIPLY'; vf.inputs[1].default_value = 0.3
    L(fino.outputs['Color'], vf.inputs[0]); L(vf.outputs[0], veta.inputs['Fac']); L(rp.outputs['Color'], veta.inputs['Color1'])
    cmix = N('ShaderNodeMixRGB')
    cmix.inputs['Color2'].default_value = (1.0, 0.03, 0.06, 1)
    cmix.inputs['Fac'].default_value = 0.0
    L(veta.outputs['Color'], cmix.inputs['Color1'])  # (el rojo se mezcla más abajo, tras el aclarado de canto)
    # fuerza de emisión = bandas + vetas finas + rojo
    f0 = N('ShaderNodeMath'); f0.operation = 'MULTIPLY_ADD'; f0.inputs[1].default_value = 0.55
    L(fino.outputs['Color'], f0.inputs[0]); L(ri.outputs['Color'], f0.inputs[2])
    f1 = N('ShaderNodeMath'); f1.operation = 'MULTIPLY'; f1.inputs[1].default_value = 2.1 * fuerza
    L(f0.outputs[0], f1.inputs[0])
    f2 = N('ShaderNodeMath'); f2.operation = 'MULTIPLY_ADD'; f2.inputs[1].default_value = 1.25 * fuerza
    L(r3.outputs['Result'], f2.inputs[0]); L(f1.outputs[0], f2.inputs[2])
    em = N('ShaderNodeEmission')
    # relieve tipo bisel: el canto redondeado se aclara y brilla (luz de contorno)
    lw = N('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.42
    canto = N('ShaderNodeMapRange')
    canto.inputs['From Min'].default_value = 0.25; canto.inputs['From Max'].default_value = 0.95
    canto.inputs['To Min'].default_value = 0.0; canto.inputs['To Max'].default_value = 1.0
    L(lw.outputs['Facing'], canto.inputs['Value'])
    cmix2 = N('ShaderNodeMixRGB')
    cmix2.inputs['Color2'].default_value = (0.45, 0.92, 1.0, 1)
    cf = N('ShaderNodeMath'); cf.operation = 'MULTIPLY'; cf.inputs[1].default_value = 0.55
    L(canto.outputs['Result'], cf.inputs[0])
    L(cf.outputs[0], cmix2.inputs['Fac']); L(cmix.outputs['Color'], cmix2.inputs['Color1'])
    f3 = N('ShaderNodeMath'); f3.operation = 'MULTIPLY_ADD'; f3.inputs[1].default_value = 1.1 * fuerza
    L(canto.outputs['Result'], f3.inputs[0]); L(f2.outputs[0], f3.inputs[2])
    crojo = N('ShaderNodeMixRGB')
    crojo.inputs['Color2'].default_value = (1.0, 0.02, 0.05, 1)
    L(r3.outputs['Result'], crojo.inputs['Fac']); L(cmix2.outputs['Color'], crojo.inputs['Color1'])
    # donde hay rojo no se suma el brillo de canto
    nr = N('ShaderNodeMath'); nr.operation = 'SUBTRACT'; nr.inputs[0].default_value = 1.0; L(r3.outputs['Result'], nr.inputs[1])
    f4 = N('ShaderNodeMath'); f4.operation = 'MULTIPLY'; L(canto.outputs['Result'], f4.inputs[0]); L(nr.outputs[0], f4.inputs[1])
    L(f4.outputs[0], f3.inputs[0])
    L(crojo.outputs['Color'], em.inputs['Color']); L(f3.outputs[0], em.inputs['Strength'])
    # opacidad: cuerpo translúcido, bandas luminosas más densas
    o1 = N('ShaderNodeMath'); o1.operation = 'MULTIPLY_ADD'; o1.inputs[1].default_value = 0.5; o1.inputs[2].default_value = 0.2 * opacidad
    L(ri.outputs['Color'], o1.inputs[0])
    o3 = N('ShaderNodeMath'); o3.operation = 'MAXIMUM'
    L(o1.outputs[0], o3.inputs[0]); L(r3.outputs['Result'], o3.inputs[1])
    o4 = N('ShaderNodeMath'); o4.operation = 'MINIMUM'; o4.inputs[1].default_value = 0.82
    L(o3.outputs[0], o4.inputs[0])
    tr = N('ShaderNodeBsdfTransparent')
    mx = N('ShaderNodeMixShader')
    L(o4.outputs[0], mx.inputs['Fac']); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    # reflejo de vidrio por encima
    gl = N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.24
    fr = N('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.33
    mx2 = N('ShaderNodeMixShader')
    frs = N('ShaderNodeMath'); frs.operation = 'MINIMUM'; frs.inputs[1].default_value = 0.2
    L(fr.outputs[0], frs.inputs[0])
    L(frs.outputs[0], mx2.inputs['Fac']); L(mx.outputs[0], mx2.inputs[1]); L(gl.outputs[0], mx2.inputs[2])
    out = N('ShaderNodeOutputMaterial')
    L(mx2.outputs[0], out.inputs['Surface'])
    return m


CINTAS = []


def cinta_malla(nombre, puntos, mat, cerrada=False, grosor=0.085, grosor_sup=0.03, K=48):
    """puntos: lista de (centro, dirección_del_ancho, ancho). Construye una cinta con VOLUMEN: lámina de vidrio de
    sección redondeada que se afina hacia el borde superior (canto fino arriba, labio más lleno abajo), sin filos.
    UV: u a lo largo, v a lo ancho."""
    bm = bmesh.new()
    n = len(puntos)
    anillos = []
    for idx, (c, d, w) in enumerate(puntos):
        d = d.normalized()
        t = (puntos[(idx + 1) % n][0] - puntos[idx - 1][0]) if (cerrada or 0 < idx < n - 1) else (puntos[min(idx + 1, n - 1)][0] - puntos[max(idx - 1, 0)][0])
        nrm = t.cross(d).normalized()
        anillo = []
        for k in range(K):
            a = math.tau * k / K
            ca, sa = math.cos(a), math.sin(a)
            # sección tipo «píldora»: caras suavemente abombadas y cantos de radio completo (sin filos)
            r_inf, r_sup = grosor / 2, grosor_sup / 2
            if ca > 1e-6:
                r = r_sup
                px = max(w / 2 - r, 0.0) + r * ca
            elif ca < -1e-6:
                r = r_inf
                px = -max(w / 2 - r, 0.0) + r * ca
            else:
                r = (r_inf + r_sup) / 2
                px = 0.0
            py = r * sa
            # la cara ancha se abomba un poco hacia el centro
            py *= 1.0 + 0.22 * (1 - min(1.0, abs(px) / (w / 2)) ** 2) if abs(sa) > 0.2 else 1.0
            v = bm.verts.new(c + d * px + nrm * py)
            anillo.append((v, px / w + 0.5))
        anillos.append(anillo)
    uvl = bm.loops.layers.uv.new('uv')
    tramos = n if cerrada else n - 1
    for i in range(tramos):
        i2 = (i + 1) % n
        for k in range(K):
            k2 = (k + 1) % K
            (v1, a1), (v2, a2), (v3, a3), (v4, a4) = anillos[i][k], anillos[i2][k], anillos[i2][k2], anillos[i][k2]
            f = bm.faces.new((v1, v2, v3, v4))
            for lp, (uu, vv) in zip(f.loops, [(i / tramos, a1), ((i + 1) / tramos, a2), ((i + 1) / tramos, a3), (i / tramos, a4)]):
                lp[uvl].uv = (uu * 4.0, vv)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nombre, me)
    col.objects.link(ob)
    for pl in ob.data.polygons:
        pl.use_smooth = True
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    CINTAS.append(ob)
    return ob


M_CINTA = mat_cinta('cinta_vidrio', rojo='aro')
M_RAMA = {'rama_sup': mat_cinta('cinta_rama_sup', rojo=0.025), 'rama_inf': mat_cinta('cinta_rama_inf')}
# Aro en forma de falda (tronco de cono abierto hacia abajo), inclinado hacia la cámara: al frente es una pared
# alta que mira a la cámara; al fondo se aplana y se ve como una franja fina con el rojo arriba.
# v=0 es el borde exterior (labio lleno + línea roja); v=1 el borde interior, fino.
AC = Vector((0.3, 2.05, 1.12))
AR = 1.0
INCL = math.radians(33)
E1 = Vector((1, 0, 0))
E2 = Vector((0, math.cos(INCL), math.sin(INCL)))
EN = Vector((0, -math.sin(INCL), math.cos(INCL)))  # eje del aro
aro_pts = []
NA = 240
for i in range(NA):
    a = math.tau * i / NA
    radial = E1 * math.cos(a) + E2 * math.sin(a)
    lejos = max(0.0, math.sin(a))
    th = math.radians(25 + 42 * lejos ** 0.7)  # ángulo de la falda respecto al eje: pared al frente, casi plana al fondo
    d = EN * math.cos(th) - radial * math.sin(th)
    aro_pts.append((AC + radial * AR, d, 0.68 + 0.04 * math.sin(a * 2 + 0.6)))
cinta_malla('cinta_aro', aro_pts, M_CINTA, cerrada=True)
# ramas que salen por la derecha: la de arriba continúa la franja del fondo; la de abajo, la pared del frente
for nombre, x0, y0, z0, sube, g0, gvar, fase, ancho in [('rama_sup', 1.2, 2.95, 1.55, 0.75, -100, 12, 0.3, 0.46), ('rama_inf', 1.3, 1.7, 0.78, 0.05, 6, 22, 2.1, 0.62)]:
    pts = []
    for i in range(140):
        t = i / 139
        x = x0 + 9.5 * t
        c = Vector((x, y0 + 0.4 * math.sin(t * 5 + fase), z0 + 0.16 * math.sin(t * 6.5 + fase) + sube * t))
        g = math.radians(g0 + gvar * math.sin(t * 5.5 + fase))
        pts.append((c, Vector((0, math.sin(g), math.cos(g))), ancho * (0.55 + 0.45 * min(1, t * 4))))
    cinta_malla(nombre, pts, M_RAMA[nombre])

# ───────────────────────── estudio: fondo, suelo y luces ─────────────────────────
mundo = bpy.data.worlds.new('mundo')
escena.world = mundo
mundo.use_nodes = True
nt = mundo.node_tree
nt.nodes.clear()
# lo que ve la cámara: degradado azul con un resplandor suave detrás del celular
tc = nt.nodes.new('ShaderNodeTexCoord')
mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Location'].default_value = (-0.62, -0.46, 0) if A.formato == '16x9' else (-0.5, -0.45, 0)
mp.inputs['Scale'].default_value = (1.0, 0.75, 1) if A.formato == '16x9' else (0.75, 1.0, 1)
nt.links.new(tc.outputs['Window'], mp.inputs['Vector'])
gr = nt.nodes.new('ShaderNodeTexGradient')
gr.gradient_type = 'SPHERICAL'
nt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
rp = nt.nodes.new('ShaderNodeValToRGB')
rp.color_ramp.interpolation = 'EASE'
rp.color_ramp.elements[0].position = 0.3
rp.color_ramp.elements[0].color = srgb('#0B1D58')
rp.color_ramp.elements[1].position = 1.0
rp.color_ramp.elements[1].color = srgb('#8DBBEA')
e = rp.color_ramp.elements.new(0.6)
e.color = srgb('#2350AE')
e = rp.color_ramp.elements.new(0.84)
e.color = srgb('#5E96D8')
nt.links.new(gr.outputs['Fac'], rp.inputs['Fac'])
fondo_cam = nt.nodes.new('ShaderNodeBackground')
nt.links.new(rp.outputs['Color'], fondo_cam.inputs['Color'])
# lo que ilumina y se refleja: un estudio azul uniforme y suave
fondo_luz = nt.nodes.new('ShaderNodeBackground')
fondo_luz.inputs['Color'].default_value = srgb('#3C6CC8')
fondo_luz.inputs['Strength'].default_value = 0.55
lp = nt.nodes.new('ShaderNodeLightPath')
mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
nt.links.new(fondo_luz.outputs[0], mx.inputs[1])
nt.links.new(fondo_cam.outputs[0], mx.inputs[2])
ow = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(mx.outputs[0], ow.inputs[0])

# suelo: azul profundo satinado que se funde con el fondo a lo lejos
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
suelo = bpy.context.object
ms = bpy.data.materials.new('suelo')
ms.use_nodes = True
nts = ms.node_tree
ps = nts.nodes['Principled BSDF']
pon(ps, 'Base Color', srgb('#0F2466'))
pon(ps, 'Roughness', 0.28)
pon(ps, ['Coat Weight', 'Clearcoat'], 0.3)
suelo.data.materials.append(ms)
suelo.is_shadow_catcher = True


def luz_area(nombre, pos, hacia, tam, potencia, color=(1, 1, 1), visible=False):
    d = bpy.data.lights.new(nombre, 'AREA')
    d.shape = 'RECTANGLE'
    d.size, d.size_y = tam
    d.energy = potencia
    d.color = color
    ob = bpy.data.objects.new(nombre, d)
    col.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    ob.visible_camera = visible
    return ob


c = tuple(CENTRO)
luz_area('principal', (-3.2, -4.2, 4.4), c, (4.5, 4.5), 900)
luz_area('relleno', (4.0, -3.4, 2.0), c, (3.5, 4.0), 320, color=(0.75, 0.86, 1.0))
for _l in (luz_area('contra_cian', (3.2, 3.2, 3.0), c, (1.0, 3.6), 700, color=(0.5, 0.85, 1.0)), luz_area('contra_izq', (-3.4, 2.8, 2.4), c, (0.8, 3.0), 420, color=(0.6, 0.75, 1.0))):
    _l.visible_glossy = False  # sin reflejos rectangulares quemados sobre la cinta de vidrio
luz_area('cenital', (0.5, 0.4, 5.2), c, (3.0, 3.0), 380)
# La cinta brilla por sí misma: se excluye de los focos para que no aparezcan reflejos blancos quemados sobre el
# vidrio (sigue reflejando el estudio azul, que es uniforme).
try:
    sin_cinta = bpy.data.collections.new('sin_cinta')
    for ob in CINTAS:
        sin_cinta.objects.link(ob)
    for co in sin_cinta.collection_objects:
        co.light_linking.link_state = 'EXCLUDE'
    for ob in col.objects:
        if ob.type == 'LIGHT':
            ob.light_linking.receiver_collection = sin_cinta
except Exception as err:
    print('sin enlace de luces:', err)

# ───────────────────────── cámara ─────────────────────────
cam_d = bpy.data.cameras.new('camara')
cam = bpy.data.objects.new('camara', cam_d)
col.objects.link(cam)
escena.camera = cam
cam_d.lens = 62 if A.formato != '16x9' else 56
if A.formato == '16x9':
    escena.render.resolution_x, escena.render.resolution_y = 1920, 1080
    cam.location = (-0.8, -7.9, 1.8)
    mira = Vector((0.5, 0, 1.22))
    cam_d.shift_x = -0.2  # el celular queda en la mitad derecha; la izquierda se reserva para el texto
else:
    escena.render.resolution_x, escena.render.resolution_y = 1080, 1920
    cam_d.sensor_fit = 'VERTICAL'
    cam.location = (-0.3, -12.2, 2.0)
    mira = Vector((0.55, 0, 1.3))
    cam_d.shift_y = 0.12  # el celular queda en la mitad inferior; arriba va el texto
cam.rotation_euler = (mira - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
cam_d.dof.use_dof = True
cam_d.dof.focus_distance = (CENTRO - Vector(cam.location)).length
cam_d.dof.aperture_fstop = 4.0
escena.render.resolution_percentage = A.escala

# ───────────────────────── render ─────────────────────────
escena.render.engine = 'CYCLES'
cy = escena.cycles
cy.samples = A.muestras
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.015
cy.max_bounces = 16
cy.transmission_bounces = 16
cy.glossy_bounces = 8
cy.transparent_max_bounces = 16
cy.caustics_reflective = False
cy.caustics_refractive = False
cy.sample_clamp_indirect = 6.0
cy.sample_clamp_direct = 0
try:
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
except Exception as err:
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
# 'Standard' conserva los azules saturados de la marca (AgX los vuelve verdosos y pálidos al subir la luz)
vs.view_transform = 'Standard'
try:
    vs.look = 'Medium High Contrast'
except Exception:
    pass
vs.exposure = -0.35
escena.render.image_settings.file_format = 'PNG'
escena.render.image_settings.color_mode = 'RGB'

# resplandor (bloom) en composición
escena.use_nodes = True
ct = escena.node_tree
ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers')
gl = ct.nodes.new('CompositorNodeGlare')
gl.glare_type = 'FOG_GLOW'
gl.quality = 'HIGH'
gl.threshold = 2.4
gl.size = 7
gl.mix = -0.4
out = ct.nodes.new('CompositorNodeComposite')
ct.links.new(rl.outputs['Image'], gl.inputs['Image'])
ct.links.new(gl.outputs['Image'], out.inputs['Image'])

if A.guardar:
    bpy.ops.wm.save_as_mainfile(filepath=A.guardar)
escena.render.filepath = A.salida
bpy.ops.render.render(write_still=True)
print('listo:', A.salida)

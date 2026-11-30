"""Escena 3D del episodio «¿Cuál de las cuatro? · El celular» (Aceleradores STEM · MESCyT).

Versión 2: fiel a los cuadros de referencia del storyboard (estudio azul suave, bloque de vidrio esmerilado,
celular despiezado en tres capas en abanico y cinta de vidrio que lo rodea por detrás).

Uso (fotograma fijo de un plano):
  blender -b -P blender/escena_celular.py -- --plano e --formato 16x9 --muestras 64 --escala 50 --salida out/blender/e.png
Planos: gancho · cuenta · s · t · e · m · cuatro      Formatos: 16x9 · 9x16      --gpu: OptiX/CUDA

Tomas animadas (30 fps; cada plano tiene su cámara, su recorrido y su acción):
  … --plano s --anim --salida out/blender/anim/            secuencia PNG  s_0000.png …
  … --plano s --anim --video --paso 2 --salida out/s.mp4   previsualización a 15 fps
  … --plano s --cuadro 20 --salida out/s_20.png            un fotograma suelto de la toma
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
ap.add_argument('--anim', action='store_true', help='renderiza la toma animada completa')
ap.add_argument('--cuadro', type=int, default=-1, help='renderiza un solo fotograma de la toma animada')
ap.add_argument('--paso', type=int, default=1, help='salto de fotogramas (2 = previsualización a 15 fps)')
ap.add_argument('--video', action='store_true', help='con --anim: escribe un MP4 en vez de la secuencia PNG')
ap.add_argument('--vista', default='filmic', help='tratamiento de color: agx · filmic · standard')
A = ap.parse_args(argv)
ANIM = A.anim or A.cuadro >= 0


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


def resta(ob, cortador, solver='EXACT'):
    bo = ob.modifiers.new('resta', 'BOOLEAN')
    bo.object = cortador
    bo.operation = 'DIFFERENCE'
    bo.solver = solver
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
    'gancho': dict(abre=0, giro=-28, incl=10, alto=0.5, placa=0, bateria=0, pantalla=0.2, malla=0, anillo=0),
    'cuenta': dict(abre=0, giro=22, incl=4, alto=0.42, placa=0, bateria=0, pantalla=0.2, malla=0, anillo=1),
    's': dict(abre=1, giro=-50, incl=7, alto=0.42, placa=0.12, bateria=1, pantalla=0, malla=0, anillo=0),
    't': dict(abre=0, giro=-26, incl=6, alto=0.42, placa=0, bateria=0, pantalla=1, malla=0, anillo=0),
    'e': dict(abre=1, giro=-50, incl=7, alto=0.42, placa=1, bateria=0.1, pantalla=0, malla=0, anillo=0),
    'm': dict(abre=0, giro=152, incl=6, alto=0.42, placa=0, bateria=0, pantalla=0, malla=1, anillo=0),
    'cuatro': dict(abre=1, giro=-50, incl=7, alto=0.42, placa=1, bateria=1, pantalla=0, malla=0, anillo=0),
    # toma continua (plano secuencia) de todo el episodio: solo tiene sentido animada (--anim / --cuadro)
    'toma': dict(abre=0, giro=0, incl=0, alto=0.42, placa=0, bateria=0, pantalla=0, malla=1, anillo=1),
}
E = PLANOS[A.plano]

# ───────────────────────── materiales ─────────────────────────
M_MARCO = material('marco', srgb('#1B2F66'), metal=1.0, rug=0.22)
M_TAPA = material('tapa', srgb('#22397A'), metal=0.0, rug=0.38, barniz=0.5)
M_NEGRO = material('negro', (0.004, 0.005, 0.01, 1), rug=0.08, barniz=1.0)
M_LENTE = material('lente', (0.003, 0.004, 0.012, 1), rug=0.02, barniz=1.0)
M_ARO = material('aro', srgb('#101C40'), metal=1.0, rug=0.15)
M_PLACA = material('placa', srgb('#021020'), rug=0.55, barniz=0.15)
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
PANT, ICONOS, GLIFOS, M_UI = [], [], [], None
# cristal frontal: se queda en el marco al despiezar (se ve la placa a través, con los reflejos del estudio)
M_CRISTAL = material('cristal', srgb('#DCEBFF'), rug=0.02, trans=1.0, ior=1.5)
placa_redonda('cristal', W - 0.06, 0.008, H - 0.06, RADIO - 0.026, M_CRISTAL, bisel=0.002, padre=frente, pos=(0, -D * 0.2 - 0.012, 0))
if ANIM or ab < 0.5:
    # pantalla (solo con el celular cerrado)
    PANT.append(placa_redonda('respaldo', W - 0.066, 0.004, H - 0.066, RADIO - 0.03, M_NEGRO, bisel=0, padre=frente, pos=(0, -D * 0.2 + 0.004, 0)))
    brillo = 0.03 + 1.5 * E['pantalla']
    # fondo de pantalla: degradado azul bajo un cristal brillante (refleja el estudio)
    M_UI = bpy.data.materials.new('ui_fondo')
    M_UI.use_nodes = True
    _nt = M_UI.node_tree
    _nt.nodes.clear()
    _tc = _nt.nodes.new('ShaderNodeTexCoord')
    _sp = _nt.nodes.new('ShaderNodeSeparateXYZ')
    _nt.links.new(_tc.outputs['Object'], _sp.inputs[0])
    _mr = _nt.nodes.new('ShaderNodeMapRange')  # altura del panel → 0…1
    _mr.inputs['From Min'].default_value = -(H - 0.085) / 2
    _mr.inputs['From Max'].default_value = (H - 0.085) / 2
    _nt.links.new(_sp.outputs['Z'], _mr.inputs['Value'])
    _rp = _nt.nodes.new('ShaderNodeValToRGB')
    _rp.color_ramp.elements[0].position = 0.0
    _rp.color_ramp.elements[0].color = srgb('#0C1F66')
    _rp.color_ramp.elements[1].position = 1.0
    _rp.color_ramp.elements[1].color = srgb('#6FA8F5')
    _e = _rp.color_ramp.elements.new(0.55)
    _e.color = srgb('#2452C4')
    _nt.links.new(_mr.outputs['Result'], _rp.inputs['Fac'])
    _em = _nt.nodes.new('ShaderNodeEmission')
    _em.inputs['Strength'].default_value = brillo
    _nt.links.new(_rp.outputs['Color'], _em.inputs['Color'])
    _gl = _nt.nodes.new('ShaderNodeBsdfGlossy')
    _gl.inputs['Roughness'].default_value = 0.2
    _fr = _nt.nodes.new('ShaderNodeFresnel')
    _fr.inputs['IOR'].default_value = 1.5
    _mx = _nt.nodes.new('ShaderNodeMixShader')
    _frm = _nt.nodes.new('ShaderNodeMath')  # tope al reflejo: sin rectángulos duros del foco sobre el cristal
    _frm.operation = 'MINIMUM'
    _frm.inputs[1].default_value = 0.2
    _nt.links.new(_fr.outputs[0], _frm.inputs[0])
    _nt.links.new(_frm.outputs[0], _mx.inputs['Fac'])
    _nt.links.new(_em.outputs[0], _mx.inputs[1])
    _nt.links.new(_gl.outputs[0], _mx.inputs[2])
    _o = _nt.nodes.new('ShaderNodeOutputMaterial')
    _nt.links.new(_mx.outputs[0], _o.inputs[0])
    PANT.append(placa_redonda('panel', W - 0.085, 0.002, H - 0.085, RADIO - 0.036, M_UI, bisel=0, padre=frente, pos=(0, -D * 0.2 - 0.0072, 0)))
    if (ANIM and A.plano in ('t', 'cuatro', 'toma')) or (not ANIM and E['pantalla'] > 0.5):
        # Apps como piezas 3D de vidrio luminoso que flotan sobre la pantalla (mismo lenguaje que la cinta y el
        # bloque): cantos biselados, brillo propio con degradado y un símbolo en relieve. Genéricas, sin marcas.
        _mats = {}

        def mat_tecla(color):
            if color not in _mats:
                m = material(f'tecla_{len(_mats)}', color, rug=0.1, barniz=1.0, emision=color, fuerza=1.15)
                nt = m.node_tree
                pr = nt.nodes['Principled BSDF']
                tc = nt.nodes.new('ShaderNodeTexCoord')
                sp = nt.nodes.new('ShaderNodeSeparateXYZ')
                nt.links.new(tc.outputs['Generated'], sp.inputs[0])
                dg = nt.nodes.new('ShaderNodeMath')  # degradado en diagonal: abajo-izquierda → arriba-derecha
                dg.operation = 'MULTIPLY_ADD'
                dg.inputs[1].default_value = 0.72
                nt.links.new(sp.outputs['Z'], dg.inputs[0])
                dx = nt.nodes.new('ShaderNodeMath')
                dx.operation = 'MULTIPLY'
                dx.inputs[1].default_value = 0.28
                nt.links.new(sp.outputs['X'], dx.inputs[0])
                nt.links.new(dx.outputs[0], dg.inputs[2])
                rp = nt.nodes.new('ShaderNodeValToRGB')
                rp.color_ramp.interpolation = 'EASE'
                rp.color_ramp.elements[0].position = 0.0
                rp.color_ramp.elements[0].color = (color[0] * 0.32, color[1] * 0.32, color[2] * 0.5, 1)
                rp.color_ramp.elements[1].position = 1.0
                rp.color_ramp.elements[1].color = (color[0] * 0.4 + 0.6, color[1] * 0.4 + 0.6, color[2] * 0.4 + 0.6, 1)
                e = rp.color_ramp.elements.new(0.52)
                e.color = color
                nt.links.new(dg.outputs[0], rp.inputs['Fac'])
                nt.links.new(rp.outputs['Color'], pr.inputs['Base Color'])
                for n in ('Emission Color', 'Emission'):
                    if n in pr.inputs:
                        nt.links.new(rp.outputs['Color'], pr.inputs[n])
                        break
                _mats[color] = m
            return _mats[color]

        M_GLIFO = emisor('glifo', (1, 1, 1, 1), 3.2)
        AZUL = srgb('#3D6BFF')
        LILA = srgb('#B9CBFF')
        PROF = srgb('#12277A')
        cols = 4
        paso = (W - 0.17) / cols
        GR = 0.034  # grosor de las piezas
        y_app = -D * 0.2 - 0.008 - GR / 2 - 0.006  # flotan un poco por delante del cristal
        z_top = H / 2 - 0.2

        def tecla(nombre, c0, f0, nc, nf, color, glifo, orden):
            """Pieza de nc×nf celdas con su esquina superior izquierda en la celda (c0, f0)."""
            w, h = paso * nc - paso * 0.3, paso * nf - paso * 0.3
            x = -(W - 0.17) / 2 + paso * (c0 + nc / 2)
            z = z_top - paso * (f0 + nf / 2)
            ob = placa_redonda(nombre, w, GR, h, min(w, h) * 0.27, mat_tecla(color), bisel=0.011, seg=10, padre=frente, pos=(x, y_app, z))
            ICONOS.append((orden, ob))
            yg = -GR / 2 - 0.0015
            if glifo == 'disco':
                GLIFOS.append(cilindro(nombre + '_g', min(w, h) * 0.2, 0.004, M_GLIFO, pos=(0, yg, 0), rot=(math.pi / 2, 0, 0), padre=ob, verts=32))
            elif glifo == 'barras':
                for k, lw in enumerate((0.62, 0.44, 0.54)):
                    GLIFOS.append(placa_redonda(f'{nombre}_g{k}', w * lw, 0.004, h * 0.085, h * 0.04, M_GLIFO, bisel=0, seg=4, padre=ob, pos=(-w * (0.62 - lw) / 2 - w * 0.02, yg, h * (0.2 - 0.2 * k))))
            elif glifo == 'onda':
                for k in range(5):
                    hh = h * (0.18, 0.4, 0.26, 0.5, 0.32)[k]
                    GLIFOS.append(placa_redonda(f'{nombre}_g{k}', w * 0.09, 0.004, hh, w * 0.04, M_GLIFO, bisel=0, seg=4, padre=ob, pos=(w * (-0.3 + 0.15 * k), yg, -h * 0.26 + hh / 2)))
            elif glifo == 'aro':
                GLIFOS.append(tubo(nombre + '_g', [(min(w, h) * 0.2 * math.cos(a * math.tau / 40), yg, min(w, h) * 0.2 * math.sin(a * math.tau / 40)) for a in range(41)], min(w, h) * 0.035, M_GLIFO, padre=ob, res=2))
            return ob

        GLIFOS = []
        # fila 0–1: cuatro apps pequeñas a la izquierda, un widget grande a la derecha
        for k, (c, f, col_, g) in enumerate([(0, 0, CIAN, 'disco'), (1, 0, AZUL, 'aro'), (0, 1, LILA, None), (1, 1, CIAN, 'aro')]):
            tecla(f'app_a{k}', c, f, 1, 1, col_, g, f)
        tecla('widget_a', 2, 0, 2, 2, ROJO, 'barras', 0.5)
        # filas 2–3: apps sueltas
        for k, (c, f, col_, g) in enumerate([(0, 2, AZUL, 'disco'), (1, 2, LILA, 'aro'), (2, 2, CIAN, None), (3, 2, AZUL, 'disco'),
                                              (0, 3, CIAN, 'aro'), (1, 3, ROJO, 'disco'), (2, 3, LILA, 'aro'), (3, 3, CIAN, None)]):
            tecla(f'app_b{k}', c, f, 1, 1, col_, g, f + c * 0.15)
        # filas 4–5: widget grande a la izquierda, cuatro apps a la derecha
        tecla('widget_b', 0, 4, 2, 2, AZUL, 'onda', 4.5)
        for k, (c, f, col_, g) in enumerate([(2, 4, LILA, 'disco'), (3, 4, ROJO, 'aro'), (2, 5, CIAN, 'aro'), (3, 5, AZUL, None)]):
            tecla(f'app_c{k}', c, f, 1, 1, col_, g, f + c * 0.15)
        # fila 6: widget ancho
        tecla('widget_c', 0, 6, 4, 1, PROF, 'barras', 6)
        # barra inferior (dock) de vidrio con cuatro apps
        dock = placa_redonda('dock', W - 0.15, 0.008, paso * 1.05, 0.05, material('dock', srgb('#9FC0FF'), rug=0.16, trans=0.85, ior=1.3, emision=srgb('#6FA6F0'), fuerza=0.25), bisel=0.003, seg=8, padre=frente, pos=(0, y_app + GR / 2 + 0.002, z_top - paso * 7.75))
        ICONOS.append((7.2, dock))
        for k, (col_, g) in enumerate([(CIAN, 'disco'), (LILA, 'aro'), (ROJO, 'disco'), (AZUL, 'aro')]):
            tecla(f'app_d{k}', k, 7.25, 1, 1, col_, g, 7.4 + k * 0.15)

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
M_PISTA = emisor('pista', (0.0, 0.62, 1.0, 1), 0.2 + 2.3 * E['placa'])
M_PISTA2 = emisor('pista2', (0.0, 0.28, 1.0, 1), 0.2 + 2.0 * E['placa'])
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
PISTAS = []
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
        PISTAS.append((r, tubo(f'pista_{k}', pts, 0.00085, m, padre=pcb, res=1)))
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
    PISTAS.append((8 + q % 12, tubo(f'pista_s_{q}', pts, 0.0008, M_PISTA2, padre=pcb, res=1)))

# 3 · tapa trasera. Al despiezar se ve por DENTRO (vista desde el frente): bandeja con la batería y los módulos
#     de cámara por su cara interior. Las lentes quedan en la cara exterior, que no se ve desde aquí.
tapa = vacio('tapa', padre=cel, pos=(0.05 * ab, SEP * 1.05, -0.02 * ab))
cuerpo = placa_redonda('cuerpo', W, D * 0.62, H, RADIO, M_MARCO, bisel=0.013, padre=tapa)
# botones laterales
placa_redonda('boton_d', 0.014, 0.03, 0.2, 0.004, M_MARCO, bisel=0.003, seg=4, padre=tapa, pos=(W / 2 + 0.004, 0, H * 0.14))
placa_redonda('boton_i1', 0.014, 0.03, 0.11, 0.004, M_MARCO, bisel=0.003, seg=4, padre=tapa, pos=(-W / 2 - 0.004, 0, H * 0.2))
placa_redonda('boton_i2', 0.014, 0.03, 0.11, 0.004, M_MARCO, bisel=0.003, seg=4, padre=tapa, pos=(-W / 2 - 0.004, 0, H * 0.1))
M_CELDAS, CHISPAS, interior = [], [], None
_antes = {o.name for o in bpy.data.objects if o.parent == tapa}
if True:  # el interior existe siempre: cerrado queda dentro del cuerpo, aplanado
    M_INT = material('interior', srgb('#0B1730'), metal=0.7, rug=0.42)
    M_ACERO = material('acero', srgb('#B9C6DC'), metal=1.0, rug=0.28)
    hueco = placa_redonda('hueco_tapa', W - 0.05, D * 0.5, H - 0.05, RADIO - 0.022, M_INT, bisel=0, padre=tapa, pos=(0, -D * 0.2, 0))
    resta(cuerpo, hueco, solver='FAST')  # con EXACT el vaciado no se aplicaba y la cara tapaba la pantalla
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
        M_CELDAS.append(emisor(f'energia_{k}', srgb('#39C8FF') if k < 4 else srgb('#3D6BFF'), 5.0 * eb if eb > 0.5 else 0.02))
        placa_redonda(f'celda_{k}', bw - 0.09, 0.003, ac / n - 0.03, 0.02, M_CELDAS[-1], bisel=0, seg=6, padre=tapa, pos=(0.02, yi - 0.0315, z))
    if eb > 0.5 or (ANIM and A.plano in ('s', 'cuatro', 'toma')):
        M_CH = emisor('chispa', CIAN, 26.0)
        for k in range(60):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.004, 0.01), segments=10, ring_count=6, location=(0.02 + random.uniform(-0.25, 0.25), yi - 0.05 - random.uniform(0, 0.3), bz + random.uniform(-0.4, 0.7)))
            s = bpy.context.object
            s.data.materials.append(M_CH)
            s.parent = tapa
            CHISPAS.append(s)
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
if True:
    # Batería, bobina y módulos cuelgan de la capa central, por su cara trasera (espejo en Y): al separar la
    # tapa se ven desde atrás, como en el cuadro S del storyboard. Cerrado, el conjunto se aplana.
    interior = vacio('interior', padre=pcb, pos=(0, 0.012, 0))
    interior.scale = (1, -1, 1)
    for _o in list(bpy.data.objects):
        if _o.parent == tapa and _o.name not in _antes and _o is not interior and not _o.name.startswith(('hueco_tapa', 'fondo_tapa')):
            _o.parent = interior
placa_redonda('lomo', W - 0.03, 0.006, H - 0.03, RADIO - 0.014, M_TAPA, bisel=0.002, padre=tapa, pos=(0, D * 0.31, 0))
ix, iz = -W / 2 + 0.225, H / 2 - 0.235
placa_redonda('isla', 0.34, 0.03, 0.36, 0.085, M_TAPA, bisel=0.008, padre=tapa, pos=(ix, D * 0.31 + 0.012, iz))
LENTES = [(ix - 0.075, iz + 0.085), (ix + 0.075, iz + 0.085), (ix - 0.075, iz - 0.075), (ix + 0.075, iz - 0.075)]
for i, (x, z) in enumerate(LENTES[:3]):
    cilindro(f'aro_{i}', 0.066, 0.03, M_ARO, pos=(x, D * 0.31 + 0.03, z), rot=(math.pi / 2, 0, 0), padre=tapa, bisel=0.006)
    cilindro(f'lente_{i}', 0.05, 0.006, M_LENTE, pos=(x, D * 0.31 + 0.046, z), rot=(math.pi / 2, 0, 0), padre=tapa)
    if i == 0:
        M_IRIS = emisor('iris_0', srgb('#3A6BFF'), 0.6 + 26 * E['malla'])
    cilindro(f'iris_{i}', 0.022, 0.003, M_IRIS if i == 0 else emisor(f'iris_{i}', srgb('#3A6BFF'), 0.6), pos=(x, D * 0.31 + 0.05, z), rot=(math.pi / 2, 0, 0), padre=tapa)
cilindro('flash', 0.026, 0.004, emisor('flash', srgb('#FFF3D6'), 1.2), pos=(*[LENTES[3][0]], D * 0.31 + 0.03, LENTES[3][1]), rot=(math.pi / 2, 0, 0), padre=tapa)

# malla de cálculo proyectada por la cámara (plano M)
proy = None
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
    proy = vacio('proyeccion', pos=tuple(origen), padre=tapa)
    malla.parent = proy
    malla.location = -origen
    wf = malla.modifiers.new('alambre', 'WIREFRAME')
    wf.thickness = 0.0045
    malla.data.materials.append(emisor('malla_m', CIAN, 6.0))
    M_RAYO = emisor('rayo', CIAN, 2.0)
    for (i, j) in [(0, 0), (n, 0), (0, n), (n, n)]:
        tubo(f'rayo_{i}_{j}', [tuple(origen), tuple(me.vertices[i * (n + 1) + j].co)], 0.0018, M_RAYO, padre=proy).location = -origen
    for (i, j) in [(4, 5), (9, 14), (15, 7), (17, 17), (6, 18)]:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, segments=14, ring_count=8, location=tuple(me.vertices[i * (n + 1) + j].co - origen))
        s = bpy.context.object
        s.data.materials.append(emisor(f'punto_{i}', BLANCO if (i + j) % 2 else ROJO, 18.0))
        s.parent = proy

# posición del celular: flota sobre el bloque, girado en tres cuartos
LOSA_Z = 0.2
CENTRO = Vector((0.55, 0, LOSA_Z + E['alto'] + H / 2))
raiz.location = CENTRO
raiz.scale = (1.22, 1.22, 1.22)
raiz.rotation_euler = (math.radians(-4), math.radians(E['incl']), math.radians(E['giro']))
if ab < 0.5:
    pcb.scale = (1, 0.2, 1)
    interior.scale = (1, -0.2, 1)

# ───────────────────────── bloque de vidrio esmerilado ─────────────────────────
M_LOSA = material('losa', srgb('#CFE3FF'), rug=0.16, trans=0.93, ior=1.3, emision=srgb('#4F8FF0'), fuerza=0.22)
# pedestal redondo, como en el storyboard, con aros de luz en la cara superior (laten cuando aterriza el celular)
losa = cilindro('losa', 1.3, LOSA_Z, M_LOSA, pos=(CENTRO.x, 0, LOSA_Z / 2), verts=128, bisel=0.035)
M_ONDA = emisor('onda_pedestal', CIAN, 0.6)
ONDAS = []
for _k, _r in enumerate((0.35, 0.62, 0.9, 1.14)):
    ONDAS.append(tubo(f'onda_{_k}', [(CENTRO.x + _r * math.cos(a * math.tau / 96), _r * math.sin(a * math.tau / 96), LOSA_Z + 0.004) for a in range(97)], 0.006, M_ONDA, res=2))

# anillo de cuenta atrás
ANILLOS = []
if E['anillo']:
    Rr = 0.86

    def arco(a0, a1, pasos=140):
        return [(CENTRO.x - Rr * math.sin(a0 + (a1 - a0) * k / pasos), CENTRO.y - Rr * math.cos(a0 + (a1 - a0) * k / pasos), LOSA_Z + 0.3) for k in range(pasos + 1)]
    ANILLOS.append(tubo('anillo_b', arco(0, math.tau * 0.74), 0.016, emisor('anillo_b', BLANCO, 12.0), res=4))
    ANILLOS.append(tubo('anillo_r', arco(math.tau * 0.76, math.tau * 0.995), 0.016, emisor('anillo_r', ROJO, 14.0), res=4))

# ───────────────────────── cinta de vidrio (elemento gráfico de la campaña) ─────────────────────────
# Como en la referencia: un aro ancho de vidrio translúcido, inclinado hacia la cámara, que rodea el celular por
# detrás, con vetas finas de luz a lo largo y una línea roja junto al borde; dos ramas salen hacia la derecha.
def mat_cinta(nombre, fuerza=1.0, opacidad=1.0):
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
    fl = N('ShaderNodeMapping'); fl.name = 'flujo'
    L(uv.outputs['UV'], fl.inputs['Vector'])
    mp = N('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.6, 5.0, 1.0)
    L(fl.outputs['Vector'], mp.inputs['Vector'])
    ru = N('ShaderNodeTexNoise')
    ru.inputs['Scale'].default_value = 2.2
    ru.inputs['Detail'].default_value = 1.5
    ru.inputs['Roughness'].default_value = 0.4
    L(mp.outputs['Vector'], ru.inputs['Vector'])
    d1 = N('ShaderNodeMath'); d1.operation = 'SUBTRACT'; d1.inputs[1].default_value = 0.5
    L(ru.outputs['Fac'], d1.inputs[0])
    su = N('ShaderNodeMath'); su.operation = 'MULTIPLY_ADD'; su.inputs[1].default_value = 0.34
    L(d1.outputs[0], su.inputs[0]); L(sep.outputs['Y'], su.inputs[2])
    # vetas finas adicionales, muy estiradas
    mp2 = N('ShaderNodeMapping')
    mp2.inputs['Scale'].default_value = (0.8, 34.0, 1.0)
    L(fl.outputs['Vector'], mp2.inputs['Vector'])
    ru2 = N('ShaderNodeTexNoise')
    ru2.inputs['Scale'].default_value = 3.0
    ru2.inputs['Detail'].default_value = 3.0
    L(mp2.outputs['Vector'], ru2.inputs['Vector'])
    fino = N('ShaderNodeValToRGB')
    fino.color_ramp.elements[0].position = 0.5; fino.color_ramp.elements[0].color = (0, 0, 0, 1)
    fino.color_ramp.elements[1].position = 0.68; fino.color_ramp.elements[1].color = (1, 1, 1, 1)
    L(ru2.outputs['Fac'], fino.inputs['Fac'])
    # color a lo ancho
    rp = N('ShaderNodeValToRGB')
    cr = rp.color_ramp
    cr.interpolation = 'EASE'
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.55, 0.95, 1.0, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.3, 0.8, 1.0, 1)
    for pos, c in [(0.1, (0.1, 0.75, 1.0, 1)), (0.26, (0.02, 0.28, 1.0, 1)), (0.44, (0.005, 0.05, 0.55, 1)), (0.6, (0.02, 0.2, 0.95, 1)), (0.74, (0.08, 0.6, 1.0, 1)), (0.86, (0.01, 0.08, 0.7, 1))]:
        e = cr.elements.new(pos); e.color = c
    L(su.outputs[0], rp.inputs['Fac'])
    # luminosidad a lo ancho (las zonas cian brillan, la franja profunda casi no)
    ri = N('ShaderNodeValToRGB')
    ir = ri.color_ramp
    ir.interpolation = 'EASE'
    ir.elements[0].position = 0.0; ir.elements[0].color = (1, 1, 1, 1)
    ir.elements[1].position = 1.0; ir.elements[1].color = (0.8, 0.8, 0.8, 1)
    for pos, v in [(0.12, 0.85), (0.28, 0.5), (0.44, 0.26), (0.6, 0.45), (0.74, 0.8), (0.86, 0.3)]:
        e = ir.elements.new(pos); e.color = (v, v, v, 1)
    L(su.outputs[0], ri.inputs['Fac'])
    # línea roja fina cerca del borde superior
    r1 = N('ShaderNodeMath'); r1.operation = 'SUBTRACT'; r1.inputs[1].default_value = 0.9
    L(sep.outputs['Y'], r1.inputs[0])
    r2 = N('ShaderNodeMath'); r2.operation = 'ABSOLUTE'
    L(r1.outputs[0], r2.inputs[0])
    r3 = N('ShaderNodeMapRange')
    r3.inputs['From Min'].default_value = 0.014; r3.inputs['From Max'].default_value = 0.03
    r3.inputs['To Min'].default_value = 1.0; r3.inputs['To Max'].default_value = 0.0
    L(r2.outputs[0], r3.inputs['Value'])
    cmix = N('ShaderNodeMixRGB')
    cmix.inputs['Color2'].default_value = (1.0, 0.03, 0.06, 1)
    L(r3.outputs['Result'], cmix.inputs['Fac']); L(rp.outputs['Color'], cmix.inputs['Color1'])
    # fuerza de emisión = bandas + vetas finas + rojo
    f0 = N('ShaderNodeMath'); f0.operation = 'MULTIPLY_ADD'; f0.inputs[1].default_value = 0.5
    L(fino.outputs['Color'], f0.inputs[0]); L(ri.outputs['Color'], f0.inputs[2])
    f1 = N('ShaderNodeMath'); f1.operation = 'MULTIPLY'; f1.inputs[1].default_value = 2.1 * fuerza
    L(f0.outputs[0], f1.inputs[0])
    f2 = N('ShaderNodeMath'); f2.operation = 'MULTIPLY_ADD'; f2.inputs[1].default_value = 1.6 * fuerza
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
    b1 = N('ShaderNodeMath'); b1.operation = 'SUBTRACT'; b1.inputs[0].default_value = 1.0; L(sep.outputs['Y'], b1.inputs[1])
    b2 = N('ShaderNodeMath'); b2.operation = 'MINIMUM'; L(sep.outputs['Y'], b2.inputs[0]); L(b1.outputs[0], b2.inputs[1])
    borde = N('ShaderNodeMapRange'); borde.interpolation_type = 'SMOOTHSTEP'
    borde.inputs['From Min'].default_value = 0.0; borde.inputs['From Max'].default_value = 0.075
    borde.inputs['To Min'].default_value = 1.0; borde.inputs['To Max'].default_value = 0.0
    L(b2.outputs[0], borde.inputs['Value'])
    cmix3 = N('ShaderNodeMixRGB')
    cmix3.inputs['Color2'].default_value = (0.55, 0.93, 1.0, 1)
    bf = N('ShaderNodeMath'); bf.operation = 'MULTIPLY'; bf.inputs[1].default_value = 0.6
    L(borde.outputs['Result'], bf.inputs[0]); L(bf.outputs[0], cmix3.inputs['Fac']); L(cmix2.outputs['Color'], cmix3.inputs['Color1'])
    f5 = N('ShaderNodeMath'); f5.operation = 'MULTIPLY_ADD'; f5.inputs[1].default_value = 0.8 * fuerza
    L(borde.outputs['Result'], f5.inputs[0]); L(f3.outputs[0], f5.inputs[2])
    L(cmix3.outputs['Color'], em.inputs['Color']); L(f5.outputs[0], em.inputs['Strength'])
    # opacidad: cuerpo translúcido, bandas luminosas más densas
    o1 = N('ShaderNodeMath'); o1.operation = 'MULTIPLY_ADD'; o1.inputs[1].default_value = 0.5; o1.inputs[2].default_value = 0.2 * opacidad
    L(ri.outputs['Color'], o1.inputs[0])
    o3 = N('ShaderNodeMath'); o3.operation = 'MAXIMUM'
    L(o1.outputs[0], o3.inputs[0]); L(r3.outputs['Result'], o3.inputs[1])
    ob_ = N('ShaderNodeMath'); ob_.operation = 'MULTIPLY'; ob_.inputs[1].default_value = 0.7; L(borde.outputs['Result'], ob_.inputs[0])
    o3b = N('ShaderNodeMath'); o3b.operation = 'MAXIMUM'; L(o3.outputs[0], o3b.inputs[0]); L(ob_.outputs[0], o3b.inputs[1])
    o4 = N('ShaderNodeMath'); o4.operation = 'MINIMUM'; o4.inputs[1].default_value = 0.82
    L(o3b.outputs[0], o4.inputs[0])
    tr = N('ShaderNodeBsdfTransparent')
    mx = N('ShaderNodeMixShader')
    L(o4.outputs[0], mx.inputs['Fac']); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    # reflejo de vidrio por encima
    gl = N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.3
    gl.inputs['Color'].default_value = (0.42, 0.56, 0.95, 1)
    fr = N('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.33
    mx2 = N('ShaderNodeMixShader')
    frs = N('ShaderNodeMath'); frs.operation = 'MINIMUM'; frs.inputs[1].default_value = 0.92
    L(fr.outputs[0], frs.inputs[0])
    L(frs.outputs[0], mx2.inputs['Fac']); L(mx.outputs[0], mx2.inputs[1]); L(gl.outputs[0], mx2.inputs[2])
    out = N('ShaderNodeOutputMaterial')
    L(mx2.outputs[0], out.inputs['Surface'])
    return m


CINTAS = []


def cinta_malla(nombre, puntos, mat, cerrada=False, grosor=0.12, grosor_sup=0.06, K=64, uv_largo=4.0):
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
                lp[uvl].uv = (uu * uv_largo, vv)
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


M_CINTA = mat_cinta('cinta_vidrio')
M_CINTA_F = mat_cinta('cinta_fondo', fuerza=0.7, opacidad=0.85)
# La cinta son aros de vidrio que ENVUELVEN al celular (la cámara puede girar 360° y siempre hay banda detrás y
# un tramo bajo en primer término). Cada aro tiene ondas, torsión y ancho variables: al girar sobre su eje la
# banda fluye de verdad. Jerarquía: pivote (precesión: hacia dónde se inclina) → inclinación → malla (giro).
AROS = []


def aro_cinta(nombre, centro, R, ancho, incl, mat, onda=0.12, lobulos=3, vuelco=16, vuelco_var=14, n=320, grosor=0.12, grosor_sup=0.06):
    piv = vacio(nombre + '_piv', pos=centro)
    inc = vacio(nombre + '_inc', padre=piv, rot=(math.radians(incl), 0, 0))
    pts = []
    for k in range(n):
        a = math.tau * k / n
        radial = Vector((math.cos(a), math.sin(a), 0))
        c = radial * (R + 0.06 * R * math.sin(2 * a + 1.3)) + Vector((0, 0, onda * math.sin(lobulos * a + 0.4)))
        v = math.radians(vuelco + vuelco_var * math.sin(2 * a + 1.1) + 0.5 * vuelco_var * math.sin(5 * a))
        d = Vector((0, 0, 1)) * math.cos(v) + radial * math.sin(v)
        pts.append((c, d, ancho * (1 + 0.22 * math.sin(lobulos * a + 2.0) + 0.1 * math.sin(7 * a))))
    ob = cinta_malla(nombre, pts, mat, cerrada=True, grosor=grosor, grosor_sup=grosor_sup, uv_largo=round(R * 2.7))
    ob.parent = inc
    AROS.append(dict(piv=piv, inc=inc, ob=ob))
    return ob


# Aro (el del plano E aprobado): detrás y a la izquierda del celular; gira sobre su eje para que la banda fluya.
aro_cinta('cinta_aro', (-0.35, 2.25, 1.32), 1.5, 0.72, 27, M_CINTA, onda=0.07, lobulos=3, vuelco=16, vuelco_var=7, n=260)
# Bandas largas que cruzan toda la escena por detrás, como en los cuadros 1, 2, 3 y 6 del storyboard. Son más
# largas que el encuadre y se deslizan a lo largo: sus ondas y torsiones viajan, así que la banda fluye.
BANDAS = []
for _nombre, _y0, _z0, _fase, _ancho, _amp in [('banda_media', 4.2, 1.95, 0.3, 0.36, 0.38), ('banda_baja', 3.3, 1.0, 2.1, 0.46, 0.26)]:
    _pts = []
    for _i in range(520):
        _x = -22 + 52 * _i / 519
        _c = Vector((_x, _y0 + 0.55 * math.sin(_x * 0.5 + _fase), _z0 + _amp * math.sin(_x * 0.62 + _fase * 1.7) + 0.12 * math.sin(_x * 1.9 + _fase)))
        _g = math.radians(14 + 34 * math.sin(_x * 0.55 + _fase) + 12 * math.sin(_x * 1.3))
        _pts.append((_c, Vector((0, math.sin(_g), math.cos(_g))), _ancho * (1 + 0.25 * math.sin(_x * 0.8 + _fase * 2))))
    BANDAS.append(cinta_malla(_nombre, _pts, M_CINTA_F, grosor=0.09, grosor_sup=0.045, uv_largo=26.0))


def coloca_cintas(f=0, remolino=0.0):
    """Hace fluir las cintas. remolino 0…1 lleva el aro a envolver al celular (cuadro 7 del storyboard)."""
    a = AROS[0]
    a['ob'].rotation_euler = (0, 0, f * 0.014)
    a['piv'].location = Vector((-0.35, 2.25, 1.32)).lerp(Vector((CENTRO.x, 0.25, 0.6)), remolino)
    a['piv'].scale = (1 + 0.3 * remolino, 1 + 0.3 * remolino, 1 - 0.45 * remolino)  # al envolver, la banda se hace más baja
    a['piv'].rotation_euler = (0, 0, 0.5 * remolino + 0.12 * math.sin(f * 0.02))
    a['inc'].rotation_euler = (math.radians(27 - 13 * remolino + 4 * (1 - remolino) * math.sin(f * 0.017)), math.radians(3 * math.sin(f * 0.023)), 0)
    for k, b in enumerate(BANDAS):
        b.location = (((0.022, -0.017)[k]) * f + (0, 6)[k], 0, 0.06 * math.sin(f * 0.03 + k))


coloca_cintas(0)

# ───────────────────────── estudio: fondo, suelo y luces ─────────────────────────
mundo = bpy.data.worlds.new('mundo')
escena.world = mundo
mundo.use_nodes = True
nt = mundo.node_tree
nt.nodes.clear()
# Estudio oscuro: la cámara ve un degradado azul noche con un resplandor suave detrás del celular; el resto de
# los rayos (luz ambiente y reflejos) ven un azul profundo uniforme y tenue.
tc = nt.nodes.new('ShaderNodeTexCoord')
mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Location'].default_value = (-0.6, -0.4, 0) if A.formato == '16x9' else (-0.5, -0.45, 0)
mp.inputs['Scale'].default_value = (1.0, 0.75, 1) if A.formato == '16x9' else (0.75, 1.0, 1)
nt.links.new(tc.outputs['Window'], mp.inputs['Vector'])
gr = nt.nodes.new('ShaderNodeTexGradient')
gr.gradient_type = 'SPHERICAL'
nt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
rp = nt.nodes.new('ShaderNodeValToRGB')
rp.color_ramp.interpolation = 'EASE'
rp.color_ramp.elements[0].position = 0.2
rp.color_ramp.elements[0].color = srgb('#020716')
rp.color_ramp.elements[1].position = 1.0
rp.color_ramp.elements[1].color = srgb('#1F55B8')
for _p, _c in ((0.5, '#061340'), (0.8, '#0C2E84')):
    _e = rp.color_ramp.elements.new(_p)
    _e.color = srgb(_c)
nt.links.new(gr.outputs['Fac'], rp.inputs['Fac'])
fondo_cam = nt.nodes.new('ShaderNodeBackground')
nt.links.new(rp.outputs['Color'], fondo_cam.inputs['Color'])
fondo_luz = nt.nodes.new('ShaderNodeBackground')
fondo_luz.inputs['Color'].default_value = srgb('#0A2266')
fondo_luz.inputs['Strength'].default_value = 0.35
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
pon(ps, 'Base Color', srgb('#020510'))
pon(ps, 'Roughness', 0.3)
pon(ps, ['Coat Weight', 'Clearcoat'], 0.25)
suelo.data.materials.append(ms)  # piso de estudio pulido: refleja el celular y la cinta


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
# Esquema de producto: caja de luz suave arriba-izquierda, dos tiras de contorno por detrás (dibujan los cantos),
# una tira cenital para los brillos largos del marco y un toque cálido bajo por la derecha.
luz_area('principal', (-3.0, -4.6, 4.6), c, (3.6, 3.6), 520, color=(0.94, 0.97, 1.0))
luz_area('tira_izq', (-3.7, 2.7, 2.6), c, (0.4, 4.4), 1100, color=(0.5, 0.82, 1.0))
luz_area('tira_der', (3.7, 2.5, 2.9), c, (0.4, 4.4), 850, color=(0.72, 0.86, 1.0))
luz_area('cenital', (0.5, 0.2, 5.2), c, (1.3, 3.8), 340)
luz_area('calida', (4.0, -2.4, 0.8), c, (0.6, 2.4), 150, color=(1.0, 0.76, 0.6))
luz_area('relleno', (0.2, -6.5, 1.4), c, (4.5, 2.2), 70, color=(0.7, 0.82, 1.0))
# La cinta brilla por sí misma: se excluye de los focos para que no aparezcan reflejos blancos quemados sobre el
# vidrio (sigue reflejando el estudio azul, que es uniforme).
try:
    sin_cinta = bpy.data.collections.new('sin_cinta')
    for ob in CINTAS:
        sin_cinta.objects.link(ob)
    for co in sin_cinta.collection_objects:
        co.light_linking.link_state = 'EXCLUDE'
    sin_piso = bpy.data.collections.new('sin_cinta_ni_piso')
    for ob in CINTAS + [suelo]:
        sin_piso.objects.link(ob)
    for co in sin_piso.collection_objects:
        co.light_linking.link_state = 'EXCLUDE'
    for ob in col.objects:
        if ob.type == 'LIGHT':
            ob.light_linking.receiver_collection = sin_piso if ob.name.startswith('tira') else sin_cinta
except Exception as err:
    print('sin enlace de luces:', err)

# ───────────────────────── cámara ─────────────────────────
cam_d = bpy.data.cameras.new('camara')
cam = bpy.data.objects.new('camara', cam_d)
col.objects.link(cam)
escena.camera = cam
cam_d.lens = 62
if A.formato == '16x9':
    escena.render.resolution_x, escena.render.resolution_y = 1920, 1080
    cam.location = (-0.8, -7.9, 2.05)
    mira = Vector((0.5, 0, 1.22))
    cam_d.shift_x = -0.12  # el celular queda en la mitad derecha; la izquierda se reserva para el texto
else:
    escena.render.resolution_x, escena.render.resolution_y = 1080, 1920
    cam_d.sensor_fit = 'VERTICAL'
    cam.location = (-0.3, -12.2, 2.0)
    mira = Vector((0.55, 0, 1.3))
    cam_d.shift_y = 0.12  # el celular queda en la mitad inferior; arriba va el texto
cam.rotation_euler = (mira - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
cam_d.dof.use_dof = True
cam_d.dof.focus_distance = (CENTRO - Vector(cam.location)).length
cam_d.dof.aperture_fstop = 3.2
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
if A.vista == 'agx':
    vs.view_transform = 'AgX'
    for _lk in ('AgX - Punchy', 'Punchy'):
        try:
            vs.look = _lk
            break
        except Exception:
            pass
    vs.exposure = 0.35
elif A.vista == 'filmic':
    vs.view_transform = 'Filmic'
    for _lk in ('Filmic - High Contrast', 'High Contrast'):
        try:
            vs.look = _lk
            break
        except Exception:
            pass
    vs.exposure = 0.5
else:
    vs.view_transform = 'Standard'
    try:
        vs.look = 'Medium High Contrast'
    except Exception:
        pass
    vs.exposure = -0.2
escena.render.image_settings.file_format = 'PNG'
escena.render.image_settings.color_mode = 'RGB'

# composición: resplandor suave y viñeta
escena.use_nodes = True
ct = escena.node_tree
ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers')
gl = ct.nodes.new('CompositorNodeGlare')
gl.glare_type = 'FOG_GLOW'
gl.quality = 'HIGH'
gl.threshold = 2.2
gl.size = 8
gl.mix = -0.7
ct.links.new(rl.outputs['Image'], gl.inputs['Image'])
el = ct.nodes.new('CompositorNodeEllipseMask')
el.width, el.height = 0.92, 0.9
bl = ct.nodes.new('CompositorNodeBlur')
bl.use_relative = True
bl.factor_x = bl.factor_y = 22
bl.filter_type = 'FAST_GAUSS'
ct.links.new(el.outputs[0], bl.inputs['Image'])
vr = ct.nodes.new('CompositorNodeMapRange')  # la viñeta oscurece como mucho un 45 % en las esquinas
vr.inputs['To Min'].default_value = 0.55
vr.inputs['To Max'].default_value = 1.0
ct.links.new(bl.outputs[0], vr.inputs['Value'])
vm = ct.nodes.new('CompositorNodeMixRGB')
vm.blend_type = 'MULTIPLY'
vm.inputs['Fac'].default_value = 1.0
ct.links.new(gl.outputs['Image'], vm.inputs[1])
ct.links.new(vr.outputs[0], vm.inputs[2])
out = ct.nodes.new('CompositorNodeComposite')
ct.links.new(vm.outputs['Image'], out.inputs['Image'])

# ───────────────────────── animación de las tomas ─────────────────────────
# Cada plano es una toma con su propio ángulo y recorrido de cámara, su acción y la cinta fluyendo.
# Se hornea un fotograma clave por fotograma (30 fps). Tiempos del episodio: gancho 0–1,5 s · cuenta 1,5–3 s ·
# S 3–5 · T 5–7 · E 7–9 · M 9–11 · las cuatro + titular 11–17,5 s (el cierre va en Remotion).
DUR = {'gancho': 45, 'cuenta': 45, 's': 60, 't': 60, 'e': 60, 'm': 60, 'cuatro': 195, 'toma': 525}


def _c(x):
    return max(0.0, min(1.0, x))


def rampa(f, a, b):
    return _c((f - a) / (b - a))


def suave(t):
    t = _c(t)
    return t * t * (3 - 2 * t)


def fuera(t, n=3):  # salida rápida que frena (snappy)
    return 1 - (1 - _c(t)) ** n


def rebote(t, c1=1.1):  # llega, se pasa un poco y asienta
    t = _c(t) - 1
    return 1 + (c1 + 1) * t ** 3 + c1 * t ** 2


def mezcla(a, b, t):
    if isinstance(a, (tuple, list, Vector)):
        return Vector(a).lerp(Vector(b), t)
    return a + (b - a) * t


def clave(f, pts, facil=None):
    """Interpola una lista [(fotograma, valor), …] con entrada y salida suaves entre claves."""
    facil = facil or suave
    if f <= pts[0][0]:
        return pts[0][1]
    for (f0, v0), (f1, v1) in zip(pts, pts[1:]):
        if f <= f1:
            return mezcla(v0, v1, facil((f - f0) / (f1 - f0)))
    return pts[-1][1]


def spline(f, pts):
    """Catmull-Rom por las claves [(fotograma, vector), …]: recorrido continuo, sin paradas ni cortes."""
    k = 0
    while k < len(pts) - 2 and f > pts[k + 1][0]:
        k += 1
    f0, f1 = pts[k][0], pts[k + 1][0]
    t = _c((f - f0) / (f1 - f0))
    t = t + 0.55 * (suave(t) - t)  # se demora un poco en cada clave y acelera entre ellas
    p0 = Vector(pts[max(k - 1, 0)][1])
    p1 = Vector(pts[k][1])
    p2 = Vector(pts[k + 1][1])
    p3 = Vector(pts[min(k + 2, len(pts) - 1)][1])
    return 0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)


# cámara de la toma continua: (fotograma, posición, punto de mira, focal)
CAM_TOMA = [
    (0, (1.4, -8.9, 1.0), (0.5, 0, 1.9), 50),      # gancho: contrapicado, el celular cae
    (24, (1.2, -8.5, 1.15), (0.5, 0, 1.45), 52),
    (45, (1.0, -8.3, 1.5), (0.55, 0, 1.4), 54),
    (68, (0.5, -8.3, 2.5), (0.55, 0, 1.2), 54),    # cuenta atrás: sube para ver el anillo
    (90, (0.2, -8.0, 2.3), (0.6, 0, 1.25), 56),
    (125, (-0.3, -6.6, 1.75), (0.85, -0.1, 1.35), 60),  # S: entra hacia la batería
    (150, (0.0, -6.9, 1.6), (0.8, -0.1, 1.35), 60),
    (180, (1.5, -7.1, 1.1), (0.55, 0, 1.4), 58),   # T: contrapicado a la pantalla
    (210, (1.2, -7.3, 1.2), (0.55, 0, 1.4), 58),
    (240, (-0.9, -8.5, 2.1), (0.5, 0, 1.36), 62),  # E: el despiece aprobado
    (270, (-0.5, -8.0, 2.0), (0.5, 0, 1.36), 62),
    (305, (1.7, -5.7, 1.45), (0.05, -0.5, 1.85), 54),  # M: la cámara trasera de perfil, la malla sale hacia la izquierda
    (330, (1.4, -5.4, 1.6), (0.05, -0.5, 1.85), 54),
    (400, (2.4, -10.6, 1.9), (2.0, 0, 1.3), 52),   # las cuatro: se abre el plano, celular a la izquierda
    (525, (2.7, -11.3, 1.95), (2.1, 0, 1.3), 52),
]


def toma(f):
    """Plano secuencia del episodio (17,5 s): el celular hace todo; la cámara lo acompaña sin cortar."""
    e = {}
    # en la cuenta atrás el celular da una vuelta completa dentro del anillo de luz (cuadro 2 del storyboard)
    e['giro'] = clave(f, [(0, 150), (24, 205), (45, 200), (90, -180), (104, -195), (150, -195), (172, -360), (210, -360), (226, -410),
                          (270, -410), (296, -588), (330, -580), (362, -720), (525, -710)])
    e['incl'] = clave(f, [(0, 34), (24, 22), (45, 20), (60, 0), (90, 0), (104, 12), (150, 12), (166, 0), (210, 0), (226, 7), (270, 7),
                          (296, 14), (330, 14), (362, 2), (525, 2)])
    if f < 45:
        e['alto'] = mezcla(3.7, 0.5, rebote(rampa(f, 0, 22)))
    else:
        e['alto'] = clave(f, [(45, 0.5), (66, 0.24), (90, 0.24), (104, 0.5), (270, 0.45), (296, 0.5), (330, 0.5), (362, 0.46), (525, 0.46)])
    e['abre'] = fuera(rampa(f, 212, 226), 5) * (1 - suave(rampa(f, 270, 283)))
    e['tapa_fuera'] = fuera(rampa(f, 96, 112), 4) * (1 - suave(rampa(f, 144, 157)))
    e['bateria'] = suave(rampa(f, 106, 122)) * (1 - suave(rampa(f, 140, 152)))
    e['pantalla'] = suave(rampa(f, 168, 178)) * (1 - rampa(f, 206, 213)) + suave(rampa(f, 352, 364))
    e['iconos'] = rampa(f, 174, 202) if f < 214 else rampa(f, 358, 388)
    e['placa'] = mezcla(0.1, 1.0, suave(rampa(f, 222, 250))) * (1 - 0.9 * suave(rampa(f, 266, 281)))
    e['malla'] = fuera(rampa(f, 298, 320)) * (1 - suave(rampa(f, 328, 340)))
    e['anillo'] = rampa(f, 42, 50) * (1 - suave(rampa(f, 54, 88)))
    e['losa'] = 0.1 + 0.9 * math.exp(-((f - 20) / 5.0) ** 2) + 0.6 * math.exp(-((f - 364) / 7.0) ** 2)
    e['remolino'] = suave(rampa(f, 332, 410))
    e['cam'] = spline(f, [(k[0], k[1]) for k in CAM_TOMA])
    e['mira'] = spline(f, [(k[0], k[2]) for k in CAM_TOMA])
    e['lente'] = clave(f, [(k[0], k[3]) for k in CAM_TOMA])
    e['shift_x'] = mezcla(-0.12, 0.0, suave(rampa(f, 335, 400)))
    e['foco_mira'] = suave(rampa(f, 286, 300)) * (1 - suave(rampa(f, 332, 346)))
    return e


def estado(plano, f, N):
    """Valores de la toma en el fotograma f (0…N-1)."""
    t = f / max(1, N - 1)
    e = dict(giro=E['giro'], incl=E['incl'], alto=E['alto'], abre=float(E['abre']), placa=float(E['placa']), bateria=0.0,
             pantalla=0.0, iconos=0.0, malla=0.0, anillo=1.0, losa=0.1, dx=0.0, lente=62, shift_x=-0.12, pistas=1.0,
             tapa_fuera=0.0, remolino=0.0, foco_mira=0.0)
    if plano == 'toma':
        e.update(toma(f))
        return e
    if plano == 'gancho':  # el celular cae girando sobre el bloque; contrapicado que se acerca
        k = rebote(rampa(f, 0, 20))
        e.update(alto=mezcla(3.6, 0.5, k), giro=mezcla(-215, -28, fuera(rampa(f, 0, 24))) + 10 * t, incl=mezcla(42, 10, fuera(rampa(f, 0, 22))),
                 pantalla=0.2, losa=0.1 + 0.9 * math.exp(-((f - 17) / 5.0) ** 2), lente=52, shift_x=-0.05,
                 cam=mezcla((2.1, -7.9, 0.85), (1.45, -6.7, 1.05), suave(t)), mira=(0.5, 0, 1.45))
    elif plano == 'cuenta':  # picado suave en órbita; el anillo se vacía
        ang = math.radians(mezcla(-9, 10, suave(t)))
        e.update(giro=mezcla(16, 34, t), pantalla=0.2, anillo=1 - suave(rampa(f, 3, 42)), lente=52, shift_x=-0.06,
                 cam=(0.55 + 8.6 * math.sin(ang), -8.6 * math.cos(ang), 3.0), mira=(0.55, 0, 1.38))
    elif plano == 's':  # el celular se abre de golpe y la cámara entra hacia la batería
        ab = fuera(rampa(f, 3, 17), 5)
        e.update(abre=ab, giro=mezcla(-36, -46, suave(t)), bateria=suave(rampa(f, 13, 26)), placa=0.12, pantalla=0.2, lente=60, shift_x=-0.08,
                 cam=mezcla((0.2, -8.6, 2.1), (1.2, -6.4, 1.75), suave(t)), mira=mezcla((0.55, 0, 1.38), (0.9, 0.25, 1.33), suave(t)))
    elif plano == 't':  # contrapicado desde la derecha; la pantalla se enciende y las apps aparecen
        e.update(giro=mezcla(18, 6, suave(t)), incl=5, pantalla=suave(rampa(f, 2, 9)), iconos=rampa(f, 7, 34), lente=58, shift_x=0.1,
                 cam=mezcla((2.9, -7.5, 0.8), (2.1, -6.6, 1.0), suave(t)), mira=(0.55, 0, 1.42))
    elif plano == 'e':  # despiece en abanico; las pistas se dibujan desde el procesador
        e.update(abre=mezcla(0.8, 1.0, fuera(rampa(f, 0, 10))), giro=mezcla(-52, -47, t), placa=mezcla(0.12, 1.0, suave(rampa(f, 5, 30))), pistas=-1, lente=62,
                 cam=mezcla((-1.5, -8.7, 2.35), (-0.45, -7.3, 1.95), suave(t)), mira=(0.5, 0, 1.22))
    elif plano == 'm':  # macro de la cámara trasera; la malla sale de la lente
        e.update(giro=mezcla(128, 140, suave(t)), malla=fuera(rampa(f, 5, 30)), lente=54, shift_x=0.0,
                 cam=mezcla((2.3, -6.6, 1.3), (1.5, -5.7, 1.55), suave(t)), mira=(0.05, -0.5, 1.82))
    elif plano == 'cuatro':  # todo encendido → se cierra → la cámara se abre y deja sitio a Camila y Elías
        cierra = suave(rampa(f, 58, 84))
        e.update(abre=1 - cierra, giro=mezcla(mezcla(-50, -44, rampa(f, 0, 58)), -10, cierra) + 6 * rampa(f, 84, N - 1), incl=mezcla(7, 2, cierra),
                 placa=1 - cierra, bateria=1 - suave(rampa(f, 54, 72)), pantalla=suave(rampa(f, 84, 94)), iconos=rampa(f, 88, 112),
                 losa=0.1 + 0.8 * math.exp(-((f - 86) / 6.0) ** 2))
        aleja = suave(rampa(f, 58, 150))
        if A.formato == '16x9':
            e.update(cam=mezcla(mezcla((-0.8, -7.9, 2.05), (-0.3, -7.6, 2.0), rampa(f, 0, 58)), (2.6, -11.2, 1.9), aleja), mira=mezcla((0.5, 0, 1.22), (2.1, 0, 1.3), aleja),
                     lente=mezcla(62, 52, aleja), shift_x=mezcla(-0.12, 0.0, aleja))
        else:
            e.update(cam=mezcla(mezcla((-0.8, -7.9, 2.05), (-0.3, -7.6, 2.0), rampa(f, 0, 58)), (0.9, -9.6, 2.3), aleja), mira=mezcla((0.5, 0, 1.22), (0.6, 0, 1.0), aleja), lente=62)
    return e


def _clave(sock, valor, f):
    sock.default_value = valor
    sock.keyframe_insert('default_value', frame=f)


def _fuerza(m):
    return m.node_tree.nodes['Emission'].inputs['Strength']


def hornea(plano, N):
    previa = None
    losa_em = M_LOSA.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    flujo = M_CINTA.node_tree.nodes['flujo'].inputs['Location']
    if plano in ('e', 'toma'):  # las pistas se dibujan en abanico desde el procesador
        for r, ob in PISTAS:
            f0 = (5 if plano == 'e' else 220) + r * 0.9
            ob.data.bevel_factor_end = 0.0
            ob.data.keyframe_insert('bevel_factor_end', frame=f0)
            ob.data.bevel_factor_end = 1.0
            ob.data.keyframe_insert('bevel_factor_end', frame=f0 + 11)
    for f in range(N):
        e = estado(plano, f, N)
        ab = e['abre']
        flota = 0.022 * math.sin(f * 0.11) if plano != 'gancho' else 0.022 * math.sin(f * 0.11) * rampa(f, 22, 40)
        raiz.location = (CENTRO.x + e['dx'], 0, LOSA_Z + e['alto'] + H / 2 + flota)
        raiz.rotation_euler = (math.radians(-4), math.radians(e['incl']), math.radians(e['giro']))
        raiz.keyframe_insert('location', frame=f)
        raiz.keyframe_insert('rotation_euler', frame=f)
        tf = e['tapa_fuera']  # la tapa trasera se separa sola (cuadro S): flota hacia un lado y gira un poco
        frente.location = (-0.06 * ab, -0.5 * ab, 0.02 * ab)
        tapa.location = (0.05 * ab - 0.86 * tf, 0.525 * ab + 0.34 * tf, -0.02 * ab + 0.05 * tf)
        tapa.rotation_euler = (0, math.radians(4 * tf), math.radians(-16 * tf))
        frente.keyframe_insert('location', frame=f)
        tapa.keyframe_insert('location', frame=f)
        tapa.keyframe_insert('rotation_euler', frame=f)
        # cerrado: la placa y el interior se aplanan dentro del cuerpo; la pantalla solo existe cerrada
        plano_y = mezcla(0.2, 1.0, _c(ab * 6))
        pcb.scale = (1, plano_y, 1)
        pcb.keyframe_insert('scale', frame=f)
        if interior:  # cuelga de la placa: se compensa su aplastamiento para que la batería salga al quitar la tapa
            interior.scale = (1, -max(plano_y, 0.2 + 0.8 * tf) / plano_y, 1)
            interior.keyframe_insert('scale', frame=f)
        for ob in PANT + [o for _, o in ICONOS] + GLIFOS:
            ob.hide_render = ab > 0.015
            ob.keyframe_insert('hide_render', frame=f)
        if M_UI:
            _clave(_fuerza(M_UI), 0.03 + 1.5 * e['pantalla'], f)
        for orden, ob in ICONOS:
            k = rebote(_c(e['iconos'] * 10.5 - orden), 1.6) if e['iconos'] > 0 else 0.0
            ob.scale = (max(k, 0.0001),) * 3
            ob.keyframe_insert('scale', frame=f)
        _clave(_fuerza(M_PISTA), 0.2 + 2.3 * e['placa'], f)
        _clave(_fuerza(M_PISTA2), 0.2 + 2.0 * e['placa'], f)
        _clave(_fuerza(M_NUCLEO), 0.4 + 9.0 * e['placa'], f)
        eb = e['bateria']
        for k, m in enumerate(M_CELDAS):  # las celdas se encienden de abajo arriba
            _clave(_fuerza(m), 0.02 + 5.0 * suave(eb * 2.2 - k * 0.3), f)
        for k, ob in enumerate(CHISPAS):
            v = suave(eb * 1.6 - (k % 7) * 0.08) * (0.75 + 0.25 * math.sin(f * 0.5 + k))
            ob.scale = (max(v, 0.0001),) * 3
            ob.keyframe_insert('scale', frame=f)
        if proy:
            proy.scale = (max(e['malla'], 0.0001),) * 3
            proy.keyframe_insert('scale', frame=f)
            _clave(_fuerza(M_IRIS), 0.6 + 26 * suave(rampa(f, 2, 8)), f)
        if ANILLOS:
            p = e['anillo']
            for ob, (a0, a1) in zip(ANILLOS, [(0.0, 0.74), (0.76, 0.995)]):
                ob.data.bevel_factor_end = _c((p - a0) / (a1 - a0))
                ob.data.keyframe_insert('bevel_factor_end', frame=f)
        _clave(losa_em, e['losa'], f)
        _clave(_fuerza(M_ONDA), 0.5 + 9.0 * max(0.0, e['losa'] - 0.1), f)
        coloca_cintas(f, e['remolino'])
        for _o in (AROS[0]['piv'], AROS[0]['inc'], AROS[0]['ob']):
            _o.keyframe_insert('location', frame=f)
            _o.keyframe_insert('rotation_euler', frame=f)
            _o.keyframe_insert('scale', frame=f)
        for _b in BANDAS:
            _b.keyframe_insert('location', frame=f)
        flujo.default_value[0] = f * 0.016
        flujo.keyframe_insert('default_value', index=0, frame=f)
        # cámara
        mira = Vector(e['mira'])
        pos = Vector(e['cam'])
        if A.formato == '9x16':  # misma dirección, más lejos: el encuadre vertical necesita distancia
            pos = mira + (pos - mira) * (1.5 if plano != 'cuatro' else 1.25)
        cam.location = pos
        rot = (mira - pos).to_track_quat('-Z', 'Y').to_euler()
        if previa:
            rot.make_compatible(previa)
        previa = rot.copy()
        cam.rotation_euler = rot
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
        cam_d.lens = e['lente']
        cam_d.keyframe_insert('lens', frame=f)
        if A.formato == '16x9':
            cam_d.shift_x = e['shift_x']
            cam_d.keyframe_insert('shift_x', frame=f)
        _fm = 1.0 if plano == 'm' else e['foco_mira']
        cam_d.dof.focus_distance = mezcla((Vector(raiz.location) - pos).length, (mira - pos).length, _fm)
        cam_d.keyframe_insert('dof.focus_distance', frame=f)


if A.guardar and not ANIM:
    bpy.ops.wm.save_as_mainfile(filepath=A.guardar)
if ANIM:
    N = DUR[A.plano]
    hornea(A.plano, N)
    escena.frame_start, escena.frame_end, escena.frame_step = 0, N - 1, max(1, A.paso)
    escena.render.fps = max(1, 30 // max(1, A.paso))
    escena.render.use_persistent_data = True
    escena.render.use_motion_blur = True
    escena.render.motion_blur_shutter = 0.35
    if A.plano == 'm':
        cam_d.dof.aperture_fstop = 2.8
    if A.guardar:
        bpy.ops.wm.save_as_mainfile(filepath=A.guardar)
    if A.cuadro >= 0:
        escena.frame_set(A.cuadro)
        escena.render.filepath = A.salida
        bpy.ops.render.render(write_still=True)
    else:
        if A.video:
            # el H.264 exige ancho y alto pares
            _r = escena.render
            _r.resolution_x = int(_r.resolution_x * A.escala / 100) // 2 * 2
            _r.resolution_y = int(_r.resolution_y * A.escala / 100) // 2 * 2
            _r.resolution_percentage = 100
            escena.render.image_settings.file_format = 'FFMPEG'
            escena.render.ffmpeg.format = 'MPEG4'
            escena.render.ffmpeg.codec = 'H264'
            escena.render.ffmpeg.constant_rate_factor = 'HIGH'
            escena.render.filepath = A.salida
        else:
            escena.render.filepath = A.salida.rstrip('/') + f'/{A.plano}_'
        bpy.ops.render.render(animation=True)
else:
    escena.render.filepath = A.salida
    bpy.ops.render.render(write_still=True)
print('listo:', A.salida)

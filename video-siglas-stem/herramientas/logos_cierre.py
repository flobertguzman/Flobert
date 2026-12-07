#!/usr/bin/env python3
"""Prepara los logos de las instituciones participantes para el cierre (fondo transparente y recorte al contenido).

Uso: python3 -I herramientas/logos_cierre.py CARPETA_DE_LOGOS
     (la carpeta descomprimida de «Logos Acelerador STEM»; escribe public/logos/*.png)
Los logos que vienen sobre fondo claro opaco (JPG/PNG sin transparencia) se separan del fondo con «des-mezcla»:
cada píxel se toma como el color del logo sobre ese fondo, así los bordes suaves quedan limpios.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = Path(sys.argv[1])
DESTINO = RAIZ / 'public' / 'logos'
DESTINO.mkdir(parents=True, exist_ok=True)
LOGOS = {  # nombre de salida → archivo del paquete (orden del cierre)
    'mescyt': '9- Logo del MESCYT.png',
    'educacion': '2- Logo del Ministerio de Educaci#U00f3n.webp',
    'micm': '3- Logo del MICM.png',
    'labpp': '16- Logo del Laboratorio de Pol#U00edticas P#U00fablicas MINPRE.jpg',
    'minpre': '15- Logo del MINPRE.png',
}
ALTO = 600  # alto de trabajo, sobra para 1080p


def sin_fondo(img):
    rgb = np.asarray(img.convert('RGB'), np.float32)
    esquinas = np.concatenate([rgb[:8, :8].reshape(-1, 3), rgb[:8, -8:].reshape(-1, 3), rgb[-8:, :8].reshape(-1, 3), rgb[-8:, -8:].reshape(-1, 3)])
    fondo = np.median(esquinas, axis=0)
    a = np.clip(((fondo - rgb) / np.maximum(fondo, 1)).max(axis=2), 0, 1)
    a = np.clip((a - 0.03) / 0.97, 0, 1)  # ruido de compresión del fondo → transparente
    color = fondo - (fondo - rgb) / np.maximum(a, 1e-3)[..., None]
    out = np.dstack([np.clip(color, 0, 255), a * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


for nombre, archivo in LOGOS.items():
    img = Image.open(ORIGEN / archivo)
    img = img.convert('RGBA') if img.mode in ('RGBA', 'LA', 'P') and np.asarray(img.convert('RGBA'))[..., 3].min() < 255 else sin_fondo(img)
    caja = Image.fromarray((np.asarray(img)[..., 3] > 8).astype(np.uint8) * 255).getbbox()
    img = img.crop(caja)
    img = img.resize((round(img.width * ALTO / img.height), ALTO), Image.LANCZOS)
    img.save(DESTINO / f'{nombre}.png', optimize=True)
    print(nombre, img.size)

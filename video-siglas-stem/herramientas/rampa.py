#!/usr/bin/env python3
"""Speed ramping de la toma continua del episodio 1.

Lee los pares [salida, fuente] de src/serie/e01_tiempos.json, construye una curva de tiempo suave y monótona
(interpolación cúbica de Fritsch–Carlson: la velocidad cambia sin saltos) y genera el video final fotograma a
fotograma desde la fuente original a 24 fps. Cada fotograma de salida promedia la fuente a lo largo de su
intervalo de obturación (180°): en los tramos rápidos eso da desenfoque de movimiento; en la cámara lenta, un
fundido entre los dos fotogramas vecinos, así no salta aunque haya menos fotogramas de fuente que de salida.

Uso: python3 -I herramientas/rampa.py FUENTE_24FPS.mp4 SALIDA.mp4 [TIEMPOS.json]
     (sin TIEMPOS usa src/serie/e01_tiempos.json)
"""
import json
import subprocess
import sys
from collections import deque
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
fuente, salida = sys.argv[1], sys.argv[2]
T = json.loads(Path(sys.argv[3] if len(sys.argv) > 3 else RAIZ / 'src' / 'serie' / 'e01_tiempos.json').read_text())
FPS_OUT, FPS_SRC, W, H = T['fps'], 24, 1280, 720


def pchip(xs, ys):
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    for k in range(1, len(xs) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    m[0], m[-1] = d[0], d[-1]

    def f(x):
        x = np.clip(x, xs[0], xs[-1])
        k = np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1)
        t = (x - xs[k]) / h[k]
        h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
        return h00 * ys[k] + h10 * h[k] * m[k] + h01 * ys[k + 1] + h11 * h[k] * m[k + 1]

    return f


xs, ys = zip(*T['rampa'])
S = pchip(xs, ys)
n_out = round(T['duracion'] * FPS_OUT)
medio = 0.25 / FPS_OUT  # obturador de 180°: medio intervalo de fotograma

lector = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', fuente, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
escritor = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS_OUT), '-i', '-',
                             '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', salida], stdin=subprocess.PIPE)
buf, sig, ultimo = deque(), 0, None
TAM = W * H * 3


def hasta(k):
    """Lee fotogramas de fuente hasta tener el índice k (o el último disponible)."""
    global sig, ultimo
    while sig <= k:
        b = lector.stdout.read(TAM)
        if len(b) < TAM:
            return
        ultimo = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        buf.append((sig, ultimo))
        sig += 1


def cuadro_en(p):
    """Fotograma de fuente en la posición fraccionaria p (mezcla lineal entre los dos vecinos)."""
    k = int(np.floor(p))
    hasta(k + 1)
    a = dict(buf).get(k, ultimo)
    b = dict(buf).get(k + 1, a)
    w = p - k
    return a.astype(np.float32) * (1 - w) + b.astype(np.float32) * w


velocidades = []
for i in range(n_out):
    t = i / FPS_OUT
    p0, p1 = float(S(t - medio)) * FPS_SRC, float(S(t + medio)) * FPS_SRC
    m = int(min(12, max(2, np.ceil(p1 - p0) + 1)))
    pos = np.linspace(p0, p1, m)
    hasta(int(np.ceil(pos[-1])) + 1)
    while buf and buf[0][0] < int(np.floor(pos[0])) - 1:
        buf.popleft()
    acum = sum(cuadro_en(max(0.0, q)) for q in pos)
    escritor.stdin.write(np.clip(acum / m + 0.5, 0, 255).astype(np.uint8).tobytes())
    velocidades.append((p1 - p0) / FPS_SRC / (2 * medio))

escritor.stdin.close()
escritor.wait()
lector.kill()
v = np.array(velocidades)
print(f'{salida}: {n_out} fotogramas · velocidad mín {v.min():.2f}x, máx {v.max():.2f}x')

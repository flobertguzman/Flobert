#!/usr/bin/env python3
"""Banda sonora de «¿Qué son las carreras STEM?» (16:9): locución de Valentina (Magnific · ElevenLabs v4) + música con ducking + efectos.

Entradas : audio/voz_valentina/*.mp3       locución (Magnific · ElevenLabs v4, acento dominicano)
           audio/musica/musica_qs_v4.mp3   música (Magnific · ElevenLabs Music v2, tropical/afro-house)
           src/serie/qs_tiempos.json       dónde entra cada frase y cada evento (lo mismo que usa Remotion)
Salida   : public/serie/qs_audio.wav       mezcla masterizada a −15 LUFS

Uso: python3 -I herramientas/audio_qs.py
"""
import json
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'herramientas'))
import audio as A  # noqa: E402

SR = A.SR
T = json.loads((RAIZ / 'src' / 'serie' / 'qs_tiempos.json').read_text())
EV, DUR = T['eventos'], T['duracion']
SALIDA = RAIZ / 'public' / 'serie' / 'qs_audio.wav'


def m(s):
    return int(round(s * SR))


def main():
    n = m(DUR)
    voz = np.zeros(n)
    for nombre, t0 in T['voz']:
        # igual que el reel: se recorta el silencio y la frase arranca en t0 (los tiempos de palabra cuentan desde ahí)
        x = A.recortar(A.decodificar(RAIZ / 'audio' / 'voz_valentina' / f'{nombre}.mp3'))
        A.sumar(voz, x, m(t0 - A.MARGEN))
    # la voz queda a ~−17 LUFS respecto a la mezcla: se iguala por RMS de las partes habladas
    hablado = voz[np.abs(voz) > 1e-4]
    voz *= 0.12 / (np.sqrt((hablado ** 2).mean()) + 1e-9)

    raw = A.ffmpeg(['-i', str(RAIZ / 'audio' / 'musica' / 'musica_qs_v4.mp3'), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'])
    mus = np.frombuffer(raw, dtype='<f4').reshape(-1, 2).copy()
    mus = np.concatenate([mus, np.zeros((max(0, n - len(mus)), 2))])[:n]
    mus *= A.ducking(voz, bajada_db=10.0)[:, None]
    fin = m(DUR - 1.2)
    mus[fin:] *= np.linspace(1, 0, n - fin)[:, None]

    fx = np.zeros(n)

    def poner(x, s, vol=1.0):
        A.sumar(fx, x * vol, m(s))

    for letra in "STEM":
        poner(A.whoosh(0.42, 0.8), EV[letra] - 0.42)
    # solo whooshes en las transiciones (sin campanas, brillos ni pop: decisión del cliente)
    poner(A.whoosh(0.6, 0.6), EV['mundo'] - 0.5)
    poner(A.whoosh(0.6, 0.6), EV['robot'] - 0.5)

    mezcla = mus * 0.8 + A.a_estereo(voz) + A.a_estereo(fx) * 0.45
    crudo = RAIZ / 'out' / 'musica' / 'qs_mezcla_cruda.wav'
    A.escribir_wav(crudo, np.tanh(mezcla))
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    A.masterizar(crudo, SALIDA)
    print(f'{SALIDA} · {DUR:.2f} s')


if __name__ == '__main__':
    main()

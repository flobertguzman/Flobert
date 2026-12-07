#!/usr/bin/env python3
"""Banda sonora del episodio 1 «El celular»: música generada + efectos sintetizados en los momentos del speed ramp.

Entradas : audio/musica/musica_a.mp3            música (ElevenLabs Music v2.5 vía Higgsfield, 132 BPM)
           src/serie/e01_tiempos.json            tiempos del episodio (los mismos que usan rampa.py y Remotion)
Salida   : public/serie/e01_audio.wav            mezcla masterizada (−15 LUFS, pico real bajo −1 dBTP)

Uso: python3 -I herramientas/audio_e01.py
"""
import json
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'herramientas'))
import audio as A  # noqa: E402  (efectos sintetizados y masterizado del reel anterior)

SR = A.SR
T = json.loads((RAIZ / 'src' / 'serie' / 'e01_tiempos.json').read_text())
EV = T['eventos']
DUR = T['duracion']
MUSICA = RAIZ / 'audio' / 'musica' / 'musica_a.mp3'
SALIDA = RAIZ / 'public' / 'serie' / 'e01_audio.wav'


def muestra(s):
    return int(round(s * SR))


def main():
    raw = A.ffmpeg(['-i', str(MUSICA), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'])
    mus = np.frombuffer(raw, dtype='<f4').reshape(-1, 2).copy()  # la música conserva su estéreo
    n = muestra(DUR)
    mus = np.concatenate([mus, np.zeros((max(0, n - len(mus)), 2))])[:n]
    fx = np.zeros(n)

    def poner(x, s, vol=1.0):
        A.sumar(fx, x * vol, muestra(s))

    # whoosh que acaba justo en cada llegada (los tramos rápidos del ramp)
    llegadas = [EV['S'], EV['T'], EV['E'], EV['M'], EV['cuatro']]
    for s in llegadas:
        d = 0.42
        poner(A.whoosh(d, 0.9), s - d)
    # el anillo de luz aparece con el primer golpe de la música
    poner(A.brillo(0.5), EV['anillo'])
    # cuenta atrás 3-2-1 y la pregunta
    for k, s in enumerate(EV['cuenta']):
        poner(A.pop(620 + 90 * k, 0.9), s)
    # «ding» de cada botón, una nota por área (do-mi-sol-do)
    for s, f0 in zip(llegadas[:4], (1046.5, 1318.5, 1568.0, 2093.0)):
        poner(A.campana(f0, 1.3, 0.75), s + 0.02)
    # ¡las cuatro!: doble ding + brillo + impacto
    poner(A.campana(1568.0, 1.4, 0.7), EV['cuatro'])
    poner(A.campana(2093.0, 1.6, 0.7), EV['cuatro'] + 0.12)
    poner(A.brillo(0.8), EV['cuatro'] + 0.05)
    poner(A.impacto(0.55), EV['cuatro'])
    # titular, pregunta y cierre
    poner(A.whoosh(0.5, 0.45, sube=False), EV['titular'] - 0.05)
    poner(A.pop(880, 0.7), EV['pregunta'])
    poner(A.brillo(0.75), EV['cierre'])
    poner(A.campana(784.0, 2.4, 0.5), EV['cierre'])

    # la música se apaga suave al final (su cola termina hacia 21,5 s)
    fin = muestra(DUR - 0.6)
    mus[fin:] *= np.linspace(1, 0, n - fin)[:, None]
    mezcla = mus * 0.9 + A.a_estereo(fx) * 0.55
    crudo = RAIZ / 'out' / 'musica' / 'e01_mezcla_cruda.wav'
    A.escribir_wav(crudo, np.tanh(mezcla))
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    A.masterizar(crudo, SALIDA)
    print(f'{SALIDA} · {DUR:.2f} s')


if __name__ == '__main__':
    main()

"""Une los tramos de Seedance en una sola toma continua (fundido corto en cada empalme).

Uso: python3 herramientas/une_tramos.py SALIDA.mp4 tramo1.mp4 tramo2.mp4 … [--fundido 0.17] [--fps 30] [--cortes 6,…]
--cortes: empalmes (n = entre el tramo n y el n+1) que van en corte seco, cuando Seedance reencuadra el arranque del tramo.
Cada tramo empieza en el cuadro del storyboard donde termina el anterior, así que el empalme es invisible.
"""
import subprocess
import sys

args = sys.argv[1:]
fundido, fps = 0.17, 30
cortes = set()
if '--cortes' in args:
    i = args.index('--cortes')
    cortes = {int(c) for c in args[i + 1].split(',')}
    del args[i:i + 2]
for clave in ('--fundido', '--fps'):
    if clave in args:
        i = args.index(clave)
        valor = float(args[i + 1])
        fundido, fps = (valor, fps) if clave == '--fundido' else (fundido, int(valor))
        del args[i:i + 2]
salida, tramos = args[0], args[1:]


def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).decode().strip())


entradas = []
for t in tramos:
    entradas += ['-i', t]
filtros = [f'[{i}:v]fps={fps},scale=1280:720:flags=lanczos,setsar=1,format=yuv420p[v{i}]' for i in range(len(tramos))]
previo, acumulado = 'v0', dur(tramos[0])
for i in range(1, len(tramos)):
    d = 1 / fps if i in cortes else fundido  # un solo fotograma de fundido = corte seco
    filtros.append(f'[{previo}][v{i}]xfade=transition=fade:duration={d:.4f}:offset={acumulado - d:.3f}[x{i}]')
    previo = f'x{i}'
    acumulado += dur(tramos[i]) - d
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', *entradas, '-filter_complex', ';'.join(filtros), '-map', f'[{previo}]',
                       '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', salida])
print(f'{salida}: {acumulado:.2f} s')

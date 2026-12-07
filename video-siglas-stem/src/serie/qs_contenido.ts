// Texto del video «¿Qué son las carreras STEM?» (16:9). Todo es texto aprobado: locución del reel de 60 s y brief §6.
// El cliente puede cambiar el texto aquí sin tocar la animación.

export const QS_TITULO = { lineas: ['¿Qué son las', 'carreras STEM?'], clave: 'STEM?' };
export const QS_SUBTITULO = 'Son cuatro áreas para entender el mundo.';
export const QS_LETRAS = { lineas: ['Cuatro letras', 'que reúnen muchas', 'carreras.'], clave: 'carreras.' };

// Carreras aprobadas por área (brief §6).
export const QS_CARRERAS: string[][] = [
  ['Biología', 'Química', 'Física'],
  ['Informática', 'Desarrollo de software'],
  ['Civil', 'Eléctrica', 'Mecánica', 'Industrial'],
  ['Matemáticas', 'Estadística'],
];

export const QS_MUNDO = { lineas: ['Estudian cómo', 'funciona el mundo'], clave: 'mundo' };
// palabra de la locución con la que entra cada acción
export const QS_ACCIONES = [
  { texto: 'Investigar', palabra: 'investigar,' },
  { texto: 'Crear herramientas', palabra: 'crear' },
  { texto: 'Resolver problemas', palabra: 'resolver' },
];

export const QS_EJEMPLOS = { lineas: ['Algunos ejemplos', 'de carreras STEM'], clave: 'STEM' };
// ejemplo por área (en el orden S·T·E·M) y la palabra con la que entra
export const QS_EJEMPLO_AREA = [
  { texto: 'Biología', palabra: 'biología,' },
  { texto: 'Informática', palabra: 'informática,' },
  { texto: 'Ingeniería civil', palabra: 'ingeniería' },
  { texto: 'Estadística', palabra: 'estadística' },
];

export const QS_ROBOT = { lineas: ['Para crear', 'un robot'], clave: 'robot' };
// sumandos (área de cada uno: T, E, M) y la palabra con la que entran
export const QS_SUMANDOS = [
  { texto: 'Programación', area: 1, palabra: 'programación,' },
  { texto: 'Ingeniería', area: 2, palabra: 'ingeniería' },
  { texto: 'Matemáticas', area: 3, palabra: 'matemáticas' },
];
export const QS_IGUAL = '= un robot';

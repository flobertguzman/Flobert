// Todo el texto del episodio 1 «El celular». `ra: true` = copy nuevo que requiere aprobación del MESCyT.
// El cliente puede cambiar el texto aquí sin tocar la animación.

export type Linea = { texto: string; ra: boolean };

export const TITULO = { lineas: ['¿De qué área es', 'tu celular?'], clave: 'celular', ra: true };
export const PREGUNTA_CUENTA: Linea = { texto: '¿S, T, E o M?', ra: true };

export type Area = {
  letra: 'S' | 'T' | 'E' | 'M';
  ingles: string;
  espanol: string;
  justificacion: [string, string];
  chip: string;
  ra: boolean;
};

export const AREAS: Area[] = [
  { letra: 'S', ingles: 'Science', espanol: 'Ciencia', justificacion: ['La batería:', 'química y física'], chip: 'Química · Física', ra: true },
  { letra: 'T', ingles: 'Technology', espanol: 'Tecnología', justificacion: ['Las apps:', 'software'], chip: 'Desarrollo de software', ra: true },
  { letra: 'E', ingles: 'Engineering', espanol: 'Ingeniería', justificacion: ['Los circuitos:', 'diseño eléctrico'], chip: 'Ingeniería eléctrica', ra: true },
  { letra: 'M', ingles: 'Mathematics', espanol: 'Matemáticas', justificacion: ['Fotos y mapas:', 'cálculos'], chip: 'Matemáticas · Estadística', ra: true },
];

export const SELLO: Linea = { texto: '¡Las cuatro!', ra: true };
// Aprobado (mismo texto del reel de 60 s).
export const TITULAR = { lineas: ['Cada área tiene', 'sus propias carreras,', 'pero muchas trabajan', 'juntas.'], clave: 'juntas.', ra: false };
export const PREGUNTA = { antes: '¿Qué área te da más', clave: 'curiosidad', despues: '?', ra: false };
export const HASHTAGS = ['#CarrerasSTEM', '#ExploraSTEMRD', '#MESCyT'];
export const AVISO_IA = 'Imágenes y música generadas con IA';

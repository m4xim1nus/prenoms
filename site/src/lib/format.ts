// Nombres et phrases à l'écran (docs/SPEC.md §5.2-5.3) : espace fine insécable
// pour les milliers, virgule décimale ; popularité sans décimale au-dessus de
// 10, une décimale en dessous.

const FINE = ' '; // espace fine insécable
const INSECABLE = ' ';

/** Entier avec séparateur de milliers : 3070 → « 3 070 ». */
export function entier(n: number): string {
  const s = Math.round(Math.abs(n)).toString();
  const groupe = s.replace(/\B(?=(\d{3})+(?!\d))/g, FINE);
  return (n < 0 ? '−' : '') + groupe;
}

/** Nombre à `decimales` décimales, virgule décimale, milliers groupés. */
export function decimal(n: number, decimales: number): string {
  const fixe = Math.abs(n).toFixed(decimales);
  const [ent, dec] = fixe.split('.');
  const signe = n < 0 && Number(fixe) !== 0 ? '−' : '';
  return signe + entier(Number(ent)) + (dec ? ',' + dec : '');
}

/** Popularité : 0 décimale à partir de 10, 1 décimale en dessous (80,09 → « 80 », 0,42 → « 0,4 »). */
export function popularite(indice: number): string {
  return decimal(indice, indice >= 10 ? 0 : 1);
}

/** Naissances pour 10 000 du sexe et de l'année, une décimale. */
export function pourDixMille(valeur: number, total: number): string {
  return decimal((valeur / total) * 10000, 1);
}

/** Variation entre deux popularités : ≥ 1 → « × 3,2 », < 1 → « ÷ 3,2 ». */
export function variation(ratio: number): string {
  return ratio >= 1 ? `×${INSECABLE}${decimal(ratio, 1)}` : `÷${INSECABLE}${decimal(1 / ratio, 1)}`;
}

/**
 * La popularité en mots pour la phrase : « 80 fois plus », « 8 fois moins »,
 * ou « à peu près autant » quand l'arrondi tombe sur 1.
 */
export function fois(indice: number): string {
  const rapport = indice >= 1 ? indice : 1 / indice;
  const texte = popularite(rapport);
  if (texte === '1' || texte === '1,0') return 'à peu près autant';
  return `${texte} fois ${indice >= 1 ? 'plus' : 'moins'}`;
}

/** « 3 070 naissances », « 5 naissances ». */
export function naissances(valeur: number): string {
  return `${entier(valeur)}${INSECABLE}naissance${valeur > 1 ? 's' : ''}`;
}

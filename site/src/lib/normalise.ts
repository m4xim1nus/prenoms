// Normalisation d'un prénom pour l'index et la recherche : NFD, retrait des
// marques diacritiques, minuscules (`LÉA` → `lea`). Même fonction que
// pipeline/prenoms_pipeline/normalise.py.

const LETTRES = 'abcdefghijklmnopqrstuvwxyz';
export const LETTRE_AUTRE = '_';

export function normaliser(prenom: string): string {
  return prenom.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
}

/** Première lettre normalisée (`a`…`z`), sinon `_` : nom du fichier d'index. */
export function lettreIndex(prenom: string): string {
  const n = normaliser(prenom);
  return n && LETTRES.includes(n[0]) ? n[0] : LETTRE_AUTRE;
}

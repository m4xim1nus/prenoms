// Familles de graphies (docs/GRAPHIES.md, cycle Graphies). Depuis le
// 30/11/2026, les JSON n'ont qu'une entrée par famille K2 : les graphies qui
// ne diffèrent que par les accents ou la ponctuation (JEROME, JÉRÔME) sont
// fusionnées sous le libellé de la famille (JÉRÔME). Un lien partagé avant,
// ou un prénom tapé sans accent, doit retrouver ce libellé.

import type { EntreeIndex } from './data/types';
import { normaliser } from './normalise';

/** Clé K2 : sans diacritiques, minuscules, sans tiret, espace ni apostrophe. Même fonction que `cle_k2` (graphies.py). */
export function cleK2(prenom: string): string {
  return normaliser(prenom).replace(/[-' ]/g, '');
}

/**
 * Libellé de la famille d'un prénom, cherché dans un fichier d'index (celui de
 * sa lettre) : le prénom lui-même s'il y figure, sinon l'entrée de même clé K2,
 * sinon `null` (prénom inconnu du fichier).
 */
export function libelleDansIndex(prenom: string, index: EntreeIndex[]): string | null {
  if (index.some(([p]) => p === prenom)) return prenom;
  const cle = cleK2(prenom);
  return index.find(([p]) => cleK2(p) === cle)?.[0] ?? null;
}

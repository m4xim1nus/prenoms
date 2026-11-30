// Familles de graphies (docs/GRAPHIES.md, cycle Graphies). Depuis le
// 30/11/2026, les JSON n'ont qu'une entrée par famille K2 : les graphies qui
// ne diffèrent que par les accents ou la ponctuation (JEROME, JÉRÔME) sont
// fusionnées sous le libellé de la famille (JÉRÔME). Un lien partagé avant,
// ou un prénom tapé sans accent, doit retrouver ce libellé.

import { ANNEE_MIN } from './data/millesime';
import type { EntreeIndex, LigneGlobal, Serie } from './data/types';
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

// --- Orthographes regroupées (familles K3, `graphies/nat`), France entière seulement

/**
 * Popularité « orthographes regroupées » d'un prénom sans famille K3 : même
 * effectif, mais le prénom moyen se compte en familles K3 (« F2 partout »,
 * docs/GRAPHIES.md §3) : `indice = valeur × N_K3 / T`, arrondi au centième.
 * Le rang parmi les familles K3 n'est pas connu : 0.
 */
export function reechelonner(serie: Serie, global: LigneGlobal[]): Serie {
  const parAnnee = new Map(global.map(([a, T, N]) => [a, N / T]));
  return serie.map((p, i) => {
    if (!p) return null;
    const r = parAnnee.get(ANNEE_MIN + i);
    return r === undefined ? null : [p[0], 0, Math.round(p[0] * r * 100) / 100];
  });
}

export interface PartGraphie {
  /** Prénom K2, ou `null` pour « autres ». */
  prenom: string | null;
  /** Nombre de graphies réunies (1, ou plus pour « autres »). */
  nombre: number;
  valeurs: (number | null)[];
  cumul: number;
}

/**
 * Lignes du panneau « les orthographes de… » : les `tete` graphies au plus
 * fort cumul, puis les autres réunies ; `debut` = première année (indice de
 * case) où la famille atteint `seuil` × son année record, pour ne pas tracer
 * des parts sur quelques naissances.
 */
export function partsGraphies(
  graphies: [string, (number | null)[]][],
  tete = 4,
  seuil = 0.05
): { lignes: PartGraphie[]; total: number[]; debut: number } {
  const cumul = (v: (number | null)[]) => v.reduce<number>((s, x) => s + (x ?? 0), 0);
  const tri = graphies
    .map(([prenom, valeurs]) => ({ prenom, nombre: 1, valeurs, cumul: cumul(valeurs) }))
    .sort((a, b) => b.cumul - a.cumul || a.prenom.localeCompare(b.prenom));
  const lignes: PartGraphie[] = tri.length > tete + 1 ? tri.slice(0, tete) : tri;
  const reste = tri.slice(lignes.length);
  const nb = graphies[0]?.[1].length ?? 0;
  if (reste.length) {
    const valeurs = Array.from({ length: nb }, (_, i) => {
      const s = reste.reduce((t, r) => t + (r.valeurs[i] ?? 0), 0);
      return s || null;
    });
    lignes.push({ prenom: null, nombre: reste.length, valeurs, cumul: cumul(valeurs) });
  }
  const total = Array.from({ length: nb }, (_, i) =>
    lignes.reduce((t, l) => t + (l.valeurs[i] ?? 0), 0)
  );
  const record = Math.max(0, ...total);
  const debut = Math.max(
    0,
    total.findIndex((t) => t > 0 && t >= seuil * record)
  );
  return { lignes, total, debut };
}

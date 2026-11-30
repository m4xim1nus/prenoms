// Tendances entre deux années (docs/SPEC.md §4.5) : jointure de deux fichiers
// « année » sur le prénom, planchers d'effectif aux deux années, ratio de deux
// popularités précalculées, tri, `n` premiers. Les prénoms hors classement
// (apparus ou trop rares au début) sont listés à part, pas cachés.

import type { LigneAnnee } from './data/types';
import type { Sens } from './url';

export interface LigneTendance {
  prenom: string;
  valeur1: number;
  valeur2: number;
  indice1: number;
  indice2: number;
  /** `indice2 / indice1`. */
  variation: number;
  /** Nombre d'orthographes de la famille (orthographes regroupées, si au moins deux). */
  orthographes?: number;
}

export interface Tendances {
  lignes: LigneTendance[];
  /** Nombre de prénoms au-dessus des planchers avant troncature à `n`. */
  classables: number;
  /**
   * Hausses : prénoms présents à l'année de fin (≥ plancher de fin) mais absents ou
   * sous le plancher de début à l'année de début. Baisses : symétrique.
   * Triés par effectif décroissant à l'année où ils sont présents.
   */
  horsClassement: { prenom: string; valeur: number }[];
}

/** En dessous, le tableau laisse place à un message. */
export const MIN_CLASSABLES = 3;

export function calculerTendances(
  debut: LigneAnnee[],
  fin: LigneAnnee[],
  planchers: [debut: number, fin: number],
  sens: Sens,
  n: number
): Tendances {
  const [pDebut, pFin] = planchers;
  // Hausses : effectif ≥ pDebut au début et ≥ pFin à la fin ; baisses : l'inverse.
  const [seuilDebut, seuilFin] = sens === 'hausses' ? [pDebut, pFin] : [pFin, pDebut];

  const parPrenom = new Map<string, LigneAnnee>();
  for (const ligne of debut) parPrenom.set(ligne[0], ligne);

  const lignes: LigneTendance[] = [];
  const horsClassement: { prenom: string; valeur: number }[] = [];
  const vusFin = new Set<string>();

  for (const ligne of fin) {
    const [prenom, valeur2, , indice2] = ligne;
    vusFin.add(prenom);
    const d = parPrenom.get(prenom);
    const valeur1 = d?.[1] ?? 0;
    if (d && valeur1 >= seuilDebut && valeur2 >= seuilFin) {
      lignes.push({
        prenom,
        valeur1,
        valeur2,
        indice1: d[3],
        indice2,
        variation: indice2 / d[3],
        orthographes: ligne[4] ?? d[4]
      });
    } else if (sens === 'hausses' && valeur2 >= seuilFin) {
      horsClassement.push({ prenom, valeur: valeur2 });
    }
  }
  if (sens === 'baisses') {
    for (const [prenom, valeur1] of debut) {
      if (valeur1 >= seuilDebut && !lignes.some((l) => l.prenom === prenom)) {
        const enFin = vusFin.has(prenom) ? fin.find((l) => l[0] === prenom)![1] : 0;
        if (enFin < seuilFin) horsClassement.push({ prenom, valeur: valeur1 });
      }
    }
  }

  lignes.sort((a, b) =>
    sens === 'hausses' ? b.variation - a.variation : a.variation - b.variation
  );
  horsClassement.sort((a, b) => b.valeur - a.valeur);

  return { lignes: lignes.slice(0, n), classables: lignes.length, horsClassement };
}

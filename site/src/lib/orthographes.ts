// Mesures de la vue globale sur les orthographes (docs/GRAPHIES.md, « Vue globale »).
// `N2` = prénoms diffusés comptés en orthographes (familles K2, accents et ponctuation
// réunis), `N3` = comptés en familles K3 (graphies regroupées).

/** Orthographes en plus, pour 100 prénoms : 100 × (N2 − N3) / N3. */
export function orthographesEnPlus(N2: number, N3: number): number {
  return N3 > 0 ? (100 * (N2 - N3)) / N3 : 0;
}

/** Part (%) des naissances données sous une autre orthographe que la plus donnée de leur prénom. */
export function partHorsDominante(T: number, H: number): number {
  return T > 0 ? (100 * H) / T : 0;
}

/**
 * Dans la hausse du nombre d'orthographes entre deux années (`ΔN2`), part (%) venue de nouvelles
 * orthographes de prénoms qui existaient déjà ; le reste est de nouveaux prénoms (`ΔN3`).
 * `null` si le nombre d'orthographes n'a pas augmenté (la part n'a alors pas de sens).
 */
export function partNouvellesOrthographes(
  de: { N2: number; N3: number },
  a: { N2: number; N3: number }
): number | null {
  const d2 = a.N2 - de.N2;
  if (d2 <= 0) return null;
  return (100 * (d2 - (a.N3 - de.N3))) / d2;
}

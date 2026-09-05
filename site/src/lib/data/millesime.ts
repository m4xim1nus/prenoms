// Le millésime est le seul paramètre du site : il nomme le dossier de données
// (docs/SPEC.md §1). Les bornes et le texte du bandeau sont ceux de l'édition 2025 ;
// `meta.json` les répète et fait foi pour tout le reste (départements, planchers, listes).

export const MILLESIME = 2025;
export const BASE_DONNEES = `/data/${MILLESIME}`;

export const ANNEE_MIN = 1900;
export const ANNEE_MAX = 2025;
/** Les 126 années, dans l'ordre des cases des séries denses. */
export const ANNEES: number[] = Array.from(
  { length: ANNEE_MAX - ANNEE_MIN + 1 },
  (_, i) => ANNEE_MIN + i
);

export const PAGE_INSEE = 'https://www.insee.fr/fr/statistiques/8595130';
export const ATTRIBUTION = `Source : Insee, fichier des prénoms, édition ${MILLESIME}.`;
export const MENTION_ARRONDI =
  'Effectifs arrondis au multiple de 5. Un prénom absent une année a été donné moins de 3 fois.';
export const LICENCE = 'Licence Ouverte 2.0';
export const PAGE_LICENCE = 'https://www.etalab.gouv.fr/licence-ouverte-open-licence/';

// Formes des JSON produits par le pipeline (docs/SPEC.md §2), relevées sur la sortie réelle.

/** Sexe Insee : `"1"` garçons, `"2"` filles. */
export type Sexe = '1' | '2';
export const SEXES: Sexe[] = ['1', '2'];
export const NOM_SEXE: Record<Sexe, string> = { '1': 'Garçons', '2': 'Filles' };

/** Zone : `null` = France entière, sinon le code du département (`"01"`, `"2A"`, `"971"`). */
export type Zone = string | null;

/** Une année d'une série : effectif (arrondi au multiple de 5), rang Insee, popularité. */
export type Point = [valeur: number, rang: number, indice: number];
/** Série dense : 126 cases 1900 → 2025, `null` = absent (moins de 3 naissances). */
export type Serie = (Point | null)[];
/** Les séries d'un prénom dans une zone, par sexe (un sexe peut manquer). */
export type SeriesPrenom = Partial<Record<Sexe, Serie>>;
/** Un fichier `series/…/{seau}.json`. */
export type Seau = Record<string, SeriesPrenom>;

/** Les deux listes de voisins d'un prénom pour un sexe (cycle Jumeaux, docs/JUMEAUX.md §4) : noms seuls, du plus proche au plus lointain. */
export type VoisinsSexe = { courbe: string[]; rythme: string[] };
/** Les voisins d'un prénom, par sexe (un sexe peut manquer) ; France entière seulement. */
export type JumeauxPrenom = Partial<Record<Sexe, VoisinsSexe>>;
/** Un fichier `jumeaux/nat/{seau}.json`, même seau que `series/nat`. */
export type SeauJumeaux = Record<string, JumeauxPrenom>;

/** Une ligne d'un fichier « année », triée par rang. */
export type LigneAnnee = [prenom: string, valeur: number, rang: number, indice: number];
export type FichierAnnee = Record<Sexe, LigneAnnee[]>;

/** Une entrée d'index : prénom Insee, cumul garçons, cumul filles (1900-2025, France). */
export type EntreeIndex = [prenom: string, garcons: number, filles: number];

/** Une ligne des agrégats : année, T (naissances du fichier), N (prénoms diffusés). */
export type LigneGlobal = [annee: number, T: number, N: number];
export interface Global {
  '1': LigneGlobal[];
  '2': LigneGlobal[];
  /** France seulement : naissances de l'état civil (T35, champ FM), 1901-2024. */
  etat_civil?: Record<Sexe, [annee: number, naissances: number][]>;
}

export interface Meta {
  millesime: number;
  annee_min: number;
  annee_max: number;
  attribution: string;
  licence: string;
  arrondi: string;
  departements: Record<string, string>;
  seaux: { nat: number; dpt: number };
  planchers: {
    indice: number;
    tendances: { nat: [number, number]; dpt: [number, number] };
    annees_nat: number;
  };
  listes: { nat: number[]; dpt: number[] };
  jumeaux?: { voisins: number; listes: string[]; effectif_absent: number };
}

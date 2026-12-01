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

/**
 * Une ligne d'un fichier « année », triée par rang. Dans `graphies/annees` (familles K3), la
 * ligne d'une famille de plusieurs orthographes porte en 5ᵉ élément leur nombre.
 */
export type LigneAnnee =
  | [prenom: string, valeur: number, rang: number, indice: number]
  | [prenom: string, valeur: number, rang: number, indice: number, orthographes: number];
export type FichierAnnee = Record<Sexe, LigneAnnee[]>;

/**
 * Une entrée d'index : prénom (libellé de sa famille K2, cycle Graphies), cumul garçons,
 * cumul filles (1900-2025, France), et, s'il appartient à une famille de `graphies/nat`,
 * le libellé de cette famille K3.
 */
export type EntreeIndex =
  | [prenom: string, garcons: number, filles: number]
  | [prenom: string, garcons: number, filles: number, familleK3: string];

/** Une famille K3 pour un sexe (`graphies/nat`) : série regroupée, et effectif de chaque graphie (prénom K2). */
export type GraphiesSexe = {
  serie: Serie;
  graphies: [prenom: string, valeurs: (number | null)[]][];
};
/** Un fichier `graphies/nat/{seau}.json`, seau = crc32(libellé K3) mod 256. */
export type SeauGraphies = Record<string, Partial<Record<Sexe, GraphiesSexe>>>;

/**
 * Une famille du catalogue de la vue Idées (`choix/{sexe}.json`, cycle Aide au choix, docs/CHOIX.md §4) :
 * clé K3, naissances de la dernière année, tendance (`round(100 × écart log10)`, `null` sous 20
 * naissances), profils (`i`, `r`, `n`), top 100 par décennie (bit k = 1900 + 10k), département typique
 * (`""` sinon), nombre d'orthographes, popularité par fenêtre de 5 ans en dixièmes de log10, et le nom
 * de la famille pour ce sexe s'il diffère de la clé.
 */
export type LigneChoix =
  | [
      cle: string,
      valeur: number,
      tendance: number | null,
      profils: string,
      decennies: number,
      dpt: string,
      orthographes: number,
      fenetres: number[]
    ]
  | [
      cle: string,
      valeur: number,
      tendance: number | null,
      profils: string,
      decennies: number,
      dpt: string,
      orthographes: number,
      fenetres: number[],
      nom: string
    ];
export interface CatalogueChoix {
  /** Première année de la première fenêtre. */
  debut: number;
  pas: number;
  lignes: LigneChoix[];
}

/**
 * La carte d'identité d'une famille K3 (`carte/{sexe}.json`, cycle Carte d'identité, docs/CARTE.md §4) :
 * pic (année, naissances), montée et descente (années, `null` hors du fichier), étiquette (`f` feu de
 * paille, `d` durable), deux époques (sommet, creux, sommet), génération (total, quart, moitié, trois
 * quarts), départements typiques (`[code, q]`), origine du mot (citation du Wiktionnaire), profils
 * et tendance de la vue Idées.
 */
export type LigneCarte = [
  pic: number,
  naissancesPic: number,
  montee: number | null,
  descente: number | null,
  etiquette: '' | 'f' | 'd',
  epoques: [number, number, number] | null,
  generation: [number, number, number, number],
  departements: [string, number][],
  origine: string,
  profils: string,
  tendance: number | null
];
export interface FichierCarte {
  lignes: Record<string, LigneCarte>;
}

/**
 * Une ligne des agrégats : année, T (naissances du fichier), N (prénoms diffusés) ; dans
 * `graphies_regroupees` seulement, H (naissances données sous une autre orthographe que la
 * plus donnée de leur famille K3, l'année même).
 */
export type LigneGlobal = [annee: number, T: number, N: number, H?: number];
export interface Global {
  '1': LigneGlobal[];
  '2': LigneGlobal[];
  /** France seulement : naissances de l'état civil (T35, champ FM), 1901-2024. */
  etat_civil?: Record<Sexe, [annee: number, naissances: number][]>;
  /** France seulement : T, N et H comptés en familles K3 (graphies regroupées). */
  graphies_regroupees?: Record<Sexe, LigneGlobal[]>;
  /**
   * France seulement (cycle Carte d'identité) : par année, naissances des dix prénoms les plus donnés,
   * prénoms diffusés pour la première fois, naissances sous ces prénoms nouveaux.
   */
  signatures?: Record<
    Sexe,
    [annee: number, top10: number, nouveaux: number, naissancesNouveaux: number][]
  >;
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
  graphies?: { defaut: string; regroupees: string; annee_libelle: number };
  carte?: {
    lissage: number;
    plancher_etiquette: number;
    feu_de_paille: number;
    durable: number;
    creux: number;
    plancher: number;
    origines: string;
  };
}

// Chargement des JSON (docs/SPEC.md §4.3) : une fonction par famille de
// fichiers, `fetch` relatif à `/data/{millesime}/`, cache mémoire par URL,
// requêtes parallèles. Un fichier manquant n'est pas une erreur : c'est un
// prénom sans série dans la zone, ou une année sans fichier (Mayotte avant 2012).

import { version } from '$app/environment';
import { SEAUX_DPT, SEAUX_NAT, nomSeau, seau } from '../hash';
import { libelleDansIndex } from '../graphies';
import { lettreIndex } from '../normalise';
import { BASE_DONNEES } from './millesime';
import type {
  CatalogueChoix,
  FichierCarte,
  EntreeIndex,
  FichierAnnee,
  Global,
  GraphiesSexe,
  JumeauxPrenom,
  Meta,
  Seau,
  SeauGraphies,
  SeauJumeaux,
  SeriesPrenom,
  Sexe,
  Zone
} from './types';

const cache = new Map<string, Promise<unknown>>();

/** Charge un JSON une seule fois ; `undefined` si le fichier n'existe pas (404). */
export function charger<T>(chemin: string): Promise<T | undefined> {
  let p = cache.get(chemin);
  if (!p) {
    // `?v=` : les JSON se cachent un jour (static/_headers) sous un nom stable ; la version du
    // build change l'URL à chaque déploiement, sinon un navigateur garde les données de la
    // version précédente avec le code de la nouvelle (v1.3.0, 30/11/2026).
    p = fetch(`${BASE_DONNEES}/${chemin}?v=${version}`).then((r) => {
      if (r.status === 404) return undefined;
      if (!r.ok) throw new Error(`Chargement impossible : ${chemin} (${r.status})`);
      return r.json();
    });
    p.catch(() => cache.delete(chemin)); // une erreur réseau se retente
    cache.set(chemin, p);
  }
  return p as Promise<T | undefined>;
}

function dossierZone(zone: Zone): string {
  return zone === null ? 'nat' : `dpt/${zone}`;
}

export async function loadMeta(): Promise<Meta> {
  const meta = await charger<Meta>('meta.json');
  if (!meta) throw new Error('meta.json introuvable');
  return meta;
}

/** Les séries (par sexe) d'un prénom dans une zone ; `{}` s'il n'y est jamais diffusé. */
export async function loadPrenom(prenom: string, zone: Zone): Promise<SeriesPrenom> {
  const n = zone === null ? SEAUX_NAT : SEAUX_DPT;
  const fichier = await charger<Seau>(
    `series/${dossierZone(zone)}/${nomSeau(seau(prenom, n), n)}.json`
  );
  return fichier?.[prenom] ?? {};
}

/** Plusieurs prénoms en parallèle, dans l'ordre demandé. */
export function loadPrenoms(prenoms: string[], zone: Zone): Promise<SeriesPrenom[]> {
  return Promise.all(prenoms.map((p) => loadPrenom(p, zone)));
}

/**
 * Le fichier « année » d'une zone ; `undefined` si la zone n'a pas cette année. `regroupe` :
 * celui des familles K3 (orthographes regroupées), France entière seulement, ignoré en département.
 */
export function loadAnnee(
  annee: number,
  zone: Zone,
  regroupe = false
): Promise<FichierAnnee | undefined> {
  return charger<FichierAnnee>(
    regroupe && zone === null
      ? `graphies/annees/${annee}.json`
      : `annees/${dossierZone(zone)}/${annee}.json`
  );
}

/** L'index d'autocomplétion des prénoms commençant par la lettre normalisée de `texte`. */
export async function loadIndex(texte: string): Promise<EntreeIndex[]> {
  return (await charger<EntreeIndex[]>(`index/${lettreIndex(texte)}.json`)) ?? [];
}

/**
 * Le libellé de famille d'un prénom (cycle Graphies) : `JEROME`, d'un lien partagé avant
 * la fusion des accents, devient `JÉRÔME`. Le prénom lui-même s'il est inconnu de l'index.
 */
export async function resoudrePrenom(prenom: string): Promise<string> {
  return libelleDansIndex(prenom, await loadIndex(prenom)) ?? prenom;
}

/** Le libellé de la famille K3 d'un prénom (4ᵉ élément de son entrée d'index), `null` s'il n'en a pas. */
export async function loadFamilleK3(prenom: string): Promise<string | null> {
  const e = (await loadIndex(prenom)).find(([p]) => p === prenom);
  return e && e.length === 4 ? e[3] : null;
}

/** Une famille K3 (orthographes regroupées), par sexe, France entière ; `{}` si inconnue. */
export async function loadGraphies(famille: string): Promise<Partial<Record<Sexe, GraphiesSexe>>> {
  const fichier = await charger<SeauGraphies>(
    `graphies/nat/${nomSeau(seau(famille, SEAUX_NAT), SEAUX_NAT)}.json`
  );
  return fichier?.[famille] ?? {};
}

/**
 * Les orthographes d'un prénom pour le panneau « Les orthographes de… » (Top, Tendances) : sa
 * famille K3 (celle de l'index : en orthographes regroupées, la ligne porte le nom de la famille
 * pour le sexe, GABRIELLE pour la clé GABRIEL) et ses données pour ce sexe ; `undefined` sans famille.
 */
export async function loadOrthographes(
  prenom: string,
  sexe: Sexe,
  regroupe: boolean
): Promise<{ famille: string; donnees: GraphiesSexe } | undefined> {
  const famille = (await loadFamilleK3(prenom)) ?? (regroupe ? prenom : null);
  if (!famille) return undefined;
  const donnees = (await loadGraphies(famille))[sexe];
  return donnees ? { famille, donnees } : undefined;
}

/** Les voisins (par sexe) d'un prénom, France entière quelle que soit la zone affichée ; `{}` s'il n'en a pas. */
export async function loadJumeaux(prenom: string): Promise<JumeauxPrenom> {
  const fichier = await charger<SeauJumeaux>(
    `jumeaux/nat/${nomSeau(seau(prenom, SEAUX_NAT), SEAUX_NAT)}.json`
  );
  return fichier?.[prenom] ?? {};
}

/** Le catalogue de la vue Idées pour un sexe (France entière, familles K3). */
export function loadChoix(sexe: Sexe): Promise<CatalogueChoix | undefined> {
  return charger<CatalogueChoix>(`choix/${sexe}.json`);
}

/** Les cartes d'identité d'un sexe (France entière, familles K3, cycle Carte d'identité). */
export function loadCarte(sexe: Sexe): Promise<FichierCarte | undefined> {
  return charger<FichierCarte>(`carte/${sexe}.json`);
}

export function loadGlobal(zone: Zone): Promise<Global | undefined> {
  return charger<Global>(zone === null ? 'global/nat.json' : `global/dpt/${zone}.json`);
}

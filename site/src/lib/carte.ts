// Carte d'identité d'un prénom (cycle Carte d'identité, docs/CARTE.md) : lecture
// d'une ligne de `carte/{sexe}.json` et phrases d'écran. Fonctions pures, testées.

import type { LigneCarte } from './data/types';
import { entier } from './format';

export interface Carte {
  /** Année du pic (popularité lissée sur 5 ans) et naissances cette année-là. */
  pic: number;
  naissancesPic: number;
  /** Années de la moitié du pic au pic, et du pic au retour à la moitié ; `null` hors du fichier. */
  montee: number | null;
  descente: number | null;
  /** `f` feu de paille, `d` durable, `''` ni l'un ni l'autre (ou pic sous 100 naissances). */
  etiquette: '' | 'f' | 'd';
  /** Deux époques : premier sommet, creux, second sommet. */
  epoques: [number, number, number] | null;
  /** Naissances depuis 1900, années du quart, de la moitié, des trois quarts du cumul. */
  total: number;
  quart: number;
  moitie: number;
  troisQuarts: number;
  /** Jusqu'à trois départements où il est au moins 3 fois plus donné qu'en moyenne depuis 1990. */
  departements: { code: string; q: number }[];
  /** Étymologie du Wiktionnaire, citée telle quelle (`''` s'il n'en donne pas). */
  origine: string;
  profils: string;
  tendance: number | null;
}

export function lireCarte(l: LigneCarte): Carte {
  const [
    pic,
    naissancesPic,
    montee,
    descente,
    etiquette,
    epoques,
    gen,
    dpts,
    origine,
    profils,
    tendance
  ] = l;
  return {
    pic,
    naissancesPic,
    montee,
    descente,
    etiquette,
    epoques,
    total: gen[0],
    quart: gen[1],
    moitie: gen[2],
    troisQuarts: gen[3],
    departements: dpts.map(([code, q]) => ({ code, q })),
    origine,
    profils,
    tendance
  };
}

// --- phrases

const NES: Record<'1' | '2', string> = { '1': 'garçons nés', '2': 'filles nées' };

export function phraseGeneration(c: Carte, sexe: '1' | '2', debut: number): string {
  return `${entier(c.total)} ${NES[sexe]} en France depuis ${debut} : un quart avant ${c.quart}, la moitié avant ${c.moitie}, trois quarts avant ${c.troisQuarts}.`;
}

/** Montée et descente en une phrase ; `debut` et `fin` : bornes du fichier. */
export function phraseDemiVie(c: Carte, debut: number): string {
  const montee =
    c.montee === null
      ? `Déjà à plus de la moitié de son pic en ${debut}`
      : `${c.montee} an${c.montee > 1 ? 's' : ''} pour monter de la moitié de son pic à son pic`;
  const descente =
    c.descente === null
      ? 'pas encore retombé à la moitié'
      : `${c.descente} an${c.descente > 1 ? 's' : ''} pour retomber à la moitié`;
  return `${montee}, ${descente}.`;
}

/** Lien vers la page du prénom dans le Wiktionnaire français (source de la citation). */
export function lienWiktionnaire(nom: string): string {
  return `https://fr.wiktionary.org/wiki/${encodeURIComponent(nom.replace(/ /g, '_'))}`;
}

/** Les étiquettes d'histoire d'une carte, dans l'ordre d'affichage. */
export function etiquettes(c: Carte): string[] {
  const out: string[] = [];
  if (c.profils.includes('d')) out.push('En décollage');
  if (c.profils.includes('n')) out.push('Nouveau');
  if (c.etiquette === 'f') out.push('Feu de paille');
  if (c.etiquette === 'd') out.push('Durable');
  if (c.profils.includes('i')) out.push('Intemporel');
  if (c.epoques) out.push('Deux époques');
  return out;
}

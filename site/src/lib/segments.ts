// Découpe d'une série dense pour le tracé (docs/SPEC.md §4.5) : segments de
// points réels, coupés là où l'état « effectif faible » change (le point
// frontière appartient aux deux), et années absentes à poser sur la ligne
// plancher « absent ».

import { ANNEE_MIN } from './data/millesime';
import type { Serie } from './data/types';

export interface PointTrace {
  /** Case dans la série (0 = 1900). */
  i: number;
  annee: number;
  valeur: number;
  rang: number;
  indice: number;
  /** Effectif sous le plancher d'affichage de la popularité. */
  faible: boolean;
}

export interface Segment {
  points: PointTrace[];
  faible: boolean;
}

export interface Decoupage {
  segments: Segment[];
  /** Cases absentes (`null`), dans l'ordre. */
  absents: number[];
  /** Tous les points réels, dans l'ordre. */
  points: PointTrace[];
}

export function decouper(serie: Serie, seuilFaible: number): Decoupage {
  const points: PointTrace[] = [];
  const absents: number[] = [];
  serie.forEach((p, i) => {
    if (p === null) absents.push(i);
    else
      points.push({
        i,
        annee: ANNEE_MIN + i,
        valeur: p[0],
        rang: p[1],
        indice: p[2],
        faible: p[0] < seuilFaible
      });
  });

  const segments: Segment[] = [];
  let courant: PointTrace[] = [];
  const clore = () => {
    if (courant.length) segments.push({ points: courant, faible: courant[0].faible });
  };
  for (const p of points) {
    const precedent = courant[courant.length - 1];
    if (precedent && p.i === precedent.i + 1) {
      if (p.faible === precedent.faible) {
        courant.push(p);
      } else {
        // Changement d'état : le point frontière ferme un segment et en ouvre un autre.
        courant.push(p);
        clore();
        courant = [p];
      }
    } else {
      clore();
      courant = [p];
    }
  }
  clore();
  return { segments, absents, points };
}

/** Plages d'indices consécutifs : [3, 4, 5, 9] → [[3, 5], [9, 9]]. */
export function plages(indices: number[]): [number, number][] {
  const out: [number, number][] = [];
  for (const i of indices) {
    const derniere = out[out.length - 1];
    if (derniere && i === derniere[1] + 1) derniere[1] = i;
    else out.push([i, i]);
  }
  return out;
}

/** Plages d'années consécutives présentes, chacune tracée d'un seul trait (un point seul = un rond). */
export function plagesReelles(d: Decoupage): PointTrace[][] {
  const out: PointTrace[][] = [];
  for (const p of d.points) {
    const derniere = out[out.length - 1];
    if (derniere && p.i === derniere[derniere.length - 1].i + 1) derniere.push(p);
    else out.push([p]);
  }
  return out;
}

<script lang="ts">
  // La popularité en une phrase (docs/SPEC.md §5.3), pour le dernier point du
  // premier prénom ou l'année touchée.
  import { capitaliser } from '$lib/casse';
  import type { Point, Sexe, Zone } from '$lib/data/types';
  import { fois, naissances } from '$lib/format';

  interface Props {
    prenom: string;
    sexe: Sexe;
    annee: number;
    point: Point | null;
    zone: Zone;
    /** Orthographes regroupées (familles K3) : le prénom moyen se compte en familles. */
    regroupe?: boolean;
  }
  let { prenom, sexe, annee, point, zone, regroupe = false }: Props = $props();

  const donne = $derived(sexe === '2' ? 'donnée' : 'donné');
  const moyen = $derived(zone === null ? 'de l’année' : 'du département');
</script>

<p class="phrase">
  {#if point}
    En {annee}, <b>{capitaliser(prenom)}</b>{regroupe ? ', toutes orthographes confondues,' : ''}
    est {donne}
    <b>{fois(point[2])}</b> que le prénom moyen {moyen}, {naissances(point[0])}.
  {:else}
    En {annee}, <b>{capitaliser(prenom)}</b>{regroupe ? ', toutes orthographes confondues,' : ''}
    a été {donne} moins de 3 fois.
  {/if}
  <a href="/methode#popularite">Comment est calculée la popularité ?</a>
</p>

<style>
  .phrase {
    font-size: 14px;
    color: var(--ink-2);
    line-height: 1.45;
    max-width: 62ch;
  }
  b {
    color: var(--ink);
    font-weight: 600;
  }
  a {
    color: var(--ink-2);
  }
</style>

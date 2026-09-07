<script lang="ts">
  // Un bloc de la vue Similaires : la phrase, le graphe compact, les huit
  // voisins (le pipeline en stocke dix, Max n'en affiche que huit, un par
  // couleur, 07/09/2026). Toucher un nom surligne sa courbe ; « Courbes › » (icône de la
  // vue, chevron) emmène dans les courbes telles qu'on les a laissées, le
  // voisin ajouté (maquette du 06/09/2026 ; « + Courbes » laissait croire
  // qu'on ajoutait une courbe ici, recette de Max du 07/09/2026).
  import { capitaliser } from '$lib/casse';
  import type { SeriesPrenom, Sexe, Zone } from '$lib/data/types';
  import { popularite } from '$lib/format';
  import { aTracer, type Liste } from '$lib/jumeaux';
  import { lienCourbe } from '$lib/url';
  import GrapheVoisins, { type Voisin } from './GrapheVoisins.svelte';
  import { ICONE_COURBES } from './Onglets.svelte';

  interface Props {
    liste: Liste;
    prenom: string;
    sexe: Sexe;
    voisins: string[];
    /** Séries nationales par prénom, celles déjà chargées. */
    series: Map<string, SeriesPrenom>;
    /** Derniers paramètres de la vue Courbes : « Courbes › » y ajoute le voisin. */
    souvenirCourbes: URLSearchParams;
    dptCourbes: Zone;
  }
  let { liste, prenom, sexe, voisins, series, souvenirCourbes, dptCourbes }: Props = $props();

  const P = $derived(capitaliser(prenom));
  const traces = $derived(aTracer(voisins));
  const dessines = $derived<Voisin[]>(
    traces.map((t) => ({ ...t, serie: series.get(t.prenom)?.[sexe] }))
  );
  const reference = $derived(series.get(prenom)?.[sexe]);

  let surligne = $state<string | null>(null);
  $effect(() => {
    // Un autre prénom, un autre sexe : plus rien de surligné.
    void prenom;
    void sexe;
    surligne = null;
  });
  function derniere(v: string): string {
    const s = series.get(v)?.[sexe];
    if (!s) return '';
    const p = s[s.length - 1];
    return p ? popularite(p[2]) : 'absent';
  }
</script>

<div class="bloc carte">
  <h2>
    {#if liste === 'courbe'}
      Prénoms qui ont suivi <b>la même courbe</b> que {P}
    {:else}
      Prénoms qui ont suivi <b>le même rythme</b> que {P}
    {/if}
  </h2>
  <GrapheVoisins
    {reference}
    voisins={dessines}
    {surligne}
    etiquette="{P} et ses voisins, popularité 1900-2025"
  />
  <ol class="voisins">
    {#each traces as { prenom: v, couleur: c }, i (v)}
      <li class:on={surligne === v} style="--c: var(--s{c})">
        <span class="rang">{i + 1}</span>
        <span class="trait"></span>
        <button
          type="button"
          class="nom"
          aria-pressed={surligne === v}
          onclick={() => (surligne = surligne === v ? null : v)}
        >
          {capitaliser(v)}
        </button>
        <span class="pop">{derniere(v)}</span>
        <a class="vers" href={lienCourbe(v, sexe, dptCourbes, souvenirCourbes)}>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d={ICONE_COURBES} /></svg>
          Courbes<span class="visually-hidden">
            : voir {capitaliser(v)} dans la vue Courbes, avec les prénoms déjà choisis</span
          ><span class="chevron" aria-hidden="true">›</span>
        </a>
      </li>
    {/each}
  </ol>
  <p class="lecture">
    {#if liste === 'courbe'}
      Même courbe : donné à peu près autant que {P}, chaque année depuis 1900 (au niveau près, pas
      seulement à la forme).
    {:else}
      Même rythme : monte et descend en même temps que {P}, quel que soit le niveau : les rares
      côtoient les grands.
    {/if}
    Popularité {2025} en regard.
    <a href="/methode#similaires">Comment sont-ils choisis ?</a>
  </p>
</div>

<style>
  .bloc {
    padding: 14px 14px 10px;
    display: grid;
    gap: 10px;
    align-content: start;
  }
  h2 {
    font-size: 17px;
    line-height: 1.25;
    font-variation-settings: 'opsz' 22;
    font-weight: 500;
  }
  h2 b {
    font-weight: 600;
  }
  .voisins {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
  }
  li {
    display: grid;
    grid-template-columns: 18px 14px minmax(0, 1fr) auto auto;
    align-items: center;
    gap: 8px;
    padding: 5px 0;
    border-top: 1px solid var(--grid);
    min-height: 38px;
  }
  li:first-child {
    border-top: 0;
  }
  .rang {
    font-size: 11.5px;
    color: var(--ink-3);
    text-align: right;
  }
  .trait {
    width: 14px;
    height: 0;
    border-top: 3px solid var(--c);
    border-radius: 2px;
  }
  .nom {
    border: 0;
    background: none;
    padding: 0;
    text-align: left;
    font-size: 15px;
    font-weight: 500;
    color: var(--ink);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  li.on .nom {
    text-decoration: underline;
    text-decoration-color: var(--c);
    text-decoration-thickness: 2px;
    text-underline-offset: 3px;
  }
  .pop {
    font-size: 13px;
    color: var(--ink-2);
  }
  .vers {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    border: 1px solid var(--hair);
    background: var(--ground);
    color: var(--ink-2);
    border-radius: 999px;
    font-size: 12px;
    padding: 4px 8px 4px 7px;
    text-decoration: none;
    white-space: nowrap;
  }
  .vers svg {
    width: 14px;
    height: 14px;
    fill: none;
    stroke: var(--ink);
    stroke-width: 2;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
  .vers .chevron {
    color: var(--ink);
    font-weight: 600;
    line-height: 1;
  }
  .vers:hover {
    border-color: var(--ink-3);
  }
  .lecture {
    font-size: 12.5px;
    color: var(--ink-3);
    line-height: 1.4;
  }
  .lecture a {
    color: var(--ink-2);
  }
</style>

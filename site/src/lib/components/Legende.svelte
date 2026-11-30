<script lang="ts">
  // Puces cliquables (docs/SPEC.md §4.4-4.5) : toucher pour masquer, la croix
  // pour retirer, un bouton pour la série de l'autre sexe quand elle existe.
  import { capitaliser } from '$lib/casse';
  import { ANNEE_MAX } from '$lib/data/millesime';
  import type { Sexe } from '$lib/data/types';
  import { entier, popularite } from '$lib/format';
  import { autreSexe, type Trace } from '$lib/traces';
  import type { Mesure } from '$lib/url';

  interface Props {
    traces: Trace[];
    mesure: Mesure;
    masques: Set<string>;
    /** Prénoms dont la série de l'autre sexe existe dans la zone. */
    avecAutre: Set<string>;
    autres: string[];
    onmasquer: (prenom: string) => void;
    onretirer: (prenom: string) => void;
    onautre: (prenom: string) => void;
    /** Nombre d'orthographes de la famille K3 de chaque prénom qui en a plusieurs (France entière). */
    orthographes?: Map<string, number>;
    /** Prénom dont le panneau des orthographes est ouvert. */
    ouvert?: string | null;
    onorthographes?: (prenom: string) => void;
  }
  let {
    traces,
    mesure,
    masques,
    avecAutre,
    autres,
    onmasquer,
    onretirer,
    onautre,
    orthographes,
    ouvert = null,
    onorthographes
  }: Props = $props();

  const principales = $derived(traces.filter((t) => !t.autre));

  function derniere(t: Trace): string {
    const p = t.serie[t.serie.length - 1];
    if (!p) return 'absent';
    return mesure === 'popularite' ? popularite(p[2]) : entier(p[0]);
  }
  const NOM: Record<Sexe, string> = { '1': 'garçons', '2': 'filles' };
</script>

<ul class="legende" aria-label="Prénoms tracés">
  {#each principales as t (t.prenom)}
    <li class="puce" class:off={masques.has(t.prenom)} style="--c: var(--s{t.couleur})">
      <button
        type="button"
        class="nom"
        aria-pressed={!masques.has(t.prenom)}
        title={masques.has(t.prenom) ? 'Afficher' : 'Masquer'}
        onclick={() => onmasquer(t.prenom)}
      >
        <i></i>
        <span>{capitaliser(t.prenom)}</span>
        <span class="v">{derniere(t)}</span>
      </button>
      {#if avecAutre.has(t.prenom)}
        <button
          type="button"
          class="autre"
          aria-pressed={autres.includes(t.prenom)}
          title="Ajouter la série {NOM[autreSexe(t.sexe)]} (pointillé)"
          onclick={() => onautre(t.prenom)}
        >
          <i class="dash"></i>
          {NOM[autreSexe(t.sexe)]}
        </button>
      {/if}
      {#if orthographes?.has(t.prenom) && onorthographes}
        <button
          type="button"
          class="autre ortho"
          aria-expanded={ouvert === t.prenom}
          title="Les orthographes de {capitaliser(t.prenom)}"
          onclick={() => onorthographes(t.prenom)}
        >
          {orthographes.get(t.prenom)} orthographes
        </button>
      {/if}
      <button
        type="button"
        class="x"
        title="Retirer"
        aria-label="Retirer {capitaliser(t.prenom)}"
        onclick={() => onretirer(t.prenom)}>×</button
      >
    </li>
  {/each}
</ul>

<style>
  .legende {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 6px 8px;
  }
  .puce {
    display: inline-flex;
    align-items: center;
    border: 1px solid var(--hair);
    border-radius: 999px;
    background: var(--surface);
    padding: 0 4px 0 0;
  }
  .puce.off {
    opacity: 0.45;
  }
  .puce.off i {
    border-top-color: var(--mute);
  }
  button {
    border: 0;
    background: transparent;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 6px 4px 6px 10px;
    border-radius: 999px;
    font-size: 14px;
    font-weight: 500;
    font-variation-settings: 'opsz' 20;
  }
  i {
    width: 14px;
    height: 0;
    border-top: 3px solid var(--c);
    border-radius: 2px;
  }
  i.dash {
    border-top-style: dashed;
  }
  .v {
    color: var(--ink-2);
    font-weight: 400;
  }
  .autre {
    font-size: 12px;
    color: var(--ink-3);
    padding-left: 8px;
    border-left: 1px solid var(--hair);
    border-radius: 0;
  }
  .autre[aria-pressed='true'],
  .ortho[aria-expanded='true'] {
    color: var(--ink);
  }
  .ortho {
    color: var(--ink-2);
    text-decoration: underline;
    text-underline-offset: 2px;
  }
  .x {
    color: var(--ink-3);
    font-size: 16px;
    padding: 4px 8px;
    line-height: 1;
  }
  .x:hover {
    color: var(--ink);
  }
</style>

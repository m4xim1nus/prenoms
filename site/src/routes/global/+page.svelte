<script lang="ts">
  // Vue globale (docs/SPEC.md §4.5, FONCTIONS §4.4) : T, N, T/N par sexe ;
  // couverture du fichier T/B (état civil, T35) pour la France.
  import { untrack } from 'svelte';
  import { loadGlobal } from '$lib/data';
  import { assurerMeta, metaStore } from '$lib/data/meta.svelte';
  import { ANNEE_MAX, ANNEE_MIN } from '$lib/data/millesime';
  import { SEXES, type Global, type Sexe } from '$lib/data/types';
  import { decimal, entier } from '$lib/format';
  import { naviguer, parametresCourants } from '$lib/navigation';
  import { ecrireGlobal, lireGlobal } from '$lib/url';
  import PanneauGlobal, { type SerieGlobale } from '$lib/components/PanneauGlobal.svelte';
  import SelecteurZone from '$lib/components/SelecteurZone.svelte';

  assurerMeta();
  const etat = $derived(lireGlobal(parametresCourants()));
  const meta = $derived(metaStore.meta);
  const nomZone = $derived(
    etat.dpt === null ? 'France entière' : (meta?.departements[etat.dpt] ?? etat.dpt)
  );

  let global = $state.raw<Global | undefined>();
  let enCours = $state(0);
  let jeton = 0;
  $effect(() => {
    const zone = etat.dpt;
    const mon = ++jeton;
    untrack(() => enCours++);
    loadGlobal(zone)
      .then((g) => {
        if (mon === jeton) global = g;
      })
      .finally(() => enCours--);
  });

  const NOM: Record<Sexe, string> = { '1': 'Garçons', '2': 'Filles' };
  const COULEUR: Record<Sexe, number> = { '1': 1, '2': 2 };

  function serie(f: (a: number, T: number, N: number) => number): SerieGlobale[] {
    if (!global) return [];
    return SEXES.map((s) => ({
      nom: NOM[s],
      couleur: COULEUR[s],
      points: global![s].map(([a, T, N]) => [a, f(a, T, N)] as [number, number])
    }));
  }
  const naissances = $derived(serie((_, T) => T));
  const prenoms = $derived(serie((_, T, N) => N));
  const moyenne = $derived(serie((_, T, N) => T / N));
  const couverture = $derived.by((): SerieGlobale[] => {
    if (!global?.etat_civil) return [];
    return SEXES.map((s) => {
      const T = new Map(global![s].map(([a, t]) => [a, t]));
      return {
        nom: NOM[s],
        couleur: COULEUR[s],
        points: global!
          .etat_civil![s].filter(([a]) => T.has(a))
          .map(([a, B]) => [a, (100 * T.get(a)!) / B] as [number, number])
      };
    });
  });

  /** Chiffres pour les trois phrases : première et dernière année, filles et garçons confondus. */
  const chiffres = $derived.by(() => {
    if (!global) return null;
    const somme = (annee: number, i: 1 | 2) =>
      SEXES.reduce((acc, s) => acc + (global![s].find(([a]) => a === annee)?.[i] ?? 0), 0);
    const premiere = Math.max(ANNEE_MIN, global['1'][0]?.[0] ?? ANNEE_MIN);
    return {
      premiere,
      T0: somme(premiere, 1),
      T1: somme(ANNEE_MAX, 1),
      N0: somme(premiere, 2),
      N1: somme(ANNEE_MAX, 2)
    };
  });
  const pourcent = (v: number) => `${decimal(v, 0)} %`;
  /** Année survolée ou touchée, la même pour les quatre panneaux ; état local, hors URL. */
  let survol = $state<number | null>(null);
</script>

<svelte:head>
  <title>Vue globale — Prénoms</title>
</svelte:head>

<section class="vue">
  <div class="entete-vue">
    <h1>Vue globale</h1>
    <p class="sourdine">Ce que contient le fichier, année par année · {nomZone}</p>
  </div>
  <div class="reglages">
    <label for="zone" class="sourdine">Zone</label>
    <SelecteurZone zone={etat.dpt} onchange={(d) => naviguer(ecrireGlobal({ dpt: d }))} />
  </div>

  <div class="panneaux" class:estompe={enCours > 0}>
    {#if global === undefined && enCours === 0}
      <p class="invite carte">Pas de données pour {nomZone}.</p>
    {:else}
      <PanneauGlobal
        titre="Naissances dans le fichier"
        sousTitre="Somme des effectifs diffusés (arrondis au multiple de 5)"
        series={naissances}
        bind:survol
      />
      <PanneauGlobal
        titre="Prénoms diffusés"
        sousTitre={etat.dpt === null
          ? 'Nombre de prénoms distincts d’au moins 3 naissances, orthographes à l’accent près réunies'
          : 'Prénoms distincts d’au moins 3 naissances dans le département : dépend du seuil local'}
        series={prenoms}
        bind:survol
      />
      <PanneauGlobal
        titre="Le prénom moyen"
        sousTitre="Naissances ÷ prénoms diffusés : le dénominateur de la popularité"
        series={moyenne}
        format={(v) => (v > 0 && v < 10 ? decimal(v, 1) : entier(v))}
        bind:survol
      />
      {#if couverture.length}
        <PanneauGlobal
          titre="Couverture du fichier"
          sousTitre="Naissances du fichier ÷ naissances de l’état civil (Insee, T35, métropole), en %"
          series={couverture}
          format={pourcent}
          bind:survol
        />
      {/if}
    {/if}
  </div>

  {#if chiffres}
    <div class="phrases">
      <p>
        <b>Les naissances sont à peu près stables</b> : {entier(chiffres.T0)} en {chiffres.premiere},
        {entier(chiffres.T1)} en {ANNEE_MAX}{etat.dpt === null
          ? ' (le fichier couvre mal les premières décennies, voir la couverture)'
          : ''}.
      </p>
      <p>
        <b>Les prénoms se multiplient</b> : {entier(chiffres.N0)} prénoms diffusés en {chiffres.premiere},
        {entier(chiffres.N1)} en {ANNEE_MAX}.
      </p>
      <p>
        <b>Le prénom moyen s’effondre</b> : {entier(chiffres.T0 / chiffres.N0)} naissances par prénom
        en
        {chiffres.premiere}, {entier(chiffres.T1 / chiffres.N1)} en {ANNEE_MAX}. C’est pourquoi la
        popularité rapporte chaque prénom au prénom moyen de son année, plutôt qu’aux naissances.
        <a href="/methode#popularite">Comment est calculée la popularité ?</a>
      </p>
    </div>
  {/if}
</section>

<style>
  .vue {
    display: grid;
    gap: 14px;
    max-width: 760px;
  }
  .entete-vue {
    display: grid;
    gap: 2px;
  }
  .reglages {
    display: flex;
    gap: 10px;
    align-items: center;
  }
  .reglages :global(select) {
    width: auto;
    padding: 6px 10px;
    font-size: 13.5px;
  }
  .panneaux {
    display: grid;
    gap: 12px;
    transition: opacity 0.2s;
  }
  .panneaux.estompe {
    opacity: 0.6;
  }
  .invite {
    padding: 20px 12px;
    color: var(--ink-2);
  }
  .phrases {
    display: grid;
    gap: 8px;
    font-size: 14px;
    color: var(--ink-2);
    max-width: 62ch;
  }
  .phrases b {
    color: var(--ink);
  }
  .phrases a {
    color: var(--ink-2);
  }
</style>

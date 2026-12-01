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
  import {
    orthographesEnPlus,
    partHorsDominante,
    partNouvellesOrthographes
  } from '$lib/orthographes';
  import { ecrireGlobal, lireGlobal } from '$lib/url';
  import PanneauGlobal, { type SerieGlobale } from '$lib/components/PanneauGlobal.svelte';
  import SelecteurZone from '$lib/components/SelecteurZone.svelte';
  import Segment from '$lib/components/Segment.svelte';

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

  // Orthographes regroupées (familles K3) : France entière seulement, comme dans Courbes.
  const k3 = $derived(etat.dpt === null ? global?.graphies_regroupees : undefined);
  const regroupe = $derived(etat.regroupe && k3 !== undefined);
  /** Les lignes (année, T, N) affichées : orthographes séparées (K2) ou familles K3. */
  const lignes = (s: Sexe) => (regroupe ? k3![s] : global![s]);

  function serie(f: (a: number, T: number, N: number) => number): SerieGlobale[] {
    if (!global) return [];
    return SEXES.map((s) => ({
      nom: NOM[s],
      couleur: COULEUR[s],
      points: lignes(s).map(([a, T, N]) => [a, f(a, T, N)] as [number, number])
    }));
  }
  const naissances = $derived(serie((_, T) => T));
  const prenoms = $derived(serie((_, T, N) => N));
  const moyenne = $derived(serie((_, T, N) => T / N));
  /** Panneaux sur les orthographes : indépendants du réglage, mesurés sur les deux niveaux. */
  const enPlus = $derived.by((): SerieGlobale[] => {
    if (!global || !k3) return [];
    return SEXES.map((s) => {
      const N3 = new Map(k3[s].map(([a, , n]) => [a, n]));
      return {
        nom: NOM[s],
        couleur: COULEUR[s],
        points: global![s]
          .filter(([a]) => N3.has(a))
          .map(([a, , N2]) => [a, orthographesEnPlus(N2, N3.get(a)!)] as [number, number])
      };
    });
  });
  const dispersion = $derived.by((): SerieGlobale[] => {
    if (!k3) return [];
    return SEXES.map((s) => ({
      nom: NOM[s],
      couleur: COULEUR[s],
      points: k3[s].map(([a, T, , H]) => [a, partHorsDominante(T, H ?? 0)] as [number, number])
    }));
  });
  /** Signatures de la diversification (cycle Carte d'identité, docs/CARTE.md §H), France entière. */
  const topDix = $derived.by((): SerieGlobale[] => {
    if (!global?.signatures) return [];
    return SEXES.map((s) => {
      const T = new Map(global![s].map(([a, t]) => [a, t]));
      return {
        nom: NOM[s],
        couleur: COULEUR[s],
        points: global!
          .signatures![s].filter(([a]) => T.get(a))
          .map(([a, top]) => [a, (100 * top) / T.get(a)!] as [number, number])
      };
    });
  });
  const nouveaux = $derived.by((): SerieGlobale[] => {
    if (!global?.signatures) return [];
    return SEXES.map((s) => ({
      nom: NOM[s],
      couleur: COULEUR[s],
      points: global!
        .signatures![s].filter(([a]) => a > ANNEE_MIN)
        .map(([a, , n]) => [a, n] as [number, number])
    }));
  });
  const signature = (series: SerieGlobale[], s: Sexe, annee: number) =>
    series[SEXES.indexOf(s)]?.points.find(([a]) => a === annee)?.[1] ?? 0;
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
      SEXES.reduce((acc, s) => acc + (lignes(s).find(([a]) => a === annee)?.[i] ?? 0), 0);
    const premiere = Math.max(ANNEE_MIN, global['1'][0]?.[0] ?? ANNEE_MIN);
    return {
      premiere,
      T0: somme(premiere, 1),
      T1: somme(ANNEE_MAX, 1),
      N0: somme(premiere, 2),
      N1: somme(ANNEE_MAX, 2)
    };
  });
  /** Chiffres des phrases sur les orthographes (France entière), première et dernière année. */
  const ortho = $derived.by(() => {
    if (!global || !k3 || !chiffres) return null;
    const au = (series: SerieGlobale[], s: Sexe, annee: number) =>
      series[SEXES.indexOf(s)]?.points.find(([a]) => a === annee)?.[1] ?? 0;
    const niveaux = (annee: number) =>
      SEXES.reduce(
        (acc, s) => ({
          N2: acc.N2 + (global![s].find(([a]) => a === annee)?.[2] ?? 0),
          N3: acc.N3 + (k3[s].find(([a]) => a === annee)?.[2] ?? 0)
        }),
        { N2: 0, N3: 0 }
      );
    const de = chiffres.premiere;
    return {
      de,
      plus: (s: Sexe, annee: number) => 100 + au(enPlus, s, annee),
      hors: (s: Sexe, annee: number) => au(dispersion, s, annee),
      nouvelles: partNouvellesOrthographes(niveaux(de), niveaux(ANNEE_MAX))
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
    <SelecteurZone zone={etat.dpt} onchange={(d) => naviguer(ecrireGlobal({ ...etat, dpt: d }))} />
  </div>
  {#if etat.dpt === null}
    <div class="reglages">
      <span class="sourdine">Orthographes</span>
      <Segment
        nom="Orthographes"
        options={[
          { valeur: 'separees', nom: 'Séparées' },
          { valeur: 'regroupees', nom: 'Regroupées' }
        ]}
        valeur={etat.regroupe ? 'regroupees' : 'separees'}
        onchange={(v) => naviguer(ecrireGlobal({ ...etat, regroupe: v === 'regroupees' }))}
      />
    </div>
  {/if}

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
        sousTitre={etat.dpt !== null
          ? 'Prénoms distincts d’au moins 3 naissances dans le département : dépend du seuil local'
          : regroupe
            ? 'Prénoms distincts d’au moins 3 naissances, en regroupant les orthographes qui se prononcent pareil'
            : 'Nombre de prénoms distincts d’au moins 3 naissances, orthographes à l’accent près réunies'}
        series={prenoms}
        bind:survol
      />
      <PanneauGlobal
        titre="Le prénom moyen"
        sousTitre="Naissances ÷ prénoms diffusés : le dénominateur de la popularité{regroupe
          ? ', orthographes regroupées'
          : ''}"
        series={moyenne}
        format={(v) => (v > 0 && v < 10 ? decimal(v, 1) : entier(v))}
        bind:survol
      />
      {#if topDix.length}
        <PanneauGlobal
          titre="Part du top 10"
          sousTitre="Naissances sous les dix prénoms les plus donnés de l’année, en % des naissances du fichier"
          series={topDix}
          format={pourcent}
          bind:survol
        />
        <PanneauGlobal
          titre="Prénoms nouveaux"
          sousTitre="Prénoms diffusés pour la première fois (au moins 3 naissances), depuis 1901"
          series={nouveaux}
          bind:survol
        />
      {/if}
      {#if enPlus.length}
        <PanneauGlobal
          titre="Orthographes en plus"
          sousTitre="Pour 100 prénoms (orthographes regroupées), combien d’orthographes diffusées s’y ajoutent"
          series={enPlus}
          format={(v) => `+${decimal(v, 0)}`}
          bind:survol
        />
        <PanneauGlobal
          titre="Une autre orthographe que la principale"
          sousTitre="Part des naissances qui n’ont pas l’orthographe la plus donnée de leur prénom cette année-là"
          series={dispersion}
          format={(v) => `${decimal(v, v < 10 ? 1 : 0)} %`}
          bind:survol
        />
      {/if}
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
      {#if topDix.length}
        <p>
          <b>Les grands prénoms pèsent de moins en moins</b> : les dix prénoms les plus donnés
          réunissaient {decimal(signature(topDix, '1', 1950), 0)} % des garçons et {decimal(
            signature(topDix, '2', 1950),
            0
          )} % des filles nés en 1950, {decimal(signature(topDix, '1', ANNEE_MAX), 0)} % et {decimal(
            signature(topDix, '2', ANNEE_MAX),
            0
          )} % en {ANNEE_MAX}. Chaque année, quelques centaines de prénoms apparaissent pour la
          première fois dans le fichier ({entier(
            signature(nouveaux, '1', ANNEE_MAX) + signature(nouveaux, '2', ANNEE_MAX)
          )} en {ANNEE_MAX}, garçons et filles).
        </p>
      {/if}
      {#if ortho}
        <p>
          <b>Une partie de la hausse est orthographique</b> : en {ANNEE_MAX}, 100 prénoms s’écrivent
          de {entier(ortho.plus('1', ANNEE_MAX))} façons chez les garçons et de {entier(
            ortho.plus('2', ANNEE_MAX)
          )} chez les filles ({entier(ortho.plus('1', ortho.de))} et {entier(
            ortho.plus('2', ortho.de)
          )} en {ortho.de}).{#if ortho.nouvelles !== null}{' '}
            Depuis {ortho.de}, environ {entier(ortho.nouvelles)} % de la hausse du nombre d’orthographes
            vient d’orthographes nouvelles de prénoms déjà là, le reste de prénoms nouveaux.{/if}
        </p>
        <p>
          <b>Les orthographes se dispersent</b> : {decimal(ortho.hors('1', ANNEE_MAX), 0)} % des garçons
          et {decimal(ortho.hors('2', ANNEE_MAX), 0)} % des filles nés en {ANNEE_MAX} n’ont pas l’orthographe
          la plus courante de leur prénom ({decimal(ortho.hors('1', ortho.de), 1)} % et
          {decimal(ortho.hors('2', ortho.de), 1)} % en {ortho.de}).
          <a href="/methode#orthographes">Qu’est-ce qu’un même prénom ?</a>
        </p>
      {/if}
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

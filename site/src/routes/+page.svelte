<script lang="ts">
  // Vue Courbes (docs/SPEC.md §4.5, §5.5) : tout l'état est dans l'URL.
  import { untrack } from 'svelte';
  import { SvelteMap, SvelteSet } from 'svelte/reactivity';
  import { capitaliser } from '$lib/casse';
  import {
    loadCarte,
    loadFamilleK3,
    loadGlobal,
    loadGraphies,
    loadPrenoms,
    resoudrePrenom
  } from '$lib/data';
  import { lireCarte } from '$lib/carte';
  import { assurerMeta, metaStore } from '$lib/data/meta.svelte';
  import { ANNEE_MAX, ANNEE_MIN, ANNEES } from '$lib/data/millesime';
  import type {
    EntreeIndex,
    FichierCarte,
    GraphiesSexe,
    LigneGlobal,
    Serie,
    Sexe,
    SeriesPrenom,
    Zone
  } from '$lib/data/types';
  import { entier, popularite } from '$lib/format';
  import { copierLien, naviguer, parametresCourants } from '$lib/navigation';
  import { reechelonner } from '$lib/graphies';
  import { decouper } from '$lib/segments';
  import { attribuerCouleurs, autreSexe, type Trace } from '$lib/traces';
  import { ecrireCourbes, lireCourbes, MAX_PRENOMS, type EtatCourbes } from '$lib/url';
  import ChampPrenom from '$lib/components/ChampPrenom.svelte';
  import Courbes from '$lib/components/Courbes.svelte';
  import Legende from '$lib/components/Legende.svelte';
  import PanneauCarte from '$lib/components/PanneauCarte.svelte';
  import PanneauGraphies from '$lib/components/PanneauGraphies.svelte';
  import Phrase from '$lib/components/Phrase.svelte';
  import Segment from '$lib/components/Segment.svelte';
  import SelecteurZone from '$lib/components/SelecteurZone.svelte';

  assurerMeta();
  const etat = $derived(lireCourbes(parametresCourants()));
  const meta = $derived(metaStore.meta);
  const seuilFaible = $derived(meta?.planchers.indice ?? 20);
  const nomZone = $derived(
    etat.dpt === null ? 'France entière' : (meta?.departements[etat.dpt] ?? etat.dpt)
  );

  function modifier(patch: Partial<EtatCourbes>) {
    naviguer(ecrireCourbes({ ...etat, ...patch }));
  }

  // --- séries : cache par (zone, prénom), chargées à la demande
  const series = new SvelteMap<string, SeriesPrenom>();
  const cle = (zone: Zone, prenom: string) => `${zone ?? 'nat'}/${prenom}`;
  let enCours = $state(0);
  let erreur = $state('');
  $effect(() => {
    const { prenoms, dpt } = etat;
    const manquants = prenoms.filter((p) => !series.has(cle(dpt, p)));
    if (!manquants.length) return;
    untrack(() => enCours++); // sans lire `enCours`, sinon l'effet se relance sur sa propre écriture
    loadPrenoms(manquants, dpt)
      .then((res) => {
        res.forEach((s, i) => series.set(cle(dpt, manquants[i]), s));
        resoudreInconnus(manquants.filter((_, i) => !Object.keys(res[i]).length));
      })
      .catch((e: Error) => (erreur = e.message))
      .finally(() => enCours--);
  });

  // Un prénom sans série peut être une graphie fusionnée (JEROME → JÉRÔME, cycle
  // Graphies) : l'URL est réécrite avec le libellé de sa famille.
  async function resoudreInconnus(inconnus: string[]) {
    if (!inconnus.length) return;
    const libelles = new Map<string, string>();
    for (const p of inconnus) libelles.set(p, await resoudrePrenom(p));
    if ([...libelles].every(([p, l]) => p === l)) return;
    const vers = (p: string) => libelles.get(p) ?? p;
    const prenoms = [...new Set(etat.prenoms.map(vers))];
    modifier({
      prenoms,
      autres: [...new Set(etat.autres.map(vers))].filter((p) => prenoms.includes(p))
    });
  }

  // --- totaux T par sexe et année (« pour 10 000 »), et T, N en familles K3
  let totaux = $state.raw<Partial<Record<Sexe, Map<number, number>>>>({});
  let globalK3 = $state.raw<Partial<Record<Sexe, LigneGlobal[]>>>({});
  $effect(() => {
    const zone = etat.dpt;
    loadGlobal(zone).then((g) => {
      if (!g) return;
      totaux = {
        '1': new Map(g['1'].map(([a, T]) => [a, T])),
        '2': new Map(g['2'].map(([a, T]) => [a, T]))
      };
      if (g.graphies_regroupees) globalK3 = g.graphies_regroupees;
    });
  });

  // --- orthographes (cycle Graphies) : famille K3 de chaque prénom et ses
  // données, France entière seulement ; « regroupé » remplace chaque courbe
  // par celle de sa famille, et la popularité se lit contre le prénom moyen
  // compté en familles K3 (docs/GRAPHIES.md §4, « F2 partout »).
  const national = $derived(etat.dpt === null);
  const regroupe = $derived(etat.regroupe && national);
  const familles = new SvelteMap<string, string | null>();
  const graphies = new SvelteMap<string, Partial<Record<Sexe, GraphiesSexe>>>();
  $effect(() => {
    if (!national) return;
    for (const p of etat.prenoms) {
      if (untrack(() => familles.has(p))) continue;
      familles.set(p, null);
      loadFamilleK3(p).then((f) => {
        familles.set(p, f);
        if (f && !graphies.has(f)) loadGraphies(f).then((g) => graphies.set(f, g));
      });
    }
  });
  function familleDe(prenom: string, sexe: Sexe): GraphiesSexe | undefined {
    const f = familles.get(prenom);
    return f ? graphies.get(f)?.[sexe] : undefined;
  }
  function serieAffichee(prenom: string, sexe: Sexe, k2: Serie): Serie {
    if (!regroupe) return k2;
    const fam = familleDe(prenom, sexe);
    if (fam) return fam.serie;
    const g = globalK3[sexe];
    return g ? reechelonner(k2, g) : k2;
  }
  const orthographes = $derived.by(() => {
    const out = new Map<string, number>();
    if (!national || !etat.sexe) return out;
    for (const p of etat.prenoms) {
      const n = familleDe(p, etat.sexe)?.graphies.length ?? 0;
      if (n > 1) out.set(p, n);
    }
    return out;
  });
  let panneau = $state<string | null>(null);
  const donneesPanneau = $derived(
    panneau && etat.sexe && national && etat.prenoms.includes(panneau)
      ? familleDe(panneau, etat.sexe)
      : undefined
  );

  // --- carte d'identité (cycle Carte d'identité, docs/CARTE.md §4) : France entière,
  // famille K3 du prénom, `c=` dans le lien ; le fichier d'un sexe se charge à l'ouverture.
  const fichiersCarte = new SvelteMap<Sexe, FichierCarte | null>();
  const carteOuverte = $derived(national && etat.sexe ? etat.carte : null);
  $effect(() => {
    const sexe = etat.sexe;
    if (!carteOuverte || !sexe || untrack(() => fichiersCarte.has(sexe))) return;
    fichiersCarte.set(sexe, null);
    loadCarte(sexe).then((f) => fichiersCarte.set(sexe, f ?? null));
  });
  const donneesCarte = $derived.by(() => {
    if (!carteOuverte || !etat.sexe) return undefined;
    const f = fichiersCarte.get(etat.sexe);
    const famille = familles.get(carteOuverte);
    if (!f || famille === undefined) return undefined; // en chargement
    const ligne = f.lignes[famille ?? carteOuverte];
    return ligne ? lireCarte(ligne) : null;
  });
  function basculerCarte(prenom: string) {
    modifier({ carte: etat.carte === prenom ? null : prenom });
  }

  function ajouterOrthographe(prenom: string) {
    if (etat.prenoms.includes(prenom)) return;
    let prenoms = [...etat.prenoms, prenom];
    if (prenoms.length > MAX_PRENOMS) prenoms = prenoms.slice(prenoms.length - MAX_PRENOMS);
    // Comparer deux orthographes n'a de sens que séparées.
    modifier({ prenoms, regroupe: false });
  }

  // --- couleurs (stables tant qu'un prénom reste), masquage local
  let couleurs = $state.raw(new Map<string, number>());
  $effect(() => {
    const prenoms = etat.prenoms;
    couleurs = attribuerCouleurs(
      prenoms,
      untrack(() => couleurs)
    );
  });
  const masques = new SvelteSet<string>();

  const VIDE = ANNEES.map(() => null);
  const traces = $derived.by((): Trace[] => {
    const sexe = etat.sexe;
    if (!sexe) return [];
    const out: Trace[] = [];
    // Regroupées, deux orthographes d'une même famille (Aurèle, Orel) donneraient deux fois la
    // même courbe : seule la première de la liste est tracée.
    const vues = new Set<string>();
    for (const prenom of etat.prenoms) {
      const sp = series.get(cle(etat.dpt, prenom));
      if (!sp) continue;
      const famille = regroupe ? familles.get(prenom) : null;
      if (famille) {
        if (vues.has(famille)) continue;
        vues.add(famille);
      }
      const couleur = couleurs.get(prenom) ?? 1;
      const serie = serieAffichee(prenom, sexe, sp[sexe] ?? VIDE);
      out.push({
        cle: `${prenom}/${sexe}`,
        prenom,
        sexe,
        couleur,
        autre: false,
        serie,
        decoupage: decouper(serie, seuilFaible)
      });
      const saK2 = etat.autres.includes(prenom) ? sp[autreSexe(sexe)] : undefined;
      const sa = saK2 ? serieAffichee(prenom, autreSexe(sexe), saK2) : undefined;
      if (sa) {
        out.push({
          cle: `${prenom}/${autreSexe(sexe)}`,
          prenom,
          sexe: autreSexe(sexe),
          couleur,
          autre: true,
          serie: sa,
          decoupage: decouper(sa, seuilFaible)
        });
      }
    }
    return out;
  });
  const visibles = $derived(traces.filter((t) => !masques.has(t.prenom)));
  const avecAutre = $derived(
    new Set(
      etat.prenoms.filter((p) => {
        const sp = series.get(cle(etat.dpt, p));
        return !!(sp && etat.sexe && sp[autreSexe(etat.sexe)]);
      })
    )
  );
  // Pendant un chargement, la vue précédente reste affichée, estompée.
  let precedentes = $state.raw<Trace[]>([]);
  $effect(() => {
    if (visibles.length) precedentes = visibles;
  });
  const affichees = $derived(visibles.length || enCours === 0 ? visibles : precedentes);

  // --- survol, fenêtre d'années (zoom, état local) et phrase
  let survol = $state<number | null>(null);
  let fenetre = $state<[number, number]>([ANNEE_MIN, ANNEE_MAX]);
  const zoome = $derived(fenetre[0] > ANNEE_MIN || fenetre[1] < ANNEE_MAX);
  const sujet = $derived.by(() => {
    const t = affichees.find((t) => !t.autre) ?? affichees[0];
    if (!t) return null;
    const annee = survol ?? ANNEE_MAX;
    return { prenom: t.prenom, sexe: t.sexe, annee, point: t.serie[annee - ANNEE_MIN] };
  });

  // --- actions
  function ajouter(entree: EntreeIndex) {
    const [prenom, garcons, filles] = entree;
    if (etat.prenoms.includes(prenom) || etat.prenoms.length >= MAX_PRENOMS) return;
    const patch: Partial<EtatCourbes> = { prenoms: [...etat.prenoms, prenom] };
    if (!etat.sexe && garcons && !filles) patch.sexe = '1';
    if (!etat.sexe && filles && !garcons) patch.sexe = '2';
    const sexe = patch.sexe ?? etat.sexe;
    // Absent dans le sexe choisi mais présent dans l'autre : on trace l'autre en pointillé.
    if (sexe && !(sexe === '1' ? garcons : filles) && (sexe === '1' ? filles : garcons)) {
      patch.autres = [...etat.autres, prenom];
    }
    modifier(patch);
  }
  function retirer(prenom: string) {
    masques.delete(prenom);
    modifier({
      prenoms: etat.prenoms.filter((p) => p !== prenom),
      autres: etat.autres.filter((p) => p !== prenom)
    });
  }
  function basculerAutre(prenom: string) {
    modifier({
      autres: etat.autres.includes(prenom)
        ? etat.autres.filter((p) => p !== prenom)
        : [...etat.autres, prenom]
    });
  }
  function basculerMasque(prenom: string) {
    if (masques.has(prenom)) masques.delete(prenom);
    else masques.add(prenom);
  }

  let tableau = $state(false);
  let copie = $state<'' | 'ok' | 'ko'>('');
  async function copier() {
    copie = (await copierLien()) ? 'ok' : 'ko';
    setTimeout(() => (copie = ''), 2000);
  }

  const SEXES = [
    { valeur: '1' as Sexe, nom: 'Garçons' },
    { valeur: '2' as Sexe, nom: 'Filles' }
  ];
  // Exemples selon le sexe choisi (recette du 05/09/2026) : un classique, un
  // prénom d'aujourd'hui, un revenant et une vague.
  const EXEMPLES: Record<Sexe, string[]> = {
    '1': ['JEAN', 'GABRIEL', 'LOUIS', 'KÉVIN'],
    '2': ['MARIE', 'EMMA', 'LOUISE', 'CHLOÉ']
  };
  const exemples = $derived(etat.sexe ? EXEMPLES[etat.sexe] : []);
  const titre = $derived(
    etat.prenoms.length
      ? `${etat.prenoms.map(capitaliser).join(', ')} — Prénoms`
      : 'Prénoms — 125 ans de prénoms en France, d’après l’Insee'
  );
</script>

<svelte:head>
  <title>{titre}</title>
</svelte:head>

<section class="vue">
  <div class="colonne-graphe">
    <div class="entete-vue">
      <Segment
        nom="Sexe"
        options={SEXES}
        valeur={etat.sexe}
        onchange={(s) => modifier({ sexe: s })}
      />
      <span class="zone">{nomZone}</span>
      {#if zoome}
        <button
          type="button"
          class="periode"
          onclick={() => (fenetre = [ANNEE_MIN, ANNEE_MAX])}
          title="Revenir à toute la période"
        >
          {Math.round(fenetre[0])}–{Math.round(fenetre[1])} <span aria-hidden="true">×</span>
          <span class="visually-hidden">, revenir à toute la période</span>
        </button>
      {/if}
    </div>

    <div class="graphe carte">
      <!-- Invites au centre du graphe, une flèche courbe vers ce qu'il faut toucher
           (recette de Max du 07/09/2026) : le sélecteur de sexe, en haut à gauche ;
           le champ prénom, sous le graphe sur téléphone, à droite au-delà de 760 px. -->
      {#if !etat.sexe}
        <p class="invite">
          <svg class="fleche vers-sexe" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M19 19C15 19 8 15 6 7M6 7l-1.5 5.5M6 7l5.5 1" />
          </svg>
          Garçons ou filles ? Choisissez pour tracer.
        </p>
      {:else if !etat.prenoms.length}
        <p class="invite">
          <span>
            Ajoutez un prénom, par exemple
            {#each exemples as p, i (p)}
              <button type="button" class="exemple" onclick={() => modifier({ prenoms: [p] })}
                >{capitaliser(p)}</button
              >{i < exemples.length - 1 ? ', ' : '.'}
            {/each}
          </span>
          <svg class="fleche vers-champ" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M12 4v15M12 19l-5-5M12 19l5-5" />
          </svg>
        </p>
      {/if}
      <Courbes
        traces={affichees}
        mesure={etat.mesure}
        echelle={etat.echelle}
        zone={etat.dpt}
        {seuilFaible}
        {totaux}
        estompe={enCours > 0}
        bind:survol
        bind:fenetre
      />
      <p class="legende-axe">
        {#if etat.mesure === 'popularite'}
          Popularité : 1 = le prénom moyen {etat.dpt === null
            ? 'de l’année'
            : 'du département'}{regroupe ? ', orthographes regroupées' : ''}.
        {:else}
          Naissances par an dans le fichier{etat.dpt === null ? '' : ', dans le département'}.
        {/if}
        {#if etat.echelle === 'log'}Échelle logarithmique.{/if}
        Sur la ligne « absent » : moins de 3 naissances.
        <span class="tactile">Pincez à deux doigts pour zoomer sur les dernières années.</span>
        <span class="souris"
          >Sélectionnez des années à la souris, ou ctrl + molette, pour zoomer.</span
        >
      </p>
    </div>

    <Legende
      {traces}
      mesure={etat.mesure}
      masques={new Set(masques)}
      {avecAutre}
      autres={etat.autres}
      onmasquer={basculerMasque}
      onretirer={retirer}
      onautre={basculerAutre}
      {orthographes}
      ouvert={panneau}
      onorthographes={(p) => (panneau = panneau === p ? null : p)}
    />

    {#if panneau && donneesPanneau && etat.sexe}
      <PanneauGraphies
        prenom={panneau}
        sexe={etat.sexe}
        donnees={donneesPanneau}
        traces={etat.prenoms}
        onajouter={ajouterOrthographe}
        onfermer={() => (panneau = null)}
      />
    {/if}

    {#if national && etat.sexe && etat.prenoms.length}
      <p class="cartes">
        <span>Carte d’identité :</span>
        {#each etat.prenoms as p, i (p)}{#if i}<span class="sep">·</span>{/if}<button
            type="button"
            aria-expanded={carteOuverte === p}
            onclick={() => basculerCarte(p)}>{capitaliser(p)}</button
          >{/each}
      </p>
    {/if}

    {#if carteOuverte && etat.sexe}
      <PanneauCarte
        prenom={carteOuverte}
        sexe={etat.sexe}
        carte={donneesCarte}
        orthographes={familleDe(carteOuverte, etat.sexe)?.graphies.length ?? 1}
        departements={meta?.departements ?? {}}
        onfermer={() => modifier({ carte: null })}
      />
    {/if}

    {#if sujet}
      <Phrase
        prenom={sujet.prenom}
        sexe={sujet.sexe}
        annee={sujet.annee}
        point={sujet.point}
        zone={etat.dpt}
        {regroupe}
      />
    {/if}
    {#if erreur}
      <p class="erreur">Les données n’ont pas pu être chargées : {erreur}</p>
    {/if}
  </div>

  <div class="colonne-reglages">
    <ChampPrenom
      sexe={etat.sexe}
      exclus={etat.prenoms}
      plein={etat.prenoms.length >= MAX_PRENOMS}
      onchoisir={ajouter}
    />

    <div class="reglages">
      <div class="ligne">
        <span>Mesure</span>
        <Segment
          nom="Mesure"
          options={[
            { valeur: 'popularite', nom: 'Popularité' },
            { valeur: 'naissances', nom: 'Naissances' }
          ]}
          valeur={etat.mesure}
          onchange={(m) => modifier({ mesure: m })}
        />
      </div>
      <div class="ligne">
        <span>Échelle</span>
        <Segment
          nom="Échelle"
          options={[
            { valeur: 'log', nom: 'Log' },
            { valeur: 'lin', nom: 'Linéaire' }
          ]}
          valeur={etat.echelle}
          onchange={(e) => modifier({ echelle: e })}
        />
      </div>
      {#if national}
        <div class="ligne">
          <span>Orthographes</span>
          <Segment
            nom="Orthographes"
            options={[
              { valeur: 'separees', nom: 'Séparées' },
              { valeur: 'regroupees', nom: 'Regroupées' }
            ]}
            valeur={etat.regroupe ? 'regroupees' : 'separees'}
            onchange={(v) => modifier({ regroupe: v === 'regroupees' })}
          />
        </div>
      {/if}
      <div class="ligne">
        <label for="zone">Zone</label>
        <SelecteurZone zone={etat.dpt} onchange={(d) => modifier({ dpt: d })} />
      </div>
    </div>

    <div class="actions">
      <button type="button" class="lien" onclick={copier}>
        {copie === 'ok' ? 'Lien copié' : copie === 'ko' ? 'Copie impossible' : 'Copier le lien'}
      </button>
      {#if traces.length}
        <button
          type="button"
          class="lien"
          aria-expanded={tableau}
          onclick={() => (tableau = !tableau)}
        >
          {tableau ? 'Masquer le tableau' : 'Voir en tableau'}
        </button>
      {/if}
    </div>
  </div>

  {#if tableau && traces.length}
    <div class="tableau-series carte">
      <table class="tableau">
        <thead>
          <tr>
            <th>Année</th>
            {#each traces as t (t.cle)}
              <th
                >{capitaliser(t.prenom)}{t.autre
                  ? ` (${t.sexe === '1' ? 'garçons' : 'filles'})`
                  : ''}</th
              >
            {/each}
          </tr>
        </thead>
        <tbody>
          {#each ANNEES as annee, i (annee)}
            <tr>
              <td>{annee}</td>
              {#each traces as t (t.cle)}
                {@const p = t.serie[i]}
                <td
                  >{p
                    ? etat.mesure === 'popularite'
                      ? popularite(p[2])
                      : entier(p[0])
                    : 'absent'}</td
                >
              {/each}
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
</section>

<style>
  .cartes {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 2px 6px;
    font-size: 13px;
    color: var(--ink-3);
    margin: 0;
  }
  .cartes button {
    border: 0;
    background: none;
    padding: 2px 0;
    font-size: 13px;
    color: var(--ink-2);
    text-decoration: underline;
    text-underline-offset: 2px;
  }
  .cartes button[aria-expanded='true'] {
    color: var(--ink);
    font-weight: 600;
  }
  .vue {
    display: grid;
    gap: 16px;
  }
  .colonne-graphe,
  .colonne-reglages {
    display: grid;
    gap: 14px;
    align-content: start;
  }
  .entete-vue {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    font-size: 13.5px;
    color: var(--ink-2);
  }
  .periode {
    margin-left: auto;
    border: 1px solid var(--hair);
    border-radius: 999px;
    background: var(--surface);
    color: var(--ink);
    font-size: 13px;
    padding: 4px 10px;
  }
  .graphe {
    padding: 12px 10px 8px;
    position: relative;
  }
  .invite {
    position: absolute;
    /* La zone tracée : le bas laisse la légende de l'axe (≈ 60 px). */
    inset: 12px 10px 60px 10px;
    z-index: 2;
    display: grid;
    place-content: center;
    justify-items: center;
    gap: 6px;
    text-align: center;
    padding: 12px;
    font-size: 15px;
    color: var(--ink-2);
  }
  .fleche {
    width: 34px;
    height: 34px;
    fill: none;
    stroke: var(--ink-2);
    stroke-width: 2;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
  @media (min-width: 760px) {
    /* Le champ est en haut à droite : la flèche du bas se retourne vers lui. */
    .fleche.vers-champ {
      transform: rotate(-135deg);
    }
  }
  .exemple {
    border: 0;
    background: none;
    padding: 0;
    color: var(--ink);
    font-weight: 500;
    text-decoration: underline;
    text-underline-offset: 2px;
  }
  .legende-axe {
    font-size: 11.5px;
    color: var(--ink-3);
    padding: 6px 4px 0;
  }
  .tactile {
    display: none;
  }
  @media (pointer: coarse) {
    .tactile {
      display: inline;
    }
    .souris {
      display: none;
    }
  }
  .reglages {
    display: grid;
    gap: 10px;
    border-top: 1px solid var(--hair);
    padding-top: 12px;
  }
  .ligne {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    font-size: 13.5px;
    color: var(--ink-2);
  }
  .ligne :global(select) {
    width: auto;
    max-width: 65%;
    padding: 6px 10px;
    font-size: 13.5px;
  }
  .actions {
    display: flex;
    gap: 14px;
    flex-wrap: wrap;
  }
  .lien {
    border: 0;
    background: none;
    padding: 0;
    color: var(--ink-2);
    font-size: 13.5px;
    text-decoration: underline;
    text-underline-offset: 2px;
  }
  .erreur {
    color: var(--s8);
    font-size: 13.5px;
  }
  .tableau-series {
    padding: 8px 12px;
    overflow-x: auto;
    max-height: 60vh;
    overflow-y: auto;
  }
  .tableau-series th {
    position: sticky;
    top: 0;
    background: var(--surface);
  }
  @media (min-width: 760px) {
    .vue {
      grid-template-columns: minmax(0, 1fr) 300px;
      gap: 24px;
      align-items: start;
    }
    .tableau-series {
      grid-column: 1 / -1;
    }
    .reglages {
      border-top: 0;
      padding-top: 0;
    }
  }
</style>

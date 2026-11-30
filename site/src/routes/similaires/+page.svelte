<script lang="ts">
  // Vue « Similaires » (cycle Jumeaux, docs/JUMEAUX.md §4, maquette du
  // 06/09/2026 ; mot d'écran choisi par Max le 07/09/2026, « jumeaux » reste
  // le nom de code) : un prénom, un sexe, deux listes de huit voisins
  // nationaux avec un graphe compact chacune. Vue nationale : pas de zone ; « Courbes › »
  // ramène aux courbes telles qu'on les a laissées, département compris.
  import { untrack } from 'svelte';
  import { SvelteMap } from 'svelte/reactivity';
  import { capitaliser } from '$lib/casse';
  import { loadJumeaux, loadPrenom, loadPrenoms, resoudrePrenom } from '$lib/data';
  import { assurerMeta } from '$lib/data/meta.svelte';
  import { ANNEE_MAX } from '$lib/data/millesime';
  import type { EntreeIndex, JumeauxPrenom, SeriesPrenom, Sexe } from '$lib/data/types';
  import { naissances } from '$lib/format';
  import { aTracer, LISTES, sexeDominant, type Liste } from '$lib/jumeaux';
  import { souvenir } from '$lib/memoire.svelte';
  import { copierLien, naviguer, parametresCourants } from '$lib/navigation';
  import { ecrireJumeaux, lienIdees, lireCourbes, lireJumeaux, type EtatJumeaux } from '$lib/url';
  import ChampPrenom from '$lib/components/ChampPrenom.svelte';
  import ListeVoisins from '$lib/components/ListeVoisins.svelte';
  import Segment from '$lib/components/Segment.svelte';

  assurerMeta();
  const etat = $derived(lireJumeaux(parametresCourants()));
  function modifier(patch: Partial<EtatJumeaux>) {
    naviguer(ecrireJumeaux({ ...etat, ...patch }));
  }

  // --- données : les listes du prénom, puis les séries nationales à dessiner
  const series = new SvelteMap<string, SeriesPrenom>();
  let jumeaux = $state.raw<JumeauxPrenom | undefined>();
  let enCours = $state(0);
  let erreur = $state('');
  let jeton = 0;
  $effect(() => {
    const prenom = etat.prenom;
    const mon = ++jeton;
    if (!prenom) {
      jumeaux = undefined;
      return;
    }
    untrack(() => enCours++);
    Promise.all([loadJumeaux(prenom), loadPrenom(prenom, null)])
      .then(async ([j, s]) => {
        if (mon !== jeton) return;
        if (!Object.keys(s).length) {
          // Graphie fusionnée d'un lien ancien (JEROME → JÉRÔME, cycle Graphies)
          const libelle = await resoudrePrenom(prenom);
          if (libelle !== prenom && mon === jeton) return modifier({ prenom: libelle });
        }
        jumeaux = j;
        series.set(prenom, s);
      })
      .catch((e: Error) => (erreur = e.message))
      .finally(() => enCours--);
  });

  /** Sexe montré : celui de l'URL, sinon celui où le prénom est le plus donné. */
  const sexe = $derived<Sexe | null>(
    etat.sexe ?? (etat.prenom ? sexeDominant(series.get(etat.prenom)) : null)
  );
  const listes = $derived(sexe ? jumeaux?.[sexe] : undefined);
  const aDessiner = $derived(
    listes ? LISTES.flatMap((l) => aTracer(listes[l]).map((t) => t.prenom)) : []
  );
  $effect(() => {
    const manquants = [...new Set(aDessiner)].filter((p) => !series.has(p));
    if (!manquants.length) return;
    untrack(() => enCours++);
    loadPrenoms(manquants, null)
      .then((res) => res.forEach((s, i) => series.set(manquants[i], s)))
      .catch((e: Error) => (erreur = e.message))
      .finally(() => enCours--);
  });

  /** Dernier point du prénom dans le sexe montré, pour l'en-tête. */
  const dernier = $derived.by(() => {
    if (!etat.prenom || !sexe) return null;
    const s = series.get(etat.prenom)?.[sexe];
    return s ? s[s.length - 1] : null;
  });
  const charge = $derived(etat.prenom !== null && jumeaux !== undefined && enCours === 0);

  // --- actions
  function choisir([prenom, garcons, filles]: EntreeIndex) {
    // Le champ remplace le prénom ; le sexe suit le prénom (celui où il est le plus donné).
    modifier({ prenom, sexe: garcons >= filles ? '1' : '2' });
  }
  let copie = $state('');
  async function copier() {
    copie = (await copierLien()) ? 'Lien copié' : 'Copie impossible';
    setTimeout(() => (copie = ''), 2000);
  }

  // Sur téléphone, un bloc à la fois (décision de Max, 06/09/2026) ; état local, hors URL.
  let visible = $state<Liste>('courbe');

  const SEXES = [
    { valeur: '1' as Sexe, nom: 'Garçons' },
    { valeur: '2' as Sexe, nom: 'Filles' }
  ];
  const EXEMPLES: Record<Sexe, string[]> = {
    '1': ['JEAN', 'GABRIEL', 'LOUIS', 'KÉVIN'],
    '2': ['MARIE', 'EMMA', 'LOUISE', 'CHLOÉ']
  };
  const souvenirCourbes = $derived(souvenir('/'));
  const courbes = $derived(lireCourbes(souvenirCourbes));
  const puces = $derived.by(() => {
    if (courbes.prenoms.length) return { titre: 'Dans vos courbes', prenoms: courbes.prenoms };
    const s = etat.sexe ?? courbes.sexe;
    return {
      titre: 'Par exemple',
      prenoms: s ? EXEMPLES[s] : ['JEAN', 'LOUISE', 'GABRIEL', 'MARIE']
    };
  });
  const titre = $derived(
    etat.prenom
      ? `Prénoms similaires à ${capitaliser(etat.prenom)} — Prénoms`
      : 'Prénoms similaires — Prénoms'
  );
</script>

<svelte:head>
  <title>{titre}</title>
</svelte:head>

<section class="vue">
  <div class="colonne-entree">
    <div class="entete-vue">
      <Segment nom="Sexe" options={SEXES} valeur={sexe} onchange={(s) => modifier({ sexe: s })} />
      <span>France entière</span>
    </div>

    {#if etat.prenom}
      <div class="courant">
        <h1>{capitaliser(etat.prenom)}</h1>
        {#if dernier}
          <span class="detail">{naissances(dernier[0])} en {ANNEE_MAX}</span>
        {:else if charge && sexe}
          <span class="detail">absent en {ANNEE_MAX}</span>
        {/if}
      </div>
    {/if}

    <ChampPrenom
      sexe={etat.sexe}
      exclus={etat.prenom ? [etat.prenom] : []}
      plein={false}
      invite={etat.prenom ? 'Chercher un autre prénom…' : 'Un prénom…'}
      onchoisir={choisir}
    />

    {#if !etat.prenom}
      <div class="invite carte">
        <h1>Similaires à quel prénom ?</h1>
        <div class="puces">
          <span class="petit">{puces.titre}</span>
          <div>
            {#each puces.prenoms as p (p)}
              <button type="button" class="puce" onclick={() => modifier({ prenom: p, sexe: null })}
                >{capitaliser(p)}</button
              >
            {/each}
          </div>
        </div>
      </div>
    {/if}
  </div>

  {#if etat.prenom && sexe}
    <div class="colonne-listes" class:estompe={enCours > 0}>
      {#if listes}
        <div class="bascule">
          <Segment
            nom="Liste"
            options={[
              { valeur: 'courbe' as Liste, nom: 'Même courbe' },
              { valeur: 'rythme' as Liste, nom: 'Même rythme' }
            ]}
            valeur={visible}
            onchange={(l) => (visible = l)}
          />
        </div>
        <div class="blocs">
          {#each LISTES as l (l)}
            <div class="volet" class:cache={visible !== l}>
              <ListeVoisins
                liste={l}
                prenom={etat.prenom}
                {sexe}
                voisins={listes[l]}
                {series}
                {souvenirCourbes}
                dptCourbes={courbes.dpt}
              />
            </div>
          {/each}
        </div>
      {:else if charge}
        <p class="vide carte">
          Pas de prénoms similaires à {capitaliser(etat.prenom)} côté
          {sexe === '1' ? 'garçons' : 'filles'} : le prénom n’y est jamais diffusé dans le fichier.
        </p>
      {/if}
    </div>
  {:else if etat.prenom && charge}
    <p class="vide carte">
      Aucun prénom « {capitaliser(etat.prenom)} » dans le fichier des prénoms, France entière.
    </p>
  {/if}

  <div class="pied">
    <p class="note">
      Deux listes de huit prénoms du même sexe, calculées sur la France entière : ceux qui ont suivi
      la même courbe (donnés à peu près autant, chaque année) et ceux qui ont suivi le même rythme
      (qui montent et descendent en même temps).
      <a href="/methode#similaires">Comment sont-ils choisis ?</a>
    </p>
    <div class="actions">
      {#if etat.prenom && sexe}
        <a class="lien" href={lienIdees(etat.prenom, sexe, souvenir('/idees'))}
          >D’autres idées comme {capitaliser(etat.prenom)} ›</a
        >
      {/if}
      <button type="button" class="lien" onclick={copier}>{copie || 'Copier le lien'}</button>
    </div>
    {#if erreur}
      <p class="erreur">Les données n’ont pas pu être chargées : {erreur}</p>
    {/if}
  </div>
</section>

<style>
  .vue {
    display: grid;
    gap: 16px;
  }
  .colonne-entree,
  .colonne-listes,
  .pied {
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
  .courant {
    display: flex;
    align-items: baseline;
    gap: 10px;
    flex-wrap: wrap;
  }
  .courant h1 {
    font-size: 30px;
    font-variation-settings: 'opsz' 40;
    letter-spacing: -0.015em;
    line-height: 1.1;
  }
  .detail {
    font-size: 13px;
    color: var(--ink-2);
  }
  .invite {
    padding: 18px 16px;
    display: grid;
    gap: 12px;
  }
  .invite h1 {
    font-size: 19px;
    font-variation-settings: 'opsz' 24;
  }
  .puces {
    display: grid;
    gap: 6px;
  }
  .puces div {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .puce {
    border: 1px solid var(--hair);
    background: var(--ground);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 14px;
    font-weight: 500;
    color: var(--ink);
  }
  .note {
    font-size: 13px;
    color: var(--ink-2);
    line-height: 1.45;
    border-left: 3px solid var(--mute);
    padding: 4px 12px;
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
  .colonne-listes {
    transition: opacity 0.2s;
  }
  .colonne-listes.estompe {
    opacity: 0.6;
  }
  .blocs {
    display: grid;
    gap: 16px;
  }
  .vide {
    padding: 20px 16px;
    color: var(--ink-2);
  }
  @media (max-width: 759px) {
    .volet.cache {
      display: none;
    }
  }
  @media (min-width: 760px) {
    .vue {
      grid-template-columns: 300px minmax(0, 1fr);
      gap: 24px;
      align-items: start;
    }
    /* Colonne de gauche : entrée puis pied ; les listes prennent la droite sur les deux rangées. */
    .colonne-entree {
      grid-column: 1;
    }
    .colonne-listes,
    .vide {
      grid-column: 2;
      grid-row: 1 / span 2;
    }
    .pied {
      grid-column: 1;
    }
    .bascule {
      display: none;
    }
    .blocs {
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }
  }
</style>

<script lang="ts">
  // Tendances entre deux années (docs/SPEC.md §4.5) : deux fichiers « année »
  // joints dans le navigateur, planchers aux deux années, ratio de popularités.
  import { untrack } from 'svelte';
  import { capitaliser } from '$lib/casse';
  import { loadAnnee } from '$lib/data';
  import { assurerMeta, metaStore } from '$lib/data/meta.svelte';
  import { NOM_SEXE, type FichierAnnee } from '$lib/data/types';
  import { entier, popularite, variation } from '$lib/format';
  import { souvenir } from '$lib/memoire.svelte';
  import { copierLien, naviguer, parametresCourants } from '$lib/navigation';
  import { calculerTendances, MIN_CLASSABLES } from '$lib/tendances';
  import {
    ecrireTendances,
    lienCourbe,
    lireTendances,
    type EtatTendances,
    type Sens
  } from '$lib/url';
  import EnTetePopularite from '$lib/components/EnTetePopularite.svelte';
  import LigneOrthographes from '$lib/components/LigneOrthographes.svelte';
  import Segment from '$lib/components/Segment.svelte';
  import SelecteurAnnee from '$lib/components/SelecteurAnnee.svelte';
  import Selecteurs from '$lib/components/Selecteurs.svelte';

  assurerMeta();
  const etat = $derived(lireTendances(parametresCourants()));
  const meta = $derived(metaStore.meta);
  const listes = $derived(
    etat.dpt === null ? (meta?.listes.nat ?? [20, 50, 200]) : (meta?.listes.dpt ?? [10, 20, 100])
  );
  const n = $derived(etat.n !== null && listes.includes(etat.n) ? etat.n : listes[0]);
  const regroupe = $derived(etat.regroupe && etat.dpt === null);
  const planchers = $derived.by((): [number, number] => {
    const t = meta?.planchers.tendances;
    return etat.dpt === null ? (t?.nat ?? [20, 50]) : (t?.dpt ?? [10, 20]);
  });
  const nomZone = $derived(
    etat.dpt === null ? 'France entière' : (meta?.departements[etat.dpt] ?? etat.dpt)
  );

  function modifier(patch: Partial<EtatTendances>) {
    naviguer(ecrireTendances({ ...etat, ...patch }));
  }

  let fichiers = $state.raw<[FichierAnnee | undefined, FichierAnnee | undefined] | null>(null);
  let enCours = $state(0);
  let erreur = $state('');
  let jeton = 0;
  $effect(() => {
    const { a1, a2, dpt } = etat;
    const groupe = regroupe;
    const mon = ++jeton;
    untrack(() => enCours++);
    Promise.all([loadAnnee(a1, dpt, groupe), loadAnnee(a2, dpt, groupe)])
      .then((f) => {
        if (mon === jeton) fichiers = f;
      })
      .catch((e: Error) => (erreur = e.message))
      .finally(() => enCours--);
  });

  /** Prénom dont le panneau des orthographes est déplié ; état local, hors URL. */
  let ouvert = $state<string | null>(null);
  const resultat = $derived.by(() => {
    const sexe = etat.sexe;
    if (!sexe || !fichiers || !fichiers[0] || !fichiers[1]) return null;
    return calculerTendances(fichiers[0][sexe], fichiers[1][sexe], planchers, etat.sens, n);
  });
  const manque = $derived(fichiers !== null && enCours === 0 && (!fichiers[0] || !fichiers[1]));

  const SENS = [
    { valeur: 'hausses' as Sens, nom: 'Hausses' },
    { valeur: 'baisses' as Sens, nom: 'Baisses' }
  ];

  let copie = $state('');
  async function copier() {
    copie = (await copierLien()) ? 'Lien copié' : 'Copie impossible';
    setTimeout(() => (copie = ''), 2000);
  }
</script>

<svelte:head>
  <title>Tendances {etat.a1} → {etat.a2} — Prénoms</title>
</svelte:head>

<section class="vue">
  <div class="entete-vue">
    <h1>{etat.sens === 'hausses' ? 'Hausses' : 'Baisses'} de {etat.a1} à {etat.a2}</h1>
    <p class="sourdine">
      {etat.sexe ? NOM_SEXE[etat.sexe] : 'Garçons ou filles'} · {nomZone}{regroupe
        ? ' · toutes orthographes confondues'
        : ''}
    </p>
  </div>

  <div class="reglages">
    <span class="annees">
      <SelecteurAnnee nom="Année de début" annee={etat.a1} onchange={(a) => modifier({ a1: a })} />
      <span aria-hidden="true">→</span>
      <SelecteurAnnee nom="Année de fin" annee={etat.a2} onchange={(a) => modifier({ a2: a })} />
    </span>
    <Segment nom="Sens" options={SENS} valeur={etat.sens} onchange={(s) => modifier({ sens: s })} />
    <Selecteurs
      sexe={etat.sexe}
      zone={etat.dpt}
      {listes}
      {n}
      onsexe={(s) => modifier({ sexe: s })}
      onzone={(d) => modifier({ dpt: d, n: null })}
      onn={(v) => modifier({ n: v === listes[0] ? null : v })}
      {regroupe}
      onregroupe={(g) => modifier({ regroupe: g })}
    />
  </div>

  <div class="carte contenu" class:estompe={enCours > 0}>
    {#if !etat.sexe}
      <p class="invite">Garçons ou filles ? Choisissez pour afficher les tendances.</p>
    {:else if etat.a1 === etat.a2}
      <p class="invite">Choisissez deux années différentes.</p>
    {:else if manque}
      <p class="invite">
        Pas de données pour {nomZone} entre {etat.a1} et {etat.a2}{etat.dpt === '976'
          ? ' (Mayotte à partir de 2012)'
          : ''}.
      </p>
    {:else if resultat}
      {#if resultat.classables < MIN_CLASSABLES}
        <p class="invite">
          Pas assez de prénoms au-dessus du plancher dans ce département entre ces deux années.
        </p>
      {:else}
        <table class="tableau">
          <thead>
            <tr>
              <th class="texte">Prénom</th>
              <th>Naissances<br /><span class="sous">{etat.a1} → {etat.a2}</span></th>
              <th
                ><EnTetePopularite zone={etat.dpt} /><br /><span class="sous"
                  >{etat.a1} → {etat.a2}</span
                ></th
              >
              <th>Variation</th>
            </tr>
          </thead>
          <tbody>
            {#each resultat.lignes as l (l.prenom)}
              <tr>
                <td class="texte"
                  ><a href={lienCourbe(l.prenom, etat.sexe, etat.dpt, souvenir('/'), regroupe)}
                    >{capitaliser(l.prenom)}</a
                  >{#if l.orthographes}<button
                      type="button"
                      class="nb"
                      aria-expanded={ouvert === l.prenom}
                      onclick={() => (ouvert = ouvert === l.prenom ? null : l.prenom)}
                      >{l.orthographes} orthographes</button
                    >{/if}</td
                >
                <td>{entier(l.valeur1)} → {entier(l.valeur2)}</td>
                <td>{popularite(l.indice1)} → {popularite(l.indice2)}</td>
                <td class="variation">{variation(l.variation)}</td>
              </tr>
              {#if ouvert === l.prenom && l.orthographes && etat.sexe}
                <LigneOrthographes
                  prenom={l.prenom}
                  sexe={etat.sexe}
                  {regroupe}
                  colonnes={4}
                  onfermer={() => (ouvert = null)}
                />
              {/if}
            {/each}
          </tbody>
        </table>
      {/if}
      {#if resultat.horsClassement.length}
        {@const k = resultat.horsClassement.length}
        {@const exemples = resultat.horsClassement.slice(0, 5).map((h) => capitaliser(h.prenom))}
        <p class="petit hors">
          {#if etat.sens === 'hausses'}
            {entier(k)} prénom{k > 1 ? 's' : ''} présent{k > 1 ? 's' : ''} en {etat.a2}
            {k > 1 ? 'étaient' : 'était'} absent{k > 1 ? 's' : ''}
            ou sous {planchers[0]} naissances en {etat.a1}, dont {exemples.join(', ')}.
          {:else}
            {entier(k)} prénom{k > 1 ? 's' : ''} présent{k > 1 ? 's' : ''} en {etat.a1}
            {k > 1 ? 'sont' : 'est'} absent{k > 1 ? 's' : ''}
            ou sous {planchers[0]} naissances en {etat.a2}, dont {exemples.join(', ')}.
          {/if}
        </p>
      {/if}
    {/if}
    {#if erreur}
      <p class="erreur">Les données n’ont pas pu être chargées : {erreur}</p>
    {/if}
  </div>

  <p class="petit">
    Variation = popularité de {etat.a2} ÷ popularité de {etat.a1}. Ne sont classés que les prénoms
    d’au moins {etat.sens === 'hausses' ? planchers[0] : planchers[1]} naissances en {etat.a1} et
    {etat.sens === 'hausses' ? planchers[1] : planchers[0]} en {etat.a2}.
    {#if regroupe}
      Orthographes regroupées : chaque ligne réunit les orthographes d’un même prénom, sa popularité
      se lit contre le prénom moyen compté en regroupements.
      <a href="/methode#orthographes">Comment sont-elles regroupées ?</a>
    {/if}
    Un prénom ouvre sa courbe ; « N orthographes » montre la part de chacune.
    <button type="button" class="lien" onclick={copier}>{copie || 'Copier le lien'}</button>
  </p>
</section>

<style>
  .vue {
    display: grid;
    gap: 14px;
    max-width: 720px;
  }
  .entete-vue {
    display: grid;
    gap: 2px;
  }
  .reglages {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 10px;
    align-items: center;
  }
  .annees {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    color: var(--ink-3);
  }
  .contenu {
    padding: 4px 12px;
    transition: opacity 0.2s;
    overflow-x: auto;
  }
  .tableau td {
    white-space: nowrap;
  }
  .contenu.estompe {
    opacity: 0.6;
  }
  .invite {
    padding: 20px 4px;
    color: var(--ink-2);
  }
  .sous {
    font-weight: 400;
    color: var(--ink-3);
    font-size: 11px;
  }
  .tableau a {
    text-decoration: none;
    font-weight: 500;
  }
  .tableau a:hover {
    text-decoration: underline;
  }
  .nb {
    margin-left: 8px;
    border: 0;
    background: none;
    padding: 0;
    color: var(--ink-3);
    font-size: 12px;
    text-decoration: underline;
    text-decoration-color: var(--grid);
    text-underline-offset: 2px;
  }
  .nb[aria-expanded='true'] {
    color: var(--ink);
  }
  /* Téléphone : sous le nom, pour ne pas pousser la popularité hors de l'écran. */
  @media (max-width: 600px) {
    .nb {
      display: block;
      margin-left: 0;
    }
  }
  .variation {
    font-weight: 600;
    white-space: nowrap;
  }
  .hors {
    padding: 10px 0 8px;
  }
  .lien {
    border: 0;
    background: none;
    padding: 0;
    color: var(--ink-2);
    font-size: inherit;
    text-decoration: underline;
    text-underline-offset: 2px;
  }
  .erreur {
    color: var(--s8);
    padding: 12px 0;
  }
</style>

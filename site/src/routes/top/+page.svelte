<script lang="ts">
  // Top d'une année (docs/SPEC.md §4.5) : le fichier « année » de la zone, trié par rang Insee.
  import { untrack } from 'svelte';
  import { capitaliser } from '$lib/casse';
  import { loadAnnee } from '$lib/data';
  import { assurerMeta, metaStore } from '$lib/data/meta.svelte';
  import { NOM_SEXE, type FichierAnnee } from '$lib/data/types';
  import { entier, popularite } from '$lib/format';
  import { souvenir } from '$lib/memoire.svelte';
  import { copierLien, naviguer, parametresCourants } from '$lib/navigation';
  import { ecrireTop, lienCourbe, lireTop, type EtatTop } from '$lib/url';
  import EnTetePopularite from '$lib/components/EnTetePopularite.svelte';
  import LigneOrthographes from '$lib/components/LigneOrthographes.svelte';
  import SelecteurAnnee from '$lib/components/SelecteurAnnee.svelte';
  import Selecteurs from '$lib/components/Selecteurs.svelte';

  assurerMeta();
  const etat = $derived(lireTop(parametresCourants()));
  const meta = $derived(metaStore.meta);
  const listes = $derived(
    etat.dpt === null ? (meta?.listes.nat ?? [20, 50, 200]) : (meta?.listes.dpt ?? [10, 20, 100])
  );
  const n = $derived(etat.n !== null && listes.includes(etat.n) ? etat.n : listes[0]);
  const regroupe = $derived(etat.regroupe && etat.dpt === null);
  const nomZone = $derived(
    etat.dpt === null ? 'France entière' : (meta?.departements[etat.dpt] ?? etat.dpt)
  );

  function modifier(patch: Partial<EtatTop>) {
    naviguer(ecrireTop({ ...etat, ...patch }));
  }

  let fichier = $state.raw<FichierAnnee | undefined>();
  let enCours = $state(0);
  let erreur = $state('');
  let jeton = 0;
  $effect(() => {
    const { annee, dpt } = etat;
    const groupe = regroupe;
    const mon = ++jeton;
    untrack(() => enCours++);
    loadAnnee(annee, dpt, groupe)
      .then((f) => {
        if (mon === jeton) fichier = f;
      })
      .catch((e: Error) => (erreur = e.message))
      .finally(() => enCours--);
  });

  const lignes = $derived(etat.sexe && fichier ? fichier[etat.sexe].slice(0, n) : []);
  /** Prénom dont le panneau des orthographes est déplié ; état local, hors URL. */
  let ouvert = $state<string | null>(null);

  let copie = $state('');
  async function copier() {
    copie = (await copierLien()) ? 'Lien copié' : 'Copie impossible';
    setTimeout(() => (copie = ''), 2000);
  }
</script>

<svelte:head>
  <title>Top {n} {etat.sexe ? NOM_SEXE[etat.sexe].toLowerCase() : ''} {etat.annee} — Prénoms</title>
</svelte:head>

<section class="vue">
  <div class="entete-vue">
    <h1>Top {n} de {etat.annee}</h1>
    <p class="sourdine">
      {etat.sexe ? NOM_SEXE[etat.sexe] : 'Garçons ou filles'} · {nomZone}{regroupe
        ? ' · toutes orthographes confondues'
        : ''}
    </p>
  </div>

  <div class="reglages">
    <SelecteurAnnee nom="Année" annee={etat.annee} onchange={(a) => modifier({ annee: a })} />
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
      <p class="invite">Garçons ou filles ? Choisissez pour afficher le classement.</p>
    {:else if fichier === undefined && enCours === 0}
      <p class="invite">
        Pas de données pour {nomZone} en {etat.annee}{etat.dpt === '976'
          ? ' (Mayotte à partir de 2012)'
          : ''}.
      </p>
    {:else if lignes.length}
      <table class="tableau">
        <thead>
          <tr>
            <th>Rang</th>
            <th class="texte">Prénom</th>
            <th>Naissances</th>
            <th><EnTetePopularite zone={etat.dpt} /></th>
          </tr>
        </thead>
        <tbody>
          {#each lignes as [prenom, valeur, rang, indice, orthographes] (prenom)}
            <tr>
              <td>{entier(rang)}</td>
              <td class="texte"
                ><a href={lienCourbe(prenom, etat.sexe, etat.dpt, souvenir('/'), regroupe)}
                  >{capitaliser(prenom)}</a
                >{#if orthographes}<button
                    type="button"
                    class="nb"
                    aria-expanded={ouvert === prenom}
                    onclick={() => (ouvert = ouvert === prenom ? null : prenom)}
                    >{orthographes} orthographes</button
                  >{/if}</td
              >
              <td>{entier(valeur)}</td>
              <td>{popularite(indice)}</td>
            </tr>
            {#if ouvert === prenom && orthographes && etat.sexe}
              <LigneOrthographes
                {prenom}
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
    {#if erreur}
      <p class="erreur">Les données n’ont pas pu être chargées : {erreur}</p>
    {/if}
  </div>

  <p class="petit">
    {#if regroupe}
      Orthographes regroupées : chaque ligne réunit les orthographes d’un même prénom (le nom
      affiché est la plus donnée depuis 2012) et son rang est calculé sur ces regroupements, ce
      n’est pas celui de l’Insee.
      <a href="/methode#orthographes">Comment sont-elles regroupées ?</a>
    {:else}
      Rang Insee, calculé sur les effectifs non arrondis : deux prénoms peuvent afficher le même
      effectif avec des rangs différents.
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

<script lang="ts">
  // Vue « Idées » (cycle Aide au choix, docs/CHOIX.md §3) : des prénoms proposés à partir de
  // prénoms aimés (ressemblance « même histoire ») et de filtres de profil, sur le catalogue d'un
  // sexe (`choix/{sexe}.json`, familles d'orthographes qui se prononcent pareil, France entière).
  // Tout l'état est dans l'URL ; seuls le nombre de lignes affichées et le volet des filtres sont
  // locaux.
  import { untrack } from 'svelte';
  import { SvelteMap } from 'svelte/reactivity';
  import { capitaliser } from '$lib/casse';
  import { loadChoix, loadFamilleK3, resoudrePrenom } from '$lib/data';
  import { assurerMeta, metaStore } from '$lib/data/meta.svelte';
  import { ANNEE_MAX } from '$lib/data/millesime';
  import type { EntreeIndex, Sexe } from '$lib/data/types';
  import { entier, variation } from '$lib/format';
  import {
    centrer,
    classeTendance,
    DECENNIES,
    departementsTypiques,
    enumerer,
    filtresActifs,
    idees,
    lireCatalogue,
    LONGUEURS,
    PROFILS,
    rapportTendance,
    TENDANCES,
    TRANCHES,
    type Idee
  } from '$lib/idees';
  import { souvenir } from '$lib/memoire.svelte';
  import { copierLien, naviguer, parametresCourants } from '$lib/navigation';
  import {
    avecParams,
    ecrireCourbes,
    ecrireIdees,
    lienCourbe,
    lireCourbes,
    lireIdees,
    MAX_PRENOMS,
    type EtatIdees
  } from '$lib/url';
  import ChampPrenom from '$lib/components/ChampPrenom.svelte';
  import MiniCourbe from '$lib/components/MiniCourbe.svelte';
  import Segment from '$lib/components/Segment.svelte';

  assurerMeta();
  const etat = $derived(lireIdees(parametresCourants()));
  const meta = $derived(metaStore.meta);
  function modifier(patch: Partial<EtatIdees>) {
    naviguer(ecrireIdees({ ...etat, ...patch }));
  }
  /** Ajoute ou retire `code` d'une liste de codes (puces à plusieurs choix). */
  function basculer<T>(liste: T[], code: T): T[] {
    return liste.includes(code) ? liste.filter((c) => c !== code) : [...liste, code];
  }

  // --- le catalogue du sexe choisi
  let catalogue = $state.raw<Idee[]>([]);
  let charge = $state<Sexe | null>(null);
  let enCours = $state(0);
  let erreur = $state('');
  let jeton = 0;
  $effect(() => {
    const sexe = etat.sexe;
    const mon = ++jeton;
    if (!sexe) return;
    untrack(() => enCours++);
    loadChoix(sexe)
      .then((c) => {
        if (mon !== jeton) return;
        catalogue = c ? lireCatalogue(c) : [];
        charge = sexe;
      })
      .catch((e: Error) => (erreur = e.message))
      .finally(() => enCours--);
  });
  const centrees = $derived(new Map(catalogue.map((i) => [i.cle, centrer(i.fenetres)])));
  const parCle = $derived(new Map(catalogue.map((i) => [i.cle, i])));
  const typiques = $derived(departementsTypiques(catalogue));

  // --- prénoms aimés : un prénom tapé (graphie) → sa famille (clé du catalogue), par l'index
  const familles = new SvelteMap<string, string>();
  $effect(() => {
    for (const p of etat.prenoms) {
      if (untrack(() => familles.has(p))) continue;
      resoudrePrenom(p)
        .then(async (libelle) => familles.set(p, (await loadFamilleK3(libelle)) ?? libelle))
        .catch(() => familles.set(p, p));
    }
  });
  const aimes = $derived(
    etat.prenoms.map((p) => {
      const cle = familles.get(p);
      return { prenom: p, cle, idee: cle ? parCle.get(cle) : undefined };
    })
  );
  const clesAimees = $derived(aimes.filter((a) => a.idee).map((a) => a.cle as string));
  const pret = $derived(
    etat.sexe !== null && charge === etat.sexe && aimes.every((a) => a.cle !== undefined)
  );

  // --- résultats
  const resultats = $derived(pret ? idees(catalogue, centrees, clesAimees, etat) : []);
  const PAS = 30;
  let affiches = $state(PAS);
  $effect(() => {
    void resultats;
    affiches = PAS;
  });
  const nomsAimes = $derived(
    aimes.filter((a) => a.idee).map((a) => capitaliser((a.idee as Idee).nom))
  );

  // --- actions
  function aimer(prenom: string) {
    if (etat.prenoms.includes(prenom) || etat.prenoms.length >= MAX_PRENOMS) return;
    modifier({ prenoms: [...etat.prenoms, prenom] });
  }
  function choisir([prenom]: EntreeIndex) {
    aimer(prenom);
  }
  function retirer(prenom: string) {
    modifier({ prenoms: etat.prenoms.filter((p) => p !== prenom) });
  }
  const lienCourbesAimes = $derived.by(() => {
    const garde = aimes.filter((a) => a.idee).map((a) => a.prenom);
    const base = lireCourbes(souvenir('/'));
    return avecParams(
      '/',
      ecrireCourbes({
        ...base,
        prenoms: garde,
        sexe: etat.sexe,
        dpt: null,
        autres: [],
        regroupe: true
      })
    );
  });
  let copie = $state('');
  async function copier() {
    copie = (await copierLien()) ? 'Lien copié' : 'Copie impossible';
    setTimeout(() => (copie = ''), 2000);
  }

  // --- volet « Plus de filtres » : ouvert d'office s'il y a un filtre actif
  const actifs = $derived(filtresActifs(etat));
  let plus = $state(false);
  $effect(() => {
    if (actifs > 0) untrack(() => (plus = true));
  });

  // --- textes
  const SEXES = [
    { valeur: '1' as Sexe, nom: 'Garçons' },
    { valeur: '2' as Sexe, nom: 'Filles' }
  ];
  const EXEMPLES: Record<Sexe, string[]> = {
    '1': ['JULES', 'GABRIEL', 'NOAH', 'MATHÉO'],
    '2': ['LOUISE', 'JADE', 'ALICE', 'CAMILLE']
  };
  const exemples = $derived.by(() => {
    const courbes = lireCourbes(souvenir('/'));
    if (courbes.prenoms.length && courbes.sexe === etat.sexe)
      return { titre: 'Dans vos courbes', prenoms: courbes.prenoms };
    return { titre: 'Par exemple', prenoms: etat.sexe ? EXEMPLES[etat.sexe] : [] };
  });
  const nomSexe = $derived(etat.sexe === '1' ? 'garçons' : 'filles');
  function nomDpt(code: string): string {
    return meta?.departements[code] ?? code;
  }
  const listeDpt = $derived(
    [...typiques].sort(([a], [b]) => nomDpt(a).localeCompare(nomDpt(b), 'fr'))
  );
  function tendanceTexte(t: number | null): string {
    const c = classeTendance(t);
    if (c === null || t === null) return '';
    if (c === 's') return 'stable';
    return `${c === 'h' ? '↑' : '↓'} ${variation(rapportTendance(t))}`;
  }
</script>

<svelte:head>
  <title>
    {nomsAimes.length ? `Idées comme ${enumerer(nomsAimes)}` : 'Idées de prénoms'} — Prénoms
  </title>
</svelte:head>

<section class="vue">
  <div class="colonne-reglages">
    <div class="entete-vue">
      <h1>Des idées de prénoms</h1>
      <div class="ligne">
        <Segment
          nom="Sexe"
          options={SEXES}
          valeur={etat.sexe}
          onchange={(s) => modifier({ sexe: s })}
        />
        <span class="sourdine">France entière</span>
      </div>
    </div>

    {#if etat.sexe}
      <div class="bloc">
        <h2 class="titre-bloc">Vos prénoms</h2>
        {#if etat.prenoms.length}
          <ul class="aimes">
            {#each aimes as a (a.prenom)}
              <li class="aime" class:absent={a.cle !== undefined && pret && !a.idee}>
                <span>{capitaliser(a.prenom)}</span>
                {#if a.cle !== undefined && pret && !a.idee}
                  <span class="petit">trop rare pour comparer</span>
                {/if}
                <button
                  type="button"
                  class="retirer"
                  aria-label="Retirer {capitaliser(a.prenom)}"
                  onclick={() => retirer(a.prenom)}>×</button
                >
              </li>
            {/each}
          </ul>
        {/if}
        <ChampPrenom
          sexe={etat.sexe}
          exclus={etat.prenoms}
          plein={etat.prenoms.length >= MAX_PRENOMS}
          invite={etat.prenoms.length
            ? '+ Un autre prénom que vous aimez…'
            : '+ Un prénom que vous aimez…'}
          onchoisir={choisir}
        />
        {#if !etat.prenoms.length && exemples.prenoms.length}
          <div class="exemples">
            <span class="petit">{exemples.titre}</span>
            {#each exemples.prenoms as p (p)}
              <button type="button" class="puce" onclick={() => aimer(p)}>{capitaliser(p)}</button>
            {/each}
          </div>
        {/if}
      </div>

      <div class="bloc">
        <h2 class="titre-bloc">Naissances en {ANNEE_MAX}</h2>
        <div class="puces" role="group" aria-label="Naissances en {ANNEE_MAX}">
          {#each TRANCHES as t (t.code)}
            <button
              type="button"
              class="puce"
              aria-pressed={etat.tranches.includes(t.code)}
              onclick={() => {
                const codes = basculer([...etat.tranches], t.code)
                  .sort()
                  .join('');
                if (codes) modifier({ tranches: codes });
              }}
              >{t.nom}<small
                >{t.max === 0
                  ? 'moins de 3'
                  : t.max === Infinity
                    ? `${entier(t.min)} et plus`
                    : `${t.min === 1 ? 5 : t.min} à ${t.max}`}</small
              ></button
            >
          {/each}
        </div>
      </div>

      <details class="bloc plus" bind:open={plus}>
        <summary
          ><span class="titre-bloc">Plus de filtres</span>{#if actifs}<span class="compte"
              >{actifs}</span
            >{/if}</summary
        >
        <div class="filtres">
          <div class="filtre">
            <h3>Tendance</h3>
            <div class="puces">
              {#each TENDANCES as t (t.code)}
                <button
                  type="button"
                  class="puce"
                  aria-pressed={etat.tendances.includes(t.code)}
                  onclick={() => modifier({ tendances: basculer(etat.tendances, t.code) })}
                  >{t.nom}</button
                >
              {/each}
            </div>
            <p class="aide">Popularité 2023-2025 contre 2018-2020, au moins une fois et demie.</p>
          </div>
          <div class="filtre">
            <h3>Profil</h3>
            <div class="puces">
              {#each PROFILS as p (p.code)}
                <button
                  type="button"
                  class="puce"
                  aria-pressed={etat.profils.includes(p.code)}
                  onclick={() => modifier({ profils: basculer(etat.profils, p.code) })}
                  >{p.nom}</button
                >
              {/each}
            </div>
            <p class="aide">
              Intemporel : donné à toutes les époques. De retour : courant avant 1950, presque
              oublié ensuite, revenu. Nouveau : apparu depuis 1990. En décollage : deux fois plus
              donné qu’il y a cinq ans, pas encore courant.
            </p>
          </div>
          <div class="filtre">
            <h3>Pas à la mode dans les années…</h3>
            <div class="puces">
              {#each DECENNIES as d (d)}
                <button
                  type="button"
                  class="puce"
                  aria-pressed={etat.eviter.includes(d)}
                  onclick={() => modifier({ eviter: basculer(etat.eviter, d) })}>{d}</button
                >
              {/each}
            </div>
            <p class="aide">Écarte le top 100 des naissances de la décennie.</p>
          </div>
          <div class="filtre">
            <h3>Sonorité</h3>
            <div class="sonorite">
              <label
                >Commence par<input
                  class="champ"
                  type="text"
                  autocomplete="off"
                  autocapitalize="off"
                  spellcheck="false"
                  maxlength="12"
                  value={etat.debut}
                  onchange={(e) => modifier({ debut: e.currentTarget.value })}
                /></label
              >
              <label
                >Finit par<input
                  class="champ"
                  type="text"
                  autocomplete="off"
                  autocapitalize="off"
                  spellcheck="false"
                  maxlength="12"
                  value={etat.fin}
                  onchange={(e) => modifier({ fin: e.currentTarget.value })}
                /></label
              >
            </div>
            <div class="puces">
              {#each LONGUEURS as l (l.code)}
                <button
                  type="button"
                  class="puce"
                  aria-pressed={etat.longueurs.includes(l.code)}
                  onclick={() => modifier({ longueurs: basculer(etat.longueurs, l.code) })}
                  >{l.nom}<small>{l.detail}</small></button
                >
              {/each}
            </div>
          </div>
          <div class="filtre">
            <h3>Typique d’un département</h3>
            <select
              class="champ"
              value={etat.dpt ?? ''}
              onchange={(e) => modifier({ dpt: e.currentTarget.value || null })}
            >
              <option value="">Peu importe</option>
              {#each listeDpt as [code, n] (code)}
                <option value={code}>{nomDpt(code)} ({n})</option>
              {/each}
            </select>
            <p class="aide">Au moins trois fois plus donné là qu’en moyenne, depuis 1990.</p>
          </div>
          {#if actifs}
            <button
              type="button"
              class="lien"
              onclick={() =>
                modifier({
                  tendances: [],
                  profils: [],
                  eviter: [],
                  debut: '',
                  fin: '',
                  longueurs: [],
                  dpt: null
                })}>Retirer ces filtres</button
            >
          {/if}
        </div>
      </details>
    {/if}
  </div>

  <div class="colonne-resultats">
    {#if !etat.sexe}
      <div class="invite carte">
        <h2>Garçons ou filles ?</h2>
        <p class="sourdine">
          Choisissez, puis donnez des prénoms que vous aimez ou des filtres : la liste propose des
          prénoms qui leur ressemblent.
        </p>
        <Segment nom="Sexe" options={SEXES} valeur={null} onchange={(s) => modifier({ sexe: s })} />
      </div>
    {:else}
      <div class="carte resultats" class:estompe={enCours > 0 || !pret}>
        {#if pret}
          <p class="phrase">
            <strong>{entier(resultats.length)}</strong>
            {resultats.length > 1 ? 'prénoms' : 'prénom'} de {nomSexe}{#if nomsAimes.length}, du
              plus au moins ressemblant à {enumerer(nomsAimes)}{:else}, des plus aux moins donnés en {ANNEE_MAX}{/if}.
          </p>
          {#if resultats.length}
            <ol class="liste">
              {#each resultats.slice(0, affiches) as r (r.idee.cle)}
                {@const i = r.idee}
                <li class="idee">
                  <MiniCourbe fenetres={i.fenetres} />
                  <div class="corps">
                    <div class="haut">
                      <a
                        class="nom"
                        href={lienCourbe(i.nom, etat.sexe, null, souvenir('/'), true, true)}
                        >{capitaliser(i.nom)}</a
                      >
                      <span class="chiffre"
                        >{i.valeur
                          ? `${entier(i.valeur)} en ${ANNEE_MAX}`
                          : 'absent en ' + ANNEE_MAX}</span
                      >
                      {#if i.tendance !== null}
                        <span
                          class="tendance"
                          class:hausse={classeTendance(i.tendance) === 'h'}
                          class:baisse={classeTendance(i.tendance) === 'b'}
                          >{tendanceTexte(i.tendance)}</span
                        >
                      {/if}
                    </div>
                    <div class="bas">
                      {#if r.proche >= 0 && clesAimees.length > 1}<span
                          >comme {capitaliser(parCle.get(clesAimees[r.proche])?.nom ?? '')}</span
                        >{/if}
                      {#if i.orthographes > 1}<span>{i.orthographes} orthographes</span>{/if}
                      {#each PROFILS.filter((p) => i.profils.includes(p.code)) as p (p.code)}<span
                          class="profil">{p.nom}</span
                        >{/each}
                      {#if i.dpt}<span>typique : {nomDpt(i.dpt)}</span>{/if}
                    </div>
                  </div>
                  <button
                    type="button"
                    class="ajouter"
                    title="Ajouter à vos prénoms"
                    aria-label="Ajouter {capitaliser(i.nom)} à vos prénoms"
                    disabled={etat.prenoms.length >= MAX_PRENOMS}
                    onclick={() => aimer(i.nom)}>+</button
                  >
                </li>
              {/each}
            </ol>
            {#if resultats.length > affiches}
              <button type="button" class="encore" onclick={() => (affiches += PAS)}
                >{Math.min(PAS, resultats.length - affiches)} de plus</button
              >
            {/if}
          {:else}
            <p class="vide">Aucun prénom ne passe tous ces filtres. Retirez-en un.</p>
          {/if}
        {:else}
          <p class="vide">Chargement…</p>
        {/if}
      </div>
    {/if}

    <div class="pied">
      <p class="note">
        Les orthographes qui se prononcent pareil comptent ensemble (Mathéo, Mattéo, Matéo).
        Naissances {ANNEE_MAX}, France entière, arrondies au multiple de 5. La ressemblance compare
        l’histoire des prénoms depuis 1901 (leur courbe, à un facteur près), pas leur son.
        <a href="/methode#idees">Comment sont-ils choisis ?</a>
      </p>
      <div class="actions">
        {#if clesAimees.length}
          <a class="lien" href={lienCourbesAimes}>Voir vos prénoms en courbes ›</a>
        {/if}
        <button type="button" class="lien" onclick={copier}>{copie || 'Copier le lien'}</button>
      </div>
      {#if erreur}
        <p class="erreur">Les données n’ont pas pu être chargées : {erreur}</p>
      {/if}
    </div>
  </div>
</section>

<style>
  .vue {
    display: grid;
    gap: 16px;
  }
  .colonne-reglages,
  .colonne-resultats,
  .pied,
  .bloc,
  .filtres,
  .filtre {
    display: grid;
    gap: 10px;
    align-content: start;
  }
  .colonne-reglages {
    gap: 18px;
  }
  .entete-vue {
    display: grid;
    gap: 8px;
  }
  .ligne {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    font-size: 13.5px;
  }
  .titre-bloc {
    font-size: 13px;
    font-weight: 600;
    color: var(--ink-2);
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }
  h3 {
    font-size: 13.5px;
    color: var(--ink);
  }
  .aimes {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .aime {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--ink);
    color: var(--surface);
    border-radius: 999px;
    padding: 4px 4px 4px 12px;
    font-weight: 500;
    font-size: 14px;
  }
  .aime.absent {
    background: var(--chip);
    color: var(--ink-2);
  }
  .aime .petit {
    color: inherit;
    opacity: 0.8;
  }
  .retirer {
    border: 0;
    background: transparent;
    color: inherit;
    font-size: 16px;
    line-height: 1;
    width: 24px;
    height: 24px;
    border-radius: 999px;
    opacity: 0.75;
  }
  .retirer:hover {
    opacity: 1;
  }
  .exemples {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .puces {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .puce {
    display: inline-flex;
    flex-direction: column;
    align-items: flex-start;
    border: 1px solid var(--hair);
    background: var(--surface);
    border-radius: 12px;
    padding: 5px 11px;
    font-size: 13.5px;
    font-weight: 500;
    color: var(--ink);
    line-height: 1.25;
  }
  .exemples .puce {
    border-radius: 999px;
    background: var(--ground);
  }
  .puce small {
    font-size: 11.5px;
    font-weight: 400;
    color: var(--ink-2);
  }
  .puce[aria-pressed='true'] {
    background: var(--ink);
    border-color: var(--ink);
    color: var(--surface);
  }
  .puce[aria-pressed='true'] small {
    color: var(--surface);
    opacity: 0.8;
  }
  .plus summary {
    cursor: pointer;
    list-style: none;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .plus summary::-webkit-details-marker {
    display: none;
  }
  .plus summary::after {
    content: '';
    width: 7px;
    height: 7px;
    border-right: 2px solid var(--ink-2);
    border-bottom: 2px solid var(--ink-2);
    transform: rotate(45deg) translateY(-2px);
    transition: transform 0.15s;
  }
  .plus[open] summary::after {
    transform: rotate(225deg) translateY(-2px);
  }
  .compte {
    background: var(--s1);
    color: #fff;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    min-width: 20px;
    height: 20px;
    display: inline-grid;
    place-items: center;
    padding: 0 6px;
  }
  .filtres {
    gap: 16px;
    padding-top: 12px;
  }
  .filtre {
    gap: 6px;
  }
  .aide {
    font-size: 12.5px;
    color: var(--ink-2);
    line-height: 1.4;
  }
  .sonorite {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  .sonorite label {
    display: grid;
    gap: 3px;
    font-size: 12.5px;
    color: var(--ink-2);
  }
  .sonorite .champ {
    padding: 7px 10px;
  }
  .invite {
    padding: 20px 16px;
    display: grid;
    gap: 12px;
    justify-items: start;
  }
  .resultats {
    padding: 12px 12px 8px;
    transition: opacity 0.2s;
  }
  .resultats.estompe {
    opacity: 0.6;
  }
  .phrase {
    font-size: 14px;
    color: var(--ink-2);
    padding: 0 4px 8px;
    border-bottom: 1px solid var(--grid);
  }
  .phrase strong {
    color: var(--ink);
    font-weight: 600;
  }
  .liste {
    list-style: none;
    margin: 0;
    padding: 0;
  }
  .idee {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 9px 4px;
    border-bottom: 1px solid var(--grid);
  }
  .corps {
    flex: 1;
    min-width: 0;
    display: grid;
    gap: 1px;
  }
  .haut {
    display: flex;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 4px 10px;
  }
  .nom {
    font-size: 16px;
    font-weight: 600;
    text-decoration: none;
  }
  .nom:hover {
    text-decoration: underline;
  }
  .chiffre {
    font-size: 13px;
    color: var(--ink-2);
  }
  .tendance {
    font-size: 12.5px;
    color: var(--ink-2);
    white-space: nowrap;
  }
  .tendance.hausse {
    color: var(--s3);
  }
  .tendance.baisse {
    color: var(--s2);
  }
  .bas {
    display: flex;
    flex-wrap: wrap;
    gap: 2px 10px;
    font-size: 12.5px;
    color: var(--ink-2);
  }
  .profil {
    color: var(--ink);
  }
  .ajouter {
    flex: none;
    width: 34px;
    height: 34px;
    border-radius: 999px;
    border: 1px solid var(--hair);
    background: var(--surface);
    color: var(--ink);
    font-size: 19px;
    line-height: 1;
  }
  .ajouter:hover:not(:disabled) {
    background: var(--ink);
    color: var(--surface);
  }
  .ajouter:disabled {
    opacity: 0.35;
    cursor: default;
  }
  .encore {
    margin: 10px auto 4px;
    display: block;
    border: 1px solid var(--hair);
    background: var(--ground);
    border-radius: 999px;
    padding: 6px 16px;
    font-size: 13.5px;
  }
  .vide {
    padding: 18px 4px;
    color: var(--ink-2);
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
    justify-self: start;
  }
  .erreur {
    color: var(--s8);
    font-size: 13.5px;
  }
  @media (min-width: 860px) {
    .vue {
      grid-template-columns: 320px minmax(0, 1fr);
      gap: 28px;
      align-items: start;
    }
  }
</style>

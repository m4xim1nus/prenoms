<script lang="ts">
  // Panneau « Carte d'identité » (cycle Carte d'identité, docs/CARTE.md §4) :
  // les traits d'une famille d'orthographes K3, France entière, lus dans
  // `carte/{sexe}.json`. Pas de classement par origine : l'étymologie du
  // Wiktionnaire est citée telle quelle, avec son lien (docs/CARTE.md §3).
  import { capitaliser } from '$lib/casse';
  import {
    etiquettes,
    lienWiktionnaire,
    phraseDemiVie,
    phraseGeneration,
    type Carte
  } from '$lib/carte';
  import { ANNEE_MIN } from '$lib/data/millesime';
  import type { Sexe } from '$lib/data/types';
  import { entier, fois } from '$lib/format';
  import { classeTendance, rapportTendance } from '$lib/idees';

  interface Props {
    prenom: string;
    sexe: Sexe;
    /** `null` : famille sous 20 naissances chaque année, `undefined` : en chargement. */
    carte: Carte | null | undefined;
    /** Nombre d'orthographes de la famille (1 si seule). */
    orthographes: number;
    departements: Record<string, string>;
    onfermer: () => void;
  }
  let { prenom, sexe, carte, orthographes, departements, onfermer }: Props = $props();

  const nom = $derived(capitaliser(prenom));
  const nes = $derived(sexe === '2' ? 'filles nées' : 'garçons nés');
  const tags = $derived(carte ? etiquettes(carte) : []);
  const tendance = $derived.by(() => {
    if (!carte || carte.tendance === null) return '';
    const r = rapportTendance(carte.tendance);
    const c = classeTendance(carte.tendance);
    const texte =
      c === 's' ? 'à peu près aussi donné qu’en 2018-2020' : `${fois(r)} donné qu’en 2018-2020`;
    return carte.profils.includes('d')
      ? `${texte} : en décollage (au moins deux fois plus donné, entre 50 et 999 naissances en 2025)`
      : texte;
  });
</script>

<section class="panneau carte" aria-label="Carte d’identité de {nom}">
  <header>
    <h2>Carte d’identité de {nom}</h2>
    <button type="button" class="fermer" aria-label="Fermer" onclick={onfermer}>×</button>
  </header>

  {#if carte === undefined}
    <p class="phrase">Chargement…</p>
  {:else if carte === null}
    <p class="phrase">
      {nom} n’a jamais été donné 20 fois une même année : trop rare pour une carte d’identité.
    </p>
  {:else}
    {#if tags.length}
      <ul class="tags" aria-label="Son histoire en un mot">
        {#each tags as t (t)}<li>{t}</li>{/each}
      </ul>
    {/if}
    <dl>
      <dt>Au plus haut</dt>
      <dd>
        en <b>{carte.pic}</b> : {entier(carte.naissancesPic)}
        {nes} cette année-là.
      </dd>

      <dt>Montée, descente</dt>
      <dd>
        {phraseDemiVie(carte, ANNEE_MIN)}
        {#if carte.etiquette === 'f'}
          Un feu de paille : monté et retombé en {(carte.montee ?? 0) + (carte.descente ?? 0)} ans, comme
          un prénom sur cinq environ.
        {:else if carte.etiquette === 'd'}
          Durable : au moins 40 ans au-dessus de la moitié de son pic.
        {/if}
      </dd>

      {#if carte.epoques}
        <dt>Deux époques</dt>
        <dd>
          un premier sommet en <b>{carte.epoques[0]}</b>, un creux en {carte.epoques[1]} (au moins dix
          fois moins donné), un retour en <b>{carte.epoques[2]}</b>.
        </dd>
      {/if}

      <dt>Génération</dt>
      <dd>{phraseGeneration(carte, sexe, ANNEE_MIN)}</dd>

      {#if tendance}
        <dt>Ces cinq dernières années</dt>
        <dd>
          {tendance}.
        </dd>
      {/if}

      <dt>Où on le donne</dt>
      <dd>
        {#if carte.departements.length}
          surtout dans
          {#each carte.departements as d, i (d.code)}{i ? ', ' : ''}<b
              >{departements[d.code] ?? d.code}</b
            >&nbsp;(×&nbsp;{d.q}){/each} : au moins trois fois plus qu’en moyenne depuis 1990.
        {:else}
          un peu partout : aucun département ne le donne trois fois plus que la moyenne depuis 1990.
        {/if}
      </dd>

      <dt>Origine du mot</dt>
      <dd>
        {#if carte.origine}
          <span class="citation">«&nbsp;{carte.origine}&nbsp;»</span>
          <a class="source" href={lienWiktionnaire(nom)} target="_blank" rel="noopener noreferrer"
            >Wiktionnaire</a
          >
        {:else}
          le Wiktionnaire n’en dit rien (ou parle d’un autre {nom}, une ville, un mot).
        {/if}
      </dd>
    </dl>
    <p class="note">
      France entière{#if orthographes > 1}, les {orthographes} orthographes qui se prononcent pareil comptées
        ensemble{/if} ; popularité lissée sur 5 ans pour le pic. Effectifs arrondis au multiple de 5.
      L’origine d’un mot ne dit rien des personnes qui le portent. Citation du Wiktionnaire (CC BY-SA
      4.0).
      <a href="/methode#carte">Comment est faite la carte ?</a>
    </p>
  {/if}
</section>

<style>
  .panneau {
    display: grid;
    gap: 10px;
    padding: 12px 14px;
  }
  header {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
  }
  h2 {
    font-size: 16px;
  }
  .fermer {
    border: 0;
    background: none;
    color: var(--ink-3);
    font-size: 20px;
    line-height: 1;
    padding: 2px 6px;
  }
  .phrase {
    font-size: 14px;
    color: var(--ink-2);
  }
  .tags {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .tags li {
    font-size: 12.5px;
    border: 1px solid var(--hair);
    border-radius: 999px;
    padding: 2px 10px;
    color: var(--ink);
  }
  dl {
    margin: 0;
    display: grid;
    grid-template-columns: minmax(7.5em, max-content) 1fr;
    gap: 8px 14px;
    font-size: 14px;
  }
  dt {
    color: var(--ink-3);
    font-size: 12.5px;
    padding-top: 1px;
  }
  dd {
    margin: 0;
    color: var(--ink-2);
  }
  b {
    color: var(--ink);
    font-weight: 600;
  }
  .citation {
    color: var(--ink);
  }
  .source {
    font-size: 12px;
    color: var(--ink-3);
    margin-left: 4px;
  }
  .note {
    font-size: 11.5px;
    color: var(--ink-3);
  }
  .note a {
    color: inherit;
  }
  @media (max-width: 480px) {
    dl {
      grid-template-columns: 1fr;
      gap: 2px;
    }
    dd {
      margin-bottom: 8px;
    }
  }
</style>

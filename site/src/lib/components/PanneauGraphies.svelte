<script lang="ts">
  // Panneau « les orthographes de… » (cycle Graphies, maquette
  // docs/maquette/graphies.html, formes A + C retenues le 30/11/2026) : parts
  // empilées des orthographes d'une famille K3 dans le temps, puis tableau.
  // France entière seulement ; chaque orthographe s'ajoute aux courbes.
  import { scaleLinear } from 'd3-scale';
  import { area } from 'd3-shape';
  import { capitaliser } from '$lib/casse';
  import { ANNEE_MAX, ANNEE_MIN } from '$lib/data/millesime';
  import type { GraphiesSexe, Sexe } from '$lib/data/types';
  import { entier } from '$lib/format';
  import { partsGraphies } from '$lib/graphies';

  interface Props {
    prenom: string;
    sexe: Sexe;
    donnees: GraphiesSexe;
    /** Prénoms déjà tracés (le bouton « ajouter » s'efface). */
    traces: string[];
    onajouter: (prenom: string) => void;
    onfermer: () => void;
  }
  let { prenom, sexe, donnees, traces, onajouter, onfermer }: Props = $props();

  const parts = $derived(partsGraphies(donnees.graphies));
  const couleur = (i: number, l: { prenom: string | null }) =>
    l.prenom === null ? 'var(--mute)' : `var(--s${i + 1})`;

  // --- phrase : la dernière année du millésime
  const DERNIERE = ANNEE_MAX - ANNEE_MIN;
  const total = $derived(parts.total[DERNIERE]);
  const repartition = $derived(
    parts.lignes
      .filter((l) => l.prenom !== null && l.valeurs[DERNIERE])
      .sort((a, b) => (b.valeurs[DERNIERE] ?? 0) - (a.valeurs[DERNIERE] ?? 0))
      .map((l) => `${capitaliser(l.prenom!)} ${Math.round((100 * l.valeurs[DERNIERE]!) / total)} %`)
  );
  const nes = $derived(sexe === '2' ? 'filles sont nées' : 'garçons sont nés');

  // --- parts empilées (100 %)
  // Dessiné à sa largeur réelle (graduations lisibles sur grand écran comme sur téléphone).
  let L = $state(340);
  const H = 160;
  const m = { g: 40, d: 6, h: 6, b: 18 };
  const a0 = $derived(ANNEE_MIN + parts.debut);
  const x = $derived(
    scaleLinear()
      .domain([a0, ANNEE_MAX])
      .range([m.g, L - m.d])
  );
  const y = scaleLinear()
    .domain([0, 1])
    .range([H - m.b, m.h]);
  const couches = $derived.by(() => {
    const annees = Array.from({ length: ANNEE_MAX - a0 + 1 }, (_, k) => a0 + k);
    const bas = annees.map(() => 0);
    return parts.lignes.map((l, i) => {
      const pts = annees.map((a, k) => {
        const t = parts.total[a - ANNEE_MIN];
        const p = t ? (l.valeurs[a - ANNEE_MIN] ?? 0) / t : 0;
        const y0 = bas[k];
        bas[k] += p;
        return { a, y0, y1: bas[k] };
      });
      const d =
        area<(typeof pts)[number]>()
          .x((p) => x(p.a))
          .y0((p) => y(p.y0))
          .y1((p) => y(p.y1))(pts) ?? '';
      return { d, c: couleur(i, l) };
    });
  });
  const graduations = $derived.by(() => {
    const pas = ANNEE_MAX - a0 > 60 ? 25 : 10;
    const out: number[] = [];
    for (let a = Math.ceil(a0 / pas) * pas; a <= ANNEE_MAX; a += pas) out.push(a);
    return out;
  });

  // --- tableau : toutes les orthographes, les 8 premières affichées
  const MAX_LIGNES = 8;
  let tout = $state(false);
  const rangees = $derived(
    donnees.graphies
      .map(([p, v]) => {
        let pic = 0;
        v.forEach((n, i) => {
          if ((n ?? 0) > (v[pic] ?? 0)) pic = i;
        });
        return {
          prenom: p,
          cumul: v.reduce<number>((s, n) => s + (n ?? 0), 0),
          derniere: v[DERNIERE],
          pic: ANNEE_MIN + pic
        };
      })
      .sort((a, b) => b.cumul - a.cumul)
  );
  const couleurDe = $derived(
    new Map(parts.lignes.map((l, i) => [l.prenom, couleur(i, l)] as const))
  );
</script>

<section class="panneau carte" aria-label="Les orthographes de {capitaliser(prenom)}">
  <header>
    <h2>Les orthographes de {capitaliser(prenom)}</h2>
    <button type="button" class="fermer" aria-label="Fermer" onclick={onfermer}>×</button>
  </header>
  <p class="phrase">
    {#if total}
      En {ANNEE_MAX}, <b>{entier(total)}</b>
      {nes} avec une des {donnees.graphies.length} orthographes de
      <b>{capitaliser(prenom)}</b> : {repartition.join(', ')}.
    {:else}
      En {ANNEE_MAX}, aucune des {donnees.graphies.length} orthographes de
      <b>{capitaliser(prenom)}</b> n’a été donnée 3 fois.
    {/if}
  </p>

  <div class="cadre" bind:clientWidth={L}>
    <svg
      width={L}
      height={H}
      viewBox="0 0 {L} {H}"
      role="img"
      aria-label="Part de chaque orthographe, {a0}–{ANNEE_MAX}"
    >
      {#each [0, 0.5, 1] as t (t)}
        <line x1={m.g} x2={L - m.d} y1={y(t)} y2={y(t)} class="grille" />
        <text x={m.g - 4} y={y(t) + 3} text-anchor="end">{t * 100} %</text>
      {/each}
      {#each couches as c, i (i)}
        <path d={c.d} fill={c.c} opacity="0.85" />
      {/each}
      {#each graduations as a (a)}
        <!-- Près du bord droit, l'année s'aligne à droite au lieu d'être coupée (« 202 »). -->
        <text x={x(a)} y={H - 4} text-anchor={L - m.d - x(a) < 14 ? 'end' : 'middle'}>{a}</text>
      {/each}
    </svg>
  </div>
  <ul class="cles">
    {#each parts.lignes as l, i (l.prenom ?? '…')}
      <li>
        <i style="background: {couleur(i, l)}"></i>{l.prenom === null
          ? `${l.nombre} autres`
          : capitaliser(l.prenom)}
      </li>
    {/each}
  </ul>

  <table class="tableau">
    <thead>
      <tr>
        <th>Orthographe</th>
        <th class="n">depuis {ANNEE_MIN}</th>
        <th class="n">en {ANNEE_MAX}</th>
        <th class="n">pic</th>
      </tr>
    </thead>
    <tbody>
      {#each tout ? rangees : rangees.slice(0, MAX_LIGNES) as r (r.prenom)}
        <tr>
          <td>
            <i style="background: {couleurDe.get(r.prenom) ?? 'var(--mute)'}"></i>
            {#if traces.includes(r.prenom)}
              {capitaliser(r.prenom)}
            {:else}
              <button
                type="button"
                class="ajout"
                title="Ajouter {capitaliser(r.prenom)} aux courbes"
                onclick={() => onajouter(r.prenom)}>{capitaliser(r.prenom)} +</button
              >
            {/if}
          </td>
          <td class="n">{entier(r.cumul)}</td>
          <td class="n">{r.derniere ? entier(r.derniere) : 'absent'}</td>
          <td class="n">{r.pic}</td>
        </tr>
      {/each}
    </tbody>
  </table>
  {#if rangees.length > MAX_LIGNES}
    <button type="button" class="lien" onclick={() => (tout = !tout)}>
      {tout ? 'Moins d’orthographes' : `Et ${rangees.length - MAX_LIGNES} autres orthographes`}
    </button>
  {/if}
  <p class="note">
    Effectifs arrondis au multiple de 5 ; une orthographe donnée moins de 3 fois une année n’est pas
    comptée cette année-là. Toucher une orthographe l’ajoute aux courbes, orthographes séparées.
    <a href="/methode#orthographes">Comment sont regroupées les orthographes ?</a>
  </p>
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
  b {
    color: var(--ink);
    font-weight: 600;
  }
  .cadre {
    min-width: 0;
  }
  svg {
    display: block;
  }
  svg text {
    font-size: 10px;
    fill: var(--ink-3);
  }
  .grille {
    stroke: var(--grid);
  }
  .cles {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 4px 14px;
    font-size: 13px;
  }
  i {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 3px;
    margin-right: 6px;
  }
  .tableau {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
  }
  .tableau th {
    text-align: left;
    font-weight: 500;
    color: var(--ink-3);
    font-size: 11.5px;
    padding: 0 4px 4px;
  }
  .tableau td {
    padding: 5px 4px;
    border-top: 1px solid var(--grid);
    font-variant-numeric: tabular-nums;
  }
  .n {
    text-align: right;
  }
  .ajout {
    border: 0;
    background: none;
    padding: 0;
    color: var(--ink);
    text-decoration: underline;
    text-underline-offset: 2px;
  }
  .lien {
    justify-self: start;
    border: 0;
    background: none;
    padding: 0;
    color: var(--ink-2);
    font-size: 13px;
    text-decoration: underline;
    text-underline-offset: 2px;
  }
  .note {
    font-size: 11.5px;
    color: var(--ink-3);
  }
  .note a {
    color: inherit;
  }
</style>

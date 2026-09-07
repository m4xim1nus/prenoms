<script lang="ts">
  // Un panneau de la vue globale (docs/SPEC.md §4.5) : une courbe par sexe,
  // échelle linéaire ou log, sur l'axe des x commun 1900-2025. Survol ou
  // toucher d'une année : curseur, points et bulle des valeurs, comme dans
  // Courbes (recette de Max du 07/09/2026) ; l'année est partagée par la page
  // (`bind:survol`), les quatre panneaux la montrent ensemble.
  import { max, min } from 'd3-array';
  import { scaleLinear, scaleLog } from 'd3-scale';
  import { line } from 'd3-shape';
  import { ANNEE_MAX, ANNEE_MIN } from '$lib/data/millesime';
  import { entier } from '$lib/format';

  export interface SerieGlobale {
    nom: string;
    couleur: number;
    points: [annee: number, valeur: number][];
  }

  interface Props {
    titre: string;
    sousTitre?: string;
    series: SerieGlobale[];
    log?: boolean;
    format?: (v: number) => string;
    /** Année survolée ou touchée, `null` sans ; partagée entre panneaux par la page. */
    survol?: number | null;
  }
  let {
    titre,
    sousTitre = '',
    series,
    log = false,
    format = entier,
    survol = $bindable(null)
  }: Props = $props();

  let largeur = $state(360);
  const hauteur = $derived(Math.round(Math.min(Math.max(largeur * 0.42, 150), 220)));
  const marge = { t: 10, r: 12, b: 22, l: 50 };
  const W = $derived(largeur - marge.l - marge.r);
  const H = $derived(hauteur - marge.t - marge.b);

  const x = $derived(
    scaleLinear()
      .domain([ANNEE_MIN, ANNEE_MAX])
      .range([marge.l, marge.l + W])
  );
  const y = $derived.by(() => {
    const vals = series.flatMap((s) => s.points.map((p) => p[1])).filter((v) => v > 0);
    const hi = vals.length ? max(vals)! : 1;
    if (log) {
      const lo = vals.length ? min(vals)! : 0.1;
      return scaleLog()
        .domain([Math.pow(10, Math.floor(Math.log10(lo))), hi * 1.2])
        .range([marge.t + H, marge.t]);
    }
    return scaleLinear()
      .domain([0, hi * 1.05])
      .range([marge.t + H, marge.t])
      .nice(3);
  });
  const graduations = $derived.by(() => {
    if (!log) return y.ticks(3);
    const [d0, d1] = y.domain();
    const out: number[] = [];
    for (let e = Math.round(Math.log10(d0)); Math.pow(10, e) <= d1 * 1.0001; e++)
      out.push(Math.pow(10, e));
    return out;
  });
  const chemin = $derived(
    line<[number, number]>()
      .x((p) => x(p[0]))
      .y((p) => y(p[1]))
  );
  const annees = [1900, 1925, 1950, 1975, 2000, 2025];
  const dernier = (s: SerieGlobale) => s.points[s.points.length - 1];

  // --- survol : un doigt ou la souris ; au doigt, toucher deux fois la même année efface.
  let cadre: HTMLDivElement | undefined = $state();
  const gauche = () => cadre?.getBoundingClientRect().left ?? 0;
  function anneeSous(e: PointerEvent): number {
    const a = Math.round(x.invert(e.clientX - gauche()));
    return Math.min(ANNEE_MAX, Math.max(ANNEE_MIN, a));
  }
  function pointerdown(e: PointerEvent) {
    const a = anneeSous(e);
    survol = e.pointerType !== 'mouse' && a === survol ? null : a;
  }
  function pointermove(e: PointerEvent) {
    if (e.pointerType === 'mouse') survol = anneeSous(e);
  }
  function pointerleave(e: PointerEvent) {
    // Un doigt « quitte » le graphe dès qu'il se lève : le survol touché doit rester.
    if (e.pointerType === 'mouse') survol = null;
  }
  /** La valeur de chaque série à l'année survolée, `null` si l'année n'y est pas. */
  const valeurs = $derived(
    survol === null
      ? []
      : series.map((s) => ({
          ...s,
          valeur: s.points.find((p) => p[0] === survol && p[1] > 0)?.[1] ?? null
        }))
  );
  const bulleADroite = $derived(survol !== null && x(survol) < marge.l + W / 2);
</script>

<div class="panneau carte">
  <div class="tete">
    <h2>{titre}</h2>
    {#if sousTitre}<p class="petit">{sousTitre}</p>{/if}
  </div>
  <div class="cadre" bind:this={cadre} bind:clientWidth={largeur}>
    <svg
      viewBox="0 0 {largeur} {hauteur}"
      width={largeur}
      height={hauteur}
      role="img"
      aria-label={titre}
      onpointerdown={pointerdown}
      onpointermove={pointermove}
      onpointerleave={pointerleave}
    >
      <g class="grille">
        {#each graduations as g (g)}
          <line x1={marge.l} x2={marge.l + W} y1={y(g)} y2={y(g)} />
          <text x={marge.l - 6} y={y(g) + 3.5} text-anchor="end">{format(g)}</text>
        {/each}
        {#each annees as a (a)}
          <text x={x(a)} y={hauteur - 5} text-anchor="middle">{a}</text>
        {/each}
      </g>
      {#each series as s (s.nom)}
        <path
          class="ligne"
          style="--c: var(--s{s.couleur})"
          d={chemin(s.points.filter((p) => p[1] > 0))}
        />
      {/each}
      {#if survol !== null}
        <line class="curseur" x1={x(survol)} x2={x(survol)} y1={marge.t} y2={marge.t + H} />
        {#each valeurs as v (v.nom)}
          {#if v.valeur !== null}
            <circle
              class="marque"
              style="--c: var(--s{v.couleur})"
              cx={x(survol)}
              cy={y(v.valeur)}
              r="4.5"
            />
          {/if}
        {/each}
      {/if}
    </svg>
    {#if survol !== null}
      <div
        class="bulle"
        role="status"
        style={bulleADroite ? `left:${x(survol) + 14}px` : `right:${largeur - x(survol) + 14}px`}
      >
        <div class="annee">{survol}</div>
        {#each valeurs as v (v.nom)}
          <div class="r" style="--c: var(--s{v.couleur})">
            <span class="nom"><i></i>{v.nom}</span>
            <span>{v.valeur === null ? '—' : format(v.valeur)}</span>
          </div>
        {/each}
      </div>
    {/if}
  </div>
  <ul class="legende">
    {#each series as s (s.nom)}
      {@const d = dernier(s)}
      <li style="--c: var(--s{s.couleur})">
        <i></i>{s.nom}{#if d}<span class="v"> {format(d[1])} en {d[0]}</span>{/if}
      </li>
    {/each}
  </ul>
</div>

<style>
  .panneau {
    padding: 12px 12px 10px;
    display: grid;
    gap: 8px;
  }
  .tete {
    display: grid;
    gap: 2px;
  }
  h2 {
    font-size: 16px;
    font-variation-settings: 'opsz' 22;
  }
  .cadre {
    position: relative;
    width: 100%;
  }
  svg {
    display: block;
    width: 100%;
    height: auto;
    overflow: visible;
    /* Un doigt : la page défile, le toucher pose l'année. */
    touch-action: pan-y;
    user-select: none;
    -webkit-user-select: none;
  }
  .curseur {
    stroke: var(--ink-3);
    stroke-width: 1;
    pointer-events: none;
  }
  .marque {
    fill: var(--c);
    stroke: var(--surface);
    stroke-width: 2;
    pointer-events: none;
  }
  /* Même bulle que les courbes : sous le graphe sur téléphone, à côté au-delà (SPEC §5.4). */
  .bulle {
    margin-top: 8px;
    display: inline-grid;
    gap: 3px;
    padding: 8px 11px;
    border-radius: 10px;
    background: var(--ink);
    color: var(--surface);
    font-size: 12.5px;
    line-height: 1.35;
    min-width: 150px;
  }
  .annee {
    font-weight: 600;
    font-size: 13px;
  }
  .r {
    display: flex;
    justify-content: space-between;
    gap: 12px;
  }
  .nom {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-weight: 500;
  }
  .nom i {
    width: 10px;
    height: 0;
    border-top: 3px solid var(--c);
    border-radius: 2px;
  }
  @media (min-width: 600px) {
    .bulle {
      position: absolute;
      top: 8px;
      margin: 0;
      pointer-events: none;
      z-index: 3;
    }
  }
  text {
    font-family: inherit;
    font-size: 10.5px;
    fill: var(--ink-3);
  }
  .grille line {
    stroke: var(--grid);
  }
  .ligne {
    fill: none;
    stroke: var(--c);
    stroke-width: 2;
    stroke-linejoin: round;
  }
  .legende {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 4px 16px;
    font-size: 13px;
  }
  .legende li {
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .legende i {
    width: 14px;
    height: 0;
    border-top: 3px solid var(--c);
    border-radius: 2px;
  }
  .v {
    color: var(--ink-2);
  }
</style>

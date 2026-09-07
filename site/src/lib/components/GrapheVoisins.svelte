<script lang="ts">
  // Graphe compact de la vue Jumeaux : le prénom de référence en encre, ses
  // voisins en couleur, popularité en log sur 1900-2025. Pas de zoom ni de
  // bulle (les courbes complètes sont à un toucher, dans la vue Courbes) ; les
  // années absentes font un trou. Modelé sur PanneauGlobal.
  import { max, min } from 'd3-array';
  import { scaleLinear, scaleLog } from 'd3-scale';
  import { line } from 'd3-shape';
  import { ANNEE_MAX, ANNEE_MIN } from '$lib/data/millesime';
  import type { Serie } from '$lib/data/types';
  import { decimal, entier } from '$lib/format';
  import { pointsPopularite } from '$lib/jumeaux';

  export interface Voisin {
    prenom: string;
    /** 1 … 8, jeton CSS `--s{couleur}`. */
    couleur: number;
    serie: Serie | undefined;
  }

  interface Props {
    reference: Serie | undefined;
    voisins: Voisin[];
    /** Prénom surligné : les autres voisins s'estompent. */
    surligne: string | null;
    etiquette: string;
  }
  let { reference, voisins, surligne, etiquette }: Props = $props();

  let largeur = $state(360);
  const hauteur = $derived(Math.round(Math.min(Math.max(largeur * 0.48, 150), 220)));
  const marge = { t: 8, r: 10, b: 22, l: 34 };
  const W = $derived(largeur - marge.l - marge.r);
  const H = $derived(hauteur - marge.t - marge.b);

  const pointsRef = $derived(pointsPopularite(reference, ANNEE_MIN));
  const pointsVoisins = $derived(
    voisins.map((v) => ({ ...v, points: pointsPopularite(v.serie, ANNEE_MIN) }))
  );

  const x = $derived(
    scaleLinear()
      .domain([ANNEE_MIN, ANNEE_MAX])
      .range([marge.l, marge.l + W])
  );
  const y = $derived.by(() => {
    const vals = [pointsRef, ...pointsVoisins.map((v) => v.points)]
      .flat()
      .map((p) => p[1])
      .filter((v) => v > 0);
    const lo = vals.length ? Math.max(min(vals)!, 0.01) : 0.1;
    const hi = vals.length ? Math.max(max(vals)!, lo * 10) : 100;
    return scaleLog()
      .domain([Math.pow(10, Math.floor(Math.log10(lo))), hi * 1.15])
      .range([marge.t + H, marge.t]);
  });
  const graduations = $derived.by(() => {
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
  /** Un trait par plage d'années consécutives : une année absente fait un trou. */
  function plages(points: [number, number][]): [number, number][][] {
    const out: [number, number][][] = [];
    let cur: [number, number][] = [];
    for (const p of points) {
      if (cur.length && cur[cur.length - 1][0] !== p[0] - 1) {
        out.push(cur);
        cur = [];
      }
      cur.push(p);
    }
    if (cur.length) out.push(cur);
    return out;
  }
  const annees = [1900, 1925, 1950, 1975, 2000, 2025];
  const graduation = (g: number) => (g >= 1 ? entier(g) : decimal(g, -Math.round(Math.log10(g))));
</script>

<div class="cadre" bind:clientWidth={largeur}>
  <svg
    viewBox="0 0 {largeur} {hauteur}"
    width={largeur}
    height={hauteur}
    role="img"
    aria-label={etiquette}
    class:sur={surligne !== null}
  >
    <g class="grille">
      {#each graduations as g (g)}
        <line x1={marge.l} x2={marge.l + W} y1={y(g)} y2={y(g)} />
        <text x={marge.l - 6} y={y(g) + 3.5} text-anchor="end">{graduation(g)}</text>
      {/each}
      {#each annees as a (a)}
        <text x={x(a)} y={hauteur - 5} text-anchor="middle">{a}</text>
      {/each}
    </g>
    {#each pointsVoisins as v (v.prenom)}
      <g class="voisin" class:on={surligne === v.prenom} style="--c: var(--s{v.couleur})">
        {#each plages(v.points) as pl, i (i)}
          <path d={chemin(pl)} />
        {/each}
      </g>
    {/each}
    <g class="reference">
      {#each plages(pointsRef) as pl, i (i)}
        <path d={chemin(pl)} />
      {/each}
    </g>
  </svg>
</div>

<style>
  .cadre {
    width: 100%;
  }
  svg {
    display: block;
    width: 100%;
    height: auto;
    overflow: visible;
  }
  text {
    font-family: inherit;
    font-size: 10.5px;
    fill: var(--ink-3);
  }
  .grille line {
    stroke: var(--grid);
  }
  path {
    fill: none;
    stroke-linejoin: round;
    stroke-linecap: round;
    transition: opacity 0.15s;
  }
  .voisin path {
    stroke: var(--c);
    stroke-width: 1.6;
  }
  .reference path {
    stroke: var(--ink);
    stroke-width: 2.6;
  }
  svg.sur .voisin path {
    opacity: 0.18;
  }
  svg.sur .voisin.on path {
    opacity: 1;
    stroke-width: 2.4;
  }
</style>

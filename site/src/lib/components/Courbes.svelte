<script lang="ts">
  // Le graphe (docs/SPEC.md §4.5, §5.1, §5.4) : SVG écrit par Svelte, échelles
  // et chemins calculés par d3-scale / d3-shape. Axe des x 1900-2025 par
  // défaut, resserré par pincement à deux doigts, ctrl + molette ou sélection
  // à la souris (état local, hors URL) ; l'axe des y se recale sur la fenêtre.
  // Pincement et molette gardent l'année de fin (2025, dernier millésime) et
  // ne déplacent que l'année de début (recette du 06/09/2026) ; seule la
  // sélection à la souris choisit ses deux bornes.
  // Un seul trait continu par série, quel que soit l'effectif (recette du
  // 05/09/2026 : plus aucun codage sous 20 naissances, la bulle et le tableau
  // portent la mention « effectif faible ») ; une barre pleine sur la ligne
  // plancher « absent » (sous l'axe en log, celle du 0 en linéaire) par plage
  // absente. Seule la série de l'autre sexe est en tirets. Une bulle par année.
  import { max, min } from 'd3-array';
  import { scaleLinear, scaleLog } from 'd3-scale';
  import { line } from 'd3-shape';
  import { capitaliser } from '$lib/casse';
  import { ANNEE_MAX, ANNEE_MIN } from '$lib/data/millesime';
  import { NOM_SEXE, type Sexe, type Zone } from '$lib/data/types';
  import { entier, naissances, popularite, pourDixMille } from '$lib/format';
  import { plages, plagesReelles, type PointTrace } from '$lib/segments';
  import type { Trace } from '$lib/traces';
  import type { Echelle, Mesure } from '$lib/url';
  import InfoBulle, { type LigneBulle } from './InfoBulle.svelte';

  interface Props {
    traces: Trace[];
    mesure: Mesure;
    echelle: Echelle;
    zone: Zone;
    seuilFaible: number;
    /** T (naissances du fichier) par sexe et année, pour « pour 10 000 ». */
    totaux: Partial<Record<Sexe, Map<number, number>>>;
    survol?: number | null;
    estompe?: boolean;
    /** Années visibles (zoom horizontal), pour que le parent affiche le retour à toute la période. */
    fenetre?: [number, number];
  }
  let {
    traces,
    mesure,
    echelle,
    zone,
    seuilFaible,
    totaux,
    survol = $bindable(null),
    estompe = false,
    fenetre = $bindable([ANNEE_MIN, ANNEE_MAX])
  }: Props = $props();

  const id = $props.id();

  // --- fenêtre d'années (zoom horizontal)
  const ETENDUE_MIN = 4;
  const zoome = $derived(fenetre[0] > ANNEE_MIN || fenetre[1] < ANNEE_MAX);
  function poserFenetre(d0: number, d1: number) {
    const etendue = Math.max(ETENDUE_MIN, Math.min(ANNEE_MAX - ANNEE_MIN, d1 - d0));
    const debut = Math.max(ANNEE_MIN, Math.min(d0, ANNEE_MAX - etendue));
    fenetre = [debut, debut + etendue];
  }
  function toutePeriode() {
    fenetre = [ANNEE_MIN, ANNEE_MAX];
  }

  // --- géométrie
  let largeur = $state(360);
  const hauteur = $derived(
    largeur < 600 ? Math.round(largeur * 0.72) : Math.min(Math.round(largeur * 0.55), 440)
  );
  const marge = $derived({ t: 12, r: 14, b: 24, l: mesure === 'naissances' ? 46 : 36 });
  const bandePlancher = $derived(echelle === 'log' ? 20 : 0);
  const W = $derived(largeur - marge.l - marge.r);
  const H = $derived(hauteur - marge.t - marge.b - bandePlancher);

  const x = $derived(
    scaleLinear()
      .domain(fenetre)
      .range([marge.l, marge.l + W])
  );
  const valeur = (p: PointTrace) => (mesure === 'popularite' ? p.indice : p.valeur);
  const visible = (p: PointTrace) => p.annee >= fenetre[0] - 0.5 && p.annee <= fenetre[1] + 0.5;

  const bornes = $derived.by((): [number, number] => {
    const vals = traces
      .flatMap((t) => t.decoupage.points.filter(visible).map(valeur))
      .filter((v) => v > 0);
    if (!vals.length) return mesure === 'popularite' ? [0.1, 100] : [10, 10000];
    return [min(vals)!, max(vals)!];
  });
  const y = $derived.by(() => {
    const [lo, hi] = bornes;
    if (echelle === 'log') {
      const bas = Math.pow(10, Math.floor(Math.log10(lo)));
      return scaleLog()
        .domain([bas, Math.max(hi * 1.25, bas * 10)])
        .range([marge.t + H, marge.t]);
    }
    return scaleLinear()
      .domain([0, hi * 1.05])
      .range([marge.t + H, marge.t])
      .nice(4);
  });
  const graduations = $derived.by(() => {
    if (echelle === 'log') {
      const [d0, d1] = y.domain();
      const out: number[] = [];
      for (let e = Math.round(Math.log10(d0)); Math.pow(10, e) <= d1 * 1.0001; e++) {
        out.push(Math.pow(10, e));
      }
      return out;
    }
    return y.ticks(4);
  });
  const yPlancher = $derived(echelle === 'log' ? marge.t + H + bandePlancher : y(0));
  const yDe = (p: PointTrace) =>
    y(echelle === 'log' ? Math.max(valeur(p), y.domain()[0]) : valeur(p));
  const chemin = line<PointTrace>()
    .x((p) => x(p.annee))
    .y((p) => yDe(p));
  /** Graduations des années : un pas qui tient dans la fenêtre (25 ans en pleine période). */
  const annees = $derived.by(() => {
    const etendue = fenetre[1] - fenetre[0];
    const pas = etendue > 60 ? 25 : etendue > 30 ? 10 : etendue > 12 ? 5 : etendue > 6 ? 2 : 1;
    const out: number[] = [];
    for (let a = Math.ceil(fenetre[0] / pas) * pas; a <= fenetre[1] + 1e-6; a += pas) out.push(a);
    return out;
  });

  function etiquette(v: number): string {
    return v < 1 ? String(v).replace('.', ',') : entier(v);
  }

  /** Point réel d'une trace à la case `i`. */
  function pointA(t: Trace, i: number): PointTrace | null {
    const p = t.serie[i];
    if (!p) return null;
    return {
      i,
      annee: ANNEE_MIN + i,
      valeur: p[0],
      rang: p[1],
      indice: p[2],
      faible: p[0] < seuilFaible
    };
  }

  // --- gestes : survol (un doigt ou souris), pincement (deux doigts), sélection (souris), molette
  let cadre: HTMLDivElement | undefined = $state();
  let svg: SVGSVGElement | undefined = $state();
  const doigts = new Map<number, number>(); // pointerId → clientX
  let pince: { a1: number; a2: number; fin: number } | null = null; // années sous les deux doigts au départ, année de fin gardée
  let brosse = $state.raw<{ debut: number; fin: number } | null>(null); // sélection souris, en px
  const gauche = () => cadre?.getBoundingClientRect().left ?? 0;

  function anneeSous(px: number): number {
    const a = Math.round(x.invert(px));
    return Math.min(Math.ceil(fenetre[1]), Math.max(Math.floor(fenetre[0]), a));
  }
  function pointer(e: PointerEvent) {
    survol = anneeSous(e.clientX - gauche());
  }
  /** Au doigt, toucher deux fois la même année efface le survol (rien ne le ferait sinon). */
  function toucher(e: PointerEvent) {
    const a = anneeSous(e.clientX - gauche());
    survol = e.pointerType !== 'mouse' && a === survol ? null : a;
  }
  function pointerdown(e: PointerEvent) {
    doigts.set(e.pointerId, e.clientX);
    if (doigts.size === 2) {
      const [p1, p2] = [...doigts.values()].map((c) => c - gauche());
      pince = { a1: x.invert(p1), a2: x.invert(p2), fin: fenetre[1] };
      brosse = null;
      survol = null;
    } else if (doigts.size === 1) {
      if (e.pointerType === 'mouse') {
        const px = e.clientX - gauche();
        brosse = { debut: px, fin: px };
      }
      toucher(e);
    }
  }
  function pointermove(e: PointerEvent) {
    if (doigts.has(e.pointerId)) doigts.set(e.pointerId, e.clientX);
    if (pince && doigts.size >= 2) {
      // L'écart entre les doigts fixe l'échelle (les années saisies restent à la même
      // distance l'une de l'autre) ; l'année de fin ne bouge pas, seul le début recule ou avance.
      const [p1, p2] = [...doigts.values()].map((c) => c - gauche());
      if (Math.abs(p2 - p1) < 10) return;
      const etendue = (W * (pince.a2 - pince.a1)) / (p2 - p1);
      poserFenetre(pince.fin - etendue, pince.fin);
      return;
    }
    if (brosse && e.buttons & 1) {
      brosse = { debut: brosse.debut, fin: e.clientX - gauche() };
      return;
    }
    if (doigts.size <= 1) pointer(e);
  }
  function pointerup(e: PointerEvent) {
    doigts.delete(e.pointerId);
    if (doigts.size < 2) pince = null;
    if (brosse) {
      const [a, b] = [Math.min(brosse.debut, brosse.fin), Math.max(brosse.debut, brosse.fin)];
      if (b - a > 8) poserFenetre(x.invert(a), x.invert(b));
      brosse = null;
    }
  }
  function pointerleave(e: PointerEvent) {
    doigts.delete(e.pointerId);
    if (doigts.size < 2) pince = null;
    // Un doigt « quitte » le graphe dès qu'il se lève : le survol touché doit rester.
    if (e.pointerType === 'mouse' && !brosse) survol = null;
  }
  function molette(e: WheelEvent) {
    // ctrl + molette (ou pincement sur pavé tactile) : zoom en gardant l'année de fin ;
    // molette horizontale : déplacement de la fenêtre. La molette verticale seule fait défiler la page.
    if (e.ctrlKey || e.metaKey) {
      e.preventDefault();
      const k = Math.exp(e.deltaY * 0.004);
      poserFenetre(fenetre[1] - (fenetre[1] - fenetre[0]) * k, fenetre[1]);
    } else if (zoome && Math.abs(e.deltaX) > Math.abs(e.deltaY)) {
      e.preventDefault();
      const dep = (e.deltaX / W) * (fenetre[1] - fenetre[0]);
      poserFenetre(fenetre[0] + dep, fenetre[1] + dep);
    }
  }
  $effect(() => {
    // `preventDefault` exige un écouteur non passif, ce que l'attribut `onwheel` ne garantit pas.
    const el = svg;
    if (!el) return;
    el.addEventListener('wheel', molette, { passive: false });
    return () => el.removeEventListener('wheel', molette);
  });

  const lignesBulle = $derived.by((): LigneBulle[] => {
    if (survol === null) return [];
    const i = survol - ANNEE_MIN;
    const annee = survol;
    return traces.map((t) => {
      const p = t.serie[i];
      const T = totaux[t.sexe]?.get(annee);
      return {
        nom: capitaliser(t.prenom) + (t.autre ? ` (${NOM_SEXE[t.sexe].toLowerCase()})` : ''),
        couleur: t.couleur,
        autre: t.autre,
        naissances: p ? naissances(p[0]) : null,
        popularite: p ? popularite(p[2]) : null,
        rang: p && p[1] > 0 ? entier(p[1]) : null, // 0 = rang inconnu (orthographes regroupées)
        pourDixMille: p && T ? pourDixMille(p[0], T) : null,
        faible: !!p && p[0] < seuilFaible
      };
    });
  });
  const bulleADroite = $derived(survol !== null && x(survol) < marge.l + W / 2);

  const description = $derived(
    traces.length
      ? `Courbes de ${[...new Set(traces.map((t) => capitaliser(t.prenom)))].join(', ')}, ${
          mesure === 'popularite' ? 'popularité' : 'naissances'
        }, ${Math.round(fenetre[0])}-${Math.round(fenetre[1])}`
      : 'Graphe vide'
  );
</script>

<div class="cadre" bind:this={cadre} bind:clientWidth={largeur} class:estompe>
  <svg
    bind:this={svg}
    viewBox="0 0 {largeur} {hauteur}"
    width={largeur}
    height={hauteur}
    role="img"
    aria-label={description}
    onpointerdown={pointerdown}
    onpointermove={pointermove}
    onpointerup={pointerup}
    onpointercancel={pointerup}
    onpointerleave={pointerleave}
    ondblclick={toutePeriode}
  >
    <defs>
      <clipPath id="clip-{id}">
        <rect x={marge.l - 4} y="0" width={W + 8} height={hauteur} />
      </clipPath>
    </defs>

    <!-- grille et axes -->
    <g class="grille">
      {#each graduations as g (g)}
        <line x1={marge.l} x2={marge.l + W} y1={y(g)} y2={y(g)} />
      {/each}
    </g>
    <g class="axe">
      {#each graduations as g (g)}
        <text x={marge.l - 6} y={y(g) + 3.5} text-anchor="end">{etiquette(g)}</text>
      {/each}
      {#each annees as a (a)}
        <text x={x(a)} y={hauteur - 6} text-anchor="middle">{a}</text>
      {/each}
      {#if echelle === 'log'}
        <line class="plancher" x1={marge.l} x2={marge.l + W} y1={yPlancher} y2={yPlancher} />
        <text x={marge.l - 6} y={yPlancher + 3.5} text-anchor="end">absent</text>
      {/if}
    </g>

    <!-- séries -->
    <g clip-path="url(#clip-{id})">
      {#each traces as t, k (t.cle)}
        <g class="trace" class:autre={t.autre} style="--c: var(--s{t.couleur})">
          {#each plages(t.decoupage.absents) as [a, b] (a)}
            <!-- une barre par plage absente, décalée par trace pour que deux prénoms restent distincts -->
            <line
              class="absent"
              x1={x(ANNEE_MIN + a - 0.5)}
              x2={x(ANNEE_MIN + b + 0.5)}
              y1={yPlancher + ((k % 3) - 1) * 3.5}
              y2={yPlancher + ((k % 3) - 1) * 3.5}
            />
          {/each}
          {#each plagesReelles(t.decoupage) as pts (pts[0].i)}
            {#if pts.length > 1}
              <path class="ligne" d={chemin(pts)} />
            {:else}
              <circle class="seul" cx={x(pts[0].annee)} cy={yDe(pts[0])} r="2.4" />
            {/if}
          {/each}
        </g>
      {/each}
    </g>

    <!-- sélection à la souris -->
    {#if brosse && Math.abs(brosse.fin - brosse.debut) > 8}
      <rect
        class="brosse"
        x={Math.min(brosse.debut, brosse.fin)}
        y={marge.t}
        width={Math.abs(brosse.fin - brosse.debut)}
        height={yPlancher - marge.t}
      />
    {/if}

    <!-- survol -->
    {#if survol !== null}
      <line class="curseur" x1={x(survol)} x2={x(survol)} y1={marge.t} y2={yPlancher} />
      {#each traces as t (t.cle)}
        {@const p = pointA(t, survol - ANNEE_MIN)}
        <circle
          class="marque"
          style="--c: var(--s{t.couleur})"
          cx={x(survol)}
          cy={p ? yDe(p) : yPlancher}
          r={p ? 4.5 : 3}
          class:vide={!p}
        />
      {/each}
    {/if}
  </svg>

  {#if survol !== null && lignesBulle.length}
    <div
      class="bulle"
      style={bulleADroite ? `left:${x(survol) + 14}px` : `right:${largeur - x(survol) + 14}px`}
    >
      <InfoBulle annee={survol} lignes={lignesBulle} />
    </div>
  {/if}
</div>

<style>
  .cadre {
    position: relative;
    width: 100%;
    transition: opacity 0.2s;
  }
  .cadre.estompe {
    opacity: 0.6;
  }
  svg {
    display: block;
    width: 100%;
    height: auto;
    /* Un doigt : la page défile ; deux doigts : le graphe reçoit le pincement. */
    touch-action: pan-y;
    overflow: visible;
    user-select: none;
    -webkit-user-select: none;
  }
  text {
    font-family: inherit;
    font-size: 10.5px;
    fill: var(--ink-3);
  }
  .grille line {
    stroke: var(--grid);
    stroke-width: 1;
  }
  .plancher {
    stroke: var(--hair);
    stroke-width: 1;
    stroke-dasharray: 2 3;
  }
  .trace {
    color: var(--c);
  }
  .ligne {
    fill: none;
    stroke: var(--c);
    stroke-width: 2;
    stroke-linejoin: round;
    stroke-linecap: round;
  }
  .autre .ligne {
    stroke-dasharray: 5 4;
  }
  .seul {
    fill: var(--c);
  }
  .absent {
    stroke: var(--c);
    stroke-width: 3;
    stroke-linecap: round;
    stroke-opacity: 0.7;
  }
  .brosse {
    fill: var(--ink);
    fill-opacity: 0.08;
    stroke: var(--ink-3);
    stroke-width: 1;
    pointer-events: none;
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
  .marque.vide {
    fill: var(--surface);
    stroke: var(--c);
    stroke-width: 1.5;
  }
  /* Téléphone : la bulle sous le graphe, jamais par-dessus (SPEC §5.4). */
  .bulle {
    margin-top: 8px;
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
</style>

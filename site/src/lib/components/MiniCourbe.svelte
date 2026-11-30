<script lang="ts">
  // Petite courbe d'une ligne de la vue Idées : popularité par fenêtre de 5 ans (log10),
  // 1901-2025. Elle montre la forme, celle que compare la ressemblance : échelle propre à
  // chaque ligne, d'au moins un facteur 10 de haut pour ne pas grossir le bruit d'un prénom
  // plat ; le niveau est dans les chiffres de la ligne. Un seul trait continu, sans axe.
  interface Props {
    /** Dixièmes de log10, une valeur par fenêtre. */
    fenetres: number[];
    largeur?: number;
    hauteur?: number;
  }
  let { fenetres, largeur = 64, hauteur = 24 }: Props = $props();

  /** Hauteur minimale de l'échelle : 10 dixièmes de log10, un facteur 10. */
  const ECART_MIN = 10;
  const bornes = $derived.by(() => {
    const bas = Math.min(...fenetres);
    const haut = Math.max(...fenetres);
    const marge = Math.max(0, ECART_MIN - (haut - bas)) / 2;
    return { min: bas - marge, max: haut + marge };
  });

  const MARGE = 2;
  const points = $derived(
    fenetres.map((v, i) => {
      const x = MARGE + (i * (largeur - 2 * MARGE)) / Math.max(1, fenetres.length - 1);
      const { min, max } = bornes;
      const y = MARGE + ((max - v) * (hauteur - 2 * MARGE)) / (max - min);
      return [x, y] as const;
    })
  );
  const trace = $derived(
    points.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`).join('')
  );
  const fin = $derived(points[points.length - 1]);
</script>

<svg
  class="mini"
  viewBox="0 0 {largeur} {hauteur}"
  width={largeur}
  height={hauteur}
  aria-hidden="true"
>
  <line x1={MARGE} x2={largeur - MARGE} y1={hauteur - MARGE} y2={hauteur - MARGE} />
  <path d={trace} />
  {#if fin}<circle cx={fin[0]} cy={fin[1]} r="2" />{/if}
</svg>

<style>
  .mini {
    flex: none;
    display: block;
    overflow: visible;
  }
  line {
    stroke: var(--grid);
    stroke-width: 1;
  }
  path {
    fill: none;
    stroke: var(--s1);
    stroke-width: 1.6;
    stroke-linejoin: round;
    stroke-linecap: round;
  }
  circle {
    fill: var(--s1);
  }
</style>

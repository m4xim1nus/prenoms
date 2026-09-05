<script lang="ts">
  // En-tête de colonne « Popularité » avec la phrase générique (docs/SPEC.md §5.3).
  import type { Zone } from '$lib/data/types';

  let { zone }: { zone: Zone } = $props();
  const moyen = $derived(zone === null ? 'de l’année' : 'du département');
</script>

<span class="ent">
  Popularité
  <a
    href="/methode#popularite"
    class="aide"
    title="1 = le prénom moyen {moyen}. 100 = donné cent fois plus que le prénom moyen. Comment est calculée la popularité ?"
    aria-label="Popularité : 1 = le prénom moyen {moyen}. Comment est calculée la popularité ?">?</a
  >
</span>

<style>
  .ent {
    white-space: nowrap;
  }
  .aide {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 16px;
    height: 16px;
    margin-left: 3px;
    border-radius: 999px;
    border: 1px solid var(--hair);
    font-size: 10.5px;
    text-decoration: none;
    color: var(--ink-3);
    vertical-align: 1px;
  }
</style>

<script lang="ts">
  import { ANNEE_MAX, ANNEE_MIN } from '$lib/data/millesime';

  let {
    annee,
    onchange,
    nom,
    min = ANNEE_MIN,
    max = ANNEE_MAX
  }: {
    annee: number;
    onchange: (a: number) => void;
    nom: string;
    min?: number;
    max?: number;
  } = $props();

  const annees = $derived(Array.from({ length: max - min + 1 }, (_, i) => max - i));
</script>

<select
  class="champ"
  aria-label={nom}
  value={String(annee)}
  onchange={(e) => onchange(Number(e.currentTarget.value))}
>
  {#each annees as a (a)}
    <option value={String(a)}>{a}</option>
  {/each}
</select>

<style>
  select {
    width: auto;
    padding: 6px 10px;
    font-size: 13.5px;
  }
</style>

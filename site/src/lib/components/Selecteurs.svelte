<script lang="ts">
  // Ligne de réglages commune aux tableaux (top, tendances) : sexe, zone, taille de liste.
  import { NOM_SEXE, SEXES, type Sexe, type Zone } from '$lib/data/types';
  import Segment from './Segment.svelte';
  import SelecteurZone from './SelecteurZone.svelte';

  interface Props {
    sexe: Sexe | null;
    zone: Zone;
    listes?: number[];
    n?: number;
    onsexe: (s: Sexe) => void;
    onzone: (z: Zone) => void;
    onn?: (n: number) => void;
  }
  let { sexe, zone, listes, n, onsexe, onzone, onn }: Props = $props();
  const optionsSexe = SEXES.map((s) => ({ valeur: s, nom: NOM_SEXE[s] }));
</script>

<div class="selecteurs">
  <Segment nom="Sexe" options={optionsSexe} valeur={sexe} onchange={onsexe} />
  <SelecteurZone {zone} onchange={onzone} />
  {#if listes && onn}
    <Segment
      nom="Taille de la liste"
      options={listes.map((v) => ({ valeur: String(v), nom: String(v) }))}
      valeur={String(n)}
      onchange={(v) => onn(Number(v))}
    />
  {/if}
</div>

<style>
  .selecteurs {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 10px;
    align-items: center;
  }
  .selecteurs :global(select) {
    width: auto;
    max-width: 100%;
    padding: 6px 10px;
    font-size: 13.5px;
  }
</style>

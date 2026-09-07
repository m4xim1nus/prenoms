<script lang="ts">
  import type { Zone } from '$lib/data/types';
  import { metaStore } from '$lib/data/meta.svelte';
  import { trierDepartements } from '$lib/departements';

  let {
    zone,
    onchange,
    id = 'zone'
  }: { zone: Zone; onchange: (zone: Zone) => void; id?: string } = $props();

  const departements = $derived(trierDepartements(metaStore.meta?.departements ?? {}));
</script>

<select
  {id}
  class="champ"
  value={zone ?? ''}
  onchange={(e) => onchange(e.currentTarget.value || null)}
>
  <option value="">France entière</option>
  {#each departements as [code, nom] (code)}
    <option value={code}>{code} · {nom}</option>
  {/each}
  {#if zone !== null && !departements.some(([code]) => code === zone)}
    <option value={zone}>{zone}</option>
  {/if}
</select>

<script lang="ts">
  // Ligne dépliée sous un prénom de Top ou Tendances : le panneau « Les orthographes de… » de la
  // vue Courbes (PanneauGraphies), France entière. Toucher une orthographe ouvre sa courbe,
  // orthographes séparées.
  import { goto } from '$app/navigation';
  import { loadOrthographes } from '$lib/data';
  import type { GraphiesSexe, Sexe } from '$lib/data/types';
  import { souvenir } from '$lib/memoire.svelte';
  import { lienCourbe } from '$lib/url';
  import PanneauGraphies from './PanneauGraphies.svelte';

  interface Props {
    prenom: string;
    sexe: Sexe;
    /** La ligne est une famille K3 (orthographes regroupées) plutôt qu'une orthographe. */
    regroupe: boolean;
    colonnes: number;
    onfermer: () => void;
  }
  let { prenom, sexe, regroupe, colonnes, onfermer }: Props = $props();

  let charge = $state.raw<{ famille: string; donnees: GraphiesSexe } | null | undefined>();
  $effect(() => {
    charge = undefined;
    let actif = true;
    loadOrthographes(prenom, sexe, regroupe).then((r) => {
      if (actif) charge = r ?? null;
    });
    return () => (actif = false);
  });
</script>

<tr class="depli">
  <td colspan={colonnes}>
    {#if charge}
      <PanneauGraphies
        prenom={charge.famille}
        {sexe}
        donnees={charge.donnees}
        traces={[]}
        onajouter={(p) => goto(lienCourbe(p, sexe, null, souvenir('/'), false))}
        {onfermer}
      />
    {:else if charge === null}
      <p class="vide">Pas d’autre orthographe connue pour ce prénom.</p>
    {:else}
      <p class="vide">Chargement…</p>
    {/if}
  </td>
</tr>

<style>
  .depli td {
    white-space: normal;
    padding: 6px 0 12px;
    border-top: 0;
  }
  .vide {
    color: var(--ink-3);
    font-size: 13px;
    padding: 6px 4px;
  }
</style>

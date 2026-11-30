<script lang="ts">
  // Une seule bulle pour tous les prénoms de l'année (docs/SPEC.md §5.4).
  export interface LigneBulle {
    nom: string;
    couleur: number;
    autre: boolean;
    /** `null` = absent (moins de 3 naissances). */
    naissances: string | null;
    popularite: string | null;
    rang: string | null;
    pourDixMille: string | null;
    faible: boolean;
  }

  let { annee, lignes }: { annee: number; lignes: LigneBulle[] } = $props();
</script>

<div class="bulle" role="status">
  <div class="annee">{annee}</div>
  {#each lignes as l (l.nom + l.autre)}
    <div class="ligne" style="--c: var(--s{l.couleur})">
      <div class="r">
        <span class="nom"><i class:dash={l.autre}></i>{l.nom}</span>
        <span>{l.popularite === null ? 'absent' : `${l.popularite} × le prénom moyen`}</span>
      </div>
      <div class="r petit">
        {#if l.naissances === null}
          <span>moins de 3 naissances</span>
        {:else}
          <span
            >{l.naissances}{l.pourDixMille === null ? '' : ` · ${l.pourDixMille} pour 10 000`}</span
          >
          {#if l.rang !== null}<span>rang {l.rang}</span>{/if}
        {/if}
      </div>
      {#if l.faible}
        <div class="warn">effectif faible, popularité indicative</div>
      {/if}
    </div>
  {/each}
</div>

<style>
  .bulle {
    display: grid;
    gap: 6px;
    padding: 9px 11px;
    border-radius: 10px;
    background: var(--ink);
    color: var(--surface);
    font-size: 12.5px;
    line-height: 1.35;
    min-width: 200px;
    max-width: 320px;
  }
  .annee {
    font-weight: 600;
    font-size: 13px;
  }
  .ligne {
    display: grid;
    gap: 1px;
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
  i {
    width: 10px;
    height: 0;
    border-top: 3px solid var(--c);
    border-radius: 2px;
  }
  i.dash {
    border-top-style: dashed;
  }
  .petit {
    opacity: 0.75;
    font-size: 11.5px;
  }
  .warn {
    color: var(--s4);
    font-size: 11.5px;
  }
</style>

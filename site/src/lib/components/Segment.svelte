<script lang="ts" generics="T extends string">
  interface Props {
    nom: string;
    options: { valeur: T; nom: string }[];
    valeur: T | null;
    onchange: (valeur: T) => void;
  }
  let { nom, options, valeur, onchange }: Props = $props();
</script>

<div class="seg" role="group" aria-label={nom}>
  {#each options as o (o.valeur)}
    <button type="button" aria-pressed={o.valeur === valeur} onclick={() => onchange(o.valeur)}>
      {o.nom}
    </button>
  {/each}
</div>

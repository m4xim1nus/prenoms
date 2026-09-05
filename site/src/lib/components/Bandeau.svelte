<script lang="ts">
  // Règle dure PLAN §4.1 : aucune valeur sans millésime ni mention de l'arrondi.
  import { ATTRIBUTION, MENTION_ARRONDI } from '$lib/data/millesime';

  let { complement = '' }: { complement?: string } = $props();
</script>

<p class="bandeau">{ATTRIBUTION} {MENTION_ARRONDI} {complement}</p>

<style>
  .bandeau {
    font-size: 11.5px;
    line-height: 1.4;
    color: var(--ink-3);
    max-width: 62ch;
  }
</style>

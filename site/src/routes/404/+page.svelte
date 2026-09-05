<script lang="ts">
  // Page servie par Cloudflare Pages pour toute adresse inconnue (build/404.html).
  // Les JSON absents (prénom sans seau) restent des 404 lus par lib/data/index.ts.
</script>

<svelte:head>
  <title>Page introuvable — Prénoms</title>
</svelte:head>

<section class="introuvable">
  <h1>Page introuvable</h1>
  <p>Cette adresse ne correspond à aucune vue du site.</p>
  <p><a href="/">Revenir aux courbes</a></p>
</section>

<style>
  .introuvable {
    padding: 24px 0;
    max-width: 62ch;
  }
  h1 {
    font-size: 20px;
    margin: 0 0 8px;
  }
  p {
    margin: 0 0 8px;
    color: var(--ink-2);
  }
</style>

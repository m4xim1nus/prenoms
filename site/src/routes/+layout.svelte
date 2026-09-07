<script lang="ts">
  import '../app.css';
  import { page } from '$app/state';
  import Onglets from '$lib/components/Onglets.svelte';
  import Bandeau from '$lib/components/Bandeau.svelte';
  import { LICENCE, PAGE_INSEE, PAGE_LICENCE } from '$lib/data/millesime';
  import { memoriser, souvenir } from '$lib/memoire.svelte';
  import { parametresCourants } from '$lib/navigation';
  import { lienVue } from '$lib/url';

  let { children } = $props();

  // Chaque vue mémorise ses derniers paramètres (jamais pendant le prerender : effet client).
  $effect(() => {
    memoriser(page.url.pathname, page.url.search);
  });
</script>

<svelte:head>
  <meta
    name="description"
    content="125 ans de prénoms en France, d’après le fichier des prénoms de l’Insee : courbes, top d’une année, tendances, France entière ou par département."
  />
  <!-- Site pour la famille et les amis : pas d'indexation (décision de Max, phase 5). -->
  <meta name="robots" content="noindex" />
  <meta name="theme-color" content="#f2f4f6" media="(prefers-color-scheme: light)" />
  <meta name="theme-color" content="#13171c" media="(prefers-color-scheme: dark)" />
</svelte:head>

<div class="app">
  <header class="entete">
    <!-- L'édition Insee ne vit plus en haut de page (recette de Max du 07/09/2026) : le
         bandeau du pied la porte sur chaque page, règle dure PLAN §4.1. -->
    <div class="marque">
      <a href={lienVue(parametresCourants(), '/', souvenir('/'), page.url.pathname)}>Prénoms</a>
      <span>125 ans de prénoms en France</span>
    </div>
    <Onglets />
  </header>

  <main>
    {@render children()}
  </main>

  <footer class="pied">
    <Bandeau />
    <p class="liens">
      <a href="/methode">Méthode et limites</a>
      <span aria-hidden="true">·</span>
      <a href={PAGE_INSEE} rel="external">Fichier des prénoms, Insee</a>
      <span aria-hidden="true">·</span>
      <a href={PAGE_LICENCE} rel="external">{LICENCE}</a>
    </p>
  </footer>
</div>

<style>
  .app {
    max-width: 1120px;
    margin: 0 auto;
    padding: 16px 16px 40px;
    display: grid;
    gap: 20px;
    min-height: 100vh;
    grid-template-rows: auto 1fr auto;
  }
  .entete {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }
  .marque {
    display: flex;
    flex-direction: column;
    gap: 1px;
  }
  .marque a {
    font-size: 22px;
    font-weight: 600;
    font-variation-settings: 'opsz' 28;
    text-decoration: none;
    letter-spacing: -0.01em;
  }
  .marque span {
    font-size: 12.5px;
    color: var(--ink-2);
    letter-spacing: 0.01em;
  }
  .pied {
    display: grid;
    gap: 8px;
    border-top: 1px solid var(--hair);
    padding-top: 14px;
  }
  .liens {
    font-size: 12.5px;
    color: var(--ink-2);
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  @media (min-width: 760px) {
    .app {
      padding: 24px 20px 48px;
    }
  }
</style>

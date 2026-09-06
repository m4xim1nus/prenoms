<script lang="ts">
  // Les quatre vues. Pictogramme + libellé, cibles larges, barre fixe en bas
  // sur téléphone (recette du 05/09/2026 : la barre passait inaperçue), en
  // couleurs inversées, encre sur fond clair (recette du 06/09/2026 : les
  // vues restaient peu visibles). Le chrome reste neutre : aucune teinte de série.
  import { page } from '$app/state';
  import { souvenir } from '$lib/memoire.svelte';
  import { lienVue } from '$lib/url';
  import { parametresCourants } from '$lib/navigation';

  const vues = [
    { chemin: '/', nom: 'Courbes', trace: 'M3 17l5-7 4 4 9-10' },
    { chemin: '/top', nom: 'Top', trace: 'M4 20v-7h4v7M10 20V6h4v14M16 20v-10h4v10' },
    { chemin: '/tendances', nom: 'Tendances', trace: 'M3 17l6-6 4 4 8-8M15 7h6v6' },
    {
      chemin: '/global',
      nom: 'Global',
      trace: 'M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M3 12h18M12 3c-4 4-4 14 0 18M12 3c4 4 4 14 0 18'
    }
  ];
</script>

<nav class="onglets" aria-label="Vues">
  {#each vues as vue (vue.chemin)}
    <a
      href={lienVue(parametresCourants(), vue.chemin, souvenir(vue.chemin), page.url.pathname)}
      aria-current={page.url.pathname === vue.chemin ? 'page' : undefined}
    >
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d={vue.trace} /></svg>
      <span>{vue.nom}</span>
    </a>
  {/each}
</nav>

<style>
  .onglets {
    display: flex;
    gap: 2px;
    padding: 3px;
    border: 1px solid var(--ink);
    border-radius: 999px;
    background: var(--ink);
  }
  a {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    text-decoration: none;
    color: var(--surface);
    opacity: 0.82;
    font-size: 13.5px;
    font-weight: 500;
    padding: 6px 12px;
    border-radius: 999px;
    white-space: nowrap;
  }
  svg {
    width: 18px;
    height: 18px;
    flex: none;
    fill: none;
    stroke: currentColor;
    stroke-width: 2;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
  a[aria-current='page'] {
    background: var(--surface);
    color: var(--ink);
    opacity: 1;
  }
  /* Téléphone : barre fixe en bas (docs/SPEC.md §4.4, §5.5), pictogramme au-dessus du libellé. */
  @media (max-width: 759px) {
    .onglets {
      position: fixed;
      left: 10px;
      right: 10px;
      bottom: max(10px, env(safe-area-inset-bottom));
      z-index: 10;
      padding: 4px;
      border-radius: 20px;
      box-shadow: var(--shadow);
    }
    a {
      flex-direction: column;
      gap: 2px;
      padding: 7px 4px 5px;
      border-radius: 16px;
      font-size: 12px;
    }
    svg {
      width: 22px;
      height: 22px;
    }
  }
</style>

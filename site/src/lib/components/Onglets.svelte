<script lang="ts" module>
  /** Tracé de l'icône de la vue Courbes, repris par le bouton « Courbes › » de la vue Similaires. */
  export const ICONE_COURBES = 'M3 17l5-7 4 4 9-10';
</script>

<script lang="ts">
  // Les six vues (Idées depuis le cycle Aide au choix). Sur grand écran, une barre en ligne dans l'en-tête (encre
  // sur fond clair, recette du 06/09/2026). Sur téléphone, un bouton dans
  // l'en-tête porte le nom de la vue courante et ouvre la liste des vues
  // (maquette du cycle Jumeaux, décision de Max du 06/09/2026 : plus de barre
  // fixe en bas, le bas de l'écran revient au contenu). Ce bouton est à la
  // fois le titre de la vue et le sélecteur général : il porte le bleu
  // d'accent du site (`--s1`, celui du focus), pour se voir et ne pas se
  // confondre avec un sélecteur encre (recette de Max du 07/09/2026). Le
  // reste du chrome reste neutre.
  import { page } from '$app/state';
  import { souvenir } from '$lib/memoire.svelte';
  import { lienVue } from '$lib/url';
  import { parametresCourants } from '$lib/navigation';

  const vues = [
    { chemin: '/', nom: 'Courbes', trace: ICONE_COURBES },
    { chemin: '/top', nom: 'Top', trace: 'M4 20v-7h4v7M10 20V6h4v14M16 20v-10h4v10' },
    { chemin: '/tendances', nom: 'Tendances', trace: 'M3 17l6-6 4 4 8-8M15 7h6v6' },
    {
      chemin: '/global',
      nom: 'Global',
      trace: 'M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M3 12h18M12 3c-4 4-4 14 0 18M12 3c4 4 4 14 0 18'
    },
    {
      chemin: '/similaires',
      nom: 'Similaires',
      trace: 'M3 15c3-7 6-9 9-5s6 5 9-1M3 20c3-7 6-9 9-5s6 5 9-1'
    },
    {
      chemin: '/idees',
      nom: 'Idées',
      trace:
        'M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V16h5v-.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3'
    }
  ];
  const METHODE = {
    chemin: '/methode',
    nom: 'Méthode et limites',
    trace: 'M4 5h16M4 12h16M4 19h10'
  };

  let ouvert = $state(false);
  const courante = $derived(
    vues.find((v) => v.chemin === page.url.pathname) ??
      (page.url.pathname === METHODE.chemin ? METHODE : null)
  );
  // Toute navigation referme le menu.
  $effect(() => {
    void page.url.pathname;
    ouvert = false;
  });
  function clavier(e: KeyboardEvent) {
    if (e.key === 'Escape') ouvert = false;
  }
</script>

<svelte:window onkeydown={ouvert ? clavier : undefined} />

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

<div class="menu-tel">
  <button
    type="button"
    class="bouton"
    aria-expanded={ouvert}
    aria-controls="menu-vues"
    onclick={() => (ouvert = !ouvert)}
  >
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" /></svg>
    <span>{courante?.nom ?? 'Vues'}</span>
    <span class="visually-hidden">, ouvrir les vues</span>
  </button>
  {#if ouvert}
    <!-- Le voile ferme le menu ; le clavier a Échap. -->
    <div class="voile" aria-hidden="true" onclick={() => (ouvert = false)}></div>
    <nav id="menu-vues" class="menu" aria-label="Vues">
      {#each vues as vue (vue.chemin)}
        <a
          href={lienVue(parametresCourants(), vue.chemin, souvenir(vue.chemin), page.url.pathname)}
          aria-current={page.url.pathname === vue.chemin ? 'page' : undefined}
        >
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d={vue.trace} /></svg>
          <span>{vue.nom}</span>
        </a>
      {/each}
      <hr />
      <a
        href={METHODE.chemin}
        aria-current={page.url.pathname === METHODE.chemin ? 'page' : undefined}
      >
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d={METHODE.trace} /></svg>
        <span>{METHODE.nom}</span>
      </a>
    </nav>
  {/if}
</div>

<style>
  svg {
    flex: none;
    fill: none;
    stroke: currentColor;
    stroke-width: 2;
    stroke-linecap: round;
    stroke-linejoin: round;
  }

  /* Grand écran : la barre en ligne. */
  .onglets {
    display: flex;
    gap: 2px;
    padding: 3px;
    border: 1px solid var(--ink);
    border-radius: 999px;
    background: var(--ink);
  }
  .onglets a {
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
  .onglets svg {
    width: 18px;
    height: 18px;
  }
  .onglets a[aria-current='page'] {
    background: var(--surface);
    color: var(--ink);
    opacity: 1;
  }

  /* Téléphone : bouton + menu. */
  .menu-tel {
    display: none;
    position: relative;
  }
  /* Bleu d'accent, texte blanc : ni encre comme les sélecteurs, ni blanc comme les cartes. */
  .bouton {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    border: 1px solid var(--s1);
    background: var(--s1);
    color: #fff;
    box-shadow: 0 1px 3px rgba(42, 120, 214, 0.35);
    border-radius: 999px;
    padding: 7px 14px 7px 11px;
    font-size: 13.5px;
    font-weight: 500;
  }
  .bouton svg {
    width: 18px;
    height: 18px;
  }
  .voile {
    position: fixed;
    inset: 0;
    z-index: 20;
    background: rgba(27, 36, 48, 0.45);
  }
  .menu {
    position: absolute;
    top: calc(100% + 8px);
    right: 0;
    z-index: 30;
    min-width: 230px;
    background: var(--surface);
    border: 1px solid var(--hair);
    border-radius: 18px;
    padding: 8px;
    display: grid;
    gap: 2px;
    box-shadow: var(--shadow);
  }
  .menu a {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 11px 12px;
    border-radius: 14px;
    text-decoration: none;
    font-size: 15px;
    font-weight: 500;
  }
  .menu svg {
    width: 22px;
    height: 22px;
  }
  .menu a[aria-current='page'] {
    background: var(--s1);
    color: #fff;
  }
  .menu hr {
    border: 0;
    border-top: 1px solid var(--hair);
    margin: 4px 8px;
  }
  @media (max-width: 759px) {
    .onglets {
      display: none;
    }
    .menu-tel {
      display: block;
    }
  }
</style>

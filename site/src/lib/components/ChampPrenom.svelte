<script lang="ts">
  // Autocomplétion (docs/FONCTIONS.md §5) : index national par première lettre,
  // recherche insensible à la casse et aux accents, classée par effectif cumulé
  // du sexe choisi (Entrée prend la première : « lou » côté filles → Louise).
  import { capitaliser } from '$lib/casse';
  import { loadIndex } from '$lib/data';
  import type { EntreeIndex, Sexe } from '$lib/data/types';
  import { entier } from '$lib/format';
  import { normaliser } from '$lib/normalise';

  interface Props {
    /** Sexe choisi : classe les propositions par son effectif ; `null` = effectif cumulé. */
    sexe?: Sexe | null;
    /** Prénoms déjà sur la courbe (non proposés). */
    exclus: string[];
    plein: boolean;
    /** Invite du champ (la vue Similaires remplace le prénom, elle n'en ajoute pas). */
    invite?: string;
    onchoisir: (entree: EntreeIndex) => void;
  }
  let { sexe = null, exclus, plein, invite = '+ Ajouter un prénom…', onchoisir }: Props = $props();

  /** Effectif cumulé servant au classement, selon le sexe choisi. */
  function poids([, g, f]: EntreeIndex): number {
    return sexe === '1' ? g : sexe === '2' ? f : g + f;
  }

  const MAX_PROPOSITIONS = 8;

  let texte = $state('');
  let propositions = $state<EntreeIndex[]>([]);
  let actif = $state(-1);
  let ouvert = $state(false);
  let jeton = 0;
  /** Recherche en cours, pour qu'une validation immédiate l'attende. */
  let recherche: Promise<void> = Promise.resolve();

  function chercher(saisie: string) {
    recherche = chercherMaintenant(saisie);
  }
  async function chercherMaintenant(saisie: string) {
    const norm = normaliser(saisie.trim());
    const mon = ++jeton;
    if (!norm) {
      propositions = [];
      return;
    }
    const index = await loadIndex(norm);
    if (mon !== jeton) return;
    propositions = index
      .filter(([p]) => normaliser(p).startsWith(norm) && !exclus.includes(p))
      .sort((a, b) => poids(b) - poids(a)) // tri stable : à égalité, l'ordre de l'index (cumul)
      .slice(0, MAX_PROPOSITIONS);
    actif = propositions.length ? 0 : -1;
    ouvert = true;
  }

  function choisir(entree: EntreeIndex) {
    onchoisir(entree);
    texte = '';
    propositions = [];
    ouvert = false;
  }

  /**
   * Entrée, ou « OK » du clavier du téléphone : ajoute la proposition active,
   * sinon la première. Passe par la soumission du formulaire, plus fiable que
   * `keydown` avec les claviers virtuels (recette du 05/09/2026).
   */
  async function valider(e: SubmitEvent) {
    e.preventDefault();
    await recherche;
    if (!propositions.length) return;
    choisir(propositions[actif >= 0 ? actif : 0]);
  }

  function clavier(e: KeyboardEvent) {
    if (!propositions.length) return;
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      actif = (actif + 1) % propositions.length;
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      actif = (actif - 1 + propositions.length) % propositions.length;
    } else if (e.key === 'Escape') {
      ouvert = false;
    }
  }

  function sexes([, g, f]: EntreeIndex): string {
    return g && f ? 'garçons et filles' : g ? 'garçons' : 'filles';
  }
</script>

<form class="champ-prenom" onsubmit={valider}>
  <label class="visually-hidden" for="prenom">Ajouter un prénom</label>
  <input
    id="prenom"
    class="champ"
    type="text"
    autocomplete="off"
    autocapitalize="off"
    spellcheck="false"
    enterkeyhint="done"
    placeholder={plein ? 'Huit prénoms au plus' : invite}
    disabled={plein}
    bind:value={texte}
    oninput={() => chercher(texte)}
    onfocus={() => (ouvert = propositions.length > 0)}
    onblur={() => setTimeout(() => (ouvert = false), 150)}
    onkeydown={clavier}
    role="combobox"
    aria-expanded={ouvert}
    aria-controls="propositions"
    aria-activedescendant={actif >= 0 ? `proposition-${actif}` : undefined}
  />
  {#if ouvert && texte.trim()}
    <ul id="propositions" class="propositions carte" role="listbox">
      {#each propositions as entree, i (entree[0])}
        <!-- svelte-ignore a11y_click_events_have_key_events -->
        <!-- Le clavier (flèches, Entrée, Échap) est géré par le champ, motif combobox. -->
        <li
          id="proposition-{i}"
          role="option"
          aria-selected={i === actif}
          class:actif={i === actif}
          onpointerdown={(e) => e.preventDefault()}
          onclick={() => choisir(entree)}
        >
          <span class="nom">{capitaliser(entree[0])}</span>
          <span class="detail">{sexes(entree)} · {entier(entree[1] + entree[2])}</span>
        </li>
      {:else}
        <li class="vide">Aucun prénom Insee ne correspond.</li>
      {/each}
    </ul>
  {/if}
</form>

<style>
  .champ-prenom {
    position: relative;
  }
  .propositions {
    position: absolute;
    z-index: 5;
    left: 0;
    right: 0;
    top: calc(100% + 4px);
    margin: 0;
    padding: 4px;
    list-style: none;
    box-shadow: var(--shadow);
    max-height: 40vh;
    overflow-y: auto;
  }
  li {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
    padding: 7px 10px;
    border-radius: 8px;
    cursor: pointer;
  }
  li.actif {
    background: var(--chip);
  }
  li.vide {
    color: var(--ink-2);
    cursor: default;
    font-size: 13.5px;
  }
  .nom {
    font-weight: 500;
    font-size: 15px;
  }
  .detail {
    font-size: 12.5px;
    color: var(--ink-2);
    white-space: nowrap;
  }
</style>

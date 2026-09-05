// Derniers paramètres de chaque vue (recette du 05/09/2026) : les onglets y
// ramènent telle qu'on l'a quittée, les prénoms des courbes compris. Mémoire de
// session, jamais dans l'URL partagée ; `sessionStorage` survit au rechargement.
import { browser } from '$app/environment';

const CLE = 'prenoms:vues';

function initial(): Record<string, string> {
  if (!browser) return {};
  try {
    return JSON.parse(sessionStorage.getItem(CLE) ?? '{}') as Record<string, string>;
  } catch {
    return {};
  }
}

/** Chemin de la vue → chaîne de requête (`?p=…`), lu par les onglets. */
export const souvenirs = $state<Record<string, string>>(initial());

export function memoriser(chemin: string, recherche: string): void {
  if (souvenirs[chemin] === recherche) return;
  souvenirs[chemin] = recherche;
  try {
    sessionStorage.setItem(CLE, JSON.stringify($state.snapshot(souvenirs)));
  } catch {
    // stockage indisponible : la mémoire reste en page
  }
}

export function souvenir(chemin: string): URLSearchParams {
  return new URLSearchParams(souvenirs[chemin] ?? '');
}

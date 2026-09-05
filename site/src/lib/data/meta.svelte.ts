// `meta.json` partagé par toutes les vues : chargé une fois dans le navigateur.

import { browser } from '$app/environment';
import { loadMeta } from './index';
import type { Meta } from './types';

export const metaStore = $state<{ meta?: Meta; erreur?: string }>({});

let demande = false;

/** À appeler depuis un composant : déclenche le chargement la première fois. */
export function assurerMeta(): void {
  if (demande || !browser) return;
  demande = true;
  loadMeta().then(
    (m) => (metaStore.meta = m),
    (e: Error) => (metaStore.erreur = e.message)
  );
}

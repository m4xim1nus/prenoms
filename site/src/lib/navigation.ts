// Accès à l'état de l'URL et navigation (docs/SPEC.md §4.2).
// Les pages sont prérendues sans paramètres : `url.searchParams` n'est lisible
// que dans le navigateur, d'où la garde `browser`. Les fonctions pures de
// lecture/écriture des paramètres sont dans `url.ts` (testées).

import { browser } from '$app/environment';
import { goto } from '$app/navigation';
import { page } from '$app/state';

const VIDE = new URLSearchParams();

/** Paramètres de l'URL courante (vides pendant le prerender). À lire dans un `$derived`. */
export function parametresCourants(): URLSearchParams {
  return browser ? page.url.searchParams : VIDE;
}

/** Remplace les paramètres de l'URL courante sans recharger, sans perdre le focus ni le défilement. */
export function naviguer(params: URLSearchParams): Promise<void> {
  const q = params.toString();
  const url = q ? `${page.url.pathname}?${q}` : page.url.pathname;
  return goto(url, { replaceState: true, keepFocus: true, noScroll: true });
}

/** Copie l'URL courante dans le presse-papiers ; `false` si le navigateur refuse. */
export async function copierLien(): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(location.href);
    return true;
  } catch {
    return false;
  }
}

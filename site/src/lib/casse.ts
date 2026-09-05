// Casse d'affichage (docs/SPEC.md §5.2) : majuscule initiale et après espace,
// tiret ou apostrophe, minuscules ailleurs. Les clés (URL, fichiers, index)
// restent en forme Insee (majuscules accentuées).

export function capitaliser(prenom: string): string {
  return prenom.toLowerCase().replace(/(^|[\s\-'’])(\p{L})/gu, (_, avant, lettre: string) => {
    return avant + lettre.toUpperCase();
  });
}

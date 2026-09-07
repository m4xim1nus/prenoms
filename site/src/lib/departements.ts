// Ordre des départements dans les listes : 01 … 19, 2A, 2B, 21 … 95, puis
// l'outre-mer 971 … 976. `meta.json` les livre dans cet ordre, mais un objet
// JavaScript passe ses clés « entières » (10 … 976) devant les autres (01 … 09,
// 2A, 2B) : d'où ce tri explicite (retour de Max, 07/09/2026).

/** Clé de tri d'un code : son numéro, la Corse entre 19 et 21. */
export function rangDepartement(code: string): number {
  if (code === '2A') return 20.1;
  if (code === '2B') return 20.2;
  return Number(code);
}

/** Les couples (code, nom) dans l'ordre des départements. */
export function trierDepartements(departements: Record<string, string>): [string, string][] {
  return Object.entries(departements).sort(([a], [b]) => rangDepartement(a) - rangDepartement(b));
}

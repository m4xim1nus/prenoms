// Hachage des prénoms en seaux : crc32 (zlib) du prénom encodé en UTF-8,
// identique à pipeline/prenoms_pipeline/hashing.py. Vecteurs docs/SPEC.md §2.

export const SEAUX_NAT = 256;
export const SEAUX_DPT = 32;

const TABLE = new Uint32Array(256);
for (let n = 0; n < 256; n++) {
  let c = n;
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  TABLE[n] = c >>> 0;
}

const encodeur = new TextEncoder();

/** crc32 non signé du prénom tel que l'Insee l'écrit (majuscules accentuées). */
export function crc32(prenom: string): number {
  let crc = 0xffffffff;
  for (const octet of encodeur.encode(prenom)) crc = TABLE[(crc ^ octet) & 0xff] ^ (crc >>> 8);
  return (crc ^ 0xffffffff) >>> 0;
}

/** Numéro de seau du prénom parmi `n`. */
export function seau(prenom: string, n: number): number {
  return crc32(prenom) % n;
}

/** Nom de fichier du seau : deux chiffres hexadécimaux (`00`…`ff` pour 256, `00`…`1f` pour 32). */
export function nomSeau(i: number, n: number): string {
  const largeur = Math.max(2, (n - 1).toString(16).length);
  return i.toString(16).padStart(largeur, '0');
}

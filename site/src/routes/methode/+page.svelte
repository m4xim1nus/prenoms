<script lang="ts">
  // Méthode et limites (docs/SPEC.md §4.5, FONCTIONS §3, SOURCES.md).
  import { LICENCE, MILLESIME, PAGE_INSEE, PAGE_LICENCE } from '$lib/data/millesime';
</script>

<svelte:head>
  <title>Méthode et limites — Prénoms</title>
</svelte:head>

<article class="methode">
  <h1>Méthode et limites</h1>

  <section id="source">
    <h2>La source</h2>
    <p>
      Toutes les valeurs du site viennent du
      <a href={PAGE_INSEE} rel="external">fichier des prénoms de l’Insee</a>, édition {MILLESIME}
      (naissances de 1900 à {MILLESIME}), publié sous
      <a href={PAGE_LICENCE} rel="external">{LICENCE}</a>. Le site ne fait que lire ce fichier :
      aucune estimation, aucun lissage. Un nouveau millésime recalcule tout ; aucune valeur n’est
      affichée sans son millésime.
    </p>
    <p>
      L’Insee ne diffuse un prénom, pour un sexe, une année et une zone, que s’il a été donné
      <b>au moins 3 fois</b>, et <b>arrondit les effectifs au multiple de 5</b> (minimum 5). Un prénom
      absent une année a donc été donné moins de 3 fois : le site l’écrit « absent » et le pose sur une
      ligne plancher sous les courbes, jamais à zéro. Le rang est celui de l’Insee, calculé sur les effectifs
      non arrondis ; deux prénoms peuvent afficher le même effectif avec des rangs différents.
    </p>
  </section>

  <section id="popularite">
    <h2>La popularité</h2>
    <p>
      Le nombre de naissances d’un prénom se compare mal d’une époque à l’autre : en 1900 le fichier
      compte quelques centaines de prénoms, en {MILLESIME} plusieurs milliers, pour à peu près autant
      de naissances. Le prénom « moyen » reçoit donc dix fois moins de naissances aujourd’hui qu’il y
      a un siècle (la <a href="/global">vue globale</a> le montre).
    </p>
    <p>
      La <b>popularité</b> rapporte chaque prénom au prénom moyen de son année, de son sexe et de sa zone
      :
    </p>
    <pre>popularité = naissances du prénom ÷ (naissances du fichier ÷ nombre de prénoms diffusés)</pre>
    <p>
      Un « prénom » réunit ses orthographes qui ne diffèrent que par les accents ou la ponctuation (<a
        href="#orthographes">voir plus bas</a
      >) : on compte les naissances et les prénoms diffusés après ce regroupement.
    </p>
    <p>
      Lecture : <b>1 = le prénom moyen de l’année</b> ;
      <b>100 = donné cent fois plus que le prénom moyen</b>. Louise en {MILLESIME} vaut 71 ; Marie en
      1950, 103 ; Marie en {MILLESIME}, 12. Le numéro un de l’année reste entre 70 et 160 de 1946 à
      {MILLESIME}, alors que sa part des naissances est divisée par six.
    </p>
    <p>Ses limites, à garder en tête :</p>
    <ul>
      <li>
        Le nombre de prénoms diffusés dépend du seuil de 3. Quand les naissances reculent, il recule
        un peu et la popularité des grands prénoms monte mécaniquement (de l’ordre de 6 % entre 2022
        et {MILLESIME} chez les filles).
      </li>
      <li>
        <b>Dans un département</b>, le seuil s’applique localement : le nombre de prénoms diffusés y
        est bien plus petit, et la popularité y est calculée par rapport au prénom moyen du
        département. Une popularité départementale <b>ne se compare pas</b> à la popularité nationale
        du même prénom, et elle est plus bruitée dans les petits départements.
      </li>
      <li>
        <b>Sous 20 naissances</b>, l’arrondi au multiple de 5 pèse au moins ± 12,5 % : l’info-bulle
        dit « effectif faible, popularité indicative ». La courbe, elle, reste un trait continu pour
        ne pas trouer la série.
      </li>
      <li>
        Sur les courbes, l’info-bulle donne aussi « pour 10 000 » : le nombre de naissances du
        prénom pour 10 000 naissances du fichier, du même sexe et de la même année.
      </li>
      <li>
        Dans les <a href="/tendances">tendances</a>, la variation est le rapport de deux
        popularités. Sur une fenêtre courte c’est presque le rapport des parts de naissances ; sur
        une fenêtre longue, elle intègre aussi la multiplication des prénoms.
      </li>
    </ul>
  </section>

  <section id="orthographes">
    <h2>Les orthographes</h2>
    <p>
      Le fichier de l’Insee écrit chaque orthographe à part, et une partie des différences vient de
      la saisie, pas du choix des parents : la part des naissances écrites avec un accent tombe de
      10 % en 2009 à 9 % en 2010, puis remonte à 17 % en 2012. Clément s’écrit Clement pendant deux
      ans, Léa Lea ; Jérôme s’écrit surtout Jerome jusqu’aux années 2000.
    </p>
    <p>
      Le site réunit donc partout les orthographes qui ne diffèrent que par <b
        >les accents, un tiret, une espace ou une apostrophe</b
      > (Jérôme et Jerome, Léo-Paul et Léopaul) : leurs naissances s’additionnent, sous l’orthographe
      la plus donnée depuis 2012.
    </p>
    <p>
      Sur les courbes, en France entière, le réglage <b>Orthographes : regroupées</b> va plus loin :
      il réunit aussi les orthographes qui ne diffèrent que par
      <b>leur orthographe et se prononcent pareil</b> : un h muet (Anna, Hanna), un y pour un i (Kylian,
      Kilian), une lettre doublée (Mattéo, Matéo), ph pour f (Raphaël, Rafael), c, ck ou qu pour k (Karine,
      Carine ; Mickaël, Michael), au pour o (Laura, Lora), un e final muet (Aurèle, Aurel, Orel). La règle
      est mécanique : elle peut réunir deux prénoms qu’une famille tient pour différents, ou en laisser
      deux séparés (Céline, Séline), c’est pourquoi elle reste un choix et non le défaut. Le bouton «
      5 orthographes » de la légende montre la part de chacune dans le temps.
    </p>
    <p>
      La vue <a href="/global">Globale</a> reprend ce réglage et ajoute, en France entière, deux
      mesures. <b>Orthographes en plus</b> : pour 100 prénoms (orthographes regroupées), combien
      d’orthographes diffusées s’y ajoutent, c’est-à-dire le nombre d’orthographes diffusées moins
      le nombre de prénoms, rapporté au nombre de prénoms.
      <b>Une autre orthographe que la principale</b>
      : parmi les naissances d’une année, la part de celles qui n’ont pas l’orthographe la plus donnée
      <em>cette année-là</em> dans leur prénom ; une orthographe peut donc être « principale » une année
      et plus la suivante. Ces deux mesures sont des minimums : une orthographe donnée moins de 3 fois
      n’y figure pas, et la hausse reste visible (un peu plus faible) quand on ignore les orthographes
      sous 20 naissances.
    </p>
    <ul>
      <li>
        Regrouper change le prénom moyen : il y a moins de prénoms diffusés, donc la popularité de
        <b>tous</b> les prénoms baisse, même sans autre orthographe (Louise en {MILLESIME} : 71 avec les
        orthographes séparées, 46 regroupées).
      </li>
      <li>
        Les effectifs d’une famille additionnent des effectifs arrondis au multiple de 5, et une
        orthographe donnée moins de 3 fois une année n’y figure pas : c’est un minimum.
      </li>
      <li>
        Le rang d’une famille est calculé par le site (effectif, puis meilleur rang Insee de ses
        orthographes) ; sans regroupement à faire, c’est le rang Insee.
      </li>
    </ul>
  </section>

  <section id="couverture">
    <h2>Avant 1946, le fichier est incomplet</h2>
    <p>
      Le fichier des prénoms ne couvre qu’une partie des naissances des premières décennies : 49 %
      en 1901, 77 % en 1920, 91 % en 1940, puis à peu près toutes de 1946 à 1993, et de 92 à 96 %
      depuis (l’Insee ne diffuse pas les prénoms trop rares). Les courbes de naissances d’avant 1946
      sont donc sous-estimées ; la popularité, elle, ne dépend que des parts internes au fichier et
      reste définie, mais avec la même réserve.
    </p>
    <p>
      La couverture affichée dans la vue globale rapporte les naissances du fichier (France entière)
      aux naissances vivantes de l’état civil en métropole (Insee, séries longues, tableau T35,
      1901-2024). Après 1994, elle est de ce fait surestimée d’environ 4 %.
    </p>
  </section>

  <section id="geographie">
    <h2>Géographie</h2>
    <p>
      Le site propose la France entière et les 101 départements, dans leur géographie actuelle
      appliquée rétroactivement par l’Insee (la Corse en 2A et 2B, les départements d’outre-mer,
      Mayotte à partir de 2012). Les régions ne sont pas proposées.
    </p>
    <p>
      La somme des départements ne redonne pas le total national : la longue traîne des prénoms
      rares n’est diffusée qu’au niveau national. Selon le sexe et l’année, les départements
      totalisent de 73 % à 98 % des naissances nationales du fichier.
    </p>
  </section>

  <section id="planchers">
    <h2>Planchers</h2>
    <ul>
      <li>
        <b>Tendances</b> : ne sont classés que les prénoms d’au moins 20 naissances à l’année de début
        et 50 à l’année de fin en France (10 puis 20 dans un département ; l’inverse pour les baisses).
        Les prénoms apparus ou trop rares au début sont listés sous le tableau, pas cachés.
      </li>
      <li>
        <b>Top</b> : 20, 50 ou 200 prénoms en France, 10, 20 ou 100 dans un département.
      </li>
      <li><b>Courbes</b> : huit prénoms au plus, une couleur par prénom.</li>
      <li><b>Similaires</b> : huit voisins par liste, une couleur par voisin.</li>
      <li><b>Popularité indicative</b> sous 20 naissances (voir plus haut).</li>
    </ul>
  </section>

  <section id="similaires">
    <h2>Les prénoms similaires</h2>
    <p>
      La vue <a href="/similaires">Similaires</a> donne, pour un prénom et un sexe, deux listes de
      huit prénoms <b>du même sexe</b>, calculées sur la <b>France entière</b> à partir des courbes de
      popularité (en logarithme, une année absente comptée comme 2 naissances) :
    </p>
    <ul>
      <li>
        <b>Même courbe</b> : les prénoms dont la popularité a été la plus proche de celle du prénom, année
        par année, depuis 1900 (écart quadratique moyen entre les deux courbes en log). Ils ont été donnés
        à peu près autant, au même moment : le niveau compte, pas seulement la forme.
      </li>
      <li>
        <b>Même rythme</b> : les prénoms dont la popularité a monté et baissé en même temps (corrélation
        entre les deux courbes), quel que soit leur niveau. Un prénom rare peut y côtoyer un très grand.
      </li>
    </ul>
    <p>
      Les listes ne sont pas symétriques : qu’Alice soit voisine de Louise n’implique pas l’inverse,
      les grands prénoms étant voisins de beaucoup de petits. Les prénoms rares ont des voisins
      rares, et leurs deux listes se ressemblent souvent. Les voisins sont calculés une fois pour
      toutes par le pipeline, sur le millésime affiché (détail dans <code>docs/JUMEAUX.md</code> du dépôt).
    </p>
  </section>

  <section id="idees">
    <h2>Les idées de prénoms</h2>
    <p>
      La vue <a href="/idees">Idées</a> part d’un catalogue par sexe, France entière : tous les
      prénoms donnés en 2025 et tous ceux qui ont atteint 20 naissances une année (4 823 pour les
      garçons, 5 223 pour les filles). Les orthographes qui <b>se prononcent pareil</b> y comptent ensemble,
      sous l’orthographe la plus donnée depuis 2012 chez ce sexe : la question « est-il rare ? » porte
      sur le prénom entendu, pas sur une graphie.
    </p>
    <ul>
      <li>
        <b>Vos prénoms</b> : la liste se classe par ressemblance de leur histoire. On compare la popularité
        par tranches de cinq ans depuis 1901 (en log), une fois retirée sa moyenne : deux prénoms qui
        ont monté et baissé de la même façon se ressemblent, même si l’un est dix fois plus donné que
        l’autre (le niveau, c’est le filtre des naissances qui le règle). Avec plusieurs prénoms, un prénom
        proche de l’un d’eux compte, proche de plusieurs il passe devant. Ce n’est ni le son ni l’origine
        du prénom : c’est son destin.
      </li>
      <li>
        <b>Naissances en 2025</b> : très rare (5 à 19), rare (20 à 49), peu courant (50 à 199), courant
        (200 à 999), très courant (1 000 et plus), ou absent (moins de 3).
      </li>
      <li>
        <b>Tendance</b> : popularité moyenne de 2023-2025 contre 2018-2020 ; en hausse ou en baisse au-delà
        d’un facteur 1,5, à partir de 20 naissances en 2025. La popularité met la natalité de côté.
      </li>
      <li>
        <b>Intemporel</b> : jamais moins d’un tiers du prénom moyen d’une décennie depuis 1900, et
        jamais plus de vingt fois d’écart entre deux décennies (Paul, Charles, Hélène, Claire).
        <b>De retour</b> : plus donné que le prénom moyen avant 1950 et aujourd’hui, au moins dix
        fois moins entre 1960 et 1999 (Jules, Léon, Louise, Rose). <b>Nouveau</b> : jamais 20
        naissances une année avant 1990. <b>En décollage</b> : popularité au moins deux fois celle d’il
        y a cinq ans, entre 50 et 999 naissances en 2025, et déjà au moins 10 par an il y a cinq ans (Isaïah,
        Emilio, Albane, Billie).
      </li>
      <li>
        <b>Pas à la mode dans les années…</b> : écarte les 100 prénoms les plus donnés de la décennie.
      </li>
      <li>
        <b>Typique d’un département</b> : le département où le prénom est le plus sur-représenté depuis
        1990, s’il y est au moins trois fois plus donné qu’en moyenne et y compte au moins 50 naissances
        (Nolwenn dans le Finistère, Guilhem dans les Pyrénées-Orientales).
      </li>
    </ul>
    <p>
      Les chiffres et les seuils ont été choisis sur les données réelles (détail dans
      <code>docs/CHOIX.md</code> du dépôt).
    </p>
  </section>

  <section id="carte">
    <h2>La carte d’identité</h2>
    <p>
      Dans la vue Courbes, France entière, « Carte d’identité » résume l’histoire d’un prénom, ses
      orthographes qui se prononcent pareil comptées ensemble. Une carte existe pour les prénoms
      donnés au moins 20 fois une même année : en dessous, un pic ne veut rien dire.
    </p>
    <ul>
      <li>
        <b>Au plus haut</b> : l’année où la popularité, lissée sur cinq ans, est la plus forte. Le lissage
        évite qu’un arrondi à 5 près décide de l’année.
      </li>
      <li>
        <b>Montée, descente</b> : le nombre d’années pour passer de la moitié du pic au pic, puis du
        pic à la moitié. La moitié des prénoms mettent 9 ans à monter et 11 ans à redescendre.
        <b>Feu de paille</b>
        : monté et retombé en 15 ans ou moins, comme un prénom sur cinq environ (Kevin, Nathalie, Sébastien)
        ; <b>durable</b> : au moins 40 ans au-dessus de la moitié de son pic (Jean, Pierre, Anne) ; ces
        deux mots ne sont posés que sur un pic d’au moins 100 naissances.
      </li>
      <li>
        <b>Deux époques</b> : deux sommets au-dessus du prénom moyen, séparés par un creux au moins dix
        fois plus bas que les deux (Jules, Louise, mais aussi Julie ou Pauline, revenues dans les années
        1980).
      </li>
      <li>
        <b>Génération</b> : les années où le nombre d’enfants nés depuis 1900 sous ce prénom atteint le
        quart, la moitié et les trois quarts du total. Ce n’est pas l’âge des personnes vivantes : le
        fichier ne connaît pas les décès.
      </li>
      <li>
        <b>Où on le donne</b> : jusqu’à trois départements où le prénom est au moins trois fois plus donné
        qu’en moyenne depuis 1990 (même règle que le département typique des Idées).
      </li>
      <li>
        <b>Origine du mot</b> : la phrase d’étymologie du
        <a href="https://fr.wiktionary.org/" target="_blank" rel="noopener noreferrer"
          >Wiktionnaire</a
        >
        (licence CC BY-SA 4.0), citée telle quelle, avec un lien vers la page. Le site ne classe pas les
        prénoms par origine : le Wiktionnaire renseigne bien moins les prénoms bretons ou turcs que les
        autres, va plus ou moins loin dans l’étymologie d’une page à l’autre, et confond parfois un prénom
        avec une ville. Un filtre par origine aurait fait de ces trous un tri. Et l’origine d’un mot ne
        dit rien des personnes qui le portent. Le site ne dit rien non plus du milieu social : aucune
        source ouverte ne le permet sans caricature.
      </li>
    </ul>
    <p>
      Les définitions et les seuils ont été choisis sur les données réelles (détail dans
      <code>docs/CARTE.md</code> du dépôt).
    </p>
  </section>

  <section id="plus-loin">
    <h2>Pour aller plus loin</h2>
    <ul>
      <li>
        Le blog de <a href="https://coulmont.com/blog/" target="_blank" rel="noopener noreferrer"
          >Baptiste Coulmont</a
        >, sociologue des prénoms, et son livre <i>Sociologie des prénoms</i> (La Découverte).
      </li>
      <li>
        Hahn &amp; Bentley (2003), <i
          >Drift as a mechanism for cultural change: an example from baby names</i
        > : la mode des prénoms ressemble à une dérive au hasard.
      </li>
      <li>
        Berger &amp; Le Mens (2009), <i
          >How adoption speed affects the abandonment of cultural tastes</i
        > : ce qui monte vite redescendrait vite (le « feu de paille »). Sur les prénoms français depuis
        1900, le lien est faible : la durée de la montée dit peu de celle de la descente.
      </li>
      <li>
        Newberry &amp; Plotkin (2022), <i>Measuring frequency-dependent selection in culture</i> : comment
        le fait d’être déjà courant freine ou pousse un prénom.
      </li>
    </ul>
  </section>

  <section id="mise-a-jour">
    <h2>Mise à jour</h2>
    <p>
      L’Insee publie une nouvelle édition chaque année. Le site est alors reconstruit entièrement à
      partir du nouveau fichier, dont l’adresse et la somme de contrôle sont consignées ; le
      millésime affiché change en même temps que toutes les valeurs.
    </p>
    <p>
      Le site est statique, sans compte ni suivi : les fichiers de données sont chargés par le
      navigateur au fur et à mesure, et l’adresse de la page contient tout ce qu’il faut pour la
      partager.
    </p>
  </section>
</article>

<style>
  .methode {
    max-width: 66ch;
    display: grid;
    gap: 22px;
  }
  section {
    display: grid;
    gap: 10px;
    scroll-margin-top: 16px;
  }
  p,
  li {
    font-size: 15px;
    line-height: 1.55;
    color: var(--ink-2);
  }
  b {
    color: var(--ink);
    font-weight: 600;
  }
  ul {
    margin: 0;
    padding-left: 20px;
    display: grid;
    gap: 6px;
  }
  code {
    font-size: 13px;
    background: var(--chip);
    padding: 1px 5px;
    border-radius: 6px;
  }
  pre {
    margin: 0;
    padding: 10px 12px;
    background: var(--chip);
    border-radius: 10px;
    font-size: 13px;
    white-space: pre-wrap;
    color: var(--ink);
  }
</style>

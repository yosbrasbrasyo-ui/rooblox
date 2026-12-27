# REDPOULL × ROBLOX — Direction artistique + prompts
Vidéo : « Roblox : sur 10 $ dépensés, le créateur touche 2 $ » · variante de chaîne **VERT**

Ce fichier sert à trois choses :
- (A) les règles visuelles de la vidéo, que le montage suit ;
- (B) un prompt maître à coller dans ChatGPT / GPT Image (ou vidIQ) pour créer les illustrations ;
- (C) des prompts de clips vidéo animés.

Les prompts d'image sont en anglais, parce que les modèles d'image les suivent mieux en anglais.

---

## A. L'ADN visuel en une phrase
**Une enquête de nuit dans un monde en blocs.** On garde le style Redpoull de ton extrait :
- fond bleu nuit ;
- texte blanc Montserrat avec le mot-clé en VERT ;
- avatar néon rond en bas à gauche ;
- cadres à coins verts.

On y ajoute le langage visuel de Roblox, sans copier aucun jeu :
- des **cubes à picots** (« studs ») ;
- un **sol quadrillé** (« baseplate ») ;
- des **personnages en blocs** (tête cube, torse, bras, jambes) ;
- des **pièces hexagonales dorées** pour l'argent.

La Partie 1 (L'ARGENT) est saturée, brillante, « jouet en plastique ». La Partie 2 (LA CHUTE) reprend les mêmes blocs, mais froids, désaturés, avec des fissures et du rouge.

### Palette (hex)
| Rôle | Couleur | Usage |
|---|---|---|
| Fond nuit 1 | `#070B17` | base de tous les écrans |
| Fond nuit 2 | `#101A3A` | dégradé, halos |
| **Vert Redpoull** | `#2CFA3E` | mot-clé, chiffres « vrais », coins des cadres, cochés ✓ |
| Rouge alerte | `#FF3B3B` | part prise par Roblox, pertes, tampons, « 2,13 $ » |
| Or Robux | `#FFC531` → `#E89B0C` | pièces, argent, billets |
| Bleu plateforme | `#3AA0FF` | sol quadrillé, ciel « jeu », éléments Roblox neutres |
| Blanc | `#FFFFFF` | texte principal |
| Gris info | `#9AA3B8` | sources, petites mentions |
| Partie 2 | même palette, saturation −35 %, fond `#05070F`, vignette forte, accents rouges | |

Une seule couleur de chaîne par vidéo : **VERT**. Jamais de rose ici.

### Typographie
- **Montserrat Black** pour les gros chiffres (180–320 px en 1080p), avec une lueur verte ou rouge légère et une ombre portée.
- **Montserrat ExtraBold**, en MAJUSCULES, pour les légendes de 2 à 5 mots, avec un seul mot-clé en vert.
  - Ce ne sont jamais les sous-titres de la voix : ce sont des **mots-clés**, comme dans ton extrait.
- Petites étiquettes en haut à gauche, du type « • PARTIE 1 — L'ARGENT » ou « • SOURCE : 10-K ROBLOX 2025 », en Montserrat Bold 26 px, dans une pastille sombre.
- Les sources des chiffres apparaissent en bas à droite, en gris, en petit, pendant 3 s.

### Mise en page 1920×1080
- **Avatar** (pack `05_avatar_parle_coin_boucle`) en bas à gauche, réduit à environ 70 %, toujours visible quand la voix parle. On ne pose jamais de contenu dessus.
- **Logo rond** en haut à droite, 96 px, opacité 90 %.
- **Zone de contenu** : le centre, décalé à droite (x de 520 à 1840) pour laisser l'avatar respirer.
- **Cadres d'image** : coins verts en L, épaisseur 6 px, avec une pastille « • TA CAPTURE », « • ILLUSTRATION » ou « • RECONSTITUTION » pour rester honnête sur l'origine des images.

### Mouvement (le rythme d'une chaîne à 10 M)
- On change de plan toutes les 3 à 5 s. Dans un plan fixe, ça bouge en continu : micro-zoom de 2 à 4 % par seconde, particules, halo qui respire.
- **Entrée des éléments** : effet « pop », d'abord grossi à 112 % puis ramené à 100 % en 0,25 s, sur un son « pop ».
- **Chiffres clés** : compteur de 0,8 à 1,2 s, puis un « impact » (petit tremblement de 0,15 s, flash blanc à 20 %, son « boom »).
- **Transitions** : balayage de blocs (des cubes recouvrent l'écran puis s'effacent), ou zoom avec flou de vitesse, sur un son « whoosh ».
- **Révélation** : 1 à 2 s de silence musical et un écran presque vide juste avant le chiffre.
- **Partie 2** : effets glitch / décalage des couleurs sur les mauvaises nouvelles, blocs qui se fissurent, chiffres qui tombent.
- **Réactions** du pack (`08_choc`, `10_wow`, `09_rire`), au maximum une toutes les 60 à 90 s, sinon ça devient lourd.

### Ce qui est interdit à l'écran
- Aucune image, aucun son, aucune voix des vidéos de People Make Games, SomeOrdinaryGamers ou Cube INC, même retournés, recadrés ou filtrés.
- Pas de logo officiel Roblox ou Fortnite créé par IA. Les vrais logos n'apparaissent que dans **tes** captures d'écran.
- Pas de photo d'enfant réel. Jack et Emil sont montrés en **personnages en blocs fictifs**, avec la mention « RECONSTITUTION ».
- Aucun site de marché noir nommé ou montré.

---

## B. PROMPT MAÎTRE IMAGES (à coller en premier dans ChatGPT / GPT Image)

> **STYLE — REDPOULL BLOCK WORLD**
> Cinematic 3D render, 16:9, 1920×1080 framing. A world made of glossy toy-plastic building blocks with small round studs on top, like a kid-friendly online sandbox game, but lit like a night-time investigation thriller. Characters are blocky toy figures: cube head with a simple painted face, rectangular torso, rectangular arms and legs, no fingers, smooth plastic with soft specular highlights. Environment sits on a large stud-covered baseplate with a faint grid. Lighting: deep navy night (#070B17 to #101A3A), strong neon green rim light (#2CFA3E) from one side, warm gold glow (#FFC531) on anything related to money, subtle volumetric haze, shallow depth of field, bokeh. Composition leaves empty dark space on the LEFT third (an avatar will be overlaid there) and keeps the subject center-right. Mood: curious, slightly ominous, premium documentary.
> **Strict rules:** no text, no letters, no numbers, no logos, no brand names, no real people, no real children, no UI screenshots, no watermark. Only original blocky toy characters and objects.

Pour chaque image, colle le prompt maître, puis **une** des scènes ci-dessous.

### Scènes — PARTIE 1 · L'ARGENT (saturée, brillante)
1. **ville-plateforme** — *Aerial view of an endless floating baseplate city at night made of thousands of tiny glowing game worlds (a castle, a race track, a garden, an obby tower), each on its own stud-covered island, connected by light bridges, tiny blocky figures everywhere, golden coins drifting up into the sky.*
2. **jardin record** — *A huge blocky vegetable garden at golden hour turning to night, rows of chunky toy carrots and pumpkins on brown stud blocks, an enormous crowd of tiny blocky players standing shoulder to shoulder all the way to the horizon, a giant glowing green counter-shaped light pillar in the sky (no digits).*
3. **l'ado créateur** — *A teenage blocky toy character (hoodie, headphones around neck) sitting at a desk made of blocks in a dark bedroom, face lit by a monitor showing an abstract glowing garden world, gold coins slowly piling up on the desk, neon green rim light.*
4. **la machine à Robux** — *A giant golden machine made of blocks: on the right, a blocky hand feeds in a big glowing paper bill; inside, the bill turns into a cascade of gold hexagon coins; on the left only a few coins fall out into a small blocky creator's hands, most coins are pulled upward by red mechanical arms into a dark vault.*
5. **le casino des jetons** — *A blocky casino counter, a cheerful blocky cashier hands out tall stacks of gold hexagon tokens, behind him a buy-back window where a sad blocky kid receives only a tiny pile, warm gold light vs cold red light on each side.*
6. **la mine de 1890 (reconstitution)** — *A 19th-century coal mine rebuilt entirely in toy blocks, blocky miners with lamps on their helmets, a company store made of blocks with metal tokens on the counter, sepia-tinted lighting with one neon green edge light, dust particles.*
7. **les millionnaires** — *A small group of blocky toy developers standing on a pedestal of gold blocks, confident poses, giant coin piles, spotlights from above, deep navy background with green rim light.*
8. **le 99 %** — *An enormous crowd of blocky creators at the foot of a very tall narrow golden tower, only a handful of figures at the very top under spotlights, everyone else in shadow at the base, dramatic low angle.*

### Scènes — PARTIE 2 · LA CHUTE (désaturée, froide, rouge)
9. **la bourse des objets** — *A dark blocky stock-exchange hall, huge glowing price charts made of stacked blocks rising and crashing, a single sparkly blue fedora hat floating under a glass dome on a pedestal, red and green lights flickering.*
10. **Jack (reconstitution)** — *A young blocky toy character (generic, not a real person) sitting alone in a dim bedroom made of blocks, looking at a monitor glowing red, his small pile of gold coins dissolving into pixels, cold blue moonlight, desaturated palette, strong vignette.*
11. **le cookie volé** — *A suspicious blocky figure in a hood handing a glowing file icon shaped like a cookie to another blocky character through a cracked wall, ominous red light, shallow depth of field.*
12. **le marché noir (générique)** — *A shadowy blocky alley at night, blocky figures in hoods exchanging glowing hats and items for bundles of coins under a flickering red sign with no text, rain, puddle reflections.*
13. **la tablette d'Halifax (reconstitution)** — *A blocky toy tablet on a kitchen table at night made of blocks, screen glowing, a stack of unpaid paper bills and a worried blocky parent silhouette in the doorway, cold light, no faces visible.*
14. **la tour qui tombe** — *A tall tower of gold stud blocks cracking and collapsing in slow motion, blocks falling into darkness, red emergency light, dust, debris frozen mid-air.*
15. **la plateforme vide** — *The floating baseplate city from scene 1, now half-empty, lights going out island by island, a few lonely blocky figures, fog, desaturated, melancholic.*
16. **le choix (conclusion)** — *A blocky toy character standing at a fork between two glowing paths: one leads to a bright golden game world, the other to a dim realistic city skyline; neon green rim light, hopeful but uncertain mood.*

Format à demander : **16:9 paysage**. Pour les Shorts, demande la même scène en **9:16** avec le sujet centré.

---

## C. PROMPTS DE CLIPS ANIMÉS (vidIQ, 6 s, 16:9, sans voix ni texte)
Chaque clip part d'une image validée ci-dessus, utilisée comme image de départ, pour garder le même style.

| # | Part de l'image | Prompt mouvement |
|---|---|---|
| V1 | 1 ville-plateforme | *Slow cinematic drone push-in over the floating block city, tiny figures moving, coins rising, gentle parallax.* |
| V2 | 4 machine à Robux | *The bill enters the machine and bursts into gold coins, most coins are yanked upward by red arms, only three coins roll out to the small creator.* |
| V3 | 9 bourse des objets | *Camera orbits the glowing fedora under the dome while the block price charts surge up then crash down, lights flicker red.* |
| V4 | 10 Jack | *Very slow push-in on the lonely blocky kid, the coins on the desk dissolve into drifting pixels, monitor glow pulses red.* |
| V5 | 14 tour qui tombe | *The golden block tower collapses in slow motion, blocks tumbling toward the camera into darkness, dust.* |

---

## D. Ce qui reste fait à la main (le programme de montage)
Le moteur de montage dessine lui-même tout ce qui doit être **exact** : les chiffres, les calculs, les barres, les compteurs, les cartes, les tampons et les titres de chapitre. On ne laisse jamais une IA écrire un chiffre dans une image, parce qu'elle se tromperait.

Les illustrations IA ne servent que d'**ambiance** derrière. Tes captures de gameplay (voir `A_FILMER_PAR_TOI.md`) restent les seules vraies images de Roblox.

### Sons (effets faits maison, aucun extrait de vidéo)
- whoosh : transitions ;
- pop : apparition ;
- impact sourd : chiffre clé ;
- montée (riser) : avant une révélation ;
- « clic » de compteur ;
- glitch : Partie 2.

Les crêtes restent à −6 dB au maximum (règle de `PROMPT_MUSIQUE`).

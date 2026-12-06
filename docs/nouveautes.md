# Nouveautés par version

[← Retour au README](../README.md) · *[English version](en/whats-new.md)*

Le détail des dernières versions. L'historique complet est aussi dans le bouton **Aide** du trainer et sur la page des [releases](https://github.com/ajikfan/MGS4-Best-Trainer-Ever/releases).

## Nouveautés de la V2.9.7

### Nouvel onglet Escouade (expérimental)

- Une escouade à toi : **nom** affiché par l'œil solide, **composition**
  de 4 rebelles d'Amérique du Sud avec l'apparence de ton choix,
  **Former l'escouade**, tableau des membres (vie, distance, état, chef,
  Soigner).
- **Visez ici** (pavé numérique **5**) : tes alliés pointent leur arme vers
  ce que tu vises et suivent la cible des yeux.
- Signes **Hold** / **En avant** accroupis si tu l'es ; tes alliés se
  couchent quand tu te couches.
- **Un ennemi qui voit un de tes alliés donne l'alerte** ; pendant
  l'alerte, tes alliés combattent vraiment les PMC.
- Tes alliés te suivent dès leur apparition, sans case à cocher, et ne te
  prennent plus pour cible au moment d'apparaître.

### Correctifs

- Les PMC ne tirent plus sur un véhicule de leur camp (Humvee de l'acte 1)
  quand ton escouade est en jeu.
- Suivi plus fiable : plus de détour après une téléportation, laisse à
  30 m, action qui plantait le jeu retirée.

## Nouveautés de la V2.9.6

### Alliés (expérimental)

- Nouvelle case **Allié** (remplace « Meryl me suit ») : le personnage
  que tu fais apparaître passe dans ton camp et te suit. Un PMC ou une
  FROG apparaît en rebelle avec leur apparence ; un soldat allié a
  30 000 points de vie ; **Toute la zone** épargne tes alliés.
- Suivi revu : chacun sa route et sa place derrière Snake, plus de
  retours en arrière, les échelles sont prises à chaque fois, et en combat
  l'allié est laissé à son IA.
- Nouveau bouton **Viens à moi** (pavé numérique **/**) : tes alliés sont
  placés autour de Snake quand ils sont coincés.
- Nouveau bouton **Attendez ici** (pavé numérique **.**) : signe **Hold**
  puis tes alliés tiennent leur position ; de nouveau, signe **En avant**
  et ils te suivent.
- **Déclencheurs** : nouvelle ligne **PNJ allié / Action / Envoyer** pour
  faire jouer une action à un allié (signes de chef, postures…).

### Faire apparaître

- Le **Gekko nain** est disponible (1.4.2), dans les zones où le jeu en a
  déjà.

### Correctif

- Plus de plantage du jeu (« Fatal error ») une minute environ après un
  changement de modèle avec **Sur le PNJ le plus proche**.

## Nouveautés de la V2.9.5

### Faire apparaître

- Les personnages ajoutés ont **toutes leurs animations** : un rebelle
  ajouté peut mettre les mains sur la tête même dans une zone où le jeu
  les a retirées (s02a20l).
- Nouvelle case **Sans route (en faction)** : le personnage ajouté reste
  en garde là où il apparaît, prêt à recevoir une route.
- Plus de plantage du jeu quand une **FROG** apparaît hors de sa zone, et
  son IA démarre ; plus de faux échecs à l'apparition des **animaux**.
- Une apparition demandée pendant qu'une autre est en cours est refusée
  avec un message, au lieu d'être ignorée.

### Apparence

- Nouveau bouton **Sur le PNJ le plus proche** : donne le modèle choisi à
  un personnage au lieu de Snake (rebelle habillé en Meryl, soldat en
  FROG…), à toute distance, jusqu'au prochain chargement.

## Nouveautés de la V2.9.4

### Combat

- Nouvelle case **FROG sans cendres** (Armes et combat) : un FROG tué
  reste au sol, puis disparaît plus tard comme un soldat ordinaire, au
  lieu de partir en cendres. Rien ne change pour un FROG endormi ou
  assommé.
- **Un coup, un mort** épargne les alliés (Meryl, Rat Patrol) : Meryl ne
  meurt plus au début du combat contre Screaming Mantis.

### Faire apparaître

- Nouveaux personnages, en 1.4.2 : **FROG (Haven Trooper)**, qui se bat
  comme un soldat, et **Poules** (un petit troupeau à côté de Snake).
- L'apparition est **refusée en pause** (menu du jeu, touche Pause, mode
  photo) et **en cinématique**, avec un message.

### Apparence

- La section **Tête** disparaît : le modèle garde sa propre tête, et celle
  de Snake est toujours masquée, **y compris après un changement de
  zone**.
- Plus de plantage au **retour au menu principal**, en **fin d'acte** ou
  au **chargement d'une sauvegarde** après un changement de modèle.
- Recherche des modèles plus rapide (faite par la DLL dans le jeu).
- Pièces mieux attribuées : les cheveux de Snake ne vont plus à Campbell,
  l'arme de Meryl n'est plus une pièce de son modèle ; une pièce sans nom
  porte celui du modèle choisi.
- ⚠️ Changer **plusieurs fois** de modèle pendant une même cinématique peut
  encore faire planter le jeu.

### Divers

- **Mode avancé** : la barre de statut affiche le niveau en cours (code de
  zone et progression).
- La DLL du trainer a changé : **relance le jeu** après la mise à jour.

## Nouveautés de la V2.9.3

### Onglet Apparence

- Un onglet à part, après Événements : la **tenue et le visage** de Snake
  en haut, puis le **modèle d'un autre personnage**.
- La liste des modèles se remplit à l'ouverture de l'onglet, se
  **cherche** (nom, numéro ou zone) et se **filtre** : Humains, Animaux,
  Pièces.
- Choisir un modèle affiche ses **pièces à cocher** : pièces liées
  (manteau, queue de cheval…), couches (cheveux, foulard…) et pièces
  ajoutées. Une pièce décochée **reste dans la liste**. Pour le modèle
  en jeu, cocher ou décocher s'applique **tout de suite** ; pour un autre
  modèle, on prépare puis on clique sur **Appliquer** (ou double-clic).
- **Ajouter une pièce…** (ou clic droit sur la liste) pose n'importe quel
  modèle de la liste sur le modèle choisi : une blessure, des cheveux,
  un accessoire. Elle arrive décochée.
- Section **Tête** : la tête de Snake, la tête du modèle seule, ou une
  **tête à part** (visages de Old Snake, tête de Naomi).
- **Remettre Snake d'origine** : combinaison OctoCamo, sans FaceCamo,
  tenue et visage automatiques, vrai corps et vrai visage, même après un
  chargement.
- Un modèle et une apparence imposée s'excluent : appliquer l'une retire
  l'autre. Le modèle tient aussi aux changements de tenue, et le corps
  imposé revient tout seul après un changement de zone.
- Le nombre de textures à charger s'affiche avant d'appliquer ;
  **Libérer la mémoire** recharge le dernier point de passage pour vider
  les textures ajoutées (un compteur les suit).

### Formes Bête complètes

- **Laughing Octopus** avec ses pieuvres, **Raging Raven** avec ses ailes
  et ses six missiles, **Screaming Mantis** avec ses six bras et ses deux
  poupées. Ces pièces sont figées dans une pose relevée pendant le
  combat : elles suivent Snake mais ne s'animent pas.
- **Crying Wolf (Beauty)** a ses cheveux sur la tête.
- La blessure par balle de **Big Mama** est ajoutée avec elle.

### Des noms pour (presque) tout

- Les **noms d'origine** du jeu sont retrouvés pour 78 modèles, avec leur
  version : simplifiée, intermédiaire ou complète (civils, miliciens,
  PMC, rebelles, soldats en exosquelette…).
- Un modèle sans nom prend celui du personnage dont il partage les
  textures ; les déductions moins sûres portent un **?**.
- Les fantômes, effets (eau, blessures, visages de la cinématique de
  l'acte 4) et accessoires sont rangés dans les pièces ; les modèles
  vides ne sont plus listés.

### Corrections

- Un message dit quand un modèle n'a pas pu être appliqué.
- Les modèles chargent moins de textures (ceux d'Octopus ne chargent plus
  le fichier de toute la zone).
- Lancé depuis une console, le trainer se ferme bien.
- Limite connue : une tête à part (visage de Old Snake) peut montrer des
  trous à la bouche et aux yeux de près, quand le jeu anime le visage.

> ⚠️ **Fonctions expérimentales** : le modèle d'un autre personnage et
> l'apparence imposée modifient la façon dont le jeu charge Snake.
> Certaines combinaisons (modèle, tenue, FaceCamo, changements de zone)
> peuvent encore donner des résultats incohérents ou **faire planter le
> jeu**. Sauvegarde avant d'essayer.

## Nouveautés de la V2.9.2

### Modèle du corps : des personnages complets

- **Pièces liées**, ajoutées toutes seules et placées là où le jeu les
  accroche : manteau de Vamp, pans de blouse de Naomi, queue de cheval et
  câbles de Raging Raven, cheveux de Big Mama.
- **Couches**, posées par-dessus le corps : cheveux, foulard de Naomi,
  chemise de Vamp, tête du Old Snake des cinématiques.
- Sous le modèle du corps, la nouvelle liste **Par-dessus** montre les
  couches ajoutées : choisis-en une et clique sur **Retirer** pour
  l'enlever. Le bouton **Ajouter par-dessus** superpose au corps appliqué
  le modèle choisi dans la liste (un foulard, des cheveux…).
- **Raging Raven en camouflage lave** reçoit son visage, celui du FaceCamo
  Raging Beauty.
- Une quarantaine de modèles nommés (Naomi, Vamp, Raiden, Otacon, Liquid,
  Big Mama, Raging Raven, soldats, civils et rebelles…), rangés en deux
  groupes : **Humains**, puis **Animaux, pièces et autres**.

## Nouveautés de la V2.9.1

### Apparence de Snake (onglet Événements)

- **Corps** et **Visage** : imposent à Snake le corps et le visage d'une
  variante de tenue, quelle que soit la tenue portée (15 corps et 31
  visages nommés : costume, Nomad, torse nu, Altaïr, Snake jeune,
  FaceCamo…). Les combinaisons que le jeu ne sait pas assembler sont
  grisées ; **Automatique** rend la main au jeu.
- **Modèle du corps (expérimental)** : Snake prend le corps d'un autre
  personnage. **Chercher** liste les modèles compatibles, humains puis
  animaux et autres : ceux de la zone d'abord, puis 187 modèles de tout
  le jeu, chargés à la demande avec leurs textures (soldats, Naomi en
  blouse blanche, Mei Ling en tenue militaire, Akiba en costume de
  marié, Little Gray, une poule…).
  - **Masquer sa tête** : la tête de Snake disparaît pour laisser voir
    celle du modèle.
  - Le modèle tient aux chargements et aux cinématiques, et se change
    aussi pendant une cinématique (une dizaine de secondes d'attente
    quand Snake pilote le Mk. II dans un briefing).
  - Les petits modèles (enfants, Little Gray) sont agrandis à la taille
    de Snake pour ne pas léviter.
  - Limites : un changement de tenue rend son corps à Snake ; une zone
    déjà pleine de textures refuse le modèle (un message le dit) ; les
    objets tenus restent placés pour les mains de Snake.

### Faire apparaître (expérimental)

- **Gekko** : il apparaît dans toutes les zones, avec ses vraies
  textures, repère Snake et les rebelles et leur tire dessus. Limites :
  son laser s'affiche en damier hors des zones à Gekko, les roquettes des
  rebelles ne l'abîment pas, et il traverse le sol de l'arène de Laughing
  Octopus.
- **Arène de Screaming Mantis** : les PMC et les Gekko y apparaissent
  aussi. Johnny, réveillé dans l'arène, ne fige plus le jeu.

### Corrections

- **Salle blanche** : le bouton retrouve la Beauty même après des
  apparitions de PNJ.

## Nouveautés de la V2.9.0

### Nouvel onglet Événements

**Toute la zone**, **Apparition de PNJ** et **Déclencheurs** (l'action
jouée par Snake) quittent l'onglet État de jeu pour un onglet à eux. Le
bouton **Salle blanche** n'est plus que dans l'onglet Boss. Les **Points
Drebin** passent en haut de l'onglet Stats, et le statut affiche la
version du jeu détectée (1.4.1 ou 1.4.2).

### Metal Gear Mk. II

- **Invisible** : les soldats ne voient plus le Mk. II non plus.
- **Intouchable** : le Mk. II ne prend plus aucun coup.
- **Batterie verrouillée** (Jauges, batterie du Solid Eye, partagée avec
  le Mk. II) : elle ne se vide plus quand il roule ; avant, le trainer la
  remontait sans empêcher la baisse.

### Faire apparaître (expérimental)

- **Laughing Octopus** (forme Bête, 1.4.2 seulement) : elle apparaît hors
  de son arène, tire sur Snake en boucle et disparaît une fois vaincue.
  Ces réglages touchent aussi son vrai combat jusqu'à la fermeture du
  jeu.
- **Meryl me suit** : une Meryl ajoutée suit Snake. Elle passe là où il
  est passé, marche, court ou s'accroupit comme lui, et s'arrête une
  dizaine de mètres derrière lui. Hors alerte, les ennemis l'ignorent ;
  pendant une alerte, les rebelles ajoutés combattent les PMC. Limites :
  elle ne se défend pas encore et peut parfois courir contre un mur.
- Plus d'alerte au moment de l'apparition, plus de plantage de groupe
  dans certaines zones.
- Les personnages non disponibles pour la version du jeu détectée sont
  grisés.

## Nouveautés de la V2.8.1

### Crying Wolf

Avec **Un coup, un mort**, un tir sur son armure en forme Bête l'achève
aussi (Létal) ou la met K.O. (Non létal). Avant, seuls les tirs sur le
corps comptaient.

### Menu pause des cinématiques

- La confirmation de **Retourner à l'écran titre** s'ouvre dans toutes
  les cinématiques : dans certaines (acte 4), rien ne se passait.
- Le retour à l'écran titre ne fait plus planter le jeu.
- En 1.4.2, la barre de sélection passe de nouveau sous la ligne.

### Faire apparaître (expérimental)

- Plus de plantage en rechargeant une partie (**Continuer**) après une
  apparition.
- Nouveau : **rebelle d'Amérique du Sud**.
- Meryl et les rebelles ne courent plus contre un mur quand aucun
  personnage du même type n'est dans la zone : ils prennent la route
  d'un autre.
- Meryl apparaît mais reste en garde sur place : un allié n'agit que sur
  ordre du scénario. Évite de lui tirer dessus (plantage constaté).

## Nouveautés de la V2.8.0

### Compatible avec MGS4 1.4.2

La mise à jour Steam du 5 novembre 2026 (MGS4 1.4.2) a recompilé le jeu :
toutes les adresses ont bougé, de façon différente d'un endroit à
l'autre. Le trainer reconnaît maintenant la version du jeu à la connexion
et utilise les adresses qui lui correspondent ; la 1.4.1 reste prise en
charge. Toutes les fonctions marchent dans les deux versions.

### Faire apparaître (expérimental)

Dans l'onglet État de jeu, groupe **Toute la zone** : choisis un
personnage dans la liste, puis **Faire apparaître** ; il apparaît à côté
de Snake, même dans une zone sans soldats. Disponibles : soldat PMC
(Moyen-Orient, Amérique du Sud, Europe de l'Est), rebelle du Moyen-Orient
(il suit le réglage **Rebelles : Neutres / Hostiles**), Gekko et Meryl.
Le trainer lit leurs ressources dans les fichiers du jeu installé (rien
n'est modifié) et les crée par les commandes du jeu.

C'est une première version : la patrouille n'est pas toujours suivie, un
rebelle ne combat pas les PMC, un Gekko traverse le sol de la salle
blanche des Beauty. Les personnages grisés (boss, autres alliés,
véhicules…) viendront plus tard. Sauvegarde avant d'essayer.

### Raccourcis seulement en jeu

Les raccourcis du trainer (touches F des profils, Pause, vitesse, * et
Espace du mode photo) ne sont pris que quand la fenêtre du jeu est au
premier plan : dans les autres programmes, ces touches marchent
normalement (Espace dans Discord pendant le mode photo, par exemple).

### Corrections

- **Screaming Mantis** avec **Un coup, un mort** : une balle sur une
  poupée la lui fait de nouveau seulement lâcher, sans finir le combat ;
  plantage possible au moment de sa défaite corrigé.
- La fenêtre **Mise à jour** affiche les nouveautés dans la langue du
  trainer.

La DLL du trainer a changé : relance le jeu après la mise à jour.

## Nouveautés de la V2.7.0

### Onglet Boss

Nouvel onglet : un encadré par boss, dans l'ordre du jeu. Laughing
Octopus, Raging Raven, Crying Wolf et Screaming Mantis ont leurs formes
**Bête** et **Beauty** côte à côte (avec le bouton **Salle blanche** côté
Beauty) ; suivent **Vamp**, **Metal Gear RAY** (vie seule, il n'a pas
d'endurance) et **Liquid Ocelot**, avec les **Phases du combat final**
(phases 1 à 4 et 3 derniers coups, par les transitions du jeu), déplacées
de l'onglet Jauges.

Chaque forme a sa vie et son endurance, curseur et case **Verrouiller**.
L'encadré du boss en cours porte « en cours », et ses barres à l'écran
suivent le curseur. Relâcher la **vie à 0** achève le boss, l'**endurance
à 0** le met K.O. : le trainer lui fait recevoir un tir de Snake et le jeu
enchaîne la suite normalement (Beauty comprises, quelle que soit leur
phase ; Vamp : à terre, puis la seringue se déclenche seule). Liquid et la
bête de Mantis restent au minimum à 1.

### Charger depuis le menu pause

Le menu pause gagne une entrée **Charger**, juste au-dessus de
Sauvegarder (à la place de Base de données). Elle ouvre l'écran de
chargement du jeu ; après le chargement, un fondu au noir, la fermeture
du menu, et la partie reprend sans compter de continue.

### Un coup, un mort

- **Laughing Octopus** : vaincue au premier tir, ses phases sont sautées
  (Létal comme Non létal).
- **Screaming Mantis** : une balle sur une poupée la lui fait lâcher, une
  balle sur Mantis la fait perdre, sans la poupée Mantis.
- **Vamp** : à terre au premier tir, puis vaincu sans seringue dès qu'il
  est au sol (aussi en Non létal).
- **Liquid Ocelot** : le premier coup met fin au combat.

### Intouchable

Contre Screaming Mantis, ses ficelles ne retiennent plus Snake, comme
après la seringue.

### Toute la zone

Tuer vise aussi les SMP et les Gekko de la poursuite à moto, les soldats
embarqués et le SMP sur le van de l'acte 3, et les **Sliders** (poursuite
à moto et Raging Raven). Les véhicules sont filtrés par camp : les motos
alliées de l'escorte sont épargnées. Les mini Gekko s'appellent désormais
**Gekko nains**.

### Menu pause des cinématiques

La ligne affiche maintenant le texte du jeu, « Retourner à l'écran
titre », dans la langue du jeu. La confirmation du jeu s'ouvre devant le
menu, un fondu au noir précède le retour au menu principal, et la ligne
disparaît en même temps que le menu.

### Mode photo

Clic gauche pour **descendre**, clic droit pour **monter**. Z et S ne
zooment plus dans certaines cinématiques, un clic n'est plus pris pour
une touche du jeu, et la couleur du bandeau est corrigée. La DLL a
changé : relancer le jeu après la mise à jour.

### Divers

- Charger et la ligne du menu des cinématiques fonctionnent de nouveau
  après un trainer fermé brutalement.
- Documentation en anglais, et bouton **Guide en ligne** dans l'aide.

## Nouveautés de la V2.6.0

### Mode photo

Nouvelle case dans le groupe **Outils de partie**, ou **\*** du pavé
numérique : une caméra libre, pilotée avec les commandes du jeu, à la
manette comme au clavier et à la souris (le bouton **Commandes du mode
photo…** les rappelle) :

- **stick gauche** (ZQSD) : se déplacer ;
- **stick droit** (souris) : orienter la caméra ;
- **RB ou RT** (clic gauche) : monter ;
- **LB ou LT** (clic droit) : descendre ;
- **X** maintenu (**A** ou **Maj** au clavier) : aller vite ;
- **Ctrl** + ZQSD : aller lentement ;
- **croix haut / bas** (molette) : zoomer, les zooms des cinématiques
  étant neutralisés pendant le mode ;
- **Y** (**E** ou **Pause** au clavier) : figer ou relancer le temps ;
- **A** (**Espace** au clavier) : téléporter Snake à la position de la
  caméra, sans quitter le mode photo, temps figé ou non (pas pendant
  les cinématiques).

Le temps est figé à l'entrée dans le mode (le monde s'arrête mais la
caméra bouge) ; Y le relance pour photographier une scène en mouvement,
y compris pendant les cinématiques. À la sortie, la case Pause reprend
son état d'avant. Tant que le mode est actif, Snake ne reçoit plus
aucune commande et le HUD du jeu (vie, radar, armes, objets) est masqué.
La caméra est déplacée par la DLL du trainer, à chaque image du jeu : après la mise à jour, relancer
le jeu pour charger la nouvelle DLL.

### Pause

En partie, la touche **Pause** (ou la case du même nom) utilise
maintenant la pause du jeu lui-même au lieu de geler tout le processus :
le monde est figé, mais le jeu reste affiché et réactif, et le mode
photo marche pendant la pause. Dans les menus, le jeu est gelé comme
avant.

### Menu pause des cinématiques

Le menu pause des cinématiques (PASSER / CONTINUER) gagne une ligne
**QUITTER** : la valider ramène au menu principal. Aucun fichier du jeu
n'est modifié : le trainer ajoute la ligne en mémoire tant qu'il est
ouvert (le jeu gère la navigation et la barre de sélection, le trainer
dessine le mot par-dessus).

### Metal Gear REX

- **Téléportation** : quand tu pilotes REX (fuite de l'acte 4, combat
  contre Ray), elle déplace REX lui-même, Snake dans le cockpit. Il est
  posé un peu au-dessus du point et retombe au sol, sans dégâts de chute.
  Les points se prennent en REX : enregistre-les en le pilotant.
- **Intouchable** : les attaques ne font plus ni dégâts ni réaction à
  REX (seules les poussées au contact, Ray qui le bouscule, restent).

### Chrono figé

Nouvelle case dans le groupe Vitesse du jeu : le compte à rebours du jeu
ne descend plus : les 5 minutes pour sortir du tunnel pendant la fuite de
REX, ou le temps limite des combats contre les Beauty (salle blanche).
Il repart de la même valeur une fois la case décochée. Le délai invisible
de 3 minutes qui mène à la salle blanche, lui, continue de s'écouler.

### Salle blanche

Nouveau bouton dans le groupe Outils de partie : contre une Beauty, après
la forme Bête, le combat passe tout de suite dans la salle blanche, sans
attendre les 3 minutes. Dans la salle blanche elle-même, il ne fait rien
(le même compteur y sert de chrono : le mettre à 0 tuerait la Beauty).

### Menu principal

Nouveau bouton dans le groupe Outils de partie : retour au menu principal
du jeu à tout moment de la partie, même pendant une cinématique, comme le
« Oui » du menu pause. Une confirmation rappelle que tout ce qui n'a pas
été sauvegardé sera perdu ; hors d'une partie (menu principal,
chargement), le bouton ne fait rien.

### Toute la zone

- Les Gekko de la fuite de REX sont enfin visés : **Tuer** les fait
  exploser, **Assommer** les fait s'accroupir quelques secondes (ils se
  relèvent seuls, comme avec Un coup, un mort en Non létal). Ils ne
  dorment pas : Endormir les ignore.

## Nouveautés de la V2.5.3

### Rat Patrol Team 01

- Nouveaux : **Jonathan** et **Ed** (acte 1).
- Un encadré par membre : son état en direct (actif, touché, endormi,
  assommé, mort) et les actions **Réveiller**, **Endormir**,
  **Assommer**, **Tuer**, au-dessus de sa vie et de son endurance.
- Une jauge verrouillée n'est plus réécrite en permanence : le jeu ne
  l'écrit plus du tout, pour ce membre seulement.

### Toute la zone

- Tuer, Assommer et Endormir fonctionnent sur les SMP de l'acte 1.
- Nouvelle cible **Rat Patrol** (Tuer, Assommer, Endormir) ; **Tous les
  PNJ** ne vise plus jamais le Rat Patrol.

### Divers

- Jauges de Snake verrouillées : plus de réécriture à chaque
  rafraîchissement, le gel du jeu suffit.

## Nouveautés de la V2.5.2

### Pas de mal de dos

Nouvelle case dans le groupe Snake : Snake ne se tient plus le dos, ni à
la réception d'une chute de haut (réception normale, les dégâts de la
chute restent), ni après être resté longtemps accroupi. Enregistrée dans
les profils F1 à F11.

### Déclencher une action

Nouvelle liste dans le groupe Snake, avec un bouton **Déclencher** :

- **Tomber de haut**, **Mal de dos accroupi** (seulement accroupi et
  immobile) et **Vomir** (debout ou accroupi selon la posture) ;
- puis 214 animations du jeu, avec leur numéro : coups, CQC, chutes,
  réveils, échelles, suspendu, électrocuté, « ça sent mauvais »…

Les actions partent dans n'importe quelle posture, sans dégâts ni son, et
Snake reprend ensuite sa posture (accroupi, allongé, face contre le sol,
sur le dos). Les animations prévues pour une autre posture peuvent donner
un résultat étrange.

## Nouveautés de la V2.5.1

### Onglet Jauges

Les jauges quittent l'onglet "État de jeu", devenu trop long, pour un
onglet à elles, rangées par groupe (Snake, Véhicules, Alliés), toujours
visibles et sur une page qui défile.

### Alliés : Meryl et Johnny

- Vie et endurance de **Meryl** et de **Johnny** (actes 1 et 5), "absent"
  quand ils ne sont pas là.
- Leurs deux jauges verrouillées : le jeu ignore les coups qu'ils
  reçoivent. Seuls eux sont protégés, les soldats autour prennent leurs
  dégâts normalement.
- Vie à 0 : ils meurent (à l'acte 5, la mort de Meryl fait échouer la
  mission). Endurance à 0 : K.O. aussitôt, sans attendre un coup.

### Divers

- Toute la zone : Assommer (soldats) et Enrager confirmés en jeu.
- Première mise à jour par petits fichiers : depuis la V2.5, le bouton
  "Mise à jour" installe cette version sans tout retélécharger.

## Nouveautés de la V2.5

### Toute la zone

Nouveau groupe dans l'onglet "État de jeu" : une action sur toute la
zone d'un clic, par les fonctions du jeu lui-même, quel que soit l'état
en cours (un ennemi endormi peut être tué, un Gekko endormi détruit).

- **Cible** : Ennemis, Rebelles ou Tous les PNJ (jamais les civils ni les
  boss). Les machines comptent comme ennemis.
- **Tuer** : soldats, Gekko, mini Gekko, véhicules, tanks et
  hélicoptères.
- **Assommer** : soldats K.O., Gekko au sol, mini Gekko paralysés.
- **Endormir** : soldats et Gekko (les mini Gekko ne dorment pas).
- **Rire, Pleurer, Enrager, Crier** : les émotions des Beauty sur les
  soldats éveillés, pendant une trentaine de secondes.
- **Rebelles : Neutres / Hostiles** : impose l'attitude des rebelles
  envers Snake tant que la case est cochée.
- Réglages enregistrés dans les profils F1 à F11.

À confirmer en jeu : Assommer sur les soldats, et Enrager.

### Mise à jour intégrée

Nouveau bouton **Mise à jour** (vert quand une version plus récente
existe). Le trainer ne télécharge que les fichiers modifiés, quelques
centaines de Ko au lieu du zip complet, vérifie leur empreinte, puis les
installe au redémarrage. La recherche au lancement se désactive dans la
même fenêtre. Pour cela, l'exe ne contient plus que le moteur (Python et
l'interface) ; le code du trainer est à côté, dans `app/`. Cette V2.5 se
télécharge donc encore en entier ; les suivantes non. Détails dans la
[FAQ](faq.md#comment-marche-la-mise-à-jour-).

### Un coup, un mort et alerte refaits

- **Un coup, un mort** est maintenant entièrement notre propre code :
  en Non létal, les soldats et les Gekko sont endormis au premier coup,
  quelle que soit l'arme ; le Mosin-Nagant détruit aussi les Gekko.
- **Alerte forcée** : revenu en Automatique, le jeu reprend son
  décompte là où il en est (avant : retour immédiat en Normal).
- **Pas d'alerte** et **Pas de rechargement** passent par des mécanismes
  du jeu lui-même (le second utilise son chargeur infini).
- Le trainer n'utilise plus aucun code repris de la table Cheat Engine
  MGS4.CT (voir les crédits du README).

## Nouveautés de la V2.4.1

- **Correctif mini Gekko** : en "Un coup, un mort" Non létal, marcher sur
  un groupe de mini Gekko pouvait faire planter le jeu. Le contact de
  Snake leur envoyait une paralysie relancée à chaque image ; ils
  sursautent maintenant normalement, et un tir les paralyse toujours.
- **Correctif OctoCamo** : les motifs qui ont leurs propres couleurs
  (Cadavre et motifs spéciaux) avaient un rendu délavé quand on les
  équipait depuis le trainer : le trainer remplaçait leurs teintes par
  celles de la table de la sauvegarde. Ils sont maintenant identiques à
  ceux du menu.
- **Invisible** : un tir sans silencieux ne fait plus passer les ennemis
  en alerte. Ils peuvent encore entendre et venir voir, et le hold-up
  reste possible.
- **Code** : le trainer est maintenant découpé en plusieurs fichiers
  (paquet `mgs4trainer/`) ; `python live_trainer.py` se lance comme avant.

## Nouveautés de la V2.4

### Profils F1 à F11 et raccourcis clavier

Toute la configuration de l'onglet "État de jeu" (et les accessoires des
armes) rangée sous une touche F1 à F11, utilisable même jeu au premier
plan, avec le son "GO" du jeu et un bandeau par-dessus le jeu ; touche
Pause et pavé numérique + / − / 0 pour la vitesse. Mode d'emploi complet
dans le [guide](guide.md#profils-f1-à-f11).

### Armes : personnaliser les accessoires

- Nouvelle colonne **Accessoires** dans l'onglet Armes, avec un bouton
  **Personnaliser** sur chaque arme qui a des emplacements. Il ouvre une
  fenêtre avec une liste par emplacement, comme le menu du jeu :
  Silencieux, Lumière, Laser, Visée, Sous le canon (avec "Aucun"). Le
  choix s'applique tout de suite, même sur l'arme que Snake a en main,
  et le menu de personnalisation du jeu se met à jour s'il est ouvert.
  Les accessoires que ta partie ne possède pas sont grisés.
- Dans la section **Accessoires**, la colonne **Munitions / Quantité**
  affiche et modifie le nombre de silencieux que tu possèdes et les
  munitions des lance-grenades montés (Masterkey, XM320, GP-30).
- Nouvelle case **Silencieux illimités** (onglet "État de jeu") : le
  silencieux monté ne s'use plus à chaque tir, quelle que soit l'arme.

### Alerte forcée : une vraie alerte

Forcer **Alerte** fait maintenant donner l'alerte par un vrai soldat de
la zone : musique, renforts, recherche, comme si Snake avait été repéré,
et le compte à rebours reste à 99.99 tant que l'alerte est forcée (avant,
il affichait 0.00). De retour en **Automatique**, le jeu reprend la main
et enchaîne normalement Évasion, Prudence puis Normal. Dans une zone sans
aucun soldat, le jeu ne gère pas d'alerte : la forcer n'a aucun effet.

### Jauges : verrouillées pour de bon, et deux nouvelles

- **Plus aucune variation** : avant, une jauge verrouillée était
  réécrite par le trainer à chaque rafraîchissement, et le jeu avait le
  temps de la faire bouger entre deux (stress qui passe de 0 à 0,1, vie
  qui baisse et remonte quand Snake est touché). Maintenant, verrouiller
  la vie, l'endurance, le stress, la batterie du Solid Eye, le Drebin
  893, le Van ou Metal Gear REX empêche le jeu lui-même d'écrire dans la
  jauge : elle ne bouge plus du tout.
- **Drebin 893** : la vie du véhicule de l'acte 2. **Van** : la vie du
  van à protéger à l'acte 3. Deux nouvelles lignes, verrouillables, qui
  affichent "absent" en dehors de leur séquence.
- **Grip et oxygène** : un verrou ne peut plus rester bloqué à 0 % (ce
  qui arrivait avec un profil enregistré alors que la jauge n'était pas
  active, et laissait la barre descendre). Verrouiller une de ces jauges
  quand elle n'est pas active la verrouille à 100 %.

### Un coup, un mort : quelle que soit l'arme, dans les deux modes

La règle est maintenant la même partout, comme pour les soldats :

- **Létal** : tout coup tue, avec n'importe quelle arme, y compris le
  pistolet tranquillisant Mk.2 ;
- **Non létal** : tout coup met K.O. en vidant l'endurance, sans jamais
  toucher à la vie, y compris avec une arme létale.

Ce qui n'a pas d'endurance est **détruit dans les deux modes** : Gekko,
tanks, hélicoptères, véhicules de Millennium Park, Metal Gear RAY et
objets destructibles. Le Mk.2 les touche aussi maintenant (hélicoptères,
Gekko, portails confirmés ; tanks préparés mais pas testés faute de
tank).

**Mini Gekko** : détruits net au premier coup en Létal (Mk.2 compris,
sans passer par la paralysie) ; **paralysés** en Non létal, avec
n'importe quelle arme (avant, une balle de Mk.23 les détruisait).

**Portails et objets destructibles** : ils tombent en un coup, mais
seulement quand le jeu l'autorise. Certains portails sont protégés par
le scénario tant que la séquence prévue n'est pas arrivée ; les forcer
plus tôt bloquait la progression (déclencheur de script jamais atteint).
Le trainer respecte donc ce verrou : le portail résiste tant que le jeu
le protège, puis cède au premier tir dès que le moment est venu.

**Boss**, toujours via la mise à mort prévue par le jeu (transitions de
phase et fins de combat gérées par le jeu) :

| Boss | Létal | Non létal |
|---|---|---|
| Laughing Octopus | un coup par phase | endurance vidée, un coup par phase (confirmé) |
| Raging Raven | un coup | endurance vidée en un coup, formes bête et Beauty (confirmé) |
| Crying Wolf | un coup, toute arme (confirmé) | endurance vidée en un coup, formes bête et Beauty (confirmé) |
| Screaming Mantis | un coup avec la poupée (confirmé) | endurance vidée en un coup avec la poupée (confirmé) |
| Les quatre Beauty | un coup (Screaming Beauty confirmée) | endurance vidée en un coup (confirmé) |
| Metal Gear RAY | détruit en un coup (confirmé) | détruit en un coup (confirmé) |
| Vamp | à terre en un tir, la seringue reste nécessaire | non couvert |
| Liquid Ocelot | voir ci-dessous | voir ci-dessous |

Pour Octopus, Raven et les Beauty, le Létal "toute arme" (Mk.2 compris)
est préparé mais n'a pas été revu en jeu.

**Liquid Ocelot** (combat final, aux poings, donc pareil dans les deux
modes) : au premier coup, sa vie **et** son endurance tombent au
plancher de la phase ; le coup suivant lance la phase suivante. Les 7
derniers coups scénarisés ne sont pas couverts.

### Metal Gear REX

- **Vie** : verrouillable (ligne "Santé Metal Gear REX"), elle ne baisse
  plus du tout.
- **Mitrailleuse** : avec **Pas de rechargement**, elle ne surchauffe
  plus. La chaleur monte normalement à chaque tir, et l'arme se bloque un
  moment à 100 % ; le trainer empêche la chaleur de monter.
- **Missiles** : avec **Munitions infinies**, toujours 15/15. REX a 15
  tubes, chacun avec son propre temps de rechargement après un tir (c'est
  pour ça que le compteur remonte tout seul) ; les tubes restent toujours
  prêts.
- **Laser** : avec **Rail Gun / Solar Gun toujours chargés**, il passe
  au niveau 5 (le maximum, avec son son) dès que tu commences à charger,
  au lieu de passer par les niveaux 1 à 5. Le laser a aussi une réserve
  d'énergie (le "x/100" du HUD) que chaque tir consomme : elle ne baisse
  plus, donc chaque tir part au niveau 5. Le rayon garde sa durée
  normale.
- La téléportation ne déplaçait pas REX (seulement la caméra) : corrigé depuis, elle déplace REX lui-même.

### Invisible : les mini Gekko aussi

Les mini Gekko ne détectent plus Snake : leurs lasers ne le reconnaissent
plus (pas de laser rouge, pas d'alerte), et ni la proximité ni le contact
ne les font réagir (plus de "!"). Il reste un passage en Prudence si
Snake reste immobile au milieu d'eux ; "Pas d'alerte" le bloque.

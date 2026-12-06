# Guide des onglets et des profils

[← Retour au README](../README.md) · *[English version](en/guide.md)*

Ce que fait chaque onglet et chaque réglage, et comment utiliser les profils F1 à F11.

### Barre du haut (toujours visible)

- **Statut** : connecté au jeu ou non (le trainer s'accroche tout seul
  à `mgs4.exe` dès qu'une partie est chargée), avec la version du jeu
  détectée (1.4.1 ou 1.4.2).
- **Mode avancé (valeurs brutes)** : affiche les colonnes "Valeur brute"
  et "Définir (brut)" dans les tableaux, et les objets internes masqués
  par défaut (certains font planter le jeu : à n'utiliser qu'en
  connaissance de cause). La barre de statut affiche aussi le niveau en
  cours (code de zone et progression).
- **Rafraîchir maintenant** / **(Re)connecter** : relit tout tout de
  suite / se raccroche au jeu (après un redémarrage du jeu par exemple).
- **Mise à jour** : cherche une nouvelle version du trainer sur GitHub
  (le bouton passe en vert quand il y en a une). Seuls les fichiers
  modifiés sont téléchargés, vérifiés, puis installés au redémarrage du
  trainer (**Redémarrer maintenant** ou **Plus tard**). Une case permet
  de désactiver la recherche au lancement.
- **Aide** : résumé, version compatible et historique des versions.
- **Profil** : le profil appliqué en dernier, et **Enregistrer sous Fx**
  pour ranger la configuration actuelle sous une touche (voir "Profils
  F1 à F11" plus bas).
- **Langue** : français ou anglais (le trainer redémarre).

### Stats

Les statistiques de la partie, telles qu'enregistrées dans la
sauvegarde, rangées par thème : **Combat** (ennemis tués, tirs dans la
tête...), **Infiltration** (alertes, ennemis endormis...),
**Mouvement**, **Objets**, **Flashbacks**, **Temps** (en heures,
minutes, secondes). Chaque valeur se modifie directement.

En haut de l'onglet, les **Points Drebin** : solde actuel et total des
ventes, avec un champ et un bouton OK pour chacun.

### État de jeu

L'onglet des réglages en direct, en plusieurs groupes :

- **Vitesse du jeu** : curseur de 10 % à 300 % (100 % au centre), case
  **Pause** (en partie, pause du jeu : le monde est figé mais le jeu
  reste affiché ; dans les menus, gel complet), case **Chrono figé** (le
  compte à rebours du jeu ne descend plus : les 5 minutes de la fuite de
  Metal Gear REX à l'acte 4, le temps limite des combats contre les
  Beauty), liste **Difficulté** (Liquid à The Boss ; change la
  difficulté enregistrée à la prochaine sauvegarde).
  Au clavier, même jeu au premier plan : touche **Pause** pour la pause,
  pavé numérique **+** / **−** pour ±10 % et **0** pour revenir à 100 %
  (bandeau "Vitesse : x %" par-dessus le jeu).
- **Outils de partie** : case **Mode photo** (ou * du pavé numérique :
  caméra libre, voir le bouton **Commandes du mode photo…** et les
  nouveautés des V2.6.0 et V2.7.0), bouton
  **Menu principal** (retour au menu principal à tout moment de la
  partie, après confirmation : la progression non sauvegardée est
  perdue). Tant que le trainer est ouvert, le menu pause des
  cinématiques gagne une ligne **Retourner à l'écran titre** et le menu
  pause une entrée **Charger** (au-dessus de Sauvegarder).
- **Alerte** :
  - **État réel** : l'état d'alerte en cours (Normal, Alerte, Évasion,
    Prudence) ;
  - **Forcer** : impose un état d'alerte au choix, ou "Automatique" pour
    laisser le jeu décider. Le jeu reste dans l'étape choisie tant que tu
    ne reviens pas sur Automatique, puis reprend son décompte là où il en
    est (Alerte → Évasion → Prudence → Normal). Depuis Normal, Alerte,
    Évasion et Prudence font donner l'alerte par un vrai soldat de la zone
    (musique, renforts, recherche) ; Normal met fin à l'alerte en cours.
    Sans soldat dans la zone, le jeu ne gère pas d'alerte : forcer n'a
    aucun effet ;
  - **Pas d'alerte** : l'alerte générale ne se déclenche jamais, quelle
    qu'en soit la cause (vue, bruit, corps trouvé, lasers des mini
    Gekko...). Les ennemis réagissent encore individuellement : un
    soldat qui te voit affiche son « ! », te vise et peut te tirer
    dessus, mais sans alerte générale, renforts ni musique d'alerte.
- **Armes et combat** :
  - **Munitions infinies** : munitions infinies d'origine du jeu sur
    toutes les armes (symbole infini au HUD) ;
  - **Pas de rechargement** : le chargeur ne se vide plus (et la
    mitrailleuse de Metal Gear REX ne surchauffe plus) ;
  - **Silencieux illimités** : le silencieux monté ne s'use plus ;
  - **Un coup, un mort**, avec le choix **Létal / Non létal**, quelle
    que soit l'arme : en Létal, tout ennemi touché tombe en un coup ; en
    Non létal, les soldats et les Gekko sont endormis au premier coup, et
    les boss mis K.O. (endurance vidée, vie intacte). Les autres machines
    (tanks, hélicoptères, véhicules, Metal Gear RAY, objets destructibles)
    sont détruites dans les deux modes, les Gekko nains détruits en Létal
    et paralysés en Non létal. Les alliés (Meryl, Rat Patrol) sont
    épargnés. Boss : voir [la page des boss](boss.md) ;
  - **Rail Gun / Solar Gun toujours chargés** : tir chargé à fond dès
    l'appui sur la gâchette (et laser de Metal Gear REX au niveau 5) ;
  - **FROG sans cendres** : un FROG tué reste au sol, puis disparaît plus
    tard comme un soldat ordinaire, au lieu de partir en cendres.
- **Snake** :
  - **Intouchable** : aucun impact n'a d'effet sur Snake (ni dégâts, ni
    projection, ni assommage) ; aux commandes de Metal Gear REX, REX
    ignore aussi les coups (ni dégâts, ni réaction), et le Metal Gear
    Mk. II ne prend plus aucun coup ;
  - **Invisible** : les soldats, les Gekko et les Gekko nains ne le voient
    plus, même debout devant eux, et un tir sans silencieux ne les fait
    plus passer en alerte (le hold-up reste possible). Le Metal Gear
    Mk. II n'est plus vu non plus. À combiner avec
    "Pas d'alerte" pour que rien ne déclenche l'alerte générale ;
  - **Pas de mal de dos** : Snake ne se tient plus le dos, ni après une
    chute de haut (réception normale, les dégâts de la chute restent), ni
    après être resté longtemps accroupi.

### Jauges

Toutes les jauges, toujours visibles, rangées par groupe (la page défile
si la fenêtre est petite) :

- **Snake** : Santé, Stamina, **Grip** (suspendu à un rebord),
  **Oxygène** (sous l'eau), Stress, batterie du Solid Eye (partagée avec
  le Metal Gear Mk. II : verrouillée, le Mk. II ne la vide plus non plus) ;
- **Véhicules** : **Drebin 893** (le véhicule de l'acte 2), **Van**
  (celui à protéger à l'acte 3), Santé de Metal Gear REX ;
- **Rat Patrol Team 01** : un encadré par membre (**Meryl**, **Johnny**,
  **Jonathan**, **Ed** ; actes 1 et 5 pour Meryl et Johnny, acte 1 pour
  Jonathan et Ed), avec son état en direct (actif, touché, endormi,
  assommé, mort), une liste **Réveiller / Endormir / Assommer / Tuer** et
  le bouton **Appliquer**, puis sa vie et son endurance.

Pour chacune : un curseur en pourcentage pour la régler, et une case
**Verrouiller** qui la maintient à ce niveau (Santé verrouillée à 100 % =
vie infinie, Grip à 100 % = grip infini...). Une jauge verrouillée ne
bouge plus du tout : le jeu n'écrit plus dedans. Les jauges absentes
affichent "pas suspendu", "hors de l'eau" ou "absent" ; les verrouiller à
ce moment-là les verrouille à 100 %, prêtes pour le moment où elles
servent.

Rat Patrol : une jauge verrouillée n'est plus écrite par le jeu, pour ce
membre seulement (vie et endurance séparément ; les soldats autour
prennent leurs dégâts normalement). Leur vie à 0 les tue (la mort de
Meryl à l'acte 5 fait échouer la mission), leur endurance à 0 les met
K.O. aussitôt. Réveiller les relève tout de suite ; Endormir les fait
tomber lentement (des « Z ») ; Assommer les fait tomber brusquement (des
étoiles) ; un équipier peut venir les réveiller.

### Boss

Un encadré par boss, dans l'ordre du jeu : **Laughing Octopus**, **Raging
Raven**, **Crying Wolf** et **Screaming Mantis** (colonnes **Bête** et
**Beauty**, avec le bouton **Salle blanche** côté Beauty), **Vamp**,
**Metal Gear RAY** et **Liquid Ocelot** (avec les **Phases du combat
final**). Chaque forme a sa vie et son endurance, curseur et case
**Verrouiller** comme dans l'onglet Jauges ; l'encadré du boss en cours
porte « en cours », les autres affichent « absent ».

Les barres à l'écran suivent aussitôt le curseur. Le verrou remonte la
jauge à chaque rafraîchissement : une courte baisse reste visible après un
coup. Relâcher le curseur de vie à 0 achève le boss, celui d'endurance
le met K.O. : le trainer lui fait recevoir un tir de Snake (létal ou non
létal), et le jeu enchaîne la suite normalement (Beauty comprises,
quelle que soit leur phase). Pour la bête de
Laughing Octopus, celle de Screaming Mantis, Vamp et Liquid Ocelot, vie et
endurance ne descendent pas sous 1 (leurs phases et leurs scripts
dépendent de la vie). Une vie verrouillée empêche les changements de phase
liés à la vie. Confirmé sur Raging Raven et Laughing Octopus ; les autres
boss sont reconnus par le nom de leur classe dans le jeu.

### Événements

Ce qui agit sur la zone et le scénario :

- **Toute la zone** : agit d'un clic sur toute la zone, par les fonctions
  du jeu lui-même, quel que soit l'état en cours (un ennemi endormi peut
  être tué).
  - **Cible** : **Ennemis**, **Rebelles**, **Tous les PNJ** (les civils,
    les boss et le Rat Patrol ne sont jamais visés) ou **Rat Patrol**
    (Tuer, Assommer et Endormir seulement) ;
  - **Tuer** : soldats, Gekko, Gekko nains, véhicules, tanks,
    hélicoptères et Sliders (les machines comptent comme ennemis, les
    véhicules selon leur camp) ;
  - **Assommer** : les soldats tombent K.O., les Gekko tombent au sol,
    les Gekko nains sont paralysés quelques secondes, les Gekko de la
    fuite de Metal Gear REX (acte 4) s'accroupissent quelques secondes ;
  - **Endormir** : soldats et Gekko (ni les Gekko nains ni les Gekko de
    la fuite de REX ne dorment) ;
  - **Rire**, **Pleurer**, **Enrager**, **Crier** : les émotions des
    Beauty, sur les soldats éveillés, pendant une trentaine de secondes ;
  - **Rebelles : Neutres / Hostiles** : cochée, impose l'attitude des
    rebelles envers Snake (une alerte déjà en cours suit son cours).
- **Apparition de PNJ** :
  - **Faire apparaître (expérimental)** : fait apparaître le personnage
    choisi dans la liste à côté de Snake, même dans une zone sans soldats
    (soldat PMC des trois régions, rebelle du Moyen-Orient ou d'Amérique
    du Sud, Gekko, Meryl, et en 1.4.2 seulement Laughing Octopus, FROG,
    Poules et Gekko nain ; les personnages grisés ne sont pas encore disponibles ou
    pas pour la version du jeu détectée). L'apparition ne met plus les
    ennemis en alerte. Elle est refusée en pause (menu du jeu, touche
    Pause, mode photo) et en cinématique. Le Gekko apparaît dans toutes les zones et tire sur Snake et
    sur les rebelles ; PMC et Gekko apparaissent aussi dans l'arène de
    Screaming Mantis. Limites : patrouille pas toujours suivie ; laser du
    Gekko en damier hors des zones à Gekko, roquettes des rebelles sans
    effet sur lui, Gekko qui traverse le sol de la salle blanche des
    Beauty et de l'arène de Laughing Octopus. Sauvegarde avant
    d'essayer.
  - Les personnages ajoutés ont **toutes leurs animations** : chaque zone
    du jeu vide celles dont elle n'a pas besoin (un rebelle ajouté en
    s02a20l ne pouvait pas mettre les mains sur la tête), le trainer
    charge la version complète. La première apparition dans une zone
    prend quelques secondes ; une autre demandée pendant ce temps est
    refusée avec un message.
  - **Sans route (en faction)** : cochée, le personnage ajouté ne prend
    aucune patrouille et reste debout, en garde, là où il apparaît, prêt
    à recevoir une route (par exemple avec MGS4 Route Editor). Une route
    libre de la zone sert de poste de garde ; s'il n'en reste plus, il
    reçoit une patrouille comme d'habitude.
  - **Laughing Octopus** (forme Bête) apparaît hors de son arène : elle
    tire sur Snake en boucle et disparaît une fois vaincue.
  - **Gekko nain** (1.4.2) : seulement dans une zone où le jeu en a déjà
    (Shadow Moses, acte 5) ; ailleurs l'apparition est refusée avec un
    message. Il prend la route de Gekko nain la plus proche de Snake.
  - **Allié (expérimental)** : cochée au moment de faire apparaître, le
    personnage rejoint ton escouade et te suit (voir l'onglet
    **Escouade**). Un **PMC** ou une **FROG** apparaît en rebelle avec leur
    apparence ; le **Gekko nain** te suit sans combattre ; le **Gekko** de
    combat passe dans ton camp sans te suivre. Avec cette case, **Sans
    route** est ignorée.
- **Déclencheurs** : choisis une action dans la liste et clique sur
  **Déclencher** pour que Snake la joue. En tête : **Tomber de haut**,
  **Mal de dos accroupi** (seulement accroupi et immobile) et **Vomir**
  (version debout ou accroupie selon la posture), puis 214 animations
  du jeu (coups, CQC, chutes, réveils, échelles, suspendu, électrocuté,
  « ça sent mauvais »…), chacune avec son numéro. Les actions partent
  dans n'importe quelle posture, sans dégâts ni son ; Snake reprend
  ensuite sa posture (accroupi, allongé, face contre le sol, sur le
  dos). Les animations prévues pour une autre posture (échelle,
  suspendu…) peuvent donner un résultat étrange.
### Escouade

Tes alliés, réunis dans une escouade à toi (expérimental, sauvegarde
avant) :

- **Escouade** : son **nom**, affiché par l'œil solide à la place de
  « No Name » (16 caractères, sans accents). Le type de base est le
  rebelle d'Amérique du Sud.
- **Composition (4 membres au plus)** : pour chaque membre, **Modèle
  choisi dans l'Apparence** prend le modèle sélectionné dans la liste de
  l'onglet Apparence (bouton Rechercher d'abord) ; **Sans modèle** garde
  l'apparence du rebelle. La composition est mémorisée. **Former
  l'escouade** fait apparaître près de toi, un par un, les membres qui
  manquent.
- **Membres** : vie, distance, état (te suit, attend, action, vise,
  combat), le **chef** à cocher (il fait les signes ; seuls les rebelles
  d'Amérique du Sud peuvent l'être pour l'instant) et **Soigner**.
- **Ordres** :
  - **Viens à moi** (pavé numérique **/**) : place tes alliés autour de
    Snake, pour débloquer ceux qui sont coincés ;
  - **Attendez ici** (pavé numérique **.**) : le chef fait le signe
    **Hold** (accroupi si tu l'es), puis tous tiennent leur position ;
    désactivé, il fait le signe **En avant** et tous te suivent de
    nouveau ;
  - **Visez ici** (pavé numérique **5**) : tes alliés s'arrêtent et
    pointent leur arme vers ce que tu vises (le PNJ sous ton réticule,
    qu'ils suivent des yeux ; sinon un point devant toi ; à l'horizontale
    seulement) ; ils baissent leur arme quand la cible meurt ;
  - **PNJ allié / Action / Envoyer** : un allié (ou tous) s'arrête et
    joue l'action choisie ; **Aucune (il te suit)** le remet au suivi.
    Les actions identifiées sont nommées (signes de chef, postures : assis
    et blessé, à genoux, couché, mains sur la tête…) ; celles qui font
    disparaître l'allié ou bloquent le jeu sont retirées.
- **Comportement** :
  - un allié est dans ton camp : il ne te tire pas dessus, **Toute la
    zone** l'épargne, il a 30 000 points de vie ;
  - il passe là où tu es passé, marche, court, s'accroupit ou se couche
    comme toi, prend les échelles, et s'arrête à sa place derrière toi ;
    plus loin que 30 m, il est replacé près de toi ;
  - **un ennemi qui voit un de tes alliés donne l'alerte**, comme s'il te
    voyait ;
  - pendant une alerte, tes alliés combattent les PMC (leur IA agit
    seule), puis reprennent le suivi.
- Limites : un allié ne franchit que les obstacles prévus pour les PNJ
  (pas une caisse que Snake escalade) ; l'escouade disparaît au
  changement de zone ; les signes du rebelle du Moyen-Orient ne sont pas
  encore connus.

### Apparence

- **Tenue et visage de Snake** : choisis une variante de corps et de
  visage puis clique sur **Appliquer** ; Snake la garde quelle que soit
  la tenue portée (15 corps et 31 visages nommés, paquet du jeu entre
  parenthèses). Les combinaisons que le jeu ne sait pas assembler sont
  grisées. **Automatique (tenue portée)** rend la main au jeu.
- **Modèle d'un autre personnage (expérimental)** :
  - La liste se remplit à l'ouverture de l'onglet (**Actualiser la
    liste** après un changement de zone) : les modèles de la zone, puis
    ceux de tout le jeu, suivis de leur zone d'origine et chargés à la
    demande avec leurs textures. Le champ de recherche filtre par nom,
    numéro ou zone ; le menu, par groupe (Humains, Animaux, Pièces).
  - Choisir un modèle affiche à droite ses **pièces** : pièces liées
    (manteau, pans de blouse, queue de cheval, câbles…), placées là où le
    jeu les accroche, couches (cheveux, foulard…) posées par-dessus, et
    pièces ajoutées. Cochées par défaut ; une pièce décochée reste dans
    la liste.
  - **Ajouter une pièce…** (ou clic droit sur un modèle de la liste) pose
    n'importe quel modèle sur le modèle choisi ; elle arrive décochée.
    **Enlever de la liste** retire une pièce ajoutée.
  - Le modèle garde sa propre tête ; celle de Snake est toujours masquée.
    Quand un modèle a plusieurs têtes à part (costume de Snake), une
    seule est cochée.
  - Pour le modèle en jeu, cocher ou décocher une pièce s'applique **tout
    de suite**. Pour un autre modèle, prépare les
    cases puis clique sur **Appliquer les changements** (ou double-clic
    sur le modèle). **En jeu** rappelle le modèle porté.
  - **Remettre Snake d'origine** : combinaison OctoCamo, sans FaceCamo,
    tenue et visage automatiques, avec son vrai corps et son vrai visage
    (en cinématique : seulement le corps et le visage).
  - Un modèle et une apparence imposée (corps et visage ci-dessus)
    s'excluent : appliquer l'une retire l'autre. Appliquer un modèle
    retire aussi le FaceCamo porté. Le corps imposé est
    réappliqué tout seul après un changement de zone.
  - Le nombre de textures à charger s'affiche sous les pièces. Les
    textures des modèles appliqués s'additionnent jusqu'au prochain
    chargement : **Libérer la mémoire** recharge le dernier point de
    passage (menu pause fermé) et le modèle revient seul.
  - Le modèle tient aux chargements, aux cinématiques et aux changements
    de tenue, et se change aussi pendant une cinématique (en changer
    plusieurs fois dans une même cinématique peut faire planter le
    jeu). Les petits modèles (enfants, Little
    Gray) sont mis à la taille de Snake, les grands (Psycho Mantis)
    réduits.
  - Formes Bête : les pieuvres d'Octopus, les ailes et missiles de Raven,
    les bras et poupées de Mantis sont figés dans une pose du combat.
  - Limites : une zone pleine de textures refuse un modèle (un message
    le dit) ; une tête à part peut montrer des trous à la bouche et aux
    yeux de près ; les objets tenus restent placés pour les mains de
    Snake.
  - ⚠️ **Expérimental** : certaines combinaisons (modèle, tenue,
    FaceCamo, changements de zone) peuvent donner des résultats
    incohérents ou **faire planter le jeu**. Sauvegarde avant d'essayer.
- **Sur le PNJ le plus proche (expérimental)** : donne le modèle choisi au
  personnage le plus proche de Snake (à moins de 3 m), au lieu de Snake :
  un rebelle habillé en Meryl, un soldat en FROG, en Naomi, en Raiden…
  Il garde son squelette, ses animations, sa voix et son comportement ;
  il porte le modèle à toute distance (ses modèles simplifiés de loin
  sont remplacés aussi). Les humains passent, y compris les FROG et les
  civils ; les animaux et les pièces seules sont refusés avec un message.
  Limites : il reprend son apparence au prochain chargement ou
  changement de zone ; ce sont toujours les **personnages les plus
  proches** qui sont visés, approche-toi bien de celui que tu veux.

### Armes

Toutes les armes du jeu, rangées par catégorie (pistolets, fusils
d'assaut, fusils de précision, explosifs, accessoires...). Pour chaque
arme :

- **État** : Non possédée / Verrouillée / Utilisable ;
- **Munitions** : la réserve, modifiable ;
- **Équiper** : met l'arme en main immédiatement, sans menu (voir
  "Équiper en direct" plus bas). Actif seulement pour les armes
  possédées ;
- **Personnaliser** (armes à emplacements d'accessoires) : un choix par
  emplacement (silencieux, lumière, laser, visée, sous le canon),
  appliqué tout de suite, même sur l'arme en main. Les accessoires non
  possédés sont grisés.

Dans la section **Accessoires**, la colonne **Munitions / Quantité**
donne le nombre de silencieux et les munitions des lance-grenades
(Masterkey, XM320, GP-30), modifiables.

Un filtre par nom permet de retrouver une arme vite.

### Objets

Les objets (rations, médicaments, Solid Eye, iPod, objets spéciaux...),
avec leur état (Verrouillé / Obtenu) et, pour les consommables, la
quantité. La batterie du Solid Eye s'affiche sur sa ligne.

### OctoCamo

- **Équipé** : le motif OctoCamo porté en ce moment.
- **FaceCamo** : les visages, avec leur état et un bouton **Équiper**.
- **Gilet** : les gilets, avec un bouton **Équiper**.
- **Octocamo** : les 21 motifs du menu camouflage, avec un bouton
  **Équiper** (y compris les motifs spéciaux). Les motifs donnés
  d'office peuvent être masqués du menu du jeu.
- **Motifs mémorisés** : les 10 emplacements de motifs capturés sur une
  surface puis enregistrés, avec leur nom quand il est connu (Béton,
  Tuile, Main...), un bouton **Équiper**, et la possibilité d'oublier
  un motif.

Équiper un motif marche aussi en pleine cinématique.

### Tenues

Les tenues et déguisements (Moyen-Orient, Amérique du Sud, Europe de
l'Est, costume de Snake, Altaïr...), avec leur état et un bouton
**Équiper**. Les déguisements d'un acte fonctionnent dans les autres
actes.

### Statuettes, Chansons, Non classés

Les statuettes et les chansons de l'iPod à débloquer ou à retirer, et
les objets encore non identifiés (onglet de recherche).

### Téléportation

- **Lieu actuel** : l'acte et la zone en cours (noms officiels du jeu).
- **Position actuelle** de Snake, et **Enregistrer ici...** pour la
  garder sous un nom.
- **X / Y / Z** : saisie manuelle, **Actualiser depuis le jeu**, et
  **Téléporter ici**.
- **Liste des points** de la zone actuelle (nom, zone, coordonnées) :
  double-clic ou **Téléporter vers le point sélectionné**, **Supprimer
  le point sélectionné**, **Rattacher à la zone actuelle** (pour un
  point sans zone).
- Aux commandes de **Metal Gear REX**, la téléportation déplace REX
  lui-même (posé un peu au-dessus du point, il retombe au sol).
- **Afficher les points de toutes les zones**.
- **Exporter** / **Importer** les points en fichier JSON.

Des points sont fournis par défaut au premier lancement.

## Profils F1 à F11


Un profil, c'est une photo de l'onglet "État de jeu" rangée sous une
touche du clavier, de F1 à F11.

**Créer un profil**

1. Règle l'onglet "État de jeu" comme tu le veux (cases cochées, Létal
   ou Non létal, jauges verrouillées et leur niveau, vitesse, difficulté,
   alerte forcée…) et monte les accessoires voulus sur tes armes.
2. Clique sur **Enregistrer sous Fx** dans la barre du haut.
3. Choisis la touche (F1 à F11), donne un nom ("godmod", "vanilla"…),
   puis **Enregistrer**. Une touche déjà prise peut être remplacée (le
   trainer demande confirmation) ou libérée avec **Supprimer**.

Ce qui est enregistré : la vitesse, la difficulté, l'alerte forcée,
toutes les cases (Pas d'alerte, Munitions infinies, Pas de rechargement,
Silencieux illimités, Un coup un mort, Rail Gun / Solar Gun toujours
chargés, Intouchable, Invisible, Pas de mal de dos), le choix Létal / Non létal, le verrou
et le niveau de chaque jauge, et les accessoires montés sur chaque arme.
Ce qui ne l'est pas : la pause, les objets et les armes elles-mêmes (un
profil ne te donne pas d'arme ; à l'application, seuls les accessoires
que ta partie possède sont montés).

**Utiliser un profil**

- **Au lancement** du trainer, une fenêtre propose de choisir le profil
  de la session (ou aucun).
- **En jeu**, appuie sur la touche du profil : il s'applique tout de
  suite, même si c'est le jeu qui est au premier plan. Seules les
  touches qui ont un profil sont prises au jeu ; les autres touches F
  restent au jeu, et F12 reste libre pour la capture d'écran Steam.
- **La même touche une deuxième fois** désactive le profil et remet la
  configuration que tu avais avant d'en activer un. Appuyer sur une
  autre touche passe directement à l'autre profil (et sa touche le
  désactive à son tour, retour à la configuration de départ).
- **Confirmation** : à chaque touche, le jeu joue lui-même son son "GO"
  (celui du tir chargé du Solar Gun, au volume du jeu), et un bandeau
  s'affiche 2 secondes en haut de la fenêtre du jeu : "F2 · godmod —
  activé" (bord vert) ou "— désactivé" (bord rouge). Le bandeau ne prend
  ni le clavier ni la souris. Il s'affiche en fenêtre et en plein écran
  fenêtré ; un plein écran exclusif peut le masquer (non testé).
- La barre du haut indique le profil appliqué en dernier.

**Deux profils sont fournis** tant que tu n'as pas enregistré les tiens :
**F1 « Normal »** (tout désactivé, aucune jauge verrouillée : le jeu
d'origine) et **F2 « God mode »** (toutes les cases cochées, Non létal,
toutes les jauges verrouillées pleines, stress à 0). Ils ne touchent ni à
la difficulté ni aux accessoires. Tu peux les remplacer ou les supprimer
comme les autres.

Les profils sont dans `profiles.json`, à côté de l'exe (ou du script),
créé au premier enregistrement.

## Raccourcis clavier


- **Pause** (la touche du clavier) : coche ou décoche la case Pause (en
  partie, pause du jeu ; dans les menus, gel complet).
- **Pavé numérique +** / **−** : vitesse du jeu +10 % / −10 % (de 10 % à
  300 % ; touche maintenue = répétée). **Pavé numérique 0** : retour à
  100 %. Le même bandeau affiche "Vitesse : x %" par-dessus le jeu.
- **Pavé numérique \*** : active ou coupe le mode photo (les commandes
  sont dans la fenêtre **Commandes du mode photo…**).
- **Pavé numérique /** : **Viens à moi** (tes alliés sont placés autour
  de Snake).
- **Pavé numérique .** : **Attendez ici** (signe Hold, puis tes alliés
  tiennent leur position ; de nouveau : signe En avant et reprise du
  suivi).
- **Pavé numérique 5** : **Visez ici** (tes alliés pointent leur arme
  vers ce que tu vises).

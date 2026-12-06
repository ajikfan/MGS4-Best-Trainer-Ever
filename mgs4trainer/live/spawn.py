"""Apparition d'un soldat PMC devant Snake (prototype, 2026-10-31).

Le jeu cree ses acteurs par des commandes de script. On rejoue ces commandes
avec nos propres arguments, apres avoir enregistre les ressources du soldat
(modeles, animations...) dans le dictionnaire de ressources. Le nom de zone
est echange le temps de cet enregistrement : le jeu en deduit le dossier des
textures HD (textures/PC_TXN_UP/stageNN/<zone>/...) et les lit lui-meme.

Les ressources sont lues dans les archives du jeu installe (core/vpak.py),
d'apres le data.cnf de la zone d'origine du soldat."""
import ctypes
import math
import os
import struct
import threading
import time
from ctypes import wintypes

from mgs4trainer.core.speedhack import kernel32
from mgs4trainer.core.vpak import StageFiles

MEM_COMMIT_RESERVE = 0x3000
PAGE_READWRITE = 0x04
PAGE_EXECUTE_READWRITE = 0x40


def _mov_rax(value: int) -> bytes:
    return b"\x48\xB8" + struct.pack("<Q", value)


def _mov_rcx(value: int) -> bytes:
    return b"\x48\xB9" + struct.pack("<Q", value)


class SpawnMixin:
    SPAWN_FUNCS = {
        "register": (0x74C9B0, "4883ec48"),
        "chara": (0x5C4D0, "40564883ec20"),
        "chara_named": (0x5C440, "48895c241857"),
        "args_end_push": (0x3EEF20, "488b05"),
        "args_set": (0x3EEF10, "48890d"),
        "args_end_pop": (0x3EEFC0, "48832d"),
        "warp": (0xB39C90, "48895c2408"),
        "start": (0xB4BBC0, "4057"),
        "alloc": (0xD20488, "e9b7ffffff"),
    }
    SPAWN_LINKVARBUF_RVA = 0x1C28B28
    SPAWN_ZONE_OFFSETS = (0x34, 0x44)  # nom de zone (voir 5C900)
    SPAWN_RESOURCES_RVA = 0x23D2F6D0  # 16 arbres : +0 gauche, +8 droite, +0x10 cle
    SPAWN_ARGS_RVA = 0x23FFAC20  # pointeur d'arguments de l'interpreteur de script
    SPAWN_CURRENT_UNIT_RVA = 0x23F0B5B8
    SPAWN_OFFSET_BASE_RVA = 0x22864B0  # base des decalages sur 32 bits (136980)
    SPAWN_OFFSET_REACH = 0x100000000
    SPAWN_ARENA_SIZE = 0x2000000
    SPAWN_MANAGER_RVA = 0x23F0B5B0  # ENE_MANAGER : +0x20 nombre de groupes
    SPAWN_TASK_LIST_RVA = 0x23D044D0
    SPAWN_UNIT_VTABLE_RVA = 0x18BA610
    SPAWN_START_VTABLE_OFFSET = 0x1C8
    SPAWN_START_FLAGS = 0x45B0
    SPAWN_START_BIT = 0x200000
    # Fiches de route (3 de 5 entiers) et groupes de routes, repris d'un acteur
    # de la zone : une route absente de la zone plante le jeu (B66A10).
    SPAWN_ROUTE_RECORD = 0x4640
    SPAWN_ROUTE_RECORD_SIZE = 0x3C
    SPAWN_ROUTE_GROUPS = 0x46EC
    SPAWN_ROUTE_GROUPS_SIZE = 8
    SPAWN_GROUND_OFFSET = -100.0

    # QG (ENE_HQC) -> valeur de camp, option 0x9737C9 de leur creation. Les
    # scripts des zones a deux camps jouent ensuite 0x664E35 (PMC, rebelles).
    # A la mort d'un allie, EB13F0 (vie a 0) et EB6470 sautent vers E98D00, qui
    # passe son SCTargetControl (+0xE8E8) au niveau 0 : la camera reste sur lui
    # et bloque Snake. Sans histoire ici, on remplace ces sauts par un retour.
    SPAWN_DEATH_CAMERA_SITES = ((0xEB1421, bytes.fromhex("e9da78feff")), (0xEB6486, bytes.fromhex("e97528feff")))
    SPAWN_GROUPS_MAX = 4
    SPAWN_GROUP_PMC = 0x971E5A
    SPAWN_GROUP_REBEL = 0x37BA8B
    # Cote du QG (option 0x9737C968). Le combat de l'acte 1 met -1 (0xC0) aux
    # deux ; essaye pour les rebelles le 2026-11-07 : aucun changement.
    # QG de l'escouade de Snake (2026-12-06) : nom a nous, cote rebelle
    SPAWN_GROUP_SQUAD = 0x4B4E53
    SPAWN_GROUP_SIDES = {SPAWN_GROUP_PMC: 0xC0, SPAWN_GROUP_REBEL: 0xC1, SPAWN_GROUP_SQUAD: 0xC1}
    SPAWN_GROUP_ARGS = "0690ca3006{name}5568c93797{side}00"
    SPAWN_GROUP_RELATION_ARGS = "06354e66065a1e97068bba3700"
    SPAWN_GROUP_RELATION_POSITIONAL = 12
    # Relation d'hostilite PMC / rebelles (commande 0x664E35) a la creation du
    # groupe rebelle : coupee (2026-11-07). Dans une zone sans rebelles
    # (s01a57l), elle mettait les escouades PMC en posture de bataille,
    # visant d'ou viendraient les rebelles, meme apres leur mort ; un rebelle
    # ajoute ne combattait de toute facon pas les PMC.
    SPAWN_DECLARE_WAR = False

    # Types d'ennemis. zone : leur zone d'origine, dont le data.cnf liste les
    # ressources et dont le nom sert a trouver leurs textures. Arguments de
    # script : parametres de procedure deja remplaces par leur valeur, nom de
    # l'acteur en +5 sur 4 octets. Retirees : les options qui lancent une
    # procedure du script d'origine (0x89F065 sur l'escouade, 0x39D643 sur
    # l'acteur : plantage a la mort) et le nom de l'escouade (0x84E412).
    # setup : commande de reglage jouee apres la creation (Gekko : 0x1C0B11).
    SPAWN_TYPES = {
        "pmc": {
            "zone": "s01a57l",
            "vtable": 0x18C31B8,
            "group": SPAWN_GROUP_PMC,
            "distance": 2000.0,
            "unit": bytes.fromhex(
                "0679690709000000005873e5303b065a1e975d0d62efca9e065e2cea09901e22"
                "00597465f23b0904000000000000"),
            "actor": bytes.fromhex(
                "063e2d3e0900000000586585a301190002c0586892a035190002c45868a3a54a"
                "190002c8586ec5ca38190002cc5c6c25b1371900030c19000310587317a16719"
                "0003145d18690d5d3608540102640855010264085601026408570102645976cc"
                "309909000000005977424f820930910000556596618ac45565b5362fe1556d91"
                "2c3ec15565498b83915d0e72ec625909e2cfcc0009000000005d0e63d7cb8b09"
                "2ecdec0009000000005d0e67aa12ac09567d48000970170000586813ee2d1200"
                "02bd586edf26ed1200033a0000"),
            "setup": None,
        },
        "rebel": {
            "zone": "s01a00l",
            "vtable": 0x18C26A8,
            "group": SPAWN_GROUP_REBEL,
            "own_route": True,
            "distance": 2000.0,
            "unit": bytes.fromhex(
                "0679690709000000005873e5303b068bba375d0d62efca9e065e2cea09901e22"
                "00597465f23b0904000000000000"),
            "actor": bytes.fromhex(
                "0655d81a0900000000586585a301190002d0586892a035190002d45c6c25b137"
                "1900030019000304587317a167190003085d18690d5d36084001026408410102"
                "64084201026408430102645d18681e4769084401026408450102640846010264"
                "08470102645968264a4c08480102645968dd0a2408490102645768acfb60084a"
                "015976cc309909000000005977424f820930910000556596618ac4556d912c3e"
                "c1586813ee2d12000338586edf26ed1200033d5d0e72ec625909e2cfcc000900"
                "0000005d0e63d7cb8b092ecdec0009000000005d0e67aa12ac09567d48000970"
                "17000000"),
            "setup": None,
        },
        "pmc_sa": {
            "zone": "s02a10l",
            "vtable": 0x18CAD80,
            "group": SPAWN_GROUP_PMC,
            "distance": 2000.0,
            "unit": bytes.fromhex(
                "0679690709000000005873e5303b065a1e975d0d62efca9e065e2cea09901e22"
                "00597465f23b0904000000000000"),
            "actor": bytes.fromhex(
                "06be4ba60900000000586585a301190002c0586892a035190002c45868a3a54a"
                "190002c8586ec5ca38190002cc586585a301190002d0586892a035190002d45c"
                "6c25b1371900030c19000310587317a167190003145d18690d5d3608ac010264"
                "08ad01026408ae01026408af0102645976cc309909000000005977424f820930"
                "910000556596618ac45565b5362fe1556d912c3ec15d0e72ec625909e2cfcc00"
                "09000000005d0e63d7cb8b092ecdec000900000000586813ee2d1200033f586e"
                "df26ed120003445d0e67aa12ac09567d4800097017000000"),
            "setup": None,
        },
        "pmc_ee": {
            "zone": "s03a10l",
            "vtable": 0x18BE1C8,
            "group": SPAWN_GROUP_PMC,
            "distance": 2000.0,
            "unit": bytes.fromhex(
                "0679690709000000005873e5303b065a1e975d0d62efca9e065e2cea09901e22"
                "00597465f23b0904000000000000"),
            "actor": bytes.fromhex(
                "063e838309000000005d0e67aa12ac09567d480009701700005d0e72ec625909"
                "e2cfcc0009000000005d0e63d7cb8b092ecdec0009000000005565498b83c458"
                "6585a301190002d0586892a035190002d4576eeb3f6101401f586e5e2d291900"
                "02d45c6c25b1371900030c19000310586813ee2d1200034a586edf26ed120003"
                "4c5d18690d5d3608460102640847010264084801026408490102645977424f82"
                "0930910000556596618ac4556d912c3ec158656fcc2bc1c1c1c100"),
            "setup": None,
        },
        # Rebelle d'Amerique du Sud (ENEMY_SOUTHAMERICA_MIL, id 0xABDA77, 2026-11-06) :
        # creation tiree du script de s02a10l, comme le PMC de la meme zone.
        "rebel_sa": {
            "zone": "s02a10l",
            "vtable": 0x18CA7F8,
            "group": SPAWN_GROUP_REBEL,
            "own_route": True,
            "distance": 2000.0,
            "unit": bytes.fromhex(
                "0679690709000000005873e5303b068bba375d0d62efca9e065e2cea09901e22"
                "00597465f23b0904000000000000"),
            "actor": bytes.fromhex(
                "0677daab0900000000586585a301190002c0586892a035190002c45868a3a54a"
                "190002c8586ec5ca38190002cc586585a301190002d0586892a035190002d45c"
                "6c25b13719000300190003045976cc309909000000005977424f820930910000"
                "556596618ac45565b5362fe1556d912c3ec15d0e72ec625909e2cfcc00090000"
                "0000586813ee2d12000342586edf26ed120003475d0e67aa12ac09567d480009"
                "7017000000"),
            "setup": None,
        },
        "rebel_ee": {
            "zone": "s03a10l",
            "vtable": 0x18F8588,
            "group": SPAWN_GROUP_REBEL,
            "own_route": True,
            "distance": 2000.0,
            "unit": bytes.fromhex(
                "0679690709000000005873e5303b068bba375d0d62efca9e065e2cea09901e22"
                "00597465f23b0904000000000000"),
            "actor": bytes.fromhex(
                "0640415209000000005d0e67aa12ac09567d48000970170000586585a3011900"
                "02f0586892a035190002f4586eeb3f61190002d0586e5e2d29190002d45c6c25"
                "b1371900030019000304586813ee2d1200034b586edf26ed1200034d5d18690d"
                "5d3608420102640843010264084401026408450102645977424f820930910000"
                "556596618ac4556d912c3ec100"),
            "setup": None,
        },
        # Meryl : pas d'escouade dans le script, mais son IA de soldat lit +0x4580
        # (nul sans escouade en cours) : on la range avec les rebelles.
        "meryl": {
            "zone": "s01a40l",
            "vtable": 0x18E65C8,
            "no_death_camera": True,
            "group": SPAWN_GROUP_REBEL,
            "own_route": True,
            # a cote de Snake : a 2000 unites, les ennemis la voyaient surgir
            # et restaient a viser ce point (s01a57l, 2026-11-07)
            "distance": 150.0,
            # IA relancee apres le demarrage (sinon elle ne demarre pas seule)
            "kick": True,
            "unit": bytes.fromhex(
                "0679690709000000005873e5303b068bba375d0d62efca9e065e2cea09901e22"
                "00597465f23b0904000000000000"),
            "actor": bytes.fromhex(
                "06e33e6609000000005765b5362f0100015c6c25b137190011c4190011c85873"
                "17a167190011cc576585a301013075576892a035013075586813ee2d190011d0"
                "586edf26ed190011d057641a66d201d0075766af246d01100e55682adf56c200"),
            "setup": None,
        },
        "gekko": {
            # Ressources et nom de zone de s04a10l (Gekko mode 3 d'origine,
            # modele 0xB0FC5C inclus, 11 Mo contre 30 pour s02a90l). Ne corrige
            # pas le laser hors des zones a Gekko (2026-11-14).
            "zone": "s04a10l",
            "vtable": 0x18EC5B8,
            "group": SPAWN_GROUP_PMC,
            "distance": 4000.0,
            "unit": bytes.fromhex(
                "067969070d0318dc015873e5303b065a1e975870b0ce01061963315c62efca9e"
                "065e2cea06901e225972ec62590610d480c159636115280610d480c10000"),
            # Commande 0x834D9E (actes 4-5, s05a10l : memes options que la
            # recette de s02a90l) : BD02E0 en mode 3 (+0xE7D4), modele
            # 0xB0FC5C (fichiers de s04a10l, ajoutes par extra_resources), IA
            # de combat. 0x24C041 (s02a90l) = mode 1, comportement de scene :
            # ignore Snake, prend les rebelles pour cible sans tirer (coups de
            # pied au contact). 0x890B33 (s01a00l) = mode 0, modele 0x1F663C :
            # plantage sans ses fichiers, texture blanche avec. (2026-11-14)
            "actor": bytes.fromhex(
                "069e4d830d2abcb501586585a3011900035c584cd8a548190003605855eaa648"
                "19000364586580a72e19000368584c26acbc1900036c58554aaebc1900037058"
                "6581a72e19000374584c27acbc1900037858554baebc1900037c586892a03519"
                "0003505c6c25b13719000354190003580000"),
            # Retires (2026-11-14, valide en jeu) : l'option 0xAC12AA67 (06
            # F87845, 01 5000 ; +0x4824 = 5000, bits 0x400 de +0x4594/+0x45C0,
            # 0x80 de +0x45CC) et la commande de reglage 0x1C0B11 jouee apres
            # (+0xE873 = 1), reprises de la scene de s02a90l : avec elles le
            # Gekko ne tire jamais. Absentes chez ceux des actes 4-5.
            "setup": None,
            # Laser (2026-11-14) : en damier beige hors des zones a Gekko
            # (s02a40l), jaune et net en zone a Gekko (s04a10l). Sans effet :
            # types lt3/octt/vlm, ressources partagees de s04a10l, slots
            # 000014d1/00001637/000019ee/00007f1d/00008d4d. Pas une question de
            # fichiers : reglage de zone a trouver (voir memoire).
        },
        # FROG (Haven Trooper, 2026-11-20, valide en s01a40l) : commandes
        # relevees au combat de s01a40l (sondes 4EC50/4ECE0, 56 creations) :
        # escouade normale 0x076979 (groupe 0x971E5A, groupe de routes de
        # reference 0x221E90 remplace par celui de la zone), soldat 0xD0B817
        # (ENEMY_HAVEN_SOLDIER). Avec les options relevees (parametres
        # remplaces), le FROG ne voyait pas Snake et ne reagissait qu'au
        # contact (options d'evenement) : il prend les options du PMC, seul
        # l'identifiant change. Vtable relevee en 1.4.2 seulement.
        "frog": {
            "zone": "s01a40l",
            "vtable": 0x12F1608,
            "game": "1.4.2",
            "group": SPAWN_GROUP_PMC,
            "distance": 2000.0,
            # Options du PMC -> le jeu demande l'accessoire 0xEFC196 (7 os,
            # un maillage, rattache par .cnp ; arme / equipement du PMC), absent
            # de s01a40l : acces nul en A98EC (dump du 2026-11-22, rdi =
            # 0x0DEFC196 ; deja le 2026-11-21). Charge depuis s01a10l avec le
            # .txn 0x41678F qui porte ses 4 textures (0x54CE8F, 0x54F836,
            # 0x54C799, 0x4AA638).
            "extra_resources": (("s01a10l", 0xEFC196), ("s01a10l", 0x41678F)),
            # IA a l'arret apres l'apparition (immobile, route attribuee ignoree,
            # 2026-11-22 progression 37) : relancee comme Meryl en la replacant
            "kick": True,
            "unit": bytes.fromhex(
                "0679690709000000005873e5303b065a1e975d0d62efca9e065e2cea09901e22"
                "00597465f23b0904000000000000"),
            "actor": bytes.fromhex(
                "0617b8d00900000000586585a301190002c0586892a035190002c45868a3a54a"
                "190002c8586ec5ca38190002cc5c6c25b1371900030c19000310587317a16719"
                "0003145d18690d5d3608540102640855010264085601026408570102645976cc"
                "309909000000005977424f820930910000556596618ac45565b5362fe1556d91"
                "2c3ec15565498b83915d0e72ec625909e2cfcc0009000000005d0e63d7cb8b09"
                "2ecdec0009000000005d0e67aa12ac09567d48000970170000586813ee2d1200"
                "02bd586edf26ed1200033a0000"),
            "setup": None,
        },
        # Gekko nain (ENEMY_KGEK, 2026-11-20) : commande 0xA15DE8 relevee en
        # s04a40l (sondes 4EC50/4ECE0, 10 creations, sans parametre de
        # procedure). Retirees : points de route (0x8BCBD763, 0xDAB3C066,
        # 0x695A2E66) et groupe de routes (0x9ECAEF62) propres a la zone,
        # chaine du script (0x84E412) ; nom 06 a58bbe -> 09 + nom.
        # Sans route, la fabrique D19580 ne cree rien si le mode (option
        # 0x3BF265) n'est pas 2 ou 3 : variante relevee en mode 3 (c3).
        # Escouade des PMC. Vtable relevee en 1.4.2 seulement.
        "gekko_dwarf": {
            "zone": "s04a40l",
            # Jouees par le script de s04a40l avant les Gekko nains : module
            # du joueur PL_PLG_KGEK (0xF68E0B), puis le reglage 0xBD13BC
            # (D193E0) qui remplit leurs globales (modele en 238BA964...).
            # Sans le reglage : modele 0, plantage A162D1 a leur montage.
            "before": (bytes.fromhex("060b8ef6586d2fb32b0653dd2a00"),
                       bytes.fromhex("06bc13bd586d131d090644685f586d55d36106083877586d28d06106db3477"
                                     "5863cacb0206963ba9586d2fb32b060b29375863051b8a06f3fa105c7a25ca3e"
                                     "0605462e067f453558764ce60106e7be3600"),
                       # 0x69E6CA (reglages : 1000, 300, 4000, 12000...), joue
                       # ensuite par le script
                       bytes.fromhex("06cae6695b682364d101e803012c01d55768d5b27401a00f57687a8e1101e02e00")),
            "vtable": 0x1326D08,
            "game": "1.4.2",
            "group": SPAWN_GROUP_PMC,
            "distance": 2000.0,
            # route 0x5962EC obligatoire meme en mode 3 (D19CF1 -> 75D90 :
            # route 0 = plantage F8BB0) : celle d'origine, remplacee par la
            # route chargee la plus proche de Snake
            "local_routes": True,
            "no_warp": True,
            "start_no_warp": True,  # demarrage sans teleportation (2026-11-28)
            # route : celle de la famille des Gekkos nains la plus proche de Snake,
            # a la place de B2AE19 (route de la recette)
            "route_family": (0xF62A3C, 0xB2AE19),
            "unit": bytes.fromhex(
                "0679690709000000005873e5303b065a1e975d0d62efca9e065e2cea09901e22"
                "00597465f23b0904000000000000"),
            "actor": bytes.fromhex(
                "06e85da10900000000586585a301190003245865173b5b19000330586892a035"
                # mode 1 (patrouille sur route, 2026-11-28) : 0x3BF265 = 1,
                # 0x88CF38 = 2, 0x85DD88 = 2, comme la majorite des creations
                # de s04a40l / s04a10l ; en mode 3 (c3, d0, c1) il restait
                # cache sur son point (sans doute en attente d'un signal)
                "190003285868a3a54a1900032c5577424f82c8557465f23bc1556e38cf88c255"
                "6e88dd85c255677627dcc25972ec62590619aeb2c1"
                # mode 1 : les trois options de point de route du jeu, sur la
                # meme route (sans elles : suivi vide, il tournait autour de
                # l'origine de la zone, 2026-11-28)
                "5963d7cb8b0619aeb2c15866c0b3da0619aeb258662e5a690619aeb2"
                "556cc1dce6c655640bd9b0"
                "df5564f86087ee00"),
            "setup": None,
        },
        # Poules (Animal, ESSAI 2026-11-20) : la commande 0x4B11A3 cree un
        # troupeau (AnimalManager, vtable 13091C0 en 1.4.2) ; sa fabrique
        # A8B790 prend une route (0x5962EC) ou une position (0x01CE53 : X, Y,
        # Z, angle), comme en s02a90l. Options reprises de s01a20l (14
        # creations relevees, modele 0x1137D7 hen_def) : indicateurs
        # 0x34BC87 = 0x1100, rayon 0x43B3FD = 750, 0x2D1153 = 0x13B ; la
        # reference de zone 0x39D650 est retiree.
        "animal": {
            # modele de la poule 0x1137D7 dans les fichiers de s02a90l (avec
            # ceux de s01a20l, plantage A98EC : modele absent)
            "zone": "s02a90l",
            "vtable": 0x13091C0,
            "game": "1.4.2",
            "boss": True,
            "position_option": bytes.fromhex("7053ce01"),
            "distance": 2000.0,
            # l'animal rejoint le troupeau de la zone s'il y en a un (2026-11-21) :
            # la reussite se juge au nombre d'animaux, pas de troupeaux
            "herd": True,
            "actor": bytes.fromhex(
                "06a3114b09000000005d147053ce010900000000010000090000000001000059"
                "6687bc3409001100005972fdb34309ee020000576453112d083b0100"),
        },
        # Laughing Octopus, forme bete (ESSAI 2026-11-07) : commande de
        # creation relevee a l'entree du combat (s02a50l, chara nomme 4EC50
        # en 1.4.2), sans parametre de procedure ; nom d'origine 06 04A663
        # remplace par 09 + nom. Pas d'escouade ni de demarrage de soldat
        # (vtable+0x1C8 nulle) : boss cree seul, a la position de l'option
        # 0x70FA4ECF (09 X, 01 Y, 09 Z, entiers), reecrite pres de Snake.
        # vtable OCTOPUS en 1.4.2 (pas d'image 1.4.1 de cette zone : sur une
        # autre version, l'acteur cree n'est pas retrouve et rien ne suit).
        "laughing": {
            "zone": "s02a50l",
            "vtable": 0x1331950,
            "game": "1.4.2",  # adresses de parade et vtable relevees en 1.4.2 seulement
            "boss": True,
            "effect_guard": True,  # effet visuel sans ressource
            "arena": True,  # zone d'arene geante avec un point
            "no_relocate": True,  # ni cachette ni teleportation
            "loop_action": 15,  # tir sur Snake, relance des qu'elle se fige
            "position_option": bytes.fromhex("70fa4ecf"),
            "distance": 4000.0,
            "actor": bytes.fromhex(
                "06e922250900000000557794113d915c73006072190018bc190018c05d1270fa"
                "4ecf0957c0fdff01182e09c7cff8ffc15d0d6585a30101e02e01002001002057"
                "6592a00101102758692bb201191001405864131248191001445a727511ce0800"
                "020801025a674d7f940802020803025a63f1ef2908040208050257737199a008"
                "0602596e696a4e08070202645a64511791080902080a0200"),
        },
    }
    # Gestionnaires absents de certaines zones (salle blanche des Beauty), dans
    # l'ordre des scripts de zone. Sans RAGDOLL_MNG : deja la, et un doublon
    # plante dans BBA1D0. Dernier : le groupe 0x971E5A cite par l'escouade.
    SPAWN_MANAGERS = tuple(bytes.fromhex(args) for args in (
        "0618ba2d0618ba2d556dddc8f8e1556d8c4ab1c357731cdbfc0100105565a4a194c800",  # ENE_MANAGER
        "0660361d0660361d5561b33de3e100",  # CORP_MANAGER
        "0697782806e439ed5565ba5a81cb00",  # ENE_GPAUTO_MNG
        "0652fb470682f85558740fe6bd06e6dc28556175ad03c300",
        "0690ca30065a1e975568c93797c000",
    ))
    SPAWN_MANAGER_POSITIONAL = 8
    # Suivi de route : une quinzaine de sites appellent B680C0 (animation du
    # point de route) puis B83F50 sans tenir compte de l'echec, et appliquent
    # une structure locale non remplie : sans route, valeurs de la pile et
    # plantage dans 8AA00. B680C0 note en entrant la structure et son id
    # (+0x44), sans rien y ecrire : un appelant passe un tampon plus petit,
    # et y ecrire mettait a 0 la moitie haute d'un rbp sauve (plantage au
    # rechargement apres Continuer, 2026-11-06). B83F50 : meme structure et
    # meme id = rien n'a ete ecrit = echec ; il garde alors l'animation en
    # cours, et sans aucune animation en pose une (8A9D0 planterait sur +0x80 nul).
    SPAWN_ROUTE_LOOKUP = 0xB680C0
    SPAWN_ROUTE_LOOKUP_ORIG = bytes.fromhex("48895c2408")
    SPAWN_ROUTE_APPLY = 0xB83F50
    SPAWN_ROUTE_APPLY_ORIG = bytes.fromhex("440fbf42308b5244")
    SPAWN_ROUTE_PLAY = 0xB83ED0
    SPAWN_ROUTE_FIND = 0x40D420
    SPAWN_ROUTE_MOTION = 0x41052B
    # Avance de l'animation (8A9D0, 20 appelants) : sans animation posee, ni
    # la fonction ni ses appelants ne tiennent (+0x50 nul). On en pose une.
    SPAWN_STEP_SITE = 0x8A9D0
    SPAWN_STEP_ORIG = bytes.fromhex("66ff4130488b4150")
    SPAWN_STEP_SET = 0x8A910
    # Liste affichee, dans l'ordre. Sans entree dans SPAWN_TYPES : grise (pas de recette).
    # SPAWN_BROKEN : recette connue mais plantage constate (rebelle d'Europe
    # de l'Est : a sa creation), grise aussi.
    # Laughing Octopus (2026-11-07) : creee, mais son effet visuel attend des
    # ressources graphiques non injectees (pointeur actif nul, plantage A3B40 ;
    # parade : vider le lien +8 de sa structure -> objet par defaut 0x33A2B8),
    # puis son IA cherche la zone d'arene de sa cible (F0C6C0, table vide hors
    # de s02a50l) et plante en F0A727. Mise en pause.
    # Laughing Octopus validee en jeu le 2026-11-11 (experimental) : hors de
    # son arene, elle tire sur Snake en boucle et s'evapore une fois vaincue
    # (_spawn_boss : effet visuel, arene fabriquee, plus de teleportation ni
    # de procedures de script, action 15 relancee, action 30 a la defaite).
    # Gekko nain (2026-11-20) : cree sans plantage, mais invisible et inerte
    # sur son point de route (mode 3 = cache, attend sans doute le signal de
    # l'evenement qui les fait sortir a Shadow Moses) : grise en attendant.
    # Gekko nain (2026-11-28) : en mode 1 il est visible et se deplace, mais
    # son suivi de route reste vide : il va au point 0 de la zone et y tourne
    # en rond. Ni le suivi ecrit apres coup, ni les trois options de point de
    # route, ni le groupe de ses routes (famille 0xF62A3C, groupe 0xE890FE en
    # s04a40l ; le script cite 0xEA2C5E / 0x221E50, vide) n'y changent rien :
    # suivre la recherche de route de sa fabrique (D19580 / D19CF1) avec x64dbg.
    SPAWN_BROKEN = frozenset({"rebel_ee"})  # gekko_dwarf : fonctionne depuis le 2026-11-28 (mode 1, demarrage sur place, route de sa famille)
    SPAWN_ROSTER = (
        "pmc", "pmc_sa", "pmc_ee", "rebel", "rebel_sa", "rebel_ee",
        "gekko", "gekko_dwarf", "frog", "zombie", "laughing", "raging",
        "crying", "screaming", "vamp", "liquid", "raiden", "meryl",
        "akiba", "jonathan", "citizen", "animal", "stryker", "humvee",
        "bmp3", "canard", "d9",
    )
    SPAWN_POSITIONAL_SIZE = 9  # fin des arguments positionnels, debut des options
    SPAWN_NAME_OFFSET = 5
    SPAWN_RESOURCE_FLAGS = 1  # comme le chargeur pour les fichiers de data.cnf
    SPAWN_FIRST_NAME = 0x7A7A0000

    def _spawn_game_root(self) -> str | None:
        """Dossier de mgs4.exe, d'apres le processus."""
        size = wintypes.DWORD(1024)
        name = ctypes.create_unicode_buffer(size.value)
        kernel32.QueryFullProcessImageNameW.argtypes = [
            wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
        if not kernel32.QueryFullProcessImageNameW(self.proc.handle, 0, name, ctypes.byref(size)):
            return None
        return os.path.dirname(name.value)

    def _spawn_resources(self, zone: str) -> list[tuple[int, bytes]]:
        """(cle, contenu) des ressources de la zone, lues une fois."""
        if not hasattr(self, "_spawn_resource_cache"):
            self._spawn_resource_cache = {}
            self._spawn_files = None
        if zone not in self._spawn_resource_cache:
            if self._spawn_files is None:
                root = self._spawn_game_root()
                if not root:
                    raise OSError("dossier du jeu introuvable")
                self._spawn_files = StageFiles(root)
            files = self._spawn_files
            self._spawn_resource_cache[zone] = [(key, files.read(path)) for key, path in files.zone_resources(zone)]
        return self._spawn_resource_cache[zone]

    def spawn_available(self, kind: str) -> bool:
        """Recette connue, sans plantage constate, et faite pour la version
        du jeu detectee (cle "game" d'une recette propre a une version)."""
        from mgs4trainer.core import versions
        recipe = self.SPAWN_TYPES.get(kind)
        if recipe is None or kind in self.SPAWN_BROKEN:
            return False
        return recipe.get("game") in (None, versions.name())

    def spawn_busy(self) -> bool:
        """Une apparition est en cours (la premiere d'une zone prepare les
        archives d'animations : quelques secondes)."""
        return bool(getattr(self, "_spawn_busy", False))

    def _spawn_route_family_present(self, family: int) -> bool:
        """La zone a-t-elle un groupe de routes de cette famille ?"""
        q = self._spawn_q
        node = q(q(self.base + self.ALLY_ROUTE_GROUPS_RVA) + 8)
        seen = set()
        while node and node not in seen and len(seen) < 64:
            seen.add(node)
            kind, _unused, groups = struct.unpack("<iii", self.proc.read_bytes(node + 0x18, 12))
            if kind & 0xFFFFFFFF == family and groups > 0:
                return True
            node = q(node + 0x10)
        return False

    def spawn_blocked(self, kind: str | None = None) -> str | None:
        """Raison de refuser une apparition, None si possible (2026-11-20,
        promis sur Nexus le 2026-11-12 ; un essai en pause n'a pas plante,
        refus garde par prudence).
        "pause" : jeu en pause (menu, touche Pause, mode photo : drapeaux
        de pause 2 et 4, comme EquipMixin) ; "cutscene" : pas de controleur
        du joueur."""
        funcs = self._live_funcs(self.MODEL_LIVE_FUNCS)
        if funcs is None:
            return None
        code = self.proc.read_bytes(funcs["state"], 6)  # mov eax, [rip + disp] ; ret
        flags = funcs["state"] + 6 + struct.unpack_from("<i", code, 2)[0]
        if struct.unpack("<I", self.proc.read_bytes(flags, 4))[0] & 6:
            return "pause"
        if not self._octocamo_controller():
            return "cutscene"
        # Gekko nain : seulement dans une zone qui a le groupe de ses routes
        # (famille 0xF62A3C : s04a10l, s04a40l, s04a50l, s05a20l) ; ailleurs
        # sa fabrique n'a ou mettre sa route (non essaye, 2026-11-28)
        recipe = self.SPAWN_TYPES.get(kind) if kind else None
        if recipe and recipe.get("start_no_warp") and not self._spawn_route_family_present(self.GEKKO_DWARF_ROUTE_KIND):
            return "dwarf_zone"
        return None

    # Case « Allie » (2026-11-28) : un soldat qui n'est pas rebelle apparait
    # en rebelle de l'acte (classe, escouade et IA de rebelle) avec
    # l'apparence de son type. Mettre un PMC dans l'escouade rebelle figeait
    # le jeu (methode +0x5C0 absente de sa classe), et changer la classe d'un
    # acteur deja construit ne change pas ce que son constructeur a prepare.
    SPAWN_ALLY_LOOKS = {"pmc": 0x313917, "pmc_sa": 0x313A8F, "pmc_ee": 0x313717, "frog": 0x7137F2}
    SPAWN_ALLY_NO_FOLLOW = frozenset({"gekko"})  # Gekko de combat : allie sur place, sans suivi (non essaye)

    def _spawn_ally_rebel(self) -> str:
        """Rebelle de l'acte de la zone (acte 3 : celui de l'acte 1, le rebelle
        europeen est grise)."""
        location = self.read_location()
        return "rebel_sa" if location and location[0].startswith("s02") else "rebel"

    def spawn_enemy(self, kind: str) -> bool:
        """Lance l'apparition dans un fil separe (les appels au jeu se font
        une image a la fois). Une seule a la fois."""
        if getattr(self, "_spawn_busy", False) or not self.spawn_available(kind):
            return False
        if not (self.connected and self.sane and self.pid and self.speed.ensure_injected(self.pid)):
            return False
        if not self.speed.main_loop_hook_installed():
            return False
        look = None
        self._spawn_requested = kind
        if self.spawn_follow and kind in self.SPAWN_ALLY_LOOKS:
            look, kind = self.SPAWN_ALLY_LOOKS[kind], self._spawn_ally_rebel()
            if not self.spawn_available(kind):
                return False
        self._spawn_busy = True
        threading.Thread(target=self._spawn_run, args=(self.SPAWN_TYPES[kind], self.spawn_follow, look),
                         daemon=True).start()
        return True

    # Changer la route d'un allie : commande de script 0x48CC82 (C74720),
    # comme s01a40l pour le Rat Patrol : 1er argument = nom de l'acteur
    # (acteur+0x18), option 0x5962EC = (route, point). Ecrit la 1re fiche de
    # route (+0x4640..+0x4650) par la recherche du jeu ; le jeu y ramene le
    # suivi de route de l'acteur a chaque image.
    ALLY_ROUTE_ARGS = "0682cc480d{name}5a72ec62590d{route}{point:02x}00"  # option de 10 octets
    ALLY_ROUTE_POSITIONAL = 9  # 06 id (4) + 0d nom (5)

    # Mode compagnon (« Meryl me suit », voir ally_follow_tick). Routes chargees : table
    # ALLY_ROUTE_TABLE_RVA (nombre, puis entrees de 0x10 : nom, ?, nombre de
    # points, decalage depuis SPAWN_OFFSET_BASE_RVA ; points de 0x30 octets,
    # position en +0). Seules les routes d'un groupe de la famille 0xEA2C5E
    # (liste ALLY_ROUTE_GROUPS_RVA : +8 tete, +0x10 suivant, +0x18 famille,
    # +0x20 nombre, +0x28 groupes ; groupe : +0xF04 nombre, +0xF28 routes
    # de 0x10, nom en +8) sont resolues par la commande.
    ALLY_ROUTE_GROUPS_RVA = 0x23F0B5C0
    ALLY_ROUTE_TABLE_RVA = 0x234F488
    ALLY_ROUTE_KIND = 0xEA2C5E
    ALLY_FOLLOW_PERIOD = 0.5
    ALLY_FOLLOW_RESEND = 3.0
    # Position d'un acteur : objet du corps (vtable+0x130 = acteur+0x2C0),
    # X/Y/Z en +0x10 -> acteur+0x2D0 (2026-11-07, s04a10l).
    ALLY_POSITION = 0x2D0
    # Route empruntee : une route de la zone qu'aucun soldat ne suit ; ses
    # points deviennent la trace de Snake (voir ALLY_TRAIL_STEP) et sont
    # remis a l'origine quand le mode est coupe (ally_follow_release).
    # Trace de Snake (2026-11-07) : l'IA rejoint un point de route en ligne
    # droite, sans chercher de chemin (Meryl coincee contre un mur a 90 m en
    # s01a57l). Les points de la route empruntee deviennent les derniers pas
    # de Snake (un tous les ALLY_TRAIL_STEP), du plus ancien a Snake : chaque
    # etape a ete parcourue, donc degagee. Elle est envoyee au pas le plus
    # proche d'elle et remonte la trace jusqu'a lui.
    ALLY_TRAIL_STEP = 200.0
    ALLY_FORMATION_GAP = 1500.0  # mm de plus sur la trace pour chaque allie suivant
    ally_wait = False  # « Attendez ici » (bouton / touche . du pave numerique)
    # Action envoyee a un allie (groupe Declencheurs, 2026-12-06) : il s'arrete
    # a sa place et la joue ; None : il reprend le suivi. L'action 25 renvoie
    # le PNJ en reserve (il disparait) : refusee. Une action entre 0 et 32 du
    # passage en revue du 2026-12-06 a tue un rebelle allie.
    # 29 bloque le jeu, 30 le debloque. 103 plante le jeu a chaque fois (deux
    # essais le 2026-12-06 : mouvement 0x159 absent pour la classe rebelle,
    # appel en 0xFFFFFFFF depuis 803583).
    ALLY_ACTION_REFUSED = frozenset({25, 29, 30, 103})
    # Signes du chef (releve de l'utilisateur, 2026-12-06) : 16 Hold, 17 Go en
    # avant ; joues par l'allie le plus proche de Snake quand « Attendez ici »
    # est active / coupe, le temps du geste.
    ALLY_SIGNAL_HOLD, ALLY_SIGNAL_GO = 16, 17
    ALLY_SIGNAL_HOLD_CROUCH, ALLY_SIGNAL_GO_CROUCH = 68, 70  # memes signes accroupi (releve du 2026-12-06 ; 69 n'est pas le Go)
    ALLY_SIGNAL_TIME = 2.5

    # Signes par type (les actions designent des mouvements de la table de la
    # classe : le meme numero ne fait pas le meme geste chez le rebelle du
    # Moyen-Orient, 2026-12-06). Releves sur le rebelle d'Amerique du Sud.
    ALLY_SIGNALS = {"rebel_sa": (16, 17, 68, 70)}  # Hold, En avant, Hold accroupi, En avant accroupi

    def _ally_signal_table(self, actor: int) -> tuple | None:
        vtable = self._spawn_q(actor) - self.base
        return next((table for kind, table in self.ALLY_SIGNALS.items()
                     if self.SPAWN_TYPES.get(kind, {}).get("vtable") == vtable), None)

    # Escouade (onglet Escouade, 2026-12-06) : rebelles d'Amerique du Sud,
    # apparence au choix ; 4 places (la table des membres d'une escouade du
    # jeu en a 4, 8229D0).
    SQUAD_MAX = 4
    SQUAD_BASE = "rebel_sa"
    squad_leader: int | None = None  # choisi dans l'onglet ; None = le plus ancien

    @staticmethod
    def _ally_age(proc, actor: int) -> int:
        return struct.unpack("<I", proc.read_bytes(actor + 0x18, 4))[0]  # nom = ordre d'apparition

    def squad_current_leader(self, allies: list[int] | None = None) -> int | None:
        """Chef : celui choisi s'il vit et que ses signes sont connus, sinon le
        plus ancien dont les signes sont connus."""
        allies = self._ally_alive() if allies is None else allies
        known = [a for a in allies if self._ally_signal_table(a)]
        if self.squad_leader in known:
            return self.squad_leader
        return min(known, key=lambda a: self._ally_age(self.proc, a)) if known else None

    def squad_form(self, models: list) -> int:
        """Fait apparaitre les places de la composition non encore occupees
        (une par une, dans un fil). Nombre de membres demandes."""
        alive = self._ally_alive()
        todo = list(models)[len(alive):self.SQUAD_MAX]
        if not todo or getattr(self, "_squad_forming", False) or not self.spawn_available(self.SQUAD_BASE):
            return 0
        if not (self.connected and self.sane and self.pid and self.speed.ensure_injected(self.pid)
                and self.speed.main_loop_hook_installed()):
            return 0
        self._squad_forming = True

        def run():
            try:
                for model in todo:
                    deadline = time.monotonic() + 30.0
                    while getattr(self, "_spawn_busy", False) and time.monotonic() < deadline:
                        time.sleep(0.2)
                    self._spawn_busy = True
                    self._spawn_requested = self.SQUAD_BASE
                    self._spawn_run(self.SPAWN_TYPES[self.SQUAD_BASE], True, model)
                    time.sleep(0.5)
            finally:
                self._squad_forming = False

        threading.Thread(target=run, daemon=True).start()
        return len(todo)

    def squad_forming(self) -> bool:
        return getattr(self, "_squad_forming", False)

    def squad_members(self) -> list[dict]:
        """Membres vivants (Meryl et allies apparus), du plus ancien au plus recent."""
        snake = self.player_position()
        fighting = time.monotonic() < getattr(self, "_ally_war_until", 0.0)
        leader = self.squad_current_leader()
        out = []
        for actor in sorted(self._ally_alive(), key=lambda a: self._ally_age(self.proc, a)):
            info = getattr(self, "_followers", {}).get(actor)
            life_object = self._spawn_q(actor + self.ALLY_LIFE_OBJECT)
            life, life_max = struct.unpack("<ii", self.proc.read_bytes(life_object + self.ALLY_LIFE, 8)) if life_object else (0, 0)
            here = struct.unpack("<3f", self.proc.read_bytes(actor + self.ALLY_POSITION, 12))
            team = getattr(self, "_ally_teams", {}).get(actor, {})
            if fighting:
                state = "combat"
            elif team.get("aim_target") or team.get("look"):
                state = "aim"
            elif team.get("action") is not None:
                state = "action"
            elif self.ally_wait or team.get("wait") is not None:
                state = "wait"
            else:
                state = "follow"
            out.append({"actor": actor, "kind": info.get("name", "rebel") if info else "meryl",
                        "look": info.get("look") if info else None, "life": life, "life_max": life_max,
                        "distance": math.dist(here, snake) if snake else 0.0, "state": state,
                        "leader": actor == leader, "signals": self._ally_signal_table(actor) is not None})
        return out

    def squad_heal(self, actor: int) -> bool:
        life_object = self._spawn_q(actor + self.ALLY_LIFE_OBJECT)
        if not life_object:
            return False
        life_max = struct.unpack("<i", self.proc.read_bytes(life_object + self.ALLY_LIFE + 4, 4))[0]
        if life_max > 0:
            self.proc.write_bytes(life_object + self.ALLY_LIFE, struct.pack("<i", life_max))
        return life_max > 0

    def ally_signal(self, hold: bool) -> None:
        """Signe Hold (attente) ou Go (reprise) par l'allie le plus proche."""
        snake = self.player_position()
        allies = self._ally_alive()
        if snake is None or not allies:
            return
        leader = self.squad_current_leader(allies)
        if leader is None:
            return  # aucun allie dont on connait les signes
        hold_up, go_up, hold_low, go_low = self._ally_signal_table(leader)
        team = self._ally_team(leader)
        low = getattr(self, "_ally_snake_crouched", False)  # Snake accroupi ou couche
        team["action"] = (hold_low if low else hold_up) if hold else (go_low if low else go_up)
        team["action_until"] = time.monotonic() + self.ALLY_SIGNAL_TIME
        team["layout"] = None

    def set_ally_action(self, actor: int | None, action: int | None) -> bool:
        """actor None : tous les allies suivis."""
        if action is not None and action in self.ALLY_ACTION_REFUSED:
            return False
        for key in set(self._ally_alive()) | set(getattr(self, "_ally_teams", {})):
            if actor is not None and key != actor:
                continue
            team = self._ally_team(key)
            team["action"], team["layout"] = action, None  # reecrit au prochain passage
            if action is None:
                team["look"], team["aim_target"] = None, None
            # sinon la visee (« Visez ici ») est gardee : l'action se joue vers la cible
            if action is None:
                team["wait"] = None
        return True

    # « Visez ici » (touche 5 du pave numerique, 2026-12-06) : la ligne de
    # visee de Snake est le regard de la camera (matrice CAMERA_RVA : 3e ligne
    # regard, 4e position ; valide en jeu : PNJ vise a 0,4 degre a 33 m). Point
    # vise = PNJ (non allie) a moins de ALLY_AIM_CONE degres de la visee, a
    # hauteur de torse, sinon ALLY_AIM_DEFAULT devant (pas de collision avec
    # le decor). Les allies s'arretent et pointent leur arme (action 48).
    ALLY_AIM_ACTION = 48
    ALLY_AIM_CONE = 8.0  # 3 degres manquaient la cible hors visee subjective (2026-12-06)
    ALLY_AIM_RANGE = 150000.0
    ALLY_AIM_DEFAULT = 30000.0
    ALLY_AIM_TORSO = 1200.0
    ALLY_AIM_FIRST_PERSON = 600.0  # camera a moins de 60 cm de Snake : vue de visee
    ALLY_FOLLOWER_ANGLE = 0x5E

    def ally_aim_point(self) -> tuple[float, float, float] | None:
        rows = self._camera_rows()
        look, cam = rows[2][:3], rows[3][:3]
        norm = math.sqrt(sum(v * v for v in look)) or 1.0
        look = [v / norm for v in look]
        allies = set(self._ally_alive()) | set(self._followers_alive())
        best = None
        manager = self._alert_manager()
        for actor in self._alert_soldiers(manager) if manager else []:
            if actor in allies:
                continue
            life_object = self._spawn_q(actor + self.ALLY_LIFE_OBJECT)
            if life_object and struct.unpack("<i", self.proc.read_bytes(life_object + self.ALLY_LIFE, 4))[0] <= 0:
                continue
            pos = struct.unpack("<3f", self.proc.read_bytes(actor + self.ALLY_POSITION, 12))
            for lift in (0.0, self.ALLY_AIM_TORSO):
                v = (pos[0] - cam[0], pos[1] + lift - cam[1], pos[2] - cam[2])
                d = math.sqrt(sum(x * x for x in v))
                if not 1000.0 < d < self.ALLY_AIM_RANGE:
                    continue
                angle = math.degrees(math.acos(max(-1.0, min(1.0, sum(v[i] * look[i] for i in range(3)) / d))))
                if angle < self.ALLY_AIM_CONE and (best is None or angle < best[0]):
                    best = (angle, (pos[0], pos[1] + self.ALLY_AIM_TORSO, pos[2]), actor)
        self._ally_aim_target = best[2] if best else None  # PNJ vise (suivi par les allies)
        self._follow_log(-2, f"Visez ici : {'PNJ ' + hex(best[2]) + f' a {best[0]:.1f} degres' if best else 'aucun PNJ dans le cone, point par defaut'} "
                             f"(camera a {math.dist(cam, self.player_position() or cam):.0f} mm de Snake)")
        if best:
            return best[1]
        snake = self.player_position() or cam
        if math.dist(cam, snake) < self.ALLY_AIM_FIRST_PERSON:
            # en visee (camera sur Snake) : la vraie ligne de visee. Vers le bas,
            # le point ou elle touche le niveau de ses pieds (30 m au plus) ;
            # sinon 30 m devant (les allies visaient tout droit, 2026-12-06)
            reach = self.ALLY_AIM_DEFAULT
            if look[1] < -0.01:
                reach = min(reach, (cam[1] - snake[1]) / -look[1])
            return tuple(cam[i] + look[i] * reach for i in range(3))
        # hors visee : 30 m dans la direction horizontale, a hauteur de torse
        # (la camera est derriere lui et regarde vers le bas : le point
        # partait sous le sol, 2026-12-06)
        flat = math.hypot(look[0], look[2]) or 1.0
        return (snake[0] + look[0] / flat * self.ALLY_AIM_DEFAULT, snake[1] + self.ALLY_AIM_TORSO,
                snake[2] + look[2] / flat * self.ALLY_AIM_DEFAULT)

    ALLY_AIM_MOVED = 300.0  # mm : visee remise a jour au-dela

    ALLY_LOWER_WEAPON = 35  # « abaisser son arme » (releve de l'utilisateur)

    def _ally_target_dead(self, target: int) -> bool:
        try:
            life_object = self._spawn_q(target + self.ALLY_LIFE_OBJECT)
            return bool(life_object) and struct.unpack("<i", self.proc.read_bytes(life_object + self.ALLY_LIFE, 4))[0] <= 0
        except OSError:
            return True  # acteur libere

    def _ally_aim_track(self, target: int) -> tuple[float, float, float] | None:
        """Position (torse) de la cible tant qu'elle vit et qu'un allie la
        percoit (statut non nul dans sa table des cibles, ENE_PLG_FIELD :
        58 entrees de 0x1590 a +0x80, statut +0x40, acteur +0x60)."""
        try:
            life_object = self._spawn_q(target + self.ALLY_LIFE_OBJECT)
            if life_object and struct.unpack("<i", self.proc.read_bytes(life_object + self.ALLY_LIFE, 4))[0] <= 0:
                return None
            seen = False
            for ally in self._ally_alive():
                field = self._spawn_q(ally + self.ALLY_FIELD)
                if not field:
                    continue
                table = self.proc.read_bytes(field + 0x80, 58 * 0x1590)
                for i in range(58):
                    if struct.unpack_from("<Q", table, i * 0x1590 + 0x60)[0] == target                             and struct.unpack_from("<i", table, i * 0x1590 + 0x40)[0] != 0:
                        seen = True
                        break
                if seen:
                    break
            if not seen:
                return None
            pos = struct.unpack("<3f", self.proc.read_bytes(target + self.ALLY_POSITION, 12))
            return (pos[0], pos[1] + self.ALLY_AIM_TORSO, pos[2])
        except OSError:
            return None

    def ally_aim_here(self) -> int:
        """Allies arretes, arme pointee vers le point vise par Snake."""
        point = self.ally_aim_point()
        if point is None:
            return 0
        done = 0
        target = getattr(self, "_ally_aim_target", None)
        for actor in self._ally_alive():
            team = self._ally_team(actor)
            team["action"], team["look"], team["layout"] = self.ALLY_AIM_ACTION, point, None
            team["aim_target"] = target
            team.pop("action_until", None)
            done += 1
        return done

    def ally_choices(self) -> list[tuple[int, str]]:
        """(acteur, type) des allies soldats vivants : « meryl » ou le type
        demande a l'apparition (un PMC apparu en rebelle reste « pmc »)."""
        out = []
        for actor in self._ally_alive():
            info = getattr(self, "_followers", {}).get(actor)
            out.append((actor, info.get("name", "rebel") if info else "meryl"))
        return out
    ALLY_TRAIL_SAME = 2500.0  # mm : pas consideres au meme endroit (le plus recent est pris)
    ALLY_TRAIL_CLIMB = 1000.0  # mm : au-dela, pas de part et d'autre gardes dans la fenetre
    ALLY_WINDOW_STRIDE = 2  # un pas sur 2 dans la fenetre de marche (~4 m)
    ALLY_WINDOW_LOST = 1500.0  # plus loin de tout point de sa fenetre : nouvelle fenetre
    ALLY_TRAIL_KEEP = 256  # pas gardes (trace + distance d'arret)
    ALLY_STOP_BEHIND = 1000.0  # arret a cette distance derriere Snake, le long de sa trace
    ALLY_STOP_FLAGS = 0x2  # +0xC des postes de garde du jeu (octets 02 00 00 00)
    ALLY_STOP_ACTION = 3  # action des postes de garde (attente sur place, debout)
    ALLY_STOP_ACTION_CROUCH = 4  # meme poste, accroupie (releve en jeu le 2026-11-07)
    ALLY_STOP_ACTION_PRONE = 5  # couche sur le ventre (Snake couche ou rampant, 2026-12-06)
    # pres du point d'arret (rayon d'arrivee ~500) : poste ; au-dela elle repart
    # (1500 la faisait attendre que Snake ait deja bien avance, 2026-11-07)
    ALLY_STOP_NEAR = 700.0
    # Allure d'un point (+0x1E), releve en jeu le 2026-11-07 : 0 marche lente,
    # 1 course, 2 marche/course, 3 marche, 4 course, 5 accroupi, 6 marche en
    # visant ; 12 (points de l'acte 1) marche. -1 = automatique : accroupie si
    # Snake l'est, course s'il court ou si elle est loin, marche sinon ; une
    # autre valeur est imposee (reglage de mise au point, pas d'interface).
    ally_point_move = -1
    # 1 ne va qu'a ~1600 unites/s (marche de Snake) ; 5 (accroupie) ~3000
    # (releve 2026-11-07) ; 4 « court » d'apres l'utilisateur
    ALLY_MOVE_RUN, ALLY_MOVE_WALK, ALLY_MOVE_CROUCH = 4, 3, 5
    # Etats de la machine principale de Snake (+0x60) accroupi : immobile
    # 9DF1E0, en mouvement 9DDF60 (1.4.2 : 6FE0F0, 6FCE70 ; releves en jeu
    # le 2026-11-07). Vitesse de Snake : marche 600-1900, course 3200-3700
    # unites/s.
    SNAKE_CROUCH_STATES = (0x9DF1E0, 0x9DDF60)
    # Snake au sol (releve en jeu le 2026-12-06, 1.4.2 : 6FF6A0 passage au sol,
    # 6F4650 couche immobile, 6F2400 rampe ; origine retrouvee par les octets)
    SNAKE_PRONE_STATES = (0x9E0790, 0x9D4FE0, 0x9D2D90)
    ALLY_RUN_SPEED = 2400.0
    ALLY_RUN_LAG = 4000.0  # plus loin de Snake : elle court pour le rattraper
    # Suivi de route de l'acteur (objet pointe par acteur+0x42D8, celui de
    # 860590) : +0x30 point vise (copie du point par 75E80), +0x58 action,
    # +0x5A allure, +0x5C attente, +0x5E orientation, +0x60 point en cours,
    # +0x80 entree de la route suivie. L'allure n'y est recopiee qu'a
    # l'arrivee a un point : ecrite ici en direct (2026-11-07).
    ALLY_FOLLOWER = 0x42D8
    ALLY_FOLLOWER_ENTRY = 0x80
    ALLY_FOLLOWER_ACTION = 0x58
    ALLY_FOLLOWER_MOVE = 0x5A
    ALLY_FOLLOWER_WAIT = 0x5C
    ALLY_FOLLOWER_TARGET = 0x30  # position visee (copie du point)
    ALLY_FOLLOWER_INDEX = 0x60  # point en cours (mot)
    # Action du poste (+0x1C) imposee si >= 0 (mise au point) ; -1 =
    # automatique (3 debout, 4 accroupie).
    ally_point_action = -1
    ALLY_POINT_PLAIN = 1  # action d'un point de passage simple (+0x1C)
    ALLY_ROUTE_POINT = 0x4650  # point en cours de la 1re fiche de route (avance avec elle)
    ALLY_STOP_WAIT = 0xFFFF  # attente infinie (postes de garde du jeu)

    def _ally_command_page(self) -> int:
        """Une page par processus pour les commandes repetees (la commande ne
        garde rien de ses arguments apres l'appel)."""
        if getattr(self, "_ally_page_pid", None) != self.pid:
            self._ally_page = self._spawn_alloc(0x1000, PAGE_EXECUTE_READWRITE)
            self._ally_page_pid = self.pid
        return self._ally_page

    def _ally_alive(self) -> list[int]:
        """Equipe de Meryl : les Meryl vivantes et les soldats apparus avec la
        case (pas les Gekkos nains, qui ont leur equipe)."""
        out = [a for a in self._followers_alive() if self._followers[a]["family"] is None]
        for ally in self._spawn_tasks(self.SPAWN_TYPES["meryl"]["vtable"]):
            if not self._ally_is_spawned(ally):
                continue  # la Meryl du jeu (missions, Rat Patrol) n'est pas detournee
            life_object = self._spawn_q(ally + 0x42B0)
            if life_object and struct.unpack("<i", self.proc.read_bytes(life_object + 0x314, 4))[0] > 0:
                out.append(ally)
        return out

    def _ally_send(self, orders: list[tuple[int, int, int]]) -> bool:
        """(allie, route, point) : commande 0x48CC82 pour chacun, dans un
        fil separe comme les apparitions."""
        if self._ally_busy_now() or not orders:
            return False
        if not (self.connected and self.sane and self.pid and self.speed.ensure_injected(self.pid)):
            return False
        if not self.speed.main_loop_hook_installed():
            return False
        self._ally_busy = True

        def run():
            self._game_lock().acquire()
            try:
                funcs = self._live_funcs(self.SPAWN_FUNCS)
                if funcs is None:
                    return
                for ally, route, point in orders:
                    args = bytes.fromhex(self.ALLY_ROUTE_ARGS.format(
                        name=self.proc.read_bytes(ally + 0x18, 4).hex(),
                        route=struct.pack("<I", route).hex(), point=0xC1 + point))
                    self._spawn_command(args, funcs["chara"], positional=self.ALLY_ROUTE_POSITIONAL,
                                        memory=self._ally_command_page())
            except (OSError, struct.error, ValueError, KeyError):
                pass
            finally:
                self._ally_busy = False
                self._game_lock().release()

        threading.Thread(target=run, daemon=True).start()
        return True

    def _ally_is_spawned(self, ally: int) -> bool:
        return struct.unpack("<I", self.proc.read_bytes(ally + 0x18, 4))[0] >> 16 == self.SPAWN_FIRST_NAME >> 16

    def ally_kick(self, allies: list[int], route: int) -> bool:
        """Replace chaque allie a sa propre position (fonction de placement :
        elle relance aussi son etat) puis l'envoie sur `route`. L'IA d'une
        Meryl ajoutee ne demarre pas seule ; la placer la debloque (s04a10l,
        2026-11-07), sans la deplacer ici."""
        if self._ally_busy_now() or not allies:
            return False
        if not (self.connected and self.sane and self.pid and self.speed.ensure_injected(self.pid)):
            return False
        if not self.speed.main_loop_hook_installed():
            return False
        self._ally_busy = True

        def run():
            self._game_lock().acquire()
            try:
                funcs = self._live_funcs(self.SPAWN_FUNCS)
                if funcs is None:
                    self._follow_log(0, "relance de l'IA : fonctions introuvables")
                    return
                page = self._ally_command_page()
                for ally in allies:
                    x, y, z = struct.unpack("<3f", self.proc.read_bytes(ally + self.ALLY_POSITION, 12))
                    self.proc.write_bytes(page + 0xF00, struct.pack("<4f", x, y, z, 1.0))
                    self.speed.game_call(funcs["warp"], ally, page + 0xF00, 0, timeout=10.0)
                    if route:
                        args = bytes.fromhex(self.ALLY_ROUTE_ARGS.format(
                            name=self.proc.read_bytes(ally + 0x18, 4).hex(),
                            route=struct.pack("<I", route).hex(), point=0xC1))
                        self._spawn_command(args, funcs["chara"], positional=self.ALLY_ROUTE_POSITIONAL, memory=page)
                    self._ally_kicked.add(ally)
            except (OSError, struct.error, ValueError, KeyError) as exc:
                self._follow_log(0, f"relance de l'IA en echec : {exc!r}")
            finally:
                self._ally_busy = False
                self._game_lock().release()

        threading.Thread(target=run, daemon=True).start()
        return True

    def _ally_route_entry(self, name: int) -> int:
        """Adresse de l'entree de table de la route (nom +0, nombre +8)."""
        b, q = self.base, self._spawn_q
        count = struct.unpack("<i", self.proc.read_bytes(b + self.ALLY_ROUTE_TABLE_RVA, 4))[0]
        table = q(b + self.ALLY_ROUTE_TABLE_RVA + 8)
        entries = self.proc.read_bytes(table, 0x10 * min(max(count, 0), 0x2000)) if table else b""
        for index in range(len(entries) // 0x10):
            if struct.unpack_from("<I", entries, 0x10 * index)[0] == name:
                return table + 0x10 * index
        return 0

    def _ally_route_entries(self) -> dict[int, tuple[int, int]]:
        """Nom de route -> (adresse des points, nombre) des routes chargees."""
        b, q = self.base, self._spawn_q
        count = struct.unpack("<i", self.proc.read_bytes(b + self.ALLY_ROUTE_TABLE_RVA, 4))[0]
        table = q(b + self.ALLY_ROUTE_TABLE_RVA + 8)
        offset_base = q(b + self.SPAWN_OFFSET_BASE_RVA)
        entries = self.proc.read_bytes(table, 0x10 * min(max(count, 0), 0x2000)) if table else b""
        out = {}
        for index in range(len(entries) // 0x10):
            name, _unused, total, offset = struct.unpack_from("<IIII", entries, 0x10 * index)
            if offset and 0 < total < 0x3F:
                out[name] = (offset_base + offset, total)
        return out

    def _ally_pick_route(self, exclude=(), family: int | None = None, allies=None, prefer=None) -> dict | None:
        """Route resolvable par la commande et suivie par aucun soldat de la
        zone (1re fiche : groupe +0x4648, index +0x464C) : ses points seront
        deplaces pres de Snake. None s'il n'y en a pas."""
        q = self._spawn_q
        grouped = {}
        node = q(q(self.base + self.ALLY_ROUTE_GROUPS_RVA) + 8)
        seen = set()
        while node and node not in seen and len(seen) < 64:
            seen.add(node)
            kind, _unused, groups = struct.unpack("<iii", self.proc.read_bytes(node + 0x18, 12))
            if kind & 0xFFFFFFFF == (family or self.ALLY_ROUTE_KIND):
                group_table = q(node + 0x28)
                for index in range(min(max(groups, 0), 64)):
                    group = q(group_table + 8 * index)
                    gid, routes = struct.unpack("<i", self.proc.read_bytes(group + 8, 4))[0], \
                        struct.unpack("<i", self.proc.read_bytes(group + 0xF04, 4))[0]
                    entries = self.proc.read_bytes(q(group + 0xF28), 0x10 * min(max(routes, 0), 0x400))
                    for r in range(len(entries) // 0x10):
                        grouped[struct.unpack_from("<I", entries, 0x10 * r + 8)[0]] = (gid, r)
            node = q(node + 0x10)
        used = set()
        manager = self._alert_manager()
        allies = set(self._ally_alive() if allies is None else allies)
        exclude = set(exclude if isinstance(exclude, (set, tuple, list)) else {exclude})
        # routes deja empruntees par une equipe (2026-11-28)
        exclude |= {team["route"]["name"] for team in getattr(self, "_ally_teams", {}).values() if team["route"]}
        followed = set()  # routes suivies en ce moment (suivi de route), meme hors fiche
        bodies = self._kgek_bodies() if family else []
        for soldier in self._alert_soldiers(manager) if manager else []:
            if soldier not in allies and (not family or self._ally_actor_alive(soldier, bodies)):
                used.add(struct.unpack("<ii", self.proc.read_bytes(soldier + 0x4648, 8)))
                follower = self._spawn_q(soldier + self.ALLY_FOLLOWER)
                if follower:
                    followed.add(self._spawn_q(follower + self.ALLY_FOLLOWER_ENTRY))
        loaded = self._ally_route_entries()
        # au moins 2 points : une route d'un seul point (sortie des renforts ?) ne
        # fait pas bouger l'allie (s01a57l, 2026-11-07)
        free = [(loaded[name][1], name) for name, pair in grouped.items()
                if pair not in used and name in loaded and name not in exclude
                and self._ally_route_entry(name) not in followed
                and loaded[name][1] >= 2]
        if not free:
            return None
        # prefer : route ou sont deja les membres (Gekko nain attache a son
        # apparition) ; sinon la plus longue : trace de Snake plus longue
        total, name = next(((t, n) for t, n in free if n == prefer), None) or max(free)
        address = loaded[name][0]
        original = self.proc.read_bytes(address, 0x30 * total)
        # Champs apres la position (+0xC..+0x30) d'un point de passage simple,
        # construits (drapeau 0, regard, action 1, allure 1, attente 0, reste a
        # 0 comme dans les routes du jeu) : en recopier un d'origine echouait
        # quand la route choisie n'en avait pas (2026-11-07). Le dernier point
        # d'origine (action 0x19) renvoie l'acteur en reserve.
        plain = struct.pack("<I3fHHHH", 0, 0.0, 0.0, 0.0, self.ALLY_POINT_PLAIN, 1, 0, 0) + bytes(12)
        return {"name": name, "address": address, "count": total, "original": original,
                "plain": plain, "pid": self.pid, "entry": self._ally_route_entry(name),
                "slot": grouped[name]}  # (groupe, numero) pour une fiche de route

    # Une route a nous (entree et points hors des groupes) ne tient pas : le
    # jeu ramene le suivi de route a celle de la fiche de l'acteur en moins de
    # 20 ms (2026-11-07). D'ou l'emprunt, avec rendu en cas de conflit.

    def _ally_route_taken(self, route: dict, allies: list[int]) -> bool:
        """Un soldat autre que les allies suit-il la route empruntee ?"""
        manager = self._alert_manager()
        others = [s for s in (self._alert_soldiers(manager) if manager else []) if s not in allies]
        bodies = self._kgek_bodies()
        for soldier in others:
            if not self._ally_actor_alive(soldier, bodies):
                continue  # detruit (Gekko nain) ou mort : sa route est libre
            follower = self._spawn_q(soldier + self.ALLY_FOLLOWER)
            if follower and self._spawn_q(follower + self.ALLY_FOLLOWER_ENTRY) == route["entry"]:
                return True
        return False

    def ally_follow_release(self) -> None:
        """Remet les points d'origine des routes empruntees."""
        for team in getattr(self, "_ally_teams", {}).values():
            self._ally_release_team(team)

    def _ally_release_team(self, team: dict) -> None:
        route, team["route"], team["layout"] = team["route"], None, None
        if route and route["pid"] == self.pid and route.get("original"):
            try:
                if self._ally_route_entries().get(route["name"], (None,))[0] == route["address"]:
                    self.proc.write_bytes(route["address"], route["original"])
                    if route.get("entry"):
                        self.proc.write_bytes(route["entry"] + 8, struct.pack("<H", route["count"]))
            except OSError:
                pass

    def _ally_live_style(self, allies: list[int], route: dict, style: tuple[int, int], team: dict) -> None:
        """Allure (et action d'essai au poste) ecrites dans le suivi de route
        de chaque allie qui suit la route empruntee : effet immediat."""
        posted = (team["layout"] or ("",))[0] == "post"
        for ally in allies:
            follower = self._spawn_q(ally + self.ALLY_FOLLOWER)
            if not follower or self._spawn_q(follower + self.ALLY_FOLLOWER_ENTRY) != route["entry"]:
                continue
            action, move = struct.unpack("<HH", self.proc.read_bytes(follower + self.ALLY_FOLLOWER_ACTION, 4))
            wanted_action = style[1] if posted else action
            if (action, move) != (wanted_action, style[0]):
                self.proc.write_bytes(follower + self.ALLY_FOLLOWER_ACTION, struct.pack("<HH", wanted_action, style[0]))

    def _ally_auto_move(self, position, allies: list[int], now: float) -> int:
        """Allure des pas (+0x1E) : imposee si ally_point_move >= 0, sinon
        d'apres Snake (accroupi -> accroupie ; course ou retard -> course)."""
        last = getattr(self, "_ally_speed_sample", None)
        speed = getattr(self, "_ally_snake_speed", 0.0)
        if last and now > last[1]:
            sample = math.dist((position[0], position[2]), (last[0][0], last[0][2])) / (now - last[1])
            speed = 0.5 * speed + 0.5 * sample
        self._ally_speed_sample, self._ally_snake_speed = (position, now), speed
        machines = self._snake_machines()
        state = self._spawn_q(machines[0] + 0x60) - self.base if machines else 0
        self._ally_snake_prone = state in self.SNAKE_PRONE_STATES
        self._ally_snake_crouched = state in self.SNAKE_CROUCH_STATES or self._ally_snake_prone
        if self.ally_point_move >= 0:
            return self.ally_point_move
        if self._ally_snake_crouched:  # couche : accroupis en marche (pas d'allure « ramper » connue)
            return self.ALLY_MOVE_CROUCH
        lag = max((math.dist(struct.unpack("<3f", self.proc.read_bytes(a + self.ALLY_POSITION, 12)), position)
                   for a in allies), default=0.0)
        # hysteresis : garde la course tant que Snake n'est pas nettement revenu a la marche
        running = getattr(self, "_ally_running", False)
        running = speed > (self.ALLY_RUN_SPEED * (0.75 if running else 1.0)) or lag > self.ALLY_RUN_LAG
        self._ally_running = running
        return self.ALLY_MOVE_RUN if running else self.ALLY_MOVE_WALK

    def _ally_point(self, position, look, action: int, move: int, wait: int = 0, angle: int = 0,
                    flags: int = 0) -> bytes:
        """Point de route de 0x30 octets (voir _ally_pick_route)."""
        return struct.pack("<3fI3fHHHH", *position, flags, *look, action, move, wait, angle) + bytes(12)

    def _ally_steer(self, ally: int, route: dict, index: int, target) -> None:
        """Ecrit dans le suivi de route de l'allie le point en cours et la
        position visee : effet immediat, sans ordre de route."""
        follower = self._spawn_q(ally + self.ALLY_FOLLOWER)
        if follower and self._spawn_q(follower + self.ALLY_FOLLOWER_ENTRY) == route["entry"]:
            self.proc.write_bytes(follower + self.ALLY_FOLLOWER_TARGET, struct.pack("<3f", *target))
            self.proc.write_bytes(follower + self.ALLY_FOLLOWER_INDEX, struct.pack("<h", index))

    # Hostilite entre groupes (2026-11-07) : table du gestionnaire des
    # soldats (ENE_MANAGER), jusqu'a 4 groupes de 8 octets a +0x15C : nom,
    # puis masque de ses groupes ennemis (+0x160, bit = rang du groupe). La
    # commande 0x664E35 (C78340 -> B5FA40) ne fait qu'y ajouter un bit dans
    # chaque sens. Mode compagnon : PMC et rebelles ennemis pendant une alerte
    # (Meryl, du groupe rebelle, combat alors), et seulement les bits ajoutes
    # par le trainer retires au retour au calme.
    ALLY_GROUP_TABLE = 0x15C
    ALLY_GROUP_SLOTS = 4

    def _ally_group_slots(self) -> dict[int, int]:
        manager = self._spawn_q(self.base + self.SPAWN_MANAGER_RVA)
        if not manager:
            return {}
        data = self.proc.read_bytes(manager + self.ALLY_GROUP_TABLE, 8 * self.ALLY_GROUP_SLOTS)
        return {struct.unpack_from("<I", data, 8 * i)[0]: i for i in range(self.ALLY_GROUP_SLOTS)
                if struct.unpack_from("<I", data, 8 * i)[0]}

    def _ally_war(self, wanted: bool, pmc_side: bool | None = None) -> None:
        """Ajoute ou retire les bits d'hostilite que le trainer a lui-meme
        poses : PMC -> escouade si pmc_side (par defaut wanted), escouade ->
        PMC si wanted."""
        pmc_side = wanted if pmc_side is None else pmc_side
        manager = self._spawn_q(self.base + self.SPAWN_MANAGER_RVA)
        slots = self._ally_group_slots()
        # guerre entre les PMC et l'escouade de Snake (son QG), sinon le QG rebelle
        pmc = slots.get(self.SPAWN_GROUP_PMC)
        rebel = slots.get(self.SPAWN_GROUP_SQUAD, slots.get(self.SPAWN_GROUP_REBEL))
        if not manager or pmc is None or rebel is None:
            return
        added = getattr(self, "_ally_war_added", {})
        if getattr(self, "_ally_war_pid", None) != self.pid:
            added, self._ally_war_pid = {}, self.pid
        for slot, enemy, side in ((pmc, rebel, pmc_side), (rebel, pmc, wanted)):
            address = manager + self.ALLY_GROUP_TABLE + 8 * slot + 4
            mask = struct.unpack("<I", self.proc.read_bytes(address, 4))[0]
            bit = 1 << enemy
            if side and not mask & bit:
                self.proc.write_bytes(address, struct.pack("<I", mask | bit))
                added[address] = bit
            elif not side and address in added and mask & added[address]:
                self.proc.write_bytes(address, struct.pack("<I", mask & ~added.pop(address)))
        self._ally_war_added = added

    # Meryl dans le camp de Snake (2026-11-07) : l'hostilite reste posee tant
    # qu'un soldat vivant la vise, meme alerte retombee (Snake invisible), puis
    # ALLY_WAR_HOLD s encore. Cible d'un soldat : module de terrain
    # (ENE_PLG_FIELD, acteur+0x42B8), pointeur +0x4E930 vers une entree de sa
    # table dont +0x60 est l'acteur vise. Sans hostilite, les PMC sont au
    # statut 1 (connus) dans la table de Meryl et elle ne tire pas ; avec,
    # statut 3 (ennemis).
    ALLY_FIELD = 0x42B8
    ALLY_FIELD_TARGET = 0x4E930
    ALLY_FIELD_ENTRY_ACTOR = 0x60
    ALLY_LIFE_OBJECT, ALLY_LIFE = 0x42B0, 0x314
    ALLY_WAR_HOLD = 5.0
    ALLY_ENGAGE_RANGE = 25000.0  # mm : un ennemi plus loin qui vise un allie ne compte pas comme une attaque

    def _ally_engaged(self, allies: list[int]) -> bool:
        """Un soldat vivant de la zone vise-t-il un allie ?"""
        manager = self._alert_manager()
        for soldier in self._alert_soldiers(manager) if manager else []:
            if soldier in allies:
                continue
            try:
                life_object = self._spawn_q(soldier + self.ALLY_LIFE_OBJECT)
                field = self._spawn_q(soldier + self.ALLY_FIELD)
                if not life_object or not field:
                    continue
                if struct.unpack("<i", self.proc.read_bytes(life_object + self.ALLY_LIFE, 4))[0] <= 0:
                    continue
                entry = self._spawn_q(field + self.ALLY_FIELD_TARGET)
                target = self._spawn_q(entry + self.ALLY_FIELD_ENTRY_ACTOR) if entry else 0
                if target in allies:
                    # seulement de pres : en zone de guerre (acte 2), un PMC a 50 m
                    # qui visait un allie le laissait en combat, il ne suivait plus
                    # Snake (2026-12-06)
                    here = struct.unpack("<3f", self.proc.read_bytes(soldier + self.ALLY_POSITION, 12))
                    there = struct.unpack("<3f", self.proc.read_bytes(target + self.ALLY_POSITION, 12))
                    if math.dist(here, there) < self.ALLY_ENGAGE_RANGE:
                        return True
            except OSError:
                continue
        return False

    # Attache directe (2026-11-28) : fiche de route 1 et 2 = la route
    # empruntee, groupe de rechange (+0x46EC) = son groupe, suivi de route
    # (+0x42D8) recopie de son point 0 (methode de l'editeur de routes).
    # Avant : un rebelle allie gardait le groupe de rechange copie d'un soldat
    # de la zone ; une reattribution du jeu lui a donne une patrouille de ce
    # groupe (A09DB1, s02a20l) et l'ordre de route ne le ramenait plus.
    ALLY_FOLLOWER_IDENT, ALLY_FOLLOWER_IDENT_COPY = 0x74, 0x90
    ALLY_FOLLOWER_LOOK, ALLY_FOLLOWER_FLAGS = 0x40, 0x54

    def _ally_bind(self, ally: int, route: dict, family: int) -> bool:
        group, index = route["slot"]
        slot = struct.pack("<IIIiI", 0, family, group, index, 0)
        self.proc.write_bytes(ally + self.SPAWN_ROUTE_RECORD, slot)
        self.proc.write_bytes(ally + self.SPAWN_ROUTE_RECORD + 0x14, slot)
        self.proc.write_bytes(ally + self.SPAWN_ROUTE_GROUPS, struct.pack("<II", family, group))
        follower = self._spawn_q(ally + self.ALLY_FOLLOWER)
        if not follower or not route.get("entry"):
            return False
        point = self.proc.read_bytes(route["address"], 0x30)
        self.proc.write_bytes(follower + self.ALLY_FOLLOWER_ENTRY, struct.pack("<Q", route["entry"]))
        self.proc.write_bytes(follower + self.ALLY_FOLLOWER_IDENT, struct.pack("<I", route["name"]))
        self.proc.write_bytes(follower + self.ALLY_FOLLOWER_IDENT_COPY, struct.pack("<II", route["name"], 0))
        self.proc.write_bytes(follower + self.ALLY_FOLLOWER_LOOK, point[0x10:0x1C])
        self.proc.write_bytes(follower + self.ALLY_FOLLOWER_FLAGS, point[0x0C:0x10])
        self.proc.write_bytes(follower + self.ALLY_FOLLOWER_ACTION, point[0x1C:0x24])
        self.proc.write_bytes(follower + self.ALLY_FOLLOWER_INDEX, struct.pack("<H", 0))
        self.proc.write_bytes(follower + self.ALLY_FOLLOWER_TARGET, point[0:12])
        return True

    def _ally_team(self, key: int) -> dict:
        """Etat du suivi d'une famille de routes (2026-11-28) : route empruntee
        et disposition ecrite. Meryl et les soldats suivent une route de la
        famille ALLY_ROUTE_KIND ; un Gekko nain, une route de la sienne."""
        if getattr(self, "_ally_teams_pid", None) != self.pid:
            self._ally_teams, self._ally_teams_pid = {}, self.pid
        return self._ally_teams.setdefault(key, {"route": None, "layout": None})

    def _ally_hold(self, allies: list[int], team: dict) -> None:
        """Combat : poste de garde d'un point a la position du premier allie
        qui suit la route empruntee, ecrit une fois par combat."""
        route = team["route"]
        if not route or route["pid"] != self.pid or not route.get("entry"):
            return
        bound = [a for a in allies
                 if self._spawn_q(self._spawn_q(a + self.ALLY_FOLLOWER) + self.ALLY_FOLLOWER_ENTRY) == route["entry"]]
        if not bound:
            return
        here = struct.unpack("<3f", self.proc.read_bytes(bound[0] + self.ALLY_POSITION, 12))
        layout = team["layout"] or ("",)
        if layout[0] == "hold" and math.dist(layout[1], here) < self.ALLY_STOP_NEAR:
            return
        # poste absent ou laisse loin derriere (un poste d'un combat
        # precedent la faisait courir vers lui a travers un mur, 2026-11-07)
        self.proc.write_bytes(route["address"], self._ally_point(
            here, here, self.ALLY_STOP_ACTION, self.ALLY_MOVE_RUN, self.ALLY_STOP_WAIT, 0, self.ALLY_STOP_FLAGS))
        self.proc.write_bytes(route["entry"] + 8, struct.pack("<H", 1))
        for ally in bound:
            self._ally_steer(ally, route, 0, struct.unpack("<3f", self.proc.read_bytes(ally + self.ALLY_POSITION, 12)))
        team["layout"] = ("hold", here)

    # PNJ apparus avec la case cochee (2026-11-28) : acteur -> vtable,
    # famille de routes (None = celle de Meryl). Passes au camp 128 (octet de
    # poids fort de acteur+0x43D0, celui du Rat Patrol) : un Gekko nain ainsi
    # regle a vu Snake sans donner l'alerte.
    ALLY_CAMP_BYTE = 0x43D7
    ALLY_CAMP = 0x80
    ALLY_SPAWN_LIFE = 30000  # vie et maximum (objet de vie +0x314 / +0x318), comme Meryl

    # Vie d'un Gekko nain (2026-11-28) : pas d'objet de vie en +0x42B0 ; elle
    # est dans un objet du gestionnaire des mini Gekko (ZoneMixin), sans
    # pointeur vers l'acteur, dont la position (+0x570) est celle de l'acteur
    # (+0x2D0). Les detruits restent dans la liste des soldats avec leur
    # route : ils la « prenaient » encore.
    KGEK_BODY_POSITION = 0x570
    KGEK_BODY_NEAR = 150.0

    def _kgek_bodies(self) -> list[tuple[float, float, float]]:
        """Positions des mini Gekko debout (vivants) de la zone."""
        out = []
        for body in self._zone_mini_gekkos():
            out.append(struct.unpack("<3f", self.proc.read_bytes(body + self.KGEK_BODY_POSITION, 12)))
        return out

    def _ally_actor_alive(self, actor: int, bodies) -> bool:
        """Soldat : objet de vie (vie > 0, ou absent) ; Gekko nain : un mini
        Gekko debout a sa position. bodies : _kgek_bodies(), lu une fois."""
        if self._spawn_q(actor) - self.base == self.SPAWN_TYPES["gekko_dwarf"]["vtable"]:
            here = struct.unpack("<3f", self.proc.read_bytes(actor + self.ALLY_POSITION, 12))
            return any(math.dist(here, body) < self.KGEK_BODY_NEAR for body in bodies)
        life_object = self._spawn_q(actor + self.ALLY_LIFE_OBJECT)
        return not life_object or struct.unpack("<i", self.proc.read_bytes(life_object + self.ALLY_LIFE, 4))[0] > 0

    def _follow_register(self, kind: dict, actor: int) -> None:
        if not actor or kind is self.SPAWN_TYPES.get("meryl"):
            return  # Meryl suit deja, apparue avec ou sans la case
        self.proc.write_bytes(actor + self.ALLY_CAMP_BYTE, bytes([self.ALLY_CAMP]))
        # vie de Meryl (30000, maximum compris) au lieu de 100 : un rebelle
        # allie mourait vite face aux PMC (2026-11-28)
        life_object = self._spawn_q(actor + self.ALLY_LIFE_OBJECT)
        if life_object:
            self.proc.write_bytes(life_object + self.ALLY_LIFE, struct.pack("<ii", self.ALLY_SPAWN_LIFE, self.ALLY_SPAWN_LIFE))
        if any(kind is self.SPAWN_TYPES.get(name) for name in self.SPAWN_ALLY_NO_FOLLOW):
            return
        self._followers_alive()  # liste de ce processus (retrouvee si besoin)
        family = kind["route_family"][0] if kind.get("route_family") else None
        self._followers[actor] = {"vtable": kind["vtable"], "family": family,
                                  "name": getattr(self, "_spawn_requested", "rebel"),
                                  "look": getattr(self, "_spawn_look_now", None)}

    def _followers_alive(self) -> list[int]:
        if getattr(self, "_followers_pid", None) != self.pid:
            # trainer relance : PNJ crees par le trainer (nom) et passes allies
            self._followers, self._followers_pid = {}, self.pid
            for kind in self.SPAWN_TYPES.values():
                if not kind.get("vtable") or kind is self.SPAWN_TYPES.get("meryl"):
                    continue
                for actor in self._spawn_tasks(kind["vtable"]):
                    if (self._ally_is_spawned(actor)
                            and self.proc.read_bytes(actor + self.ALLY_CAMP_BYTE, 1)[0] >= self.ALLY_CAMP):
                        family = kind["route_family"][0] if kind.get("route_family") else None
                        self._followers[actor] = {"vtable": kind["vtable"], "family": family}
        tasks, out, bodies = {}, [], None
        for actor, info in list(self._followers.items()):
            vtable = info["vtable"]
            if vtable not in tasks:
                tasks[vtable] = self._spawn_tasks(vtable)
            if actor not in tasks[vtable]:
                del self._followers[actor]
                continue
            if info["family"] is not None and bodies is None:
                bodies = self._kgek_bodies()
            if self._ally_actor_alive(actor, bodies or []):
                out.append(actor)
        return out

    # « Viens a moi » (2026-12-06) : les allies soldats vivants (Meryl et PNJ
    # apparus avec « Allie ») sont places autour de Snake par la fonction de
    # placement du jeu (voir ally_recall). Pas le Gekko nain : cette fonction
    # le faisait planter (99A8F5, 2026-11-20).
    ALLY_RECALL_SPAN = 0x5000
    ALLY_RECALL_SPOTS = ((400.0, 0.0), (-400.0, 0.0), (0.0, 400.0), (0.0, -400.0),
                         (700.0, 700.0), (-700.0, 700.0), (700.0, -700.0), (-700.0, -700.0))

    # Laisse (2026-12-06) : un allie soldat qui reste plus de ALLY_LEASH_TIME a
    # plus de ALLY_LEASH de Snake, hors attente, action et combat, est replace
    # pres de lui (Big Mama repartait sans cesse vers un endroit, cause non
    # trouvee : ni sa route, ni son acteur, ni son escouade).
    ALLY_LEASH = 30000.0
    ALLY_LEASH_TIME = 3.0

    # Nom de l'escouade (2026-12-06) : l'oeil solide affiche la chaine pointee
    # par [acteur+0x4580]+0x70 (fiche de l'unite, partagee par ses soldats :
    # « Rebel », « P.Armement »...), sinon « No Name » (805F4D, 8BFF5C).
    # L'unite d'un allie apparu par le trainer n'a pas de nom : on y met le
    # notre (texte ASCII dans une page a nous). Vide : rien n'est touche.
    ALLY_SQUAD_NAME_MAX = 16
    ALLY_UNIT_INFO, ALLY_UNIT_NAME = 0x4580, 0x70
    ally_squad_name = ""

    def _ally_squad_name_tick(self, allies: list[int]) -> None:
        name = self.ally_squad_name.encode("ascii", "ignore")[:self.ALLY_SQUAD_NAME_MAX]
        if getattr(self, "_squad_text_pid", None) != self.pid:
            self._squad_text, self._squad_text_pid, self._squad_written = None, self.pid, None
        if not name:
            return
        if self._squad_text is None:
            self._squad_text = self._spawn_alloc(0x40, PAGE_READWRITE)
        if self._squad_written != name:
            self.proc.write_bytes(self._squad_text, name + bytes(0x40 - len(name)))
            self._squad_written = name
        for ally in allies:
            if not self._ally_is_spawned(ally):
                continue  # Meryl du jeu, Rat Patrol : leur escouade a son nom
            info = self._spawn_q(ally + self.ALLY_UNIT_INFO)
            if info and self._spawn_q(info + self.ALLY_UNIT_NAME) != self._squad_text:
                self.proc.write_bytes(info + self.ALLY_UNIT_NAME, struct.pack("<Q", self._squad_text))

    def _ally_leash(self, allies: list[int], position, now: float) -> None:
        far = []
        for ally in allies:
            team = self._ally_team(ally)
            if team.get("action") is not None:
                team.pop("far_since", None)
                continue
            here = struct.unpack("<3f", self.proc.read_bytes(ally + self.ALLY_POSITION, 12))
            if math.dist(here, position) < self.ALLY_LEASH:
                team.pop("far_since", None)
                continue
            since = team.setdefault("far_since", now)
            if now - since > self.ALLY_LEASH_TIME:
                far.append(ally)
        if far and self.ally_recall(far):
            for ally in far:
                self._ally_team(ally).pop("far_since", None)
            self._follow_log(-3, f"laisse : {[hex(a) for a in far]} replace(s) pres de Snake")

    def ally_recall(self, only: list[int] | None = None) -> int:
        """Allies soldats places autour de Snake par la fonction de placement du
        jeu (celle de la relance de l'IA), dans un fil comme les apparitions.
        Les ecritures directes des copies de position (premiere version) ne
        deplacaient pas son point d'ancrage : un allie relance loin de Snake y
        retournait en courant apres chaque « Viens a moi » (2026-12-06)."""
        if not (self.connected and self.sane) or self._ally_busy_now():
            return 0
        snake = self.player_position()
        allies = only if only is not None else self._ally_alive()
        if snake is None or not allies:
            return 0
        if not (self.pid and self.speed.ensure_injected(self.pid) and self.speed.main_loop_hook_installed()):
            return 0
        self._ally_busy = True
        spots = [(ally, (snake[0] + dx, snake[1] + self.SPAWN_GROUND_OFFSET, snake[2] + dz))
                 for ally, (dx, dz) in zip(allies, self.ALLY_RECALL_SPOTS)]

        def run():
            self._game_lock().acquire()
            try:
                funcs = self._live_funcs(self.SPAWN_FUNCS)
                if funcs is None:
                    return
                page = self._ally_command_page()
                for ally, (x, y, z) in spots:
                    self.proc.write_bytes(page + 0xF00, struct.pack("<4f", x, y, z, 1.0))
                    self.speed.game_call(funcs["warp"], ally, page + 0xF00, 0, timeout=10.0)
                    team = getattr(self, "_ally_teams", {}).get(ally)
                    if team is not None:
                        team["layout"], team["progress"] = None, None  # nouvelle fenetre depuis sa nouvelle place
                        team["wait"] = None  # en attente : il attend la ou il a ete place
            except (OSError, struct.error, ValueError, KeyError) as exc:
                self._follow_log(0, f"Viens a moi en echec : {exc!r}")
            finally:
                self._ally_busy = False
                self._game_lock().release()

        threading.Thread(target=run, daemon=True).start()
        return len(spots)

    def _follow_team_route(self, family: int) -> int | None:
        """Route libre de cette famille pour une apparition avec la case (la
        plus longue, suivie par aucun vivant, allies compris) : le suivi
        l'adopte ensuite pour ce PNJ. None : pas de route libre (route la plus
        proche de Snake)."""
        route = self._ally_pick_route(getattr(self, "_ally_banned", set()), family=family, allies=[])
        return route["name"] if route and route["name"] <= 0xFFFFFF else None

    @staticmethod
    def _ally_vertical(a, b) -> bool:
        """Pas surtout vertical : plus de hauteur que de distance au sol."""
        return abs(b[1] - a[1]) > math.hypot(b[0] - a[0], b[2] - a[2])

    def ally_follow_tick(self, enabled: bool) -> None:
        """Mode compagnon (2026-11-07, etendu le 2026-11-28 a tout PNJ apparu
        avec la case). Par famille de routes, une route de la zone que personne
        ne suit est empruntee ; Meryl et les soldats y sont attaches par la
        commande 0x48CC82, un Gekko nain des son apparition (route de sa
        recette). Ensuite tout passe par ses donnees et par le suivi de route
        de chacun (acteur+0x42D8) :
          - en marche : la route ne garde que les pas de Snake devant eux,
            du plus proche jusqu'au dernier, ALLY_STOP_BEHIND derriere
            lui (nombre de points reduit d'autant, dans la table du jeu) ;
          - a l'arrivee : route d'un point, poste de garde (attente infinie,
            action 3 debout / 4 accroupie), ils ne bougent plus ;
          - allure et action ecrites en direct dans leur suivi.
        Un point atteint passe au suivant dans la meme image : jamais une
        route dont tous les points sont identiques sans attente (gel)."""
        now = time.monotonic()
        if not enabled:
            if any(team["route"] for team in getattr(self, "_ally_teams", {}).values()):
                self.ally_follow_release()
            if getattr(self, "_ally_war_added", None):
                self._ally_war(False)
            return
        if now - getattr(self, "_ally_follow_last", 0.0) < self.ALLY_FOLLOW_PERIOD:
            return
        self._ally_follow_last = now
        position = self.player_position()
        main = self._ally_alive()
        families: dict[int, list[int]] = {}
        for actor in self._followers_alive():
            family = self._followers[actor]["family"]
            if family is not None:
                families.setdefault(family, []).append(actor)
        everyone = main + [a for group in families.values() for a in group]
        alert = self.read_alert_state() != 0
        # combat seulement quand Snake est en alerte (demande du 2026-12-06) :
        # un ennemi qui visait un allie le laissait a son IA, il ne suivait plus
        # (_ally_engaged n'est plus utilise ici)
        if everyone and alert:
            self._ally_war_until = now + self.ALLY_WAR_HOLD
        fighting = bool(everyone) and now < getattr(self, "_ally_war_until", 0.0)
        if fighting and not getattr(self, "_ally_was_fighting", False):
            self._ally_free_for_combat(everyone)
        if main and not alert and now - getattr(self, "_ally_spotted_last", 0.0) > self.ALLY_SPOT_PERIOD:
            self._ally_spotted_last = now
            self._ally_spotted(main)
        if fighting and now - getattr(self, "_ally_hostile_last", 0.0) > self.ALLY_HOSTILE_PERIOD:
            self._ally_hostile_known(main)
            self._ally_hostile_last = now
        self._ally_was_fighting = fighting
        # Hostilite a sens unique (2026-12-06, demande : un ennemi qui voit un
        # allie doit donner l'alerte) : les PMC tiennent l'escouade pour ennemie
        # en permanence ; l'escouade ne tient les PMC pour ennemis qu'en alerte
        # (en permanence, un rebelle allie chargeait un PMC connu a 79 m, hors
        # de vue, droit contre un mur, 2026-11-28).
        self._ally_war(fighting and bool(main), pmc_side=bool(main))
        self._follow_log(-1, f"equipe de Meryl {[hex(a) for a in main]}, autres {[(hex(f), [hex(a) for a in g]) for f, g in families.items()]}, "
                             f"suiveurs inscrits {len(getattr(self, '_followers', {}))}, combat {fighting}")
        if position is None or not everyone:
            return
        move = self._ally_auto_move(position, everyone, now)
        post_action = self.ally_point_action if self.ally_point_action >= 0 else (
            self.ALLY_STOP_ACTION_PRONE if getattr(self, "_ally_snake_prone", False) else
            self.ALLY_STOP_ACTION_CROUCH if getattr(self, "_ally_snake_crouched", False) else self.ALLY_STOP_ACTION)
        # trace de Snake (commune aux equipes)
        trail = getattr(self, "_ally_trail", [])
        if not trail or math.dist(trail[-1], position) >= self.ALLY_TRAIL_STEP:
            # Snake repasse pres d'un pas deja fait : la boucle est retiree (le
            # pas le plus proche des allies sautait d'un passage a l'autre et
            # ils refaisaient la boucle, 2026-11-28)
            again = next((i for i in range(len(trail) - 3) if math.dist(trail[i], position) < self.ALLY_TRAIL_STEP), None)
            # pas si un allie est encore sur le morceau a retirer : il perdait sa
            # trace et devait rejoindre Snake en ligne droite, bloque par le
            # decor (repasse pres du debut de la trace, 2026-12-06) ; il refait
            # la boucle, un chemin deja parcouru
            if again is not None and any(
                    team.get("progress") in trail[again + 1:] for team in getattr(self, "_ally_teams", {}).values()):
                again = None
            if again is not None:
                trail = trail[:again + 1]
            # montee ou descente verticale (echelle, 2026-12-06) : seuls le pas
            # du pied et celui du haut restent. Les pas notes le long de
            # l'echelle etaient des points suspendus, et un PNJ ne la prenait
            # qu'une fois sur deux.
            if len(trail) >= 2 and self._ally_vertical(trail[-2], trail[-1]) and self._ally_vertical(trail[-1], position):
                trail = trail[:-1]
            trail = (trail + [tuple(position)])[-self.ALLY_TRAIL_KEEP:]
            self._ally_trail = trail
        # une route par allie : partagee, elle etait taillee pour le plus en
        # retard et l'autre suivait des points mal places (2026-11-28)
        for team_key in [k for k in getattr(self, "_ally_teams", {}) if k not in everyone]:
            self._ally_release_team(self._ally_teams.pop(team_key))  # mort ou parti
        for slot, ally in enumerate(everyone):
            family = next((f for f, group in families.items() if ally in group), self.ALLY_ROUTE_KIND)
            self._ally_team_tick(family, [ally], everyone, position, fighting, (move, post_action), ally in main, slot)
        if not fighting and not self.ally_wait:
            self._ally_leash(main, position, now)
        self._ally_squad_name_tick(main)

    def _follow_log(self, family: int, message: str) -> None:
        """Etape du suivi dans %TEMP%/mgs4trainer_follow.log, quand elle change
        (mise au point du 2026-11-28 : suivi sans effet, sans erreur visible)."""
        last = getattr(self, "_follow_log_last", {})
        if last.get(family) == message:
            return
        last[family] = message
        self._follow_log_last = last
        try:
            with open(os.path.join(os.environ.get("TEMP", "."), "mgs4trainer_follow.log"), "a", encoding="utf-8") as log:
                log.write(f"{time.strftime('%H:%M:%S')} {family & 0xFFFFFFFFFFFF:#x} {message}\n")
        except OSError:
            pass

    # Ennemis deja connus (2026-12-06, valide en jeu : ils tirent) : une entree
    # de la table des cibles creee avant la guerre garde le statut 1 (connu)
    # tant que l'allie ne revoit pas le soldat ; pendant une alerte, les PMC
    # deja connus passent a 3 (ennemi) dans la table des allies seulement. Le
    # jeu ne remet pas la valeur a 1.
    ALLY_HOSTILE_CAMPS = (1, 16)  # PMC, SMP
    ALLY_HOSTILE_PERIOD = 2.0
    ALLY_FIELD_ENTRIES, ALLY_FIELD_ENTRY = 58, 0x1590

    # Allie repere (2026-12-06, demande : un ennemi qui voit un allie doit
    # donner l'alerte). Le camp 128 des allies fait qu'un PMC qui les voit les
    # note seulement « connu » (statut 1), sans alerte. Le trainer regarde donc
    # la table des cibles des PMC : un allie en vue (drapeaux +0x44 bit 0x2,
    # constate : PMC a 9 m oui, a 20 m non) a moins de ALLY_SPOT_RANGE, et ce
    # PMC donne l'alerte (trigger_real_alert, comme un vrai reperage).
    ALLY_SPOT_PERIOD = 1.0
    ALLY_SPOT_RANGE = 25000.0
    ALLY_SPOT_SEEN = 0x2

    def _ally_spotted(self, allies: list[int]) -> None:
        manager = self._alert_manager()
        if not manager:
            return
        spots = {a: struct.unpack("<3f", self.proc.read_bytes(a + self.ALLY_POSITION, 12)) for a in allies}
        for soldier in self._alert_soldiers(manager):
            try:
                if self.proc.read_bytes(soldier + self.ALLY_CAMP_BYTE, 1)[0] not in self.ALLY_HOSTILE_CAMPS:
                    continue
                life_object = self._spawn_q(soldier + self.ALLY_LIFE_OBJECT)
                if not life_object or struct.unpack("<i", self.proc.read_bytes(life_object + self.ALLY_LIFE, 4))[0] <= 0:
                    continue
                here = struct.unpack("<3f", self.proc.read_bytes(soldier + self.ALLY_POSITION, 12))
                if min(math.dist(here, p) for p in spots.values()) > self.ALLY_SPOT_RANGE:
                    continue
                field = self._spawn_q(soldier + self.ALLY_FIELD)
                if not field:
                    continue
                table = self.proc.read_bytes(field + 0x80, self.ALLY_FIELD_ENTRIES * self.ALLY_FIELD_ENTRY)
                for i in range(self.ALLY_FIELD_ENTRIES):
                    offset = i * self.ALLY_FIELD_ENTRY
                    actor = struct.unpack_from("<Q", table, offset + 0x60)[0]
                    if actor in spots and struct.unpack_from("<I", table, offset + 0x44)[0] & self.ALLY_SPOT_SEEN                             and math.dist(here, spots[actor]) < self.ALLY_SPOT_RANGE:
                        if self.trigger_real_alert(first=soldier):
                            self._follow_log(-4, f"allie {actor:#x} vu par le PMC {soldier:#x} : alerte")
                        return
            except OSError:
                continue

    def _ally_hostile_known(self, allies: list[int]) -> None:
        manager = self._alert_manager()
        hostile = set()
        for soldier in self._alert_soldiers(manager) if manager else []:
            try:
                if self.proc.read_bytes(soldier + self.ALLY_CAMP_BYTE, 1)[0] not in self.ALLY_HOSTILE_CAMPS:
                    continue
                life_object = self._spawn_q(soldier + self.ALLY_LIFE_OBJECT)
                if life_object and struct.unpack("<i", self.proc.read_bytes(life_object + self.ALLY_LIFE, 4))[0] > 0:
                    hostile.add(soldier)  # vivant (pas de balles sur un corps)
            except OSError:
                continue
        for ally in allies:
            field = self._spawn_q(ally + self.ALLY_FIELD)
            if not field:
                continue
            table = self.proc.read_bytes(field + 0x80, self.ALLY_FIELD_ENTRIES * self.ALLY_FIELD_ENTRY)
            for i in range(self.ALLY_FIELD_ENTRIES):
                offset = i * self.ALLY_FIELD_ENTRY
                if struct.unpack_from("<i", table, offset + 0x40)[0] == 1                         and struct.unpack_from("<Q", table, offset + 0x60)[0] in hostile:
                    self.proc.write_bytes(field + 0x80 + offset + 0x40, struct.pack("<i", 3))

    def _ally_free_for_combat(self, allies: list[int]) -> None:
        """Debut d'une alerte : actions et visee annulees, action ordinaire dans
        leur suivi et sur leur point (2026-12-06 : restes en « arme pointee »,
        action 48 de « Visez ici », ils visaient les PMC sans jamais tirer)."""
        self.set_ally_action(None, None)
        for ally in allies:
            follower = self._spawn_q(ally + self.ALLY_FOLLOWER)
            if not follower:
                continue
            self.proc.write_bytes(follower + self.ALLY_FOLLOWER_ACTION, struct.pack("<H", self.ALLY_POINT_PLAIN))
            route = (getattr(self, "_ally_teams", {}).get(ally) or {}).get("route")
            if route and route.get("entry") == self._spawn_q(follower + self.ALLY_FOLLOWER_ENTRY):
                count = struct.unpack("<H", self.proc.read_bytes(route["entry"] + 8, 2))[0]
                for k in range(min(count, route["count"])):
                    self.proc.write_bytes(route["address"] + 0x30 * k + 0x1C, struct.pack("<H", self.ALLY_POINT_PLAIN))

    def _ally_team_tick(self, family: int, allies: list[int], everyone: list[int], position,
                        fighting: bool, style: tuple[int, int], command: bool, slot: int = 0) -> None:
        try:
            self._ally_team_step(family, allies, everyone, position, fighting, style, command, slot)
        except Exception as exc:  # noqa: BLE001 - note puis relancee
            import traceback
            self._follow_log(family, "erreur " + "".join(traceback.format_exception(exc)))
            raise

    def _ally_team_step(self, family: int, allies: list[int], everyone: list[int], position,
                        fighting: bool, style: tuple[int, int], command: bool, slot: int = 0) -> None:
        log = lambda message: self._follow_log(allies[0], message)
        team = self._ally_team(allies[0])  # une route par allie
        route = team["route"]
        if route and (route["pid"] != self.pid or not route.get("entry")
                      or self._ally_route_entry(route["name"]) != route["entry"]):
            team["route"] = route = None  # zone rechargee : la route d'origine est revenue
        if route and self._ally_route_taken(route, everyone):
            # un soldat a recu la route empruntee (un PMC suivait Snake comme
            # Meryl, 2026-11-07) : rendue telle quelle, une autre est empruntee
            self._ally_release_team(team)
            self._ally_banned = getattr(self, "_ally_banned", set()) | {route["name"]}
            route = None
        if route is None:
            prefer = None
            if not command:
                follower = self._spawn_q(allies[0] + self.ALLY_FOLLOWER)
                entry = self._spawn_q(follower + self.ALLY_FOLLOWER_ENTRY) if follower else 0
                prefer = struct.unpack("<I", self.proc.read_bytes(entry, 4))[0] if entry else None
            route = self._ally_pick_route(getattr(self, "_ally_banned", set()), family=family, allies=everyone,
                                          prefer=prefer)
            team["route"], team["layout"] = route, None
            if route is None:
                log("aucune route libre")
                return

        if command:
            # attache : une fois par allie (et apres relance de son IA), avant
            # tout le reste, combat compris : une Meryl apparue pendant une
            # alerte suivait sinon la route de sa recette (patrouille de la
            # zone, 19 points) en ligne droite, a travers un mur (2026-11-07)
            if getattr(self, "_ally_kicked_pid", None) != self.pid:
                self._ally_kicked, self._ally_kicked_pid = set(), self.pid
            new = [a for a in allies if a not in self._ally_kicked and self._ally_is_spawned(a)]
            if new:
                log(f"relance de l'IA de {[hex(a) for a in new]} (route {route['name']:#x})")
                self.ally_kick(new, 0)  # relance de son IA, sans ordre de route
                return
            # attache par la commande de route : le jeu ramene le suivi a la
            # route de la fiche de l'acteur a chaque image (une route a nous,
            # hors des groupes, etait quittee en moins de 20 ms, 2026-11-07)
            unbound = [a for a in allies if self._spawn_q(self._spawn_q(a + self.ALLY_FOLLOWER) + self.ALLY_FOLLOWER_ENTRY)
                       != route["entry"]]
            if unbound:
                # la route empruntee ramenee d'abord a sa position (poste d'un
                # point) : elle ne part ni vers le debut d'origine de la route
                # ni vers un ancien pas de la trace
                here = struct.unpack("<3f", self.proc.read_bytes(unbound[0] + self.ALLY_POSITION, 12))
                self.proc.write_bytes(route["address"], self._ally_point(
                    here, here, self.ALLY_STOP_ACTION, self.ALLY_MOVE_RUN, self.ALLY_STOP_WAIT, 0,
                    self.ALLY_STOP_FLAGS))
                self.proc.write_bytes(route["entry"] + 8, struct.pack("<H", 1))
                team["layout"] = ("hold", here)
                if team.get("bound_once") or team.get("sends", 0) >= 2:
                    # deja attache une fois : le jeu lui a donne une autre route,
                    # ramene directement sur la sienne
                    for ally in unbound:
                        self._ally_bind(ally, route, family)
                    log(f"ramene sur sa route {route['name']:#x} (le jeu lui en avait donne une autre)")
                    return
                sent = self._ally_send([(a, route["name"], 0) for a in unbound])
                team["sends"] = team.get("sends", 0) + (1 if sent else 0)  # sans effet deux fois : attache directe
                log(f"ordre de route {route['name']:#x} a {[hex(a) for a in unbound]} : {'envoye' if sent else 'refuse (occupe)'}")
                return
            team["bound_once"] = True
            for ally in allies:
                # groupe de rechange sur celui de sa route (une reattribution du
                # jeu y pioche)
                if self.proc.read_bytes(ally + self.SPAWN_ROUTE_GROUPS, 8) != struct.pack("<II", family, route["slot"][0]):
                    self.proc.write_bytes(ally + self.SPAWN_ROUTE_GROUPS, struct.pack("<II", family, route["slot"][0]))
        else:
            # attaches a leur apparition (route de leur recette) ; ni commande
            # ni replacement (le placement du jeu plantait le Gekko nain, 99A8F5)
            bound = [a for a in allies if self._spawn_q(self._spawn_q(a + self.ALLY_FOLLOWER) + self.ALLY_FOLLOWER_ENTRY)
                     == route["entry"]]
            if not bound:
                # sur une autre route (reattribution du jeu) : ramene directement
                for ally in allies:
                    self._ally_bind(ally, route, family)
                log(f"ramene sur sa route {route['name']:#x}")
                return
            allies = bound
            if not allies:
                log(f"aucun n'est sur la route {route['name']:#x}")
                return

        if fighting:
            # en alerte, son IA de combat agit seule : piloter son suivi de
            # route la ramenait sans cesse a la trace, elle ne ripostait pas
            # et courait contre un mur (2026-11-07). Le poste est ramene une
            # fois a sa position : laisse tel quel, elle repartait en ligne
            # droite vers l'ancien poste, a travers un mur. En deplacement
            # (acteur+0x45E0 bit 0x800), son module de cible ne vise que sa
            # destination et elle ne tire pas.
            # 2026-12-06 : plus de poste de garde pendant le combat (route
            # reduite a un point a sa position, replace s'il s'eloignait de
            # 7 m) : son IA de combat le deplacait et ce poste le rappelait
            # vers un point que Snake ne lui avait pas donne. La route reste
            # telle quelle, le suivi reprend apres le combat.
            log("combat : laisse a son IA")
            team["layout"] = None  # nouvelle fenetre a la reprise
            return

        move, post_action = style
        if team.get("action_until") and time.monotonic() > team["action_until"]:
            # geste fini (signe Hold / Go, arme baissee) : attente normale, reprise
            # du suivi, ou action suivante (poste debout apres l'arme baissee)
            team["action"], team["action_until"], team["layout"] = team.pop("after_action", None), None, None
        if self.ally_wait or team.get("action") is not None:
            # « Attendez ici » (ou action envoyee a cet allie) : poste a
            # l'endroit ou il etait a l'ordre (repris apres un combat ou « Viens
            # a moi »)
            if team.get("wait") is None:
                team["wait"] = struct.unpack("<3f", self.proc.read_bytes(allies[0] + self.ALLY_POSITION, 12))
            spot = team["wait"]
            # action choisie dans le trainer (case « Action », bouton « Jouer »)
            action = team["action"] if team.get("action") is not None else post_action
            # point regarde : celui de « Visez ici » (sinon sa place)
            if team.get("aim_target"):
                # cible mobile : visee remise sur sa position tant qu'un allie
                # la percoit encore (2026-12-06)
                target = team["aim_target"]
                where = self._ally_aim_track(target)
                if where is None and self._ally_target_dead(target):
                    # cible morte : arme baissee, puis poste debout jusqu'au
                    # prochain ordre (demande du 2026-12-06)
                    team["aim_target"] = None
                    team["action"], team["action_until"] = self.ALLY_LOWER_WEAPON, time.monotonic() + self.ALLY_SIGNAL_TIME
                    team["after_action"] = self.ALLY_STOP_ACTION
                    action = team["action"]
                elif where is None:
                    team["aim_target"] = None  # perdue : derniere position gardee
                elif math.dist(where, team["look"]) > self.ALLY_AIM_MOVED:
                    team["look"] = where
            look = team.get("look") or spot
            angle = int(math.atan2(look[0] - spot[0], look[2] - spot[2]) / (2 * math.pi) * 0x10000) & 0xFFFF \
                if team.get("look") else 0
            wanted = ("wait", spot, style, action, look)
            if team["layout"] != wanted:
                self.proc.write_bytes(route["address"], self._ally_point(
                    spot, look, action, move, self.ALLY_STOP_WAIT, angle, self.ALLY_STOP_FLAGS))
                self.proc.write_bytes(route["entry"] + 8, struct.pack("<H", 1))
                self._ally_steer(allies[0], route, 0, spot)
                follower = self._spawn_q(allies[0] + self.ALLY_FOLLOWER)
                if follower:
                    # le suivi ne recopie le point qu'a l'arrivee : action, regard
                    # et orientation ecrits en direct (essais du 2026-12-06)
                    self.proc.write_bytes(follower + self.ALLY_FOLLOWER_ACTION, struct.pack("<H", action))
                    self.proc.write_bytes(follower + self.ALLY_FOLLOWER_LOOK, struct.pack("<3f", *look))
                    self.proc.write_bytes(follower + self.ALLY_FOLLOWER_ANGLE, struct.pack("<H", angle))
                team["layout"] = wanted
                log(f"attend ici {[round(v) for v in spot]}, action {action}")
            return
        if team.get("wait") is not None:
            team["wait"], team["layout"] = None, None  # fin de l'attente : nouvelle fenetre
            follower = self._spawn_q(allies[0] + self.ALLY_FOLLOWER)
            if follower:
                # l'action du poste (arme pointee de « Visez ici »...) restait
                # dans le suivi jusqu'au point suivant : marche ordinaire
                self.proc.write_bytes(follower + self.ALLY_FOLLOWER_ACTION, struct.pack("<H", self.ALLY_POINT_PLAIN))
        self._ally_live_style(allies, route, style, team)

        # arret ALLY_STOP_BEHIND derriere Snake le long de sa trace, plus
        # ALLY_FORMATION_GAP par allie devant lui dans la liste : chacun sa
        # place sur la trace (ils s'arretaient tous au meme point, 2026-12-06)
        trail = self._ally_trail
        stop_behind = self.ALLY_STOP_BEHIND + slot * self.ALLY_FORMATION_GAP
        behind, cut = 0.0, len(trail) - 1
        while cut > 0 and behind < stop_behind:
            behind += math.dist(trail[cut], trail[cut - 1])
            cut -= 1
        if behind < stop_behind or cut < 1:
            # trace trop courte : poste sur place (ramene a elle si elle s'en
            # est eloignee)
            log(f"trace trop courte ({behind:.0f}) : poste sur place, route {route['name']:#x}")
            self._ally_hold(allies, team)
            return
        path = trail[:cut + 1]
        stop = path[-1]
        heres = {ally: struct.unpack("<3f", self.proc.read_bytes(ally + self.ALLY_POSITION, 12)) for ally in allies}

        layout = team["layout"]
        facing = int(math.atan2(position[0] - stop[0], position[2] - stop[2]) / (2 * math.pi) * 0x10000) & 0xFFFF
        if all(math.dist(heres[a], stop) < self.ALLY_STOP_NEAR for a in allies):
            # poste : 1 point (attente infinie), elle ne bouge plus
            wanted = ("post", stop, style)
            log(f"arrive : poste, route {route['name']:#x}")
            if layout != wanted:
                self.proc.write_bytes(route["address"], self._ally_point(
                    stop, stop, post_action, move, self.ALLY_STOP_WAIT, facing, self.ALLY_STOP_FLAGS))
                self.proc.write_bytes(route["entry"] + 8, struct.pack("<H", 1))
                for ally in allies:
                    self._ally_steer(ally, route, 0, stop)
                team["layout"] = wanted
            return

        # en marche (2026-11-28) : fenetre de pas de la trace devant lui, un
        # tous les ALLY_WINDOW_STRIDE, gardee tant qu'il n'approche pas de sa
        # fin. Reecrire toute la trace a chaque pas de Snake (sous-echantillon
        # qui changeait a chaque fois) le renvoyait sans cesse vers un autre
        # point : il avancait par a-coups et coupait en ligne droite.
        ally, here = allies[0], heres[allies[0]]
        points = layout[1] if layout and layout[0] == "trail" else None
        if points:
            k = min(range(len(points)), key=lambda i: (math.dist(points[i], here), -i))
            if math.dist(points[k], here) < self.ALLY_WINDOW_LOST and (k < len(points) - 2 or points[-1] == stop):
                return
        # jamais en arriere sur la trace : la recherche part du pas ou il etait
        # (sa fenetre sautait d'un passage de Snake a l'autre, il restait sur
        # place, 2026-11-28) ; trace raccourcie (boucle retiree) : tout
        start = path.index(team["progress"]) if team.get("progress") in path else 0
        # parmi les pas tout proches de lui, le plus recent : la trace qui
        # repasse au meme endroit le renvoyait sur l'ancien passage, il refaisait
        # tout le detour (apres « Viens a moi », 2026-12-06)
        close = [i for i in range(start, len(path)) if math.dist(path[i], here) < self.ALLY_TRAIL_SAME]
        nearest = max(close) if close else min(range(start, len(path)), key=lambda i: (math.dist(path[i], here), -i))
        team["progress"] = path[nearest]
        picks = list(range(nearest, len(path), self.ALLY_WINDOW_STRIDE))
        if picks[-1] != len(path) - 1:
            picks.append(len(path) - 1)
        # pas de part et d'autre d'un changement de hauteur toujours gardes :
        # un pas sur deux sautait parfois le pied de l'echelle (2026-12-06)
        steps = {i for k in range(nearest, len(path) - 1)
                 if abs(path[k + 1][1] - path[k][1]) > self.ALLY_TRAIL_CLIMB for i in (k, k + 1)}
        picks = sorted(set(picks) | steps)
        picks = picks[:route["count"]]
        if len(picks) < 2:
            picks = [max(len(path) - 2, 0), len(path) - 1]
        ahead = [path[i] for i in picks]
        log(f"en marche : nouvelle fenetre de {len(ahead)} pas ({nearest} -> {picks[-1]} sur {len(path)}), route {route['name']:#x}")
        data = b"".join(self._ally_point(point, ahead[i + 1], self.ALLY_POINT_PLAIN, move)
                        for i, point in enumerate(ahead[:-1]))
        # dernier pas : poste de garde (attente infinie) ; la fenetre est
        # remplacee avant qu'il l'atteigne (sauf a l'arret)
        data += self._ally_point(ahead[-1], ahead[-1], post_action, move, self.ALLY_STOP_WAIT, facing,
                                 self.ALLY_STOP_FLAGS)
        self.proc.write_bytes(route["address"], data)
        self.proc.write_bytes(route["entry"] + 8, struct.pack("<H", len(ahead)))
        self._ally_steer(ally, route, 1, ahead[1])
        team["layout"] = ("trail", tuple(ahead), style)

    def _game_lock(self) -> threading.Lock:
        """Une commande de jeu a la fois (apparition, ordres aux allies)."""
        if not hasattr(self, "_game_lock_obj"):
            self._game_lock_obj = threading.Lock()
        return self._game_lock_obj

    def _ally_busy_now(self) -> bool:
        """Les ordres aux allies s'effacent devant une apparition en attente
        ou un ordre deja en cours (ils reviennent toutes les 2 s)."""
        return getattr(self, "_spawn_busy", False) or getattr(self, "_ally_busy", False)

    spawn_follow = False  # case « Me suit » au moment du clic (voir ally_follow_tick)
    _spawn_follow_now = False

    def _spawn_run(self, kind: dict, follow: bool = False, look: int | None = None) -> None:
        # attend la fin d'un ordre en cours (mode compagnon) au lieu d'etre
        # refusee : apparitions qui echouaient au hasard (2026-11-07)
        locked = self._game_lock().acquire(timeout=15.0)
        self._spawn_step = "verrou du jeu"
        result, error = False, None
        try:
            if locked:
                self._spawn_follow_now, self._spawn_last, self._spawn_look_now = follow, 0, look
                result = self._spawn_enemy(kind)
                if result and follow:
                    self._spawn_step = "suivi"
                    self._follow_register(kind, self._spawn_last)
                if result and look is not None:
                    # apparence, dans le meme fil et sous le meme verrou : le
                    # suivi (relance de l'IA, ordre de route) attend la fin
                    self._spawn_step = "apparence"
                    time.sleep(0.5)  # instance du modele placee sur lui
                    if self._equip_lock.acquire(blocking=False):
                        try:
                            result = self._set_npc_model_live(look, (), None, self._spawn_last) is not False
                        finally:
                            self._equip_lock.release()
                    else:
                        result = False
        except Exception as exc:  # noqa: BLE001 - toute erreur notee (echec muet le 2026-11-24)
            error = exc
        finally:
            if locked:
                self._game_lock().release()
            self._spawn_busy = False
        if not result:
            self._spawn_log(kind, error)
            if error is not None and not isinstance(error, (OSError, struct.error, ValueError, KeyError, StopIteration)):
                import traceback
                try:
                    with open(os.path.join(os.environ.get("TEMP", "."), "mgs4trainer_spawn.log"), "a", encoding="utf-8") as log:
                        log.write("".join(traceback.format_exception(error)))
                except OSError:
                    pass

    def _spawn_log(self, kind: dict, error) -> None:
        """Echec d'une apparition : etape et zone dans %TEMP%/mgs4trainer_spawn.log."""
        try:
            location = self.read_location()
        except (OSError, AttributeError):  # jeu ferme pendant l'apparition
            location = None
        name = next((k for k, v in self.SPAWN_TYPES.items() if v is kind), "?")
        line = (f"{time.strftime('%Y-%m-%d %H:%M:%S')} {name} zone={location[0] if location else '?'} "
                f"echec a l'etape : {getattr(self, '_spawn_step', '?')}" + (f" ({error!r})" if error else "") + "\n")
        try:
            with open(os.path.join(os.environ.get("TEMP", "."), "mgs4trainer_spawn.log"), "a", encoding="utf-8") as log:
                log.write(line)
        except OSError:
            pass

    def _spawn_q(self, address: int) -> int:
        return struct.unpack("<Q", self.proc.read_bytes(address, 8))[0]

    def _spawn_enemy(self, kind: dict) -> bool:
        funcs = self._live_funcs(self.SPAWN_FUNCS)
        position = self.player_position()
        self._spawn_step = "fonctions/position"
        if funcs is None or position is None:
            return False
        if self._spawn_q(self.base + self.SPAWN_CURRENT_UNIT_RVA):
            return False  # un script de creation est en cours
        if kind.get("boss"):
            return self._spawn_boss(kind, funcs, position)
        self._spawn_step = "detours de route/gestionnaires"
        if not self._spawn_patch_route() or not self._spawn_managers(funcs):
            return False
        self._spawn_step = "QG"
        # Pas de PMC dans l'escouade rebelle (essai du 2026-11-28, plantage) :
        # le traitement des escouades rebelles (ABAF80) appelle la methode
        # +0x5C0 de chaque membre ; la table de la classe PMC (0x12F4838 en
        # 1.4.2) s'arrete avant, +0x5C0 y vaut 0x3005992B7 : saut dans le vide
        # (violation DEP) a l'arrivee de Meryl dans l'escouade.
        # Allie rebelle : QG de l'escouade de Snake au lieu du QG rebelle du jeu
        # (2026-12-06). Le Humvee de s01a57l porte le nom du QG rebelle
        # (+0xAFC) : cree par le trainer puis mis en guerre contre les PMC, il
        # faisait du Humvee (conduit par un PMC) une cible pour les PMC.
        squad = self._spawn_follow_now and kind["group"] == self.SPAWN_GROUP_REBEL
        if not self._spawn_group(funcs, self.SPAWN_GROUP_SQUAD if squad else kind["group"]):
            return False
        if kind.get("no_death_camera") and not self._spawn_patch_death_camera():
            return False
        self._spawn_step = "ressources"
        if not self._spawn_register(funcs, kind["zone"], kind.get("extra_resources", ())):
            return False
        self.move_loop_guard()
        # Commandes prealables (2026-11-20, Gekko nain : module du joueur
        # PL_PLG_KGEK que son script cree avant eux), une fois par zone.
        if kind.get("before"):
            self._spawn_step = "commandes prealables"
            here = self.read_location()
            done = getattr(self, "_spawn_before_done", set())
            for args in kind["before"]:
                key = (self.pid, here[0] if here else None, args)
                if key in done:
                    continue
                if self._spawn_command(args, funcs["chara"], positional=4) is None:
                    return False
                done.add(key)
            self._spawn_before_done = done
        # Une fois les groupes crees par le trainer dans une zone, toutes les
        # apparitions suivantes de cette zone recoivent des routes locales.
        location = self.read_location()
        zone_key = (self.pid, location[0] if location else None)
        self._spawn_step = "groupes de routes"
        route_fallback = not self._spawn_zone_groups()
        if route_fallback:
            if not self._spawn_route_groups_setup(funcs):
                return False
            self._spawn_route_fallback_zone = zone_key
        elif getattr(self, "_spawn_route_fallback_zone", None) == zone_key:
            route_fallback = True
        self._spawn_step = "groupe de l'unite"
        unit_template = self._spawn_unit_for_zone(kind["unit"])
        if unit_template is None:
            return False
        if squad:
            rebel = b"" + self.SPAWN_GROUP_REBEL.to_bytes(3, "little")
            if rebel not in unit_template:
                return False
            unit_template = unit_template.replace(rebel, b"" + self.SPAWN_GROUP_SQUAD.to_bytes(3, "little"))
        actor_template = kind["actor"]
        if route_fallback:
            unit_template = self._spawn_local_routes(unit_template, position)
            actor_template = self._spawn_local_routes(actor_template, position)
        elif kind.get("local_routes"):
            actor_template = self._spawn_local_routes(actor_template, position)
        if kind.get("route_family"):
            # route de sa famille la plus proche de Snake, a son niveau
            # (Gekko nain : B2AE19 en dur passait sur un mur 6 m plus haut,
            # il roulait contre, 2026-11-28)
            self._spawn_step = "route de sa famille"
            family, recipe_route = kind["route_family"]
            # avec la case : la route de son equipe (empruntee pour suivre Snake)
            forced = self._follow_team_route(family) if self._spawn_follow_now else None
            actor_template = self._spawn_family_route(actor_template, position, family, recipe_route, forced)
            if actor_template is None:
                return False
        self._spawn_step = "place dans la liste des ennemis"
        if not self._spawn_enemy_slot(funcs):
            return False
        self._spawn_names = self._spawn_next_names()
        units = self._spawn_tasks(self.SPAWN_UNIT_VTABLE_RVA)
        unit_args = self._spawn_named(unit_template, self._spawn_names)
        self._spawn_step = "creation de l'unite"
        if self._spawn_command(unit_args, funcs["chara_named"]) is None:
            return False
        created = self._spawn_tasks(self.SPAWN_UNIT_VTABLE_RVA) - units
        if len(created) != 1:
            return False
        unit = created.pop()
        actors = self._spawn_tasks(kind["vtable"])
        actor_name = self._spawn_names + 1
        self._spawn_step = "creation de l'acteur"
        if self._spawn_command(self._spawn_named(actor_template, actor_name), funcs["chara"], unit) is None:
            return False
        created = self._spawn_tasks(kind["vtable"]) - actors
        if len(created) != 1:
            return False
        soldier = self._spawn_last = created.pop()
        if self._spawn_follow_now and kind is not self.SPAWN_TYPES.get("meryl"):
            # allie : camp de Snake des sa creation, avant placement et IA (ecrit
            # a la fin, l'escouade visait Snake le temps de l'apparition, 2026-12-06)
            self.proc.write_bytes(soldier + self.ALLY_CAMP_BYTE, bytes([self.ALLY_CAMP]))
        self._spawn_step = "reglage"
        if kind["setup"]:
            args, positional, name_offset = kind["setup"]
            args = args[:name_offset] + struct.pack("<I", actor_name) + args[name_offset + 4:]
            if self._spawn_command(args, funcs["chara"], positional=positional) is None:
                return False
        # Gekko nain : place par sa route, pas de suite de soldat. La
        # teleportation des soldats marque son composant de modele, et sa mise
        # a jour suivante voulait le recaler au sol avec +0x238 (vide chez lui,
        # plantage 99A8F5, 2026-11-20).
        if kind.get("no_warp"):
            if kind.get("start_no_warp"):
                return self._spawn_start_in_place(soldier, funcs)
            return True
        # Tout de suite : ne au point (0, 0, 0), il tomberait sous la carte.
        target = self._spawn_alloc(0x100, PAGE_READWRITE)
        x, y, z = position
        self.proc.write_bytes(target, struct.pack(
            "<4f", x + kind["distance"], y + self.SPAWN_GROUND_OFFSET, z, 1.0))
        self._spawn_step = "placement"
        if self.speed.game_call(funcs["warp"], soldier, target, 0, timeout=10.0) is None:
            return False
        vtable = self._spawn_q(soldier)
        if self._spawn_q(vtable + self.SPAWN_START_VTABLE_OFFSET) != funcs["start"]:
            return False
        # un allie ne prend pas le poste de « Sans route » : il le suit de toute
        # facon, et un allie apparu ainsi repartait sans cesse ailleurs
        # (Big Mama, 2026-12-06)
        if not (self.spawn_post and not self._spawn_follow_now
                and self._spawn_post_route(soldier, (x + kind["distance"], y, z), position)):
            self._spawn_copy_route(soldier, kind)
        flags = struct.unpack("<I", self.proc.read_bytes(soldier + self.SPAWN_START_FLAGS, 4))[0]
        self.proc.write_bytes(soldier + self.SPAWN_START_FLAGS, struct.pack("<I", flags | self.SPAWN_START_BIT))
        self._spawn_step = "demarrage"
        if self.speed.game_call(funcs["start"], soldier, timeout=10.0) is None:
            return False
        if kind.get("kick"):
            # la placer de nouveau relance son etat : son IA demarre (voir ally_kick)
            self.speed.game_call(funcs["warp"], soldier, target, 0, timeout=10.0)
        return True

    def _spawn_start_in_place(self, soldier: int, funcs: dict[str, int]) -> bool:
        """Demarrage sans teleportation (Gekko nain, 2026-11-28). Sa fabrique
        ajoute au groupe de ses routes (famille 0xF62A3C) une entree pour la
        route de la recette et remplit l'emplacement 1 de sa fiche, mais c'est
        le demarrage (vtable+0x1C8, le meme que les soldats) qui remplit le
        suivi de route : sans lui, suivi vide, il tournait autour du point 0
        de la zone. Emplacement 2 = emplacement 1 (il citait le groupe vide
        0x221E50 de la famille des soldats)."""
        vtable = self._spawn_q(soldier)
        if self._spawn_q(vtable + self.SPAWN_START_VTABLE_OFFSET) != funcs["start"]:
            return False
        record = self.proc.read_bytes(soldier + self.SPAWN_ROUTE_RECORD, 0x14)
        if struct.unpack_from("<I", record, 4)[0] != self.GEKKO_DWARF_ROUTE_KIND:
            return False
        self.proc.write_bytes(soldier + self.SPAWN_ROUTE_RECORD + 0x14, record)
        flags = struct.unpack("<I", self.proc.read_bytes(soldier + self.SPAWN_START_FLAGS, 4))[0]
        self.proc.write_bytes(soldier + self.SPAWN_START_FLAGS, struct.pack("<I", flags | self.SPAWN_START_BIT))
        self._spawn_step = "demarrage sur place"
        return self.speed.game_call(funcs["start"], soldier, timeout=10.0) is not None

    GEKKO_DWARF_ROUTE_KIND = 0xF62A3C  # famille des groupes de routes des Gekkos nains

    def _spawn_boss(self, kind: dict, funcs: dict[str, int], position) -> bool:
        """Boss cree seul (ESSAI) : ressources de sa zone, puis sa commande de
        creation (chara nomme), position de depart ecrite dans l'option
        position_option : 09 X (int32), 01 Y (int16), 09 Z (int32)."""
        self._spawn_step = "ressources de la zone du boss"
        if not self._spawn_register(funcs, kind["zone"]):
            return False
        self._spawn_step = "commande de creation"
        self._spawn_names = self._spawn_next_names()
        args = self._spawn_named(kind["actor"], self._spawn_names + 1)
        at = args.index(kind["position_option"]) + len(kind["position_option"])
        x, y, z = position
        y = max(-0x8000, min(0x7FFF, int(y)))
        place = (b"\x09" + struct.pack("<i", int(x + kind["distance"])) + b"\x01" + struct.pack("<h", y)
                 + b"\x09" + struct.pack("<i", int(z)))
        if args[at] != 0x09 or args[at + 5] != 0x01 or args[at + 8] != 0x09:
            return False  # option de position inattendue
        args = args[:at] + place + args[at + len(place):]
        if kind.get("effect_guard") and not self._spawn_boss_effect_guard():
            return False
        if kind.get("no_relocate") and not (self._spawn_boss_no_relocate() and self._spawn_boss_fallback()):
            return False
        before = self._spawn_tasks(kind["vtable"])
        animals_before = self._spawn_herd_animals(before) if kind.get("herd") else set()
        if self._spawn_command(args, funcs["chara_named"], positional=self.SPAWN_POSITIONAL_SIZE) is None:
            return False
        self._spawn_step = "verification apres creation"
        after = self._spawn_tasks(kind["vtable"])
        if kind.get("herd"):  # nouvel animal dans un troupeau, existant ou nouveau
            return bool(self._spawn_herd_animals(after) - animals_before)
        created = after - before
        if len(created) != 1:
            return False
        boss = created.pop()
        if kind.get("arena"):
            self._spawn_boss_arena(boss, (x + kind["distance"], position[1], z))
        if kind.get("loop_action"):
            threading.Thread(target=self._spawn_boss_loop, args=(boss, kind["loop_action"]), daemon=True).start()
        return True

    # Troupeau (AnimalManager) : liste de ses animaux entre +0x10 et +0xC10
    # (nombre en +0xC10), fiches Work@Animal<Espece> (2026-11-21, s02a10l).
    SPAWN_HERD_LIST, SPAWN_HERD_LIST_END = 0x10, 0xC10

    def _spawn_herd_animals(self, herds) -> set[int]:
        """Fiches des animaux de ces troupeaux."""
        out = set()
        for herd in herds:
            try:
                raw = self.proc.read_bytes(herd + self.SPAWN_HERD_LIST, self.SPAWN_HERD_LIST_END - self.SPAWN_HERD_LIST)
            except OSError:
                continue
            for k in range(0, len(raw), 8):
                work = struct.unpack_from("<Q", raw, k)[0]
                if 0x10000 < work < 0x7FFFFFFFFFFF:
                    out.add(work)
        return out

    # Relance d'action (ESSAI 2026-11-11) : sans arene, Octopus ne decide plus
    # rien apres une action (la suite attend un point de l'arene) et reste
    # figee. Machines d'etats de l'acteur : nombre +0x34, tableau [+0x38] de
    # 0x130 (id +0x128, etat +0xA4) ; machine 1 = action, machine 2 = sous-
    # etape. Action 15 (essai en jeu) : elle tire sur Snake (sous-etapes
    # 0x59-0x5D, fin d'animation en 0x5C) puis s'arrete. Si la sous-etape ne
    # change plus pendant BOSS_LOOP_IDLE s, l'action est relancee par F21E60
    # (changement d'action du jeu), dans le fil du jeu.
    BOSS_SET_ACTION = 0xF21E60
    BOSS_LOOP_IDLE = 3.0
    # Machine 0 : 2 = combat ; 6 = mise hors de combat (endurance 0, vu en
    # jeu). Action 30 : fin de combat, elle tombe et s'evapore (essai en jeu).
    BOSS_DOWN_MODE = 6
    BOSS_DEFEAT_ACTION = 30

    def _spawn_boss_machines(self, boss: int) -> dict[int, int]:
        count = struct.unpack("<i", self.proc.read_bytes(boss + 0x34, 4))[0]
        table = self._spawn_q(boss + 0x38)
        out = {}
        for k in range(min(max(count, 0), 8)):
            machine, state = struct.unpack("<ii", self.proc.read_bytes(table + k * 0x130 + 0x128, 4)
                                           + self.proc.read_bytes(table + k * 0x130 + 0xA4, 4))
            out[machine] = state
        return out

    def _spawn_boss_loop(self, boss: int, action: int) -> None:
        last, since = None, time.monotonic()
        while True:
            time.sleep(0.25)
            try:
                if boss not in self._spawn_tasks(self.SPAWN_TYPES["laughing"]["vtable"]):
                    return
                life_object = self._spawn_q(boss + 0x42B0)
                life, _, stamina = struct.unpack("<iii", self.proc.read_bytes(life_object + 0x314, 12)) \
                    if life_object else (1, 0, 1)
                machines = self._spawn_boss_machines(boss)
            except OSError:
                return
            if life <= 0 or stamina <= 0 or machines.get(0) == self.BOSS_DOWN_MODE:
                # vaincue (vie ou endurance a 0 ; mode 6 vu en jeu) : action
                # de fin de combat (elle tombe et s'evapore), plus de relance
                with self._game_lock():
                    self.speed.game_call(self.base + self.BOSS_SET_ACTION, boss, self.BOSS_DEFEAT_ACTION, timeout=5.0)
                return
            state = (machines.get(1), machines.get(2))
            now = time.monotonic()
            if state != last:
                last, since = state, now
                continue
            if now - since < self.BOSS_LOOP_IDLE:
                continue
            with self._game_lock():
                self.speed.game_call(self.base + self.BOSS_SET_ACTION, boss, action, timeout=5.0)
            last, since = None, time.monotonic()

    # Parades pour un boss hors de son arene (ESSAI 2026-11-11, adresses 1.4.2
    # seulement, comme la recette de Laughing Octopus).
    # Effet visuel : A2B50 (tache d'effet d'Octopus, F06380) recopie la
    # ressource d'une structure (+0xD8 / +0xE8) dans le pointeur actif
    # 0x17341D0 ; ressource absente hors de sa zone -> pointeur nul ->
    # plantage A3B40 a l'image suivante. Detour de l'ecriture (A2C6F,
    # « mov [rip+..], rax ») : nul -> objet par defaut du jeu (global 0x1734170,
    # objet 0x33A2B8), le repli que le jeu prevoit lui-meme.
    BOSS_EFFECT_SITE = 0xA2C6F
    BOSS_EFFECT_ORIGINAL = bytes.fromhex("4889055a156901")
    BOSS_EFFECT_RETURN = 0xA2C76
    BOSS_EFFECT_ACTIVE = 0x17341D0
    BOSS_EFFECT_DEFAULT = 0x1734170
    # Arene : F0C6C0 cherche la zone d'arene contenant un point dans la table
    # d'Octopus (entrees de 0xA50 a +0x5970, nombre +0x127B0 ; boite min
    # +0x960 / max +0x970 ; points : nombre +0xA30, pointeurs +0x988,
    # positions +0x9C0 de 0x20) ; table vide hors de s02a50l -> nul, que
    # plusieurs appelants lisent sans test (plantage F0A727, et division par
    # +0xA30). Une zone geante avec un point pres de Snake.
    BOSS_ARENA_TABLE, BOSS_ARENA_COUNT, BOSS_ARENA_STRIDE = 0x5970, 0x127B0, 0xA50
    BOSS_AREA_BOX_MIN, BOSS_AREA_BOX_MAX = 0x960, 0x970
    BOSS_AREA_POINTS, BOSS_AREA_POINT_PTRS, BOSS_AREA_POINT_POS = 0xA30, 0x988, 0x9C0

    def _spawn_boss_effect_guard(self) -> bool:
        """Pose une fois par processus le detour de l'effet visuel."""
        from mgs4trainer.core import versions
        if versions.name() != "1.4.2":
            return False
        site = self.base + self.BOSS_EFFECT_SITE
        current = self.proc.read_bytes(site, len(self.BOSS_EFFECT_ORIGINAL))
        if current[0] == 0xE9:
            return True  # deja pose
        if current != self.BOSS_EFFECT_ORIGINAL:
            return False
        cave = self.proc.alloc_near(site, 0x1000)
        if not cave:
            return False
        code = (
            b"\x48\x85\xC0"                                                   # test rax, rax
            + b"\x75\x0D"                                                     # jnz +13
            + b"\x48\xB8" + struct.pack("<Q", self.base + self.BOSS_EFFECT_DEFAULT)  # mov rax, defaut
            + b"\x48\x8B\x00"                                                 # mov rax, [rax]
            + b"\x51"                                                         # push rcx
            + b"\x48\xB9" + struct.pack("<Q", self.base + self.BOSS_EFFECT_ACTIVE)   # mov rcx, actif
            + b"\x48\x89\x01"                                                 # mov [rcx], rax
            + b"\x59"                                                         # pop rcx
            + b"\xFF\x25\x00\x00\x00\x00" + struct.pack("<Q", self.base + self.BOSS_EFFECT_RETURN)
        )
        self.proc.write_bytes(cave, code)
        self.proc.write_bytes(site, b"\xE9" + struct.pack("<i", cave - (site + 5)) + b"\x90\x90")
        return True

    # Boucle de deplacement sans fin (2026-11-14, arene de Mantis s05a20l) :
    # C81A20 (1.4.2 917B80 ; composant ENE_PLG_ROUTE a acteur+0x42D8) fait
    # avancer l'animation ([comp]->+0x98) et recommence tant que la position
    # (+0x30) n'a pas bouge (ucomiss ; je debut de boucle C81A61, aux sites
    # C81AC8 et C81BDB). Johnny reveille (par le trainer ou par un soldat
    # ajoute) a une route qui ne le deplace jamais : jeu fige. Garde-fou : au
    # bout de MOVE_LOOP_LIMIT tours sans deplacement, on sort par la suite
    # normale (comme s'il avait bouge) ; un acteur qui bouge n'est pas touche.
    # (site, octets d'origine) ; la suite est juste apres les octets d'origine
    MOVE_LOOP_SITES = (
        (0xC81AC8, bytes.fromhex("0f2ecf7494")),
        (0xC81BDB, bytes.fromhex("0f2ecf0f847dfeffff")),
    )
    MOVE_LOOP_START = 0xC81A61
    MOVE_LOOP_LIMIT = 2000

    def move_loop_guard(self) -> bool:
        """Pose une fois par processus le garde-fou de la boucle de deplacement."""
        if not (self.connected and self.sane):
            return False
        sites = [(self.base + rva, original, self.base + rva + len(original)) for rva, original in self.MOVE_LOOP_SITES]
        current = [self.proc.read_bytes(site, len(original)) for site, original, _ in sites]
        if all(c[0] == 0xE9 for c in current):
            return True  # deja pose
        if any(c != original for c, (_, original, _) in zip(current, sites)):
            return False
        cave = self.proc.alloc_near(sites[0][0], 0x1000)
        if not cave:
            return False
        counter = cave + 0x800
        loop = self.base + self.MOVE_LOOP_START
        for index, (site, original, resume) in enumerate(sites):
            code_at = cave + index * 0x80
            code = bytearray(b"\x0F\x2E\xCF")                                 # ucomiss xmm1, xmm7
            jne_at = len(code); code += b"\x75\x00"                           # jne suite
            code += b"\xFF\x05" + struct.pack("<i", counter - (code_at + len(code) + 6))         # inc [compteur]
            code += b"\x81\x3D" + struct.pack("<i", counter - (code_at + len(code) + 10)) + struct.pack("<I", self.MOVE_LOOP_LIMIT)
            jae_at = len(code); code += b"\x73\x00"                           # jae sortie
            code += b"\xFF\x25\x00\x00\x00\x00" + struct.pack("<Q", loop)    # jmp debut de boucle
            exit_at = len(code)                                                # compteur a 0, puis suite
            code += b"\xC7\x05" + struct.pack("<i", counter - (code_at + len(code) + 10)) + struct.pack("<I", 0)
            code += b"\xFF\x25\x00\x00\x00\x00" + struct.pack("<Q", resume)  # jmp suite
            code[jne_at + 1] = exit_at - (jne_at + 2)                          # il a bouge
            code[jae_at + 1] = exit_at - (jae_at + 2)                          # trop de tours
            self.proc.write_bytes(code_at, bytes(code))
        self.proc.write_bytes(counter, bytes(4))
        for index, (site, original, _) in enumerate(sites):
            jump = b"\xE9" + struct.pack("<i", cave + index * 0x80 - (site + 5))
            self.proc.write_bytes(site, jump + b"\x90" * (len(original) - 5))
        return True

    # Deplacements d'Octopus : F0A6D0(boss, 0, type) choisit une destination
    # dans une zone d'arene (types 1, 2, 8, 0x10, 0x20, 0x40, 0x80, 0x800) et
    # renvoie > 0 si trouvee ; ses appelants (F1CD20, F1CE00, F1CE90, F1CF70,
    # decision F3AD80) passent a autre chose sinon. Debut remplace par
    # « xor eax,eax ; ret » : plus de cachette ni de teleportation, le reste
    # du combat continue. Touche aussi son vrai combat : pose seulement a
    # l'apparition hors arene, pour la session de jeu (ESSAI 2026-11-11).
    # Procedures de script d'Octopus : ses reactions (contact avec Snake,
    # phases, defaite...) lancent par 2DA1A0 des procedures dont les numeros
    # viennent de sa recette (+0x4468, +0x4C74..+0x4C98) ; hors de s02a50l
    # ils designent d'autres procedures (un contact a lance une liste de 355
    # « slot_save » de s01a57l : pile debordee en 2DA9E5, 2026-11-11). Les
    # 8 appels sont coupes (call -> « xor eax,eax », jmp -> « xor eax,eax ;
    # ret ») ; meme reserve que ci-dessus (son vrai combat en est prive).
    BOSS_PATCHES = (
        (0xF0A6D0, "448944241848", "31c0c3"),       # destination d'arene : aucune
        (0xF183B1, "e8ea1d3cff", "31c0909090"),
        (0xF1C7F5, "e8a6d93bff", "31c0909090"),
        (0xF1F75B, "e840aa3bff", "31c0909090"),
        (0xF1FF1B, "e880a23bff", "31c0909090"),
        (0xF3B643, "e858eb39ff", "31c0909090"),
        (0xF3D709, "e892ca39ff", "31c0909090"),
        (0xF3DA1C, "e97fc739ff", "31c0c39090"),
        (0xF3DED2, "e9c9c239ff", "31c0c39090"),
    )

    def _spawn_boss_no_relocate(self) -> bool:
        from mgs4trainer.core import versions
        if versions.name() != "1.4.2":
            return False
        todo = []
        for rva, original, patch in self.BOSS_PATCHES:
            original, patch = bytes.fromhex(original), bytes.fromhex(patch)
            current = self.proc.read_bytes(self.base + rva, len(original))
            if current.startswith(patch):
                continue
            if current != original:
                return False  # code inattendu : rien n'est pose
            todo.append((self.base + rva, patch))
        for site, patch in todo:
            self.proc.write_bytes(site, patch)
        return True

    def _spawn_boss_arena(self, boss: int, point) -> None:
        """Une zone d'arene geante (tout le monde dedans) avec un point."""
        spot = self._spawn_alloc(0x1000, PAGE_READWRITE)
        area = boss + self.BOSS_ARENA_TABLE
        self.proc.write_bytes(area + self.BOSS_AREA_BOX_MIN, struct.pack("<4f", -1e9, -1e9, -1e9, 1.0))
        self.proc.write_bytes(area + self.BOSS_AREA_BOX_MAX, struct.pack("<4f", 1e9, 1e9, 1e9, 1.0))
        self.proc.write_bytes(area + self.BOSS_AREA_POINT_PTRS, struct.pack("<Q", spot))
        self.proc.write_bytes(area + self.BOSS_AREA_POINT_POS, struct.pack("<4f", *point, 1.0))
        self.proc.write_bytes(area + self.BOSS_AREA_POINTS, struct.pack("<i", 1))
        self.proc.write_bytes(boss + self.BOSS_ARENA_COUNT, struct.pack("<i", 1))
        # Seconde liste de points (F0C5F0, plus proche point libre -> +0x26628,
        # lu sans test en F39A27) : entrees de 0x60 a +0x12FD0, nombre
        # +0x13BD0, mot +0x8 = 0 (libre), position +0x10.
        # Un point utilise est marque occupe (+0x8) : un seul ne suffit pas
        # (plus de point libre apres la premiere teleportation, plantage
        # F394C1). BOSS_POINT_RING points en cercle autour de l'apparition.
        x, y, z = point
        for k in range(self.BOSS_POINT_RING):
            angle = 2 * math.pi * k / self.BOSS_POINT_RING
            entry = boss + self.BOSS_POINT_LIST + k * self.BOSS_POINT_STRIDE
            self.proc.write_bytes(entry + 0x8, struct.pack("<H", 0))
            self.proc.write_bytes(entry + 0x10, struct.pack(
                "<4f", x + self.BOSS_POINT_RADIUS * math.cos(angle), y,
                z + self.BOSS_POINT_RADIUS * math.sin(angle), 1.0))
        self.proc.write_bytes(boss + self.BOSS_POINT_COUNT, struct.pack("<i", self.BOSS_POINT_RING))

    # Action de repli d'Octopus : sa decision (F3AD80, entree de l'etat 2 de
    # sa machine 0) ne trouve plus rien sans arene et ne lance aucune action
    # (elle reste en boule). Detour de F3AE1E (11 octets, dernier essai
    # F0A6D0) : lance l'action BOSS_FALLBACK_ACTION (F21E60 via F3AE35).
    # Action 12 (choisie par le jeu sans arene, sur un drapeau) : boule,
    # chute au sol, se releve (vu en jeu le 2026-11-11).
    BOSS_POINT_LIST, BOSS_POINT_COUNT, BOSS_POINT_STRIDE = 0x12FD0, 0x13BD0, 0x60  # 32 au plus
    BOSS_POINT_RING, BOSS_POINT_RADIUS = 8, 2500.0
    BOSS_FALLBACK_SITE = 0xF3AE1E
    BOSS_FALLBACK_ORIGINAL = bytes.fromhex("33d2448d4201")  # puis call F0A6D0 (e8 + 4)
    BOSS_FALLBACK_SET_ACTION, BOSS_FALLBACK_SKIP = 0xF3AE35, 0xF3AE3A
    BOSS_FALLBACK_ACTION = 15  # tir sur Snake (essai en jeu : 12 = boule, chute, releve)

    def _spawn_boss_fallback(self) -> bool:
        from mgs4trainer.core import versions
        if versions.name() != "1.4.2":
            return False
        site = self.base + self.BOSS_FALLBACK_SITE
        current = self.proc.read_bytes(site, 11)
        if current[0] == 0xE9:
            return True  # deja pose
        if current[:6] != self.BOSS_FALLBACK_ORIGINAL or current[6] != 0xE8:
            return False
        cave = self.proc.alloc_near(site, 0x1000)
        if not cave:
            return False
        code = (
            b"\xBA" + struct.pack("<I", self.BOSS_FALLBACK_ACTION)           # mov edx, action
            + b"\x48\x8B\xCB"                                                 # mov rcx, rbx
            + b"\xFF\x25\x00\x00\x00\x00" + struct.pack("<Q", self.base + self.BOSS_FALLBACK_SET_ACTION)
        )
        self.proc.write_bytes(cave, code)
        self.proc.write_bytes(site, b"\xE9" + struct.pack("<i", cave - (site + 5)) + b"\x90" * 6)
        return True

    def _spawn_managers(self, funcs: dict[str, int]) -> bool:
        """Cree les gestionnaires s'il n'y en a pas. Sans groupe, l'inscription
        de l'escouade (B54070) lit un pointeur nul : on s'arrete."""
        if not self._spawn_q(self.base + self.SPAWN_MANAGER_RVA):
            for args in self.SPAWN_MANAGERS:
                if self._spawn_command(args, funcs["chara_named"], positional=self.SPAWN_MANAGER_POSITIONAL) is None:
                    return False
        manager = self._spawn_q(self.base + self.SPAWN_MANAGER_RVA)
        return bool(manager) and struct.unpack("<i", self.proc.read_bytes(manager + 0x20, 4))[0] > 0

    def _spawn_groups_present(self) -> set[int]:
        manager = self._spawn_q(self.base + self.SPAWN_MANAGER_RVA)
        count = struct.unpack("<i", self.proc.read_bytes(manager + 0x20, 4))[0]
        groups = self._spawn_q(manager + 0x28)
        return {
            struct.unpack("<I", self.proc.read_bytes(self._spawn_q(groups + i * 8) + 0x18, 4))[0]
            for i in range(count)
        }

    # Liste des ennemis d'ENE_MANAGER (2026-11-14, arene de Mantis : 2 places,
    # Johnny et un PMC ajoute) : +0x30 capacite, +0x34 nombre, +0x38 tableau
    # de places de 0x10 (acteur en +8). 838370 (1.4.1 : voir table) y inscrit
    # chaque nouvel ennemi et echoue sans place libre : l'initialisation du
    # Gekko (BD1510) le detruit alors. On agrandit le tableau (alloue par le
    # jeu, libere par lui en quittant la zone ; l'ancien reste perdu).
    SPAWN_ENEMY_SLOTS = (0x30, 0x38, 0x10, 8)  # capacite, tableau, taille d'une place, acteur
    SPAWN_ENEMY_GROW = 8
    SPAWN_ENEMY_MAX = 64

    def _spawn_enemy_slot(self, funcs: dict[str, int]) -> bool:
        """Une place libre dans la liste des ennemis, en l'agrandissant au besoin."""
        cap_offset, array_offset, size, actor_offset = self.SPAWN_ENEMY_SLOTS
        manager = self._spawn_q(self.base + self.SPAWN_MANAGER_RVA)
        if not manager:
            return False
        capacity = struct.unpack("<i", self.proc.read_bytes(manager + cap_offset, 4))[0]
        array = self._spawn_q(manager + array_offset)
        if capacity <= 0 or not array:
            return True  # forme inattendue : on laisse le jeu decider
        slots = self.proc.read_bytes(array, capacity * size)
        if any(not struct.unpack_from("<Q", slots, i * size + actor_offset)[0] for i in range(capacity)):
            return True
        if capacity >= self.SPAWN_ENEMY_MAX:
            return False
        grown = capacity + self.SPAWN_ENEMY_GROW
        new_array = self.speed.game_call(funcs["alloc"], grown * size, timeout=10.0)
        if not new_array:
            return False
        self.proc.write_bytes(new_array, slots + bytes((grown - capacity) * size))
        self.proc.write_bytes(manager + array_offset, struct.pack("<Q", new_array))
        self.proc.write_bytes(manager + cap_offset, struct.pack("<i", grown))
        return True

    def _spawn_grow_groups(self, funcs: dict[str, int], manager: int, limit: int) -> bool:
        """Agrandit le tableau des groupes (zones a un seul QG). Alloue par le
        jeu, qui le liberera en quittant la zone ; l'ancien reste perdu. Les
        tables du gestionnaire ont 4 places."""
        if limit >= self.SPAWN_GROUPS_MAX:
            return False
        groups = self._spawn_q(manager + 0x28)
        array = self.speed.game_call(funcs["alloc"], (limit + 1) * 8, timeout=10.0)
        if not array:
            return False
        self.proc.write_bytes(array, self.proc.read_bytes(groups, limit * 8) + bytes(8))
        self.proc.write_bytes(manager + 0x28, struct.pack("<Q", array))
        self.proc.write_bytes(manager + 0x1C, struct.pack("<i", limit + 1))
        return True

    def _spawn_group(self, funcs: dict[str, int], group: int) -> bool:
        """Cree le QG de l'escouade s'il manque : sans lui, B54070 lit un
        pointeur nul. Puis la relation entre camps, s'il y en a deux."""
        present = self._spawn_groups_present()
        if group in present:
            return True
        manager = self._spawn_q(self.base + self.SPAWN_MANAGER_RVA)
        limit = struct.unpack("<i", self.proc.read_bytes(manager + 0x1C, 4))[0]
        if len(present) >= limit and not self._spawn_grow_groups(funcs, manager, limit):
            return False
        args = self.SPAWN_GROUP_ARGS.format(
            name=group.to_bytes(3, "little").hex(), side=f"{self.SPAWN_GROUP_SIDES[group]:02x}")
        if self._spawn_command(bytes.fromhex(args), funcs["chara_named"], positional=self.SPAWN_MANAGER_POSITIONAL) is None:
            return False
        present = self._spawn_groups_present()
        if group not in present:
            return False
        if self.SPAWN_DECLARE_WAR and set(self.SPAWN_GROUP_SIDES) <= present:
            args = bytes.fromhex(self.SPAWN_GROUP_RELATION_ARGS)
            return self._spawn_command(args, funcs["chara"], positional=self.SPAWN_GROUP_RELATION_POSITIONAL) is not None
        return True

    def _spawn_patch_death_camera(self) -> bool:
        for rva, orig in self.SPAWN_DEATH_CAMERA_SITES:
            if not rva:
                continue  # chemin absent de cette version du jeu (versions/*.json)
            current = self.proc.read_bytes(self.base + rva, len(orig))
            if current == orig:
                self.proc.write_bytes(self.base + rva, bytes((0xC3,)) + bytes((0x90,)) * (len(orig) - 1))
            elif current[0] != 0xC3:
                return False
        return True

    def _spawn_patch_route(self) -> bool:
        """Pose les deux detours du suivi de route, une fois par partie."""
        lookup = self.base + self.SPAWN_ROUTE_LOOKUP
        apply = self.base + self.SPAWN_ROUTE_APPLY
        current = self.proc.read_bytes(apply, len(self.SPAWN_ROUTE_APPLY_ORIG))
        if current != self.SPAWN_ROUTE_APPLY_ORIG:
            return current[0] == 0xE9
        if self.proc.read_bytes(lookup, len(self.SPAWN_ROUTE_LOOKUP_ORIG)) != self.SPAWN_ROUTE_LOOKUP_ORIG:
            return False
        cave = self.proc.alloc_near(lookup)
        if not cave:
            return False
        noted = cave + 0x1F0  # structure (+0), son id a l'entree (+8)

        def rip(end: int, target: int) -> bytes:
            return struct.pack("<i", target - end)
        lookup_code = bytearray()
        lookup_code += bytes.fromhex("488915") + rip(cave + len(lookup_code) + 7, noted)       # mov [note], rdx
        lookup_code += bytes.fromhex("4885d27409")                                              # test rdx, rdx ; jz suite
        lookup_code += bytes.fromhex("8b4244")                                                  # mov eax, [rdx + 0x44] (lecture seule)
        lookup_code += bytes.fromhex("8905") + rip(cave + len(lookup_code) + 6, noted + 8)      # mov [note + 8], eax
        lookup_code += self.SPAWN_ROUTE_LOOKUP_ORIG                                             # suite :
        lookup_code += b"\xFF\x25\x00\x00\x00\x00" + struct.pack("<Q", lookup + len(self.SPAWN_ROUTE_LOOKUP_ORIG))
        lookup_code = bytes(lookup_code)
        motion = struct.pack("<I", self.SPAWN_ROUTE_MOTION)
        fallback = (
            b"\x51\x48\x83\xEC\x20"                    # push rcx ; sub rsp, 0x20
            + b"\xB9" + motion + b"\x31\xD2"             # mov ecx, animation ; xor edx, edx
            + _mov_rax(self.base + self.SPAWN_ROUTE_FIND) + b"\xFF\xD0"  # call rax
            + b"\x48\x83\xC4\x20\x59"                  # add rsp, 0x20 ; pop rcx
            + b"\x48\x85\xC0\x75\x01\xC3"              # test rax, rax ; jnz +1 ; ret
            + b"\xBA" + motion + b"\x45\x33\xC0"         # mov edx, animation ; xor r8d, r8d
        )
        keep = (
            b"\x41\xB8\xFF\xFF\xFF\xFF"                # mov r8d, -1 (image en cours)
            + b"\x83\xB9\x90\x00\x00\x00\x00"          # cmp dword ptr [rcx + 0x90], 0
            + b"\x75" + bytes((len(fallback),))           # jne jeu
        )
        apply_cave = cave + 0x40
        # Structure notee par B680C0 et id inchange : la recherche a echoue.
        check = bytearray(self.SPAWN_ROUTE_APPLY_ORIG[:5])                                      # movsx r8d, word [rdx + 0x30]
        check += bytes.fromhex("483b15") + rip(apply_cave + len(check) + 7, noted)              # cmp rdx, [note]
        check += bytes.fromhex("750f")                                                          # jne lire
        check += bytes.fromhex("8b4244")                                                        # mov eax, [rdx + 0x44]
        check += bytes.fromhex("3b05") + rip(apply_cave + len(check) + 6, noted + 8)            # cmp eax, [note + 8]
        check += bytes.fromhex("7504")                                                          # jne lire
        check += bytes.fromhex("31d2")                                                          # xor edx, edx (echec)
        check += bytes.fromhex("eb03")                                                          # jmp tester
        check += self.SPAWN_ROUTE_APPLY_ORIG[5:]                                                # lire : mov edx, [rdx + 0x44]
        apply_code = (
            bytes(check)
            + b"\x85\xD2\x75" + bytes((len(keep) + len(fallback),))  # tester : test edx, edx ; jnz jeu
            + keep + fallback
            + b"\xFF\x25\x00\x00\x00\x00" + struct.pack("<Q", self.base + self.SPAWN_ROUTE_PLAY)  # jeu: jmp [rip]
        )
        step_cave = cave + 0x100
        step = self.base + self.SPAWN_STEP_SITE
        if self.proc.read_bytes(step, len(self.SPAWN_STEP_ORIG)) != self.SPAWN_STEP_ORIG:
            return False
        step_set = (
            bytes.fromhex("488b4c2420")                # mov rcx, [rsp + 0x20]
            + bytes.fromhex("ba") + motion             # mov edx, animation
            + bytes.fromhex("4533c0")                  # xor r8d, r8d
            + _mov_rax(self.base + self.SPAWN_STEP_SET) + bytes.fromhex("ffd0")  # call rax
        )
        step_fix = (
            bytes.fromhex("514883ec20")                # push rcx ; sub rsp, 0x20
            + bytes.fromhex("b9") + motion + bytes.fromhex("31d2")  # mov ecx, animation ; xor edx, edx
            + _mov_rax(self.base + self.SPAWN_ROUTE_FIND) + bytes.fromhex("ffd0")  # call rax
            + bytes.fromhex("4885c074") + bytes((len(step_set),))  # test rax, rax ; jz fin
            + step_set
            + bytes.fromhex("4883c42059")              # fin: add rsp, 0x20 ; pop rcx
        )
        step_code = (
            bytes.fromhex("4883795000")                # cmp qword ptr [rcx + 0x50], 0
            + bytes.fromhex("75") + bytes((len(step_fix),))  # jne jeu
            + step_fix
            + self.SPAWN_STEP_ORIG                     # jeu:
            + bytes.fromhex("ff2500000000") + struct.pack("<Q", step + len(self.SPAWN_STEP_ORIG))
        )
        self.proc.write_bytes(cave, lookup_code)
        self.proc.write_bytes(apply_cave, apply_code)
        self.proc.write_bytes(step_cave, step_code)
        self.proc.write_bytes(lookup, b"\xE9" + struct.pack("<i", cave - (lookup + 5)))
        self.proc.write_bytes(apply, b"\xE9" + struct.pack("<i", apply_cave - (apply + 5)))
        self.proc.write_bytes(step, bytes.fromhex("e9") + struct.pack("<i", step_cave - (step + 5)) + bytes.fromhex("909090"))
        return True

    # Faction sur place a l'apparition (demande 2026-11-24, case de l'onglet
    # Evenements) : au lieu de la route d'un autre acteur, une route libre de
    # la zone est empruntee (une route hors des groupes ne tient pas, voir
    # _ally_pick_route) et reecrite en poste de garde a l'endroit
    # d'apparition : deux points superposes, action 3 (debout), attente
    # infinie, drapeaux des postes du jeu, regard a l'oppose de Snake. Elle
    # n'est pas rendue (le changement de zone recharge les routes).
    spawn_post = False

    def _spawn_post_route(self, soldier: int, spot, snake) -> bool:
        """Fiche de route du soldat = poste de garde a `spot` ; False s'il n'y
        a pas de route libre (le soldat garde alors la route copiee)."""
        if getattr(self, "_spawn_post_pid", None) != self.pid:
            self._spawn_post_pid, self._spawn_post_names = self.pid, set()
        exclude = set(self._spawn_post_names)  # routes des equipes exclues par _ally_pick_route
        route = self._ally_pick_route(exclude)
        if route is None or not route.get("entry"):
            return False
        dx, dz = spot[0] - snake[0], spot[2] - snake[2]
        length = math.hypot(dx, dz) or 1.0
        look = (spot[0] + dx / length * 10000.0, spot[1], spot[2] + dz / length * 10000.0)
        point = self._ally_point(spot, look, self.ALLY_STOP_ACTION, 1, self.ALLY_STOP_WAIT, 0, self.ALLY_STOP_FLAGS)
        self.proc.write_bytes(route["address"], point * 2)
        self.proc.write_bytes(route["entry"] + 8, struct.pack("<H", 2))
        group, index = route["slot"]
        slot = struct.pack("<IIIiI", 0, self.ALLY_ROUTE_KIND, group, index, 0)
        self.proc.write_bytes(soldier + self.SPAWN_ROUTE_RECORD, slot)
        self.proc.write_bytes(soldier + self.SPAWN_ROUTE_RECORD + 0x14, slot)
        self.proc.write_bytes(soldier + self.SPAWN_ROUTE_GROUPS, struct.pack("<II", self.ALLY_ROUTE_KIND, group))
        self._spawn_post_names.add(route["name"])
        return True

    def _spawn_copy_route(self, soldier: int, kind: dict) -> None:
        """Reprend la route d'un acteur de la zone, s'il y en a un : sans
        acteur a copier, le soldat garde ses fiches vides. own_route : de
        preference celle d'un acteur du meme type ; a defaut, celle d'un autre
        (sans route, l'IA vise un point par defaut et court contre un mur :
        Meryl en s01a57l, 2026-11-06)."""
        actors = self._zone_soldiers()
        same = [a for a, _life, _gauges in actors if self._spawn_q(a) == self._spawn_q(soldier)]
        others = [a for a, _life, _gauges in actors if a not in same] if kind.get("own_route") else []
        for actor in (same + others) if kind.get("own_route") else [a for a, _l, _g in actors]:
            record = self.proc.read_bytes(actor + self.SPAWN_ROUTE_RECORD, self.SPAWN_ROUTE_RECORD_SIZE)
            if actor != soldier and struct.unpack_from("<i", record, 8)[0] > 0:
                groups = self.proc.read_bytes(actor + self.SPAWN_ROUTE_GROUPS, self.SPAWN_ROUTE_GROUPS_SIZE)
                self.proc.write_bytes(soldier + self.SPAWN_ROUTE_RECORD, record)
                self.proc.write_bytes(soldier + self.SPAWN_ROUTE_GROUPS, groups)
                return

    # Groupe de routes de l'unite (option 0x9ECAEF62 = famille 0xEA2C5E,
    # groupe) : les recettes portent 0x221E90 (s01a57l). Dans une zone sans
    # ce groupe, le jeu le cherche sans tester l'echec (A29510, depuis le
    # code des formations 847E8A) et plante : en s01a40l, 2026-11-07. On le
    # remplace par un groupe de la zone ; le Gekko (route de ce groupe dans
    # sa recette) n'apparait que si le groupe existe.
    SPAWN_UNIT_GROUP = 0x221E90

    def _spawn_zone_groups(self) -> list[int]:
        """Groupes de routes (famille ALLY_ROUTE_KIND) de la zone."""
        q = self._spawn_q
        node = q(q(self.base + self.ALLY_ROUTE_GROUPS_RVA) + 8)
        out, seen = [], set()
        while node and node not in seen and len(seen) < 64:
            seen.add(node)
            kind, _unused, groups = struct.unpack("<iii", self.proc.read_bytes(node + 0x18, 12))
            if kind == self.ALLY_ROUTE_KIND:
                table = q(node + 0x28)
                out += [struct.unpack("<i", self.proc.read_bytes(q(table + 8 * i) + 8, 4))[0]
                        for i in range(min(max(groups, 0), 64))]
            node = q(node + 0x10)
        return out

    # Groupes de routes absents (ESSAI 2026-11-14, arene de Mantis s05a20l :
    # 520 routes chargees, aucun groupe de la famille 0xEA2C5E, la commande
    # du script n'a pas encore tourne). Chaque zone a une commande 0x01DCFD
    # (famille 0xEA2C5E, option 0x3ECA257A et deux valeurs, ex. s01a57l
    # 0x2E4605 / 0xB925CC) qui construit ses groupes depuis ses routes : on
    # rejoue celle du script de la zone en cours.
    SPAWN_ROUTE_SETUP_PREFIX = bytes.fromhex("06fddc01065e2cea5c7a25ca3e")
    SPAWN_ROUTE_SETUP_POSITIONAL = 8

    # Routes des recettes absentes de la zone (arene de Mantis : le groupe
    # cree par la commande ci-dessous reste vide, le code des formations
    # 84895B cherche une route et lit un pointeur nul en F8BB0). Les routes
    # de l'option 0x5962EC72 (valeurs 06 + 3 octets [+ C1] ou 09 + 4 octets)
    # absentes de la table chargee sont remplacees par la route de la zone la
    # plus proche de Snake (premier point : decalage depuis
    # SPAWN_OFFSET_BASE_RVA, position en +0).
    SPAWN_ROUTE_OPTIONS = (bytes.fromhex("72ec6259"), bytes.fromhex("63611528"),  # + 0x28156163 (Gekko)
                           # points de route du Gekko nain en mode 1 (2026-11-28)
                           bytes.fromhex("63d7cb8b"), bytes.fromhex("66c0b3da"), bytes.fromhex("662e5a69"))

    def _spawn_loaded_routes(self) -> dict[int, tuple[float, float, float] | None]:
        b, q = self.base, self._spawn_q
        count = struct.unpack("<i", self.proc.read_bytes(b + self.ALLY_ROUTE_TABLE_RVA, 4))[0]
        table = q(b + self.ALLY_ROUTE_TABLE_RVA + 8)
        offsets = q(b + self.SPAWN_OFFSET_BASE_RVA)
        raw = self.proc.read_bytes(table, max(count, 0) * 0x10) if count > 0 else b""
        routes = {}
        for i in range(len(raw) // 0x10):
            name, _unused, points, offset = struct.unpack_from("<IIII", raw, i * 0x10)
            routes[name] = struct.unpack("<fff", self.proc.read_bytes(offsets + offset, 12)) if points else None
        return routes

    def _spawn_family_routes(self, family: int) -> set[int]:
        """Identifiants des routes des groupes de cette famille dans la zone."""
        q = self._spawn_q
        node = q(q(self.base + self.ALLY_ROUTE_GROUPS_RVA) + 8)
        seen, out = set(), set()
        while node and node not in seen and len(seen) < 64:
            seen.add(node)
            kind, _unused, groups = struct.unpack("<iii", self.proc.read_bytes(node + 0x18, 12))
            if kind & 0xFFFFFFFF == family:
                table = q(node + 0x28)
                for index in range(min(max(groups, 0), 64)):
                    group = q(table + 8 * index)
                    routes = struct.unpack("<i", self.proc.read_bytes(group + 0xF04, 4))[0]
                    entries = self.proc.read_bytes(q(group + 0xF28), 0x10 * min(max(routes, 0), 0x400))
                    out |= {struct.unpack_from("<I", entries, 0x10 * r + 8)[0] & 0xFFFFFF
                            for r in range(len(entries) // 0x10)}
            node = q(node + 0x10)
        out.discard(0xFFFFFF)
        return out

    SPAWN_FAMILY_HEIGHT_WEIGHT = 4.0  # un ecart de hauteur compte 4 fois (autre niveau)

    def _spawn_family_route(self, args: bytes, position, family: int, recipe_route: int,
                            forced: int | None = None) -> bytes | None:
        """Recette dont la route recipe_route (et ses options de point de
        route) est remplacee par `forced` (route de l'equipe qui suit Snake)
        ou par la route de la famille dont un point est le plus proche de
        Snake ; None si la zone n'en a aucune."""
        if forced is not None:
            self._spawn_family_choice = forced
            return args.replace(b"\x06" + recipe_route.to_bytes(3, "little"), b"\x06" + forced.to_bytes(3, "little"))
        names = self._spawn_family_routes(family)
        if not names:
            return None
        b, q = self.base, self._spawn_q
        count = struct.unpack("<i", self.proc.read_bytes(b + self.ALLY_ROUTE_TABLE_RVA, 4))[0]
        table = q(b + self.ALLY_ROUTE_TABLE_RVA + 8)
        offsets = q(b + self.SPAWN_OFFSET_BASE_RVA)
        raw = self.proc.read_bytes(table, max(count, 0) * 0x10) if count > 0 else b""
        x, y, z = position
        best = None
        for i in range(len(raw) // 0x10):
            name, _unused, points, offset = struct.unpack_from("<IIII", raw, i * 0x10)
            if name & 0xFFFFFF not in names or not points or points > 0x400:
                continue
            data = self.proc.read_bytes(offsets + offset, 0x30 * points)
            for k in range(points):
                px, py, pz = struct.unpack_from("<3f", data, 0x30 * k)
                cost = (px - x) ** 2 + (pz - z) ** 2 + self.SPAWN_FAMILY_HEIGHT_WEIGHT * (py - y) ** 2
                if best is None or cost < best[0]:
                    best = (cost, name & 0xFFFFFF)
        if best is None:
            return None
        old, new = recipe_route.to_bytes(3, "little"), best[1].to_bytes(3, "little")
        self._spawn_family_choice = best[1]
        return args.replace(b"\x06" + old, b"\x06" + new)

    def _spawn_local_routes(self, args: bytes, position) -> bytes:
        routes = self._spawn_loaded_routes()
        placed = [(name, pos) for name, pos in routes.items() if pos and name < 0x1000000]
        if not placed:
            return args
        x, _y, z = position
        nearest = min(placed, key=lambda r: (r[1][0] - x) ** 2 + (r[1][2] - z) ** 2)[0]
        out = bytearray(args)
        for option in self.SPAWN_ROUTE_OPTIONS:
            at = out.find(option)
            while at >= 0:
                j = at + len(option)
                while j < len(out) and out[j] in (0x06, 0x09):
                    size = 3 if out[j] == 0x06 else 4
                    value = int.from_bytes(out[j + 1:j + 1 + size], "little")
                    if value and value not in routes:
                        out[j + 1:j + 1 + size] = nearest.to_bytes(size, "little")
                    j += 1 + size
                    if j < len(out) and out[j] == 0xC1:
                        j += 1
                at = out.find(option, j)
        return bytes(out)

    def _spawn_route_setup_args(self) -> bytes | None:
        location = self.read_location()
        if location is None:
            return None
        self._spawn_resources(self.SPAWN_TYPES["pmc"]["zone"])  # charge self._spawn_files
        files = self._spawn_files
        path = next((p for p in files.entries if p.endswith(".gcx") and f"/{location[0]}/" in p), None)
        if path is None:
            return None
        script = files.read(path)
        start = script.find(self.SPAWN_ROUTE_SETUP_PREFIX)
        if start < 0:
            return None
        end = start + len(self.SPAWN_ROUTE_SETUP_PREFIX)
        while script[end] in (0x06, 0x09):
            end += 4 if script[end] == 0x06 else 5
        if script[end] != 0x00 or end == start + len(self.SPAWN_ROUTE_SETUP_PREFIX):
            return None
        return script[start:end + 1]

    def _spawn_route_groups_setup(self, funcs: dict[str, int]) -> bool:
        args = self._spawn_route_setup_args()
        if args is None:
            return False
        if self._spawn_command(args, funcs["chara"], positional=self.SPAWN_ROUTE_SETUP_POSITIONAL) is None:
            return False
        return bool(self._spawn_zone_groups())

    def _spawn_unit_for_zone(self, unit: bytes) -> bytes | None:
        groups = self._spawn_zone_groups()
        if self.SPAWN_UNIT_GROUP in groups:
            return unit
        if not groups:
            return None
        group = groups[0] & 0xFFFFFFFF
        long_form = b"\x09" + struct.pack("<I", self.SPAWN_UNIT_GROUP)
        if long_form in unit:
            return unit.replace(long_form, b"\x09" + struct.pack("<I", group))
        # Forme courte (06 + 3 octets, recette du Gekko) : meme longueur si le
        # groupe de la zone tient sur 3 octets (s02a40l, 2026-11-14 : sans
        # cela, le Gekko n'apparaissait pas hors des zones ayant 0x221E90).
        short_form = b"\x06" + self.SPAWN_UNIT_GROUP.to_bytes(3, "little")
        if short_form in unit and group < 0x1000000:
            return unit.replace(short_form, b"\x06" + group.to_bytes(3, "little"))
        return None

    def _spawn_named(self, args: bytes, name: int) -> bytes:
        end = self.SPAWN_NAME_OFFSET + 4
        return args[:self.SPAWN_NAME_OFFSET] + struct.pack("<I", name) + args[end:]

    def _spawn_alloc(self, size: int, protection: int) -> int:
        address = kernel32.VirtualAllocEx(self.proc.handle, None, size, MEM_COMMIT_RESERVE, protection)
        if not address:
            raise OSError("allocation impossible")
        return address

    def _spawn_next_names(self) -> int:
        """Nom de la prochaine unite (l'acteur prend +1). Au premier appel pour
        ce processus, apres les noms deja donnes dans la partie : un trainer
        relance repartait de SPAWN_FIRST_NAME, et l'ordre de route d'un soldat
        allait a un ancien Gekko nain du meme nom (2026-11-28)."""
        if getattr(self, "_spawn_names_pid", None) != self.pid:
            used = self.SPAWN_FIRST_NAME
            vtables = {kind["vtable"] for kind in self.SPAWN_TYPES.values() if kind.get("vtable")}
            vtables.add(self.SPAWN_UNIT_VTABLE_RVA)
            actors = set().union(*(self._spawn_tasks(v) for v in vtables))
            manager = self._alert_manager()
            actors |= set(self._alert_soldiers(manager) if manager else [])
            for actor in actors:
                try:
                    name = struct.unpack("<I", self.proc.read_bytes(actor + 0x18, 4))[0]
                except OSError:
                    continue
                if name >> 16 == self.SPAWN_FIRST_NAME >> 16:
                    used = max(used, name & ~1)
            self._spawn_names, self._spawn_names_pid = used, self.pid
        self._spawn_names += 2
        return self._spawn_names

    def _spawn_tasks(self, vtable_rva: int) -> set[int]:
        vtable = self.base + vtable_rva
        head = self.base + self.SPAWN_TASK_LIST_RVA
        node = self._spawn_q(head + 0x20)
        seen = set()
        found = set()
        while node and node != head and node not in seen:
            seen.add(node)
            for actor in (self._spawn_q(node + 0x90), node + 0xC0):
                try:
                    if actor and self._spawn_q(actor) == vtable:
                        found.add(actor)
                except OSError:
                    pass
            node = self._spawn_q(node + 0x20)
        return found

    def _spawn_present_keys(self) -> set[int]:
        keys = set()
        tree = self.base + self.SPAWN_RESOURCES_RVA
        stack = [self._spawn_q(tree + i * 8) for i in range(16)]
        while stack:
            node = stack.pop()
            if node:
                keys.add(struct.unpack("<I", self.proc.read_bytes(node + 0x10, 4))[0])
                stack += [self._spawn_q(node), self._spawn_q(node + 8)]
        return keys

    def _spawn_register(self, funcs: dict[str, int], zone: str,
                        extra: tuple[tuple[str, int], ...] = ()) -> bool:
        """Enregistre les ressources absentes. Le dictionnaire est vide a
        chaque changement de zone ; les tampons du trainer sont reutilises,
        et recopies car le jeu peut les modifier. extra : (zone, id) de
        fichiers pris dans une autre zone (tous les types de cet id),
        enregistres sous le nom de leur zone : le jeu y cherche les pixels
        des textures (sous un autre nom : Gekko tout noir, 2026-11-14)."""
        for other, file_id in extra:
            files = [r for r in self._spawn_resources(other) if r[0] & 0xFFFFFF == file_id]
            if not self._spawn_register_list(funcs, other, files):
                return False
        return self._spawn_register_list(funcs, zone, self._spawn_resources(zone))

    # Archives d'animations reduites (ESSAI 2026-11-14, arene de Mantis
    # s05a20l) : la zone charge la cle 0x08816825 depuis s05a10l, meme liste
    # d'animations mais celles des soldats videes (2,4 Mo contre 4,0) ; un
    # soldat ajoute y trouve des animations vides (corps tordu, acces nul en
    # F8BB0). Noeud du dictionnaire : +0x10 cle, +0x14 taille, +0x20 donnees.
    # Une archive (type 0x08) deja presente et plus petite (chaque zone a
    # sa version : 2,4 Mo dans l'arene, 3,7 a 5,2 ailleurs) est
    # enregistree par le jeu sous une cle de rechange, puis son noeud
    # (taille, donnees) est recopie dans celui de la cle d'origine.
    SPAWN_SWAP_TYPES = (0x08,)
    SPAWN_SWAP_XOR = 0x5A5A5A
    SPAWN_NODE_SIZE, SPAWN_NODE_DATA = 0x14, 0x20

    def _spawn_resource_nodes(self) -> dict[int, int]:
        nodes = {}
        tree = self.base + self.SPAWN_RESOURCES_RVA
        stack = [self._spawn_q(tree + i * 8) for i in range(16)]
        while stack:
            node = stack.pop()
            if node and node not in nodes.values():
                nodes[struct.unpack("<I", self.proc.read_bytes(node + 0x10, 4))[0]] = node
                stack += [self._spawn_q(node), self._spawn_q(node + 8)]
        return nodes

    def _spawn_register_list(self, funcs: dict[str, int], zone: str, resources) -> bool:
        nodes = self._spawn_resource_nodes()
        present = set(nodes)
        resources = [(key, self._spawn_complete_motion(key, data) if key >> 24 in self.SPAWN_SWAP_TYPES else data)
                     for key, data in resources]
        missing = [resource for resource in resources if resource[0] not in present]
        swaps = []
        for key, data in resources:
            if key in present and key >> 24 in self.SPAWN_SWAP_TYPES:
                size = struct.unpack("<I", self.proc.read_bytes(nodes[key] + self.SPAWN_NODE_SIZE, 4))[0]
                alias = (key & 0xFF000000) | ((key ^ self.SPAWN_SWAP_XOR) & 0xFFFFFF)
                if size < len(data) and alias not in present:
                    swaps.append((key, alias))
                    missing.append((alias, data))
        if not missing:
            return True
        if not self._spawn_register_entries(funcs, zone, missing):
            return False
        if swaps:
            nodes = self._spawn_resource_nodes()
            for key, alias in swaps:
                if key in nodes and alias in nodes:
                    source, target = nodes[alias], nodes[key]
                    self.proc.write_bytes(target + self.SPAWN_NODE_DATA, self.proc.read_bytes(source + self.SPAWN_NODE_DATA, 8))
                    self.proc.write_bytes(target + self.SPAWN_NODE_SIZE, self.proc.read_bytes(source + self.SPAWN_NODE_SIZE, 4))
        return True

    def _spawn_complete_motion(self, key: int, data: bytes) -> bytes:
        """Archive d'animations la plus complete du jeu pour cette cle (fusion
        des versions de toutes les zones, voir core/mtar) : chaque zone vide
        les animations dont elle n'a pas besoin, et un PNJ ajoute les trouvait
        vides (mains sur la tete des rebelles absente en s02a20l, pleine en
        s02a10l : demande 2026-11-24). Plus grande que celle de la zone, elle
        la remplace par le noeud du dictionnaire (voir SPAWN_SWAP_TYPES)."""
        from mgs4trainer.core import mtar
        cache = getattr(self, "_spawn_motion_cache", None)
        if cache is None:
            cache = self._spawn_motion_cache = {}
        if key not in cache:
            files = self._spawn_files
            name = f"/{key & 0xFFFFFF:08x}.mtar"
            try:
                versions = [files.read(path) for path in files.entries if path.endswith(name)] if files else []
                cache[key] = mtar.most_complete(versions) if versions else data
            except (OSError, ValueError, struct.error, IndexError):
                cache[key] = data
        return cache[key]

    def _spawn_register_entries(self, funcs: dict[str, int], zone: str, missing,
                                flags: int | None = None) -> bool:
        if getattr(self, "_spawn_blob_pid", None) != self.pid:
            self._spawn_blob_pid, self._spawn_blobs = self.pid, {}
            self._spawn_arena, self._spawn_arena_left = 0, 0
        entries = b""
        for key, data in missing:
            if key not in self._spawn_blobs:
                self._spawn_blobs[key] = self._spawn_blob(len(data))
                if not self._spawn_blobs[key]:
                    del self._spawn_blobs[key]
                    return False
            self.proc.write_bytes(self._spawn_blobs[key], data)
            entries += struct.pack("<QIII", self._spawn_blobs[key], key,
                                   self.SPAWN_RESOURCE_FLAGS if flags is None else flags, len(data)) + bytes(4)
        table = self._spawn_alloc(0x1000 + len(entries), PAGE_EXECUTE_READWRITE)
        self.proc.write_bytes(table + 0x1000, entries)
        stub = self._spawn_register_stub(table, table + 0x1000, len(missing), funcs["register"], zone)
        self.proc.write_bytes(table + 0x100, stub)
        return self.speed.game_call(table + 0x100, timeout=30.0) is not None

    def _spawn_blob(self, size: int) -> int:
        """Place pour une ressource, 0 si aucune. Dans un bloc au-dessus de la
        base des decalages 32 bits du jeu (voir SPAWN_OFFSET_BASE_RVA) : plus
        loin, l'animation pointerait a cote (plantage dans DCB8B0)."""
        size = (size + 0x10F) & ~0xF
        if size > self.SPAWN_ARENA_SIZE:
            # plus grand que la reserve (txn d'une zone entiere : 41 Mo pour
            # Laughing Octopus, 2026-11-17) : bloc a part, meme portee
            base = self._spawn_q(self.base + self.SPAWN_OFFSET_BASE_RVA)
            block = self.proc.alloc_near(base, size, self.SPAWN_OFFSET_REACH)
            return block if base < block < base + self.SPAWN_OFFSET_REACH - size else 0
        if size > self._spawn_arena_left:
            base = self._spawn_q(self.base + self.SPAWN_OFFSET_BASE_RVA)
            arena = self.proc.alloc_near(base, self.SPAWN_ARENA_SIZE, self.SPAWN_OFFSET_REACH) if size <= self.SPAWN_ARENA_SIZE else 0
            if not base < arena < base + self.SPAWN_OFFSET_REACH - self.SPAWN_ARENA_SIZE:
                return 0
            self._spawn_arena, self._spawn_arena_left = arena, self.SPAWN_ARENA_SIZE
        address = self._spawn_arena
        self._spawn_arena += size
        self._spawn_arena_left -= size
        return address

    def _spawn_register_stub(self, saved: int, entries: int, count: int, register: int, zone_name: str) -> bytes:
        """Echange le nom de zone, appelle register sur chaque entree
        {tampon, cle, indicateur, taille}, restaure le nom. saved : 16 octets."""
        lvb = self.base + self.SPAWN_LINKVARBUF_RVA
        first, second = self.SPAWN_ZONE_OFFSETS
        zone = struct.unpack("<Q", zone_name.encode() + bytes(1))[0]
        head = (
            b"\x53\x56\x57\x48\x83\xEC\x20"            # push rbx/rsi/rdi ; sub rsp, 0x20
            + b"\x48\xBB" + struct.pack("<Q", saved)   # mov rbx, saved
            + _mov_rax(lvb) + b"\x48\x8B\x00"          # mov rax, [rax]
            + bytes((0x48, 0x8B, 0x48, first))         # mov rcx, [rax + first]
            + b"\x48\x89\x0B"                          # mov [rbx], rcx
            + bytes((0x48, 0x8B, 0x48, second))        # mov rcx, [rax + second]
            + b"\x48\x89\x4B\x08"                      # mov [rbx + 8], rcx
            + _mov_rcx(zone)
            + bytes((0x48, 0x89, 0x48, first))         # mov [rax + first], rcx
            + bytes((0x48, 0x89, 0x48, second))        # mov [rax + second], rcx
            + b"\x48\xBE" + struct.pack("<Q", entries)  # mov rsi, entries
            + b"\xBF" + struct.pack("<I", count)       # mov edi, count
        )
        body = (
            b"\x48\x8B\x0E"                            # mov rcx, [rsi]
            + b"\x8B\x56\x08"                          # mov edx, [rsi + 8]
            + b"\x44\x8B\x46\x0C"                      # mov r8d, [rsi + 0xC]
            + b"\x44\x8B\x4E\x10"                      # mov r9d, [rsi + 0x10]
            + _mov_rax(register) + b"\xFF\xD0"         # call rax
            + b"\x48\x83\xC6\x18"                      # add rsi, 0x18
            + b"\xFF\xCF"                              # dec edi
        )
        # nxt: test edi, edi ; jz fin ; body ; jmp nxt
        loop = b"\x85\xFF\x74" + bytes((len(body) + 2,)) + body
        loop += b"\xEB" + struct.pack("<b", -(len(loop) + 2))
        tail = (
            _mov_rax(lvb) + b"\x48\x8B\x00"
            + b"\x48\x8B\x0B"                          # mov rcx, [rbx]
            + bytes((0x48, 0x89, 0x48, first))
            + b"\x48\x8B\x4B\x08"                      # mov rcx, [rbx + 8]
            + bytes((0x48, 0x89, 0x48, second))
            + b"\x48\x83\xC4\x20\x5F\x5E\x5B\xC3"      # add rsp, 0x20 ; pop ; ret
        )
        return head + loop + tail

    def _spawn_command(self, args: bytes, command: int, unit: int = 0, positional: int = 0,
                       memory: int = 0) -> int | None:
        """Execute une commande de creation comme l'interpreteur de script :
        fin des arguments empilee, pointeur d'arguments, appel, depilage.
        memory : page reutilisee (commandes repetees), sinon une neuve."""
        funcs = self._live_funcs(self.SPAWN_FUNCS)
        if funcs is None:
            return None
        memory = memory or self._spawn_alloc(0x1000, PAGE_EXECUTE_READWRITE)
        buffer, code = memory + 0x100, memory + 0x600
        self.proc.write_bytes(buffer, args)
        stub = self._spawn_command_stub(buffer, command, unit, funcs, positional or self.SPAWN_POSITIONAL_SIZE)
        self.proc.write_bytes(code, stub)
        return self.speed.game_call(code, timeout=10.0)

    def _spawn_command_stub(self, buffer: int, command: int, unit: int, funcs: dict[str, int], positional: int) -> bytes:
        args_pointer = self.base + self.SPAWN_ARGS_RVA
        current_unit = self.base + self.SPAWN_CURRENT_UNIT_RVA
        code = (
            b"\x53\x56\x48\x83\xEC\x28"                # push rbx/rsi ; sub rsp, 0x28
            + _mov_rax(current_unit) + b"\x48\x8B\x30"  # mov rsi, [rax]
            + _mov_rax(args_pointer) + b"\x48\x8B\x18"  # mov rbx, [rax]
        )
        if unit:
            code += _mov_rax(current_unit) + _mov_rcx(unit) + b"\x48\x89\x08"  # mov [rax], rcx
        code += (
            _mov_rcx(buffer + positional)
            + _mov_rax(funcs["args_end_push"]) + b"\xFF\xD0"
            + _mov_rcx(buffer)
            + _mov_rax(funcs["args_set"]) + b"\xFF\xD0"
            + _mov_rax(command) + b"\xFF\xD0"
            + _mov_rax(funcs["args_end_pop"]) + b"\xFF\xD0"
            + _mov_rax(args_pointer) + b"\x48\x89\x18"  # mov [rax], rbx
            + _mov_rax(current_unit) + b"\x48\x89\x30"  # mov [rax], rsi
            + b"\x48\x83\xC4\x28\x5E\x5B\xC3"          # add rsp, 0x28 ; pop ; ret
        )
        return code

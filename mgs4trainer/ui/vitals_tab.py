"""Onglet Etat de jeu (reglages en direct, jauges, profils)."""
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QFrame, QGridLayout, QGroupBox, QHBoxLayout,
    QDialog, QDialogButtonBox, QHeaderView, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMenu,
    QMessageBox, QPushButton, QRadioButton, QScrollArea, QSlider, QSpinBox, QSplitter, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QWidget,
)

import mgs4save

from mgs4trainer.core.gamedata import ALERT_STATE_NAMES, VITALS
from mgs4trainer.core.i18n import alert_state_name, facecamo_name, tr, vital_display_name, ally_squad_name, set_ally_squad_name, squad_models, set_squad_models
from mgs4trainer.live import MGS4Live
from mgs4trainer.ui.common import AMMO_LOCK_REFRESH_MS, warn_dialog
from mgs4trainer.ui.photo_help import PhotoControlsDialog

# Onglet Boss (2026-10-25) : un encadre par boss dans l'ordre du jeu, la bete
# et la Beauty cote a cote ; cles = MGS4Live.BOSS_CLASSES. Forme None = boss
# a une seule forme.
BOSS_ROSTER = (
    ("Laughing Octopus", (("octopus_beast", "beast"), ("octopus_beauty", "beauty"))),
    ("Raging Raven", (("raven_beast", "beast"), ("raven_beauty", "beauty"))),
    ("Crying Wolf", (("wolf_beast", "beast"), ("wolf_beauty", "beauty"))),
    ("Screaming Mantis", (("mantis_beast", "beast"), ("mantis_beauty", "beauty"))),
    ("Vamp", (("vamp", None),)),
    ("Metal Gear RAY", (("ray", None),)),
    ("Liquid Ocelot", (("liquid", None),)),
)
# Boss sans endurance (Metal Gear RAY : maximum 0) : ligne Vie seule.
BOSS_LIFE_ONLY = {"ray"}


def boss_gauges(key: str) -> tuple[str, ...]:
    return ("life",) if key in BOSS_LIFE_ONLY else ("life", "stamina")


# Lignes des jauges de boss : nom de ligne = nom de jauge MGS4Live.
BOSS_ROWS = {f"boss:{key}:{which}": f"boss:{key}:{which}"
             for _name, forms in BOSS_ROSTER for key, _form in forms for which in boss_gauges(key)}



class _RefreshCombo(QComboBox):
    """Liste deroulante rafraichie juste avant de s'ouvrir (allies apparus ou
    morts depuis)."""

    def __init__(self, refresh):
        super().__init__()
        self._refresh = refresh

    def showPopup(self):
        self._refresh()
        super().showPopup()

class VitalsTab(QWidget):
    """Onglet "Etat de jeu" : Sante/Stamina/Stress/Batterie Solid
    Eye/Sante Metal Gear REX (live.read_vital_percent/write_vital_percent,
    voir VITALS) via un curseur 0-100% (pas la valeur brute - la vraie
    borne max de chaque champ est lue en live et sert a convertir), avec
    une case "Verrouiller" par ligne (reecrit le pourcentage a chaque
    rafraichissement - "vie infinie" etc.), plus l'etat d'alerte en
    lecture seule (l'ecriture ne tient pas, voir ALERT_STATE_RVA)."""

    # Mapping asymetrique centre sur 0 = vitesse normale (1.0x) : moitie
    # gauche du curseur (-100..0) va de 10% a 100%, moitie droite (0..100)
    # de 100% a 300% - le curseur reste visuellement symetrique (demande
    # explicite de l'utilisateur : "au milieu pour la vitesse normale")
    # meme si la plage de vitesses couverte ne l'est pas.
    SPEED_SLIDER_RANGE = (-100, 100)
    SPEED_SLOWDOWN_FLOOR = 0.1  # multiplicateur au bout gauche (-100)
    SPEED_BOOST_CEILING = 3.0  # multiplicateur au bout droit (+100)

    @classmethod
    def _speed_from_slider(cls, value: int) -> float:
        if value <= 0:
            return 1.0 + (value / 100) * (1.0 - cls.SPEED_SLOWDOWN_FLOOR)
        return 1.0 + (value / 100) * (cls.SPEED_BOOST_CEILING - 1.0)

    def __init__(self, live: MGS4Live):
        super().__init__()
        self.live = live
        self.value_labels: dict[str, QLabel] = {}
        self.sliders: dict[str, QSlider] = {}
        self.lock_checks: dict[str, QCheckBox] = {}
        self.locked_percents: dict[str, float] = {}
        # Maximum de chaque jauge du joueur (grip, oxygene), voir
        # PLAYER_GAUGE_ROWS.
        self._gauge_max = {name: self.PLAYER_GAUGE_MAX for name in self.PLAYER_GAUGE_ROWS}
        # "Munitions infinies" : drapeau d'arme du jeu (MGS4Live.
        # set_infinite_ammo) depuis le 2026-10-04, plus de reecriture des
        # reserves (l'ancienne boucle faisait ramer le trainer).

        # Difficulte d'un profil choisi avant l'accrochage, ecrite par
        # sync_to_game (la liste se recale sur le jeu a chaque rafraichissement).
        self._pending_difficulty: int | None = None

        layout = QVBoxLayout(self)

        # Regroupement en QGroupBox par theme (demande utilisateur
        # 2026-10-01 : l'onglet devenait trop charge en controles empiles
        # a plat) - purement visuel, aucun changement de comportement des
        # widgets eux-memes (meme noms, memes connexions).
        speed_group = QGroupBox(tr("vitals.speed_group"))
        speed_layout = QVBoxLayout(speed_group)

        speed_row = QHBoxLayout()
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(*self.SPEED_SLIDER_RANGE)
        self.speed_slider.setValue(0)
        self.speed_slider.valueChanged.connect(self._on_speed_changed)
        speed_row.addWidget(self.speed_slider, 1)
        self.speed_value_label = QLabel("100 %")
        self.speed_value_label.setMinimumWidth(60)
        speed_row.addWidget(self.speed_value_label)
        self.pause_check = QCheckBox(tr("vitals.pause"))
        self.pause_check.toggled.connect(self._on_pause_toggled)
        speed_row.addWidget(self.pause_check)
        self.timer_freeze_check = QCheckBox(tr("vitals.timer_freeze"))
        self.timer_freeze_check.setToolTip(tr("vitals.timer_freeze_tooltip"))
        self.timer_freeze_check.toggled.connect(self._on_timer_freeze_toggled)
        speed_row.addWidget(self.timer_freeze_check)
        speed_layout.addLayout(speed_row)

        difficulty_row = QHBoxLayout()
        difficulty_row.addWidget(QLabel(tr("vitals.difficulty")))
        self.difficulty_combo = QComboBox()
        for score in sorted(mgs4save.DIFFICULTY_NAMES):
            self.difficulty_combo.addItem(tr(f"difficulty.{score}"), score)
        self.difficulty_combo.setToolTip(tr("vitals.difficulty_tooltip"))
        self.difficulty_combo.activated.connect(self._on_difficulty_changed)
        difficulty_row.addWidget(self.difficulty_combo)
        difficulty_row.addStretch(1)
        speed_layout.addLayout(difficulty_row)
        layout.addWidget(speed_group)

        # Outils de partie (2026-10-24) : mode photo et boutons d'action,
        # sortis du groupe Vitesse (trop charge).
        tools_group = QGroupBox(tr("vitals.tools_group"))
        tools_row = QHBoxLayout(tools_group)
        # Mode photo (2026-10-23) : la case est pilotee par TrainerWindow
        # (raccourcis clavier, camera libre ; voir live/camera.py) ; ses
        # commandes sont dans une fenetre a part (ui/photo_help.py).
        self.photo_check = QCheckBox(tr("vitals.photo_mode"))
        self.photo_check.setToolTip(tr("vitals.photo_mode_tooltip"))
        tools_row.addWidget(self.photo_check)
        photo_help_btn = QPushButton(tr("vitals.photo_controls"))
        photo_help_btn.clicked.connect(lambda: PhotoControlsDialog(self).exec())
        tools_row.addWidget(photo_help_btn)
        tools_separator = QFrame()
        tools_separator.setFrameShape(QFrame.VLine)
        tools_separator.setFrameShadow(QFrame.Sunken)
        tools_row.addWidget(tools_separator)
        # Salle blanche (2026-10-23) : bouton sous chaque Beauty dans l'onglet
        # Boss (_build_boss_page), MGS4Live.beauty_to_white_room.
        # Retour au menu principal (2026-10-23) : MGS4Live.return_to_title.
        self.title_btn = QPushButton(tr("vitals.return_to_title"))
        self.title_btn.setToolTip(tr("vitals.return_to_title_tooltip"))
        self.title_btn.clicked.connect(self._on_return_to_title)
        tools_row.addWidget(self.title_btn)
        tools_row.addStretch(1)
        layout.addWidget(tools_group)

        alert_group = QGroupBox(tr("vitals.alert_group"))
        alert_layout = QVBoxLayout(alert_group)

        alert_row = QHBoxLayout()
        alert_row.addWidget(QLabel(tr("vitals.alert_real_state")))
        self.alert_label = QLabel("?")
        self.alert_label.setStyleSheet("font-weight: bold;")
        alert_row.addWidget(self.alert_label)
        alert_row.addStretch(1)
        alert_layout.addLayout(alert_row)

        force_row = QHBoxLayout()
        force_row.addWidget(QLabel(tr("vitals.alert_force")))
        self.alert_force_combo = QComboBox()
        self.alert_force_combo.addItem(tr("vitals.alert_auto"))
        for state_value in sorted(ALERT_STATE_NAMES):
            self.alert_force_combo.addItem(alert_state_name(state_value))
        self.alert_force_combo.setToolTip(tr("vitals.alert_force_tooltip"))
        self.alert_force_combo.activated.connect(self._on_alert_force_changed)
        force_row.addWidget(self.alert_force_combo)
        force_row.addStretch(1)
        alert_layout.addLayout(force_row)

        self.no_alerts_check = QCheckBox(tr("vitals.no_alerts"))
        self.no_alerts_check.setToolTip(tr("vitals.no_alerts_tooltip"))
        self.no_alerts_check.toggled.connect(self._on_no_alerts_toggled)
        alert_layout.addWidget(self.no_alerts_check)
        layout.addWidget(alert_group)

        # Toute la zone (2026-10-13) : sommeil et emotions sur tous les
        # soldats eveilles, voir MGS4Live.zone_action.
        zone_group = QGroupBox(tr("vitals.zone_group"))
        zone_group.setToolTip(tr("vitals.zone_tooltip"))
        zone_layout = QVBoxLayout(zone_group)
        zone_row = QHBoxLayout()
        zone_layout.addLayout(zone_row)
        zone_row.addWidget(QLabel(tr("vitals.zone_target")))
        self.zone_target_combo = QComboBox()
        for target in self.live.ZONE_TARGETS:
            self.zone_target_combo.addItem(tr(f"vitals.zone_target_{target}"), target)
        zone_row.addWidget(self.zone_target_combo)
        self.zone_buttons = [self.zone_target_combo]
        for action in ("kill", "knockout", "sleep", "laugh", "cry", "rage", "scream"):
            button = QPushButton(tr(f"vitals.zone_{action}"))
            button.setToolTip(tr("vitals.zone_tooltip"))
            button.clicked.connect(lambda _checked=False, a=action: self._on_zone_action(a))
            zone_row.addWidget(button)
            self.zone_buttons.append(button)
        zone_row.addStretch(1)
        # Attitude des rebelles (maintenue dans refresh, voir
        # MGS4Live.maintain_rebel_attitude).
        rebels_row = QHBoxLayout()
        self.rebels_check = QCheckBox(tr("vitals.rebels"))
        self.rebels_check.setToolTip(tr("vitals.rebels_tooltip"))
        rebels_row.addWidget(self.rebels_check)
        pill, self.rebels_neutral_btn, self.rebels_hostile_btn, self._rebels_group = self._build_pill_toggle(
            tr("vitals.rebels_neutral"), tr("vitals.rebels_hostile")
        )
        rebels_row.addWidget(pill)
        rebels_row.addStretch(1)
        zone_layout.addLayout(rebels_row)
        self.zone_buttons += [self.rebels_check, self.rebels_neutral_btn, self.rebels_hostile_btn]
        # Apparition d'un soldat : voir MGS4Live.spawn_enemy ; ligne placee
        # dans l'onglet Evenements (_build_events_page).
        self.spawn_btn = QPushButton(tr("vitals.spawn_soldier"))
        self.spawn_btn.setToolTip(tr("vitals.spawn_soldier_tooltip"))
        self.spawn_btn.clicked.connect(self._on_spawn_soldier)
        self.spawn_type_combo = QComboBox()
        for kind in self.live.SPAWN_ROSTER:
            self.spawn_type_combo.addItem(tr(f"vitals.spawn_type_{kind}"), kind)
        self._update_spawn_items()
        # Faction sur place : voir MGS4Live._spawn_post_route (2026-11-24)
        self.spawn_post_check = QCheckBox(tr("vitals.spawn_post"))
        self.spawn_post_check.setToolTip(tr("vitals.spawn_post_tooltip"))
        self.spawn_post_check.toggled.connect(lambda on: setattr(self.live, "spawn_post", on))
        # Mode compagnon : voir MGS4Live.ally_follow_tick (appele par la fenetre).
        self.ally_follow_check = QCheckBox(tr("vitals.ally_follow"))
        self.ally_follow_check.setToolTip(tr("vitals.ally_follow_tooltip"))
        self.ally_follow_check.toggled.connect(lambda on: setattr(self.live, "spawn_follow", on))
        # « Viens a moi » (2026-12-06) : allies places pres de Snake (aussi
        # touche / du pave numerique, voir MainWindow)
        self.ally_recall_btn = QPushButton(tr("vitals.ally_recall"))
        self.ally_recall_btn.setToolTip(tr("vitals.ally_recall_tooltip"))
        self.ally_recall_btn.clicked.connect(self.recall_allies)
        # « Attendez ici » (2026-12-06) : bouton a bascule, aussi touche . du
        # pave numerique (voir MainWindow)
        self.ally_wait_btn = QPushButton(tr("vitals.ally_wait"))
        self.ally_wait_btn.setCheckable(True)
        self.ally_wait_btn.setToolTip(tr("vitals.ally_wait_tooltip"))
        self.ally_wait_btn.toggled.connect(self._on_ally_wait)
        # « Visez ici » (2026-12-06) : aussi touche 5 du pave numerique
        self.ally_aim_btn = QPushButton(tr("vitals.ally_aim"))
        self.ally_aim_btn.setToolTip(tr("vitals.ally_aim_tooltip"))
        self.ally_aim_btn.clicked.connect(self.aim_allies)
        # Nom de l'escouade des allies, affiche par l'oeil solide (2026-12-06)
        self.ally_squad_edit = QLineEdit()
        self.ally_squad_edit.setMaxLength(16)
        self.ally_squad_edit.setFixedWidth(130)
        self.ally_squad_edit.setPlaceholderText("No Name")
        self.ally_squad_edit.setToolTip(tr("vitals.ally_squad_tooltip"))
        self.ally_squad_edit.setText(ally_squad_name())
        self.live.ally_squad_name = self.ally_squad_edit.text()
        self.ally_squad_edit.textEdited.connect(self._on_ally_squad_name)
        # Action envoyee a un allie (groupe Declencheurs, 2026-12-06), comme
        # les declencheurs de Snake : allie, action, Envoyer
        self.ally_pick_combo = _RefreshCombo(self._refresh_ally_choices)
        self.ally_pick_combo.setMinimumWidth(220)
        self._refresh_ally_choices()
        self.ally_action_combo = QComboBox()
        self.ally_action_combo.setMinimumWidth(280)
        self.ally_action_combo.addItem(tr("vitals.ally_action_none"), None)
        for action in self.ALLY_ACTIONS:
            key = f"vitals.ally_action_{action}"
            name = tr(key)
            label = f"{name} ({action})" if name != key else tr("vitals.ally_action_number").format(action=action)
            self.ally_action_combo.addItem(label, action)
        self.ally_action_combo.setToolTip(tr("vitals.ally_action_tooltip"))
        self.ally_action_btn = QPushButton(tr("vitals.ally_action_send"))
        self.ally_action_btn.setToolTip(tr("vitals.ally_action_tooltip"))
        self.ally_action_btn.clicked.connect(self._on_ally_action_send)
        self.zone_buttons += [self.spawn_type_combo, self.spawn_btn, self.spawn_post_check, self.ally_follow_check,
                              self.ally_recall_btn, self.ally_wait_btn, self.ally_aim_btn, self.ally_pick_combo, self.ally_action_combo,
                              self.ally_action_btn]
        # groupe place dans l'onglet Evenements (_build_events_page)
        self.zone_group = zone_group
        # Apparence de Snake (2026-11-14) : variantes de corps / visage
        # imposees (MGS4Live.set_model_variants), listes lues dans le jeu.
        self.model_body_combo = QComboBox()
        self.model_face_combo = QComboBox()
        for combo in (self.model_body_combo, self.model_face_combo):
            combo.addItem(tr("vitals.model_auto"), None)
            combo.setMaxVisibleItems(20)
        self.model_body_combo.currentIndexChanged.connect(lambda _index: self._update_model_face_items())
        self.model_apply_btn = QPushButton(tr("vitals.model_apply"))
        self.model_apply_btn.setToolTip(tr("vitals.model_tooltip"))
        self.model_apply_btn.clicked.connect(self._on_model_apply)
        self.zone_buttons += [self.model_body_combo, self.model_face_combo, self.model_apply_btn]
        # Onglet Apparence (2026-11-18) : liste avec recherche et filtre,
        # pieces du modele choisi a cocher (la liste ne retrecit plus quand
        # on en retire une), changements regroupes sur un seul Appliquer.
        self.model_search = QLineEdit()
        self.model_search.setPlaceholderText(tr("vitals.model_search"))
        self.model_search.setClearButtonEnabled(True)
        self.model_search.textChanged.connect(lambda _text: self._filter_model_list())
        self.model_filter = QComboBox()
        for key, group in (("vitals.model_filter_all", None), ("vitals.model_swap_humans", "human"),
                           ("vitals.model_swap_animals", "animal"), ("vitals.model_swap_parts", "part")):
            self.model_filter.addItem(tr(key).strip("— "), group)
        self.model_filter.setCurrentIndex(1)  # Humains au lancement
        self.model_filter.currentIndexChanged.connect(lambda _index: self._filter_model_list())
        self.model_swap_find_btn = QPushButton(tr("vitals.model_swap_refresh"))
        self.model_swap_find_btn.setToolTip(tr("vitals.model_swap_tooltip"))
        self.model_swap_find_btn.clicked.connect(self._on_model_swap_find)
        self.model_list = QListWidget()
        self.model_list.setToolTip(tr("vitals.model_list_tooltip"))
        self.model_list.currentItemChanged.connect(lambda _cur, _prev: self._on_model_selected())
        self.model_list.itemDoubleClicked.connect(lambda _item: self._on_model_swap_apply())
        self.model_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.model_list.customContextMenuRequested.connect(self._on_model_list_menu)
        self.model_pieces_list = QListWidget()
        self.model_pieces_list.setToolTip(tr("vitals.model_pieces_tooltip"))
        self.model_pieces_list.itemChanged.connect(lambda _item: self._on_model_piece_toggled())
        # pieces du modele en jeu appliquees des qu'on coche (2026-11-18),
        # clics rapproches regroupes
        self._model_auto_timer = QTimer(self)
        self._model_auto_timer.setSingleShot(True)
        self._model_auto_timer.setInterval(700)
        self._model_auto_timer.timeout.connect(self._model_auto_apply)
        # Apparence imposee (corps / visage) : le jeu remet son choix a zero
        # au changement de zone (2026-11-18) ; reimposee apres le chargement.
        self._appearance_wanted = (None, None)
        self._appearance_timer = QTimer(self)
        self._appearance_timer.setInterval(2000)
        self._appearance_timer.timeout.connect(self._reassert_appearance)
        self._appearance_timer.start()
        self.model_piece_add_btn = QPushButton(tr("vitals.model_piece_add"))
        self.model_piece_add_btn.setToolTip(tr("vitals.model_piece_add_tooltip"))
        self.model_piece_add_btn.clicked.connect(self._on_model_piece_add)
        self.model_piece_drop_btn = QPushButton(tr("vitals.model_piece_drop"))
        self.model_piece_drop_btn.setToolTip(tr("vitals.model_piece_drop_tooltip"))
        self.model_piece_drop_btn.clicked.connect(self._on_model_piece_drop)
        self.model_swap_apply_btn = QPushButton(tr("vitals.model_apply"))
        self.model_swap_apply_btn.setToolTip(tr("vitals.model_apply_pending_tooltip"))
        self.model_swap_apply_btn.clicked.connect(self._on_model_swap_apply)
        self.model_npc_btn = QPushButton(tr("vitals.model_npc_apply"))
        self.model_npc_btn.setToolTip(tr("vitals.model_npc_apply_tooltip"))
        self.model_npc_btn.clicked.connect(self._on_model_npc_apply)
        self.model_reset_btn = QPushButton(tr("vitals.model_swap_reset"))
        self.model_reset_btn.setToolTip(tr("vitals.model_swap_reset_tooltip"))
        self.model_reset_btn.clicked.connect(self._on_model_swap_reset)
        self.model_cost_label = QLabel("")
        self.model_applied_label = QLabel("")
        # (corps, pieces liees gardees, couches, tete masquee) applique en jeu
        self._model_applied = (None, (), (), False)
        self._model_extras = {}   # corps -> pieces ajoutees a la main
        self._model_extra_checked = set()  # pieces ajoutees cochees (modele pas encore en jeu)
        self._model_groups = {}   # modele -> "human" / "animal" / "part"
        # memoire des textures ajoutees par les modeles, liberee en
        # rechargeant le point de passage (le modele applique revient seul)
        self.model_memory_label = QLabel("")
        self.model_free_btn = QPushButton(tr("vitals.model_free_memory"))
        self.model_free_btn.setToolTip(tr("vitals.model_free_memory_tooltip"))
        self.model_free_btn.clicked.connect(self._on_model_free_memory)
        self.zone_buttons += [self.model_search, self.model_filter, self.model_swap_find_btn, self.model_list,
                              self.model_pieces_list, self.model_piece_add_btn, self.model_piece_drop_btn,
                              self.model_swap_apply_btn, self.model_npc_btn,
                              self.model_reset_btn,
                              self.model_free_btn]

        weapons_group = QGroupBox(tr("vitals.weapons_group"))
        weapons_layout = QVBoxLayout(weapons_group)

        weapons_row = QHBoxLayout()
        self.infinite_ammo_check = QCheckBox(tr("vitals.infinite_ammo"))
        self.infinite_ammo_check.setToolTip(tr("vitals.infinite_ammo_tooltip"))
        self.infinite_ammo_check.toggled.connect(self._on_infinite_ammo_toggled)
        weapons_row.addWidget(self.infinite_ammo_check)
        self.no_reload_check = QCheckBox(tr("vitals.no_reload"))
        self.no_reload_check.setToolTip(tr("vitals.no_reload_tooltip"))
        self.no_reload_check.toggled.connect(self._on_no_reload_toggled)
        weapons_row.addWidget(self.no_reload_check)
        self.infinite_silencer_check = QCheckBox(tr("vitals.infinite_silencer"))
        self.infinite_silencer_check.setToolTip(tr("vitals.infinite_silencer_tooltip"))
        self.infinite_silencer_check.toggled.connect(self._on_infinite_silencer_toggled)
        weapons_row.addWidget(self.infinite_silencer_check)
        self.instant_kill_check = QCheckBox(tr("vitals.instant_kill"))
        self.instant_kill_check.setToolTip(tr("vitals.instant_kill_tooltip"))
        self.instant_kill_check.toggled.connect(self._apply_instant_kill_mode)
        weapons_row.addWidget(self.instant_kill_check)
        pill, self.lethal_btn, self.non_lethal_btn, self._lethal_group = self._build_pill_toggle(
            tr("vitals.lethal"), tr("vitals.non_lethal")
        )
        self.lethal_btn.setToolTip(tr("vitals.lethal_tooltip"))
        self.non_lethal_btn.setToolTip(tr("vitals.non_lethal_tooltip"))
        self.lethal_btn.toggled.connect(self._apply_instant_kill_mode)
        self.non_lethal_btn.toggled.connect(self._apply_instant_kill_mode)
        weapons_row.addWidget(pill)
        weapons_row.addStretch(1)
        weapons_layout.addLayout(weapons_row)

        self.railgun_charge_check = QCheckBox(tr("vitals.railgun_charge"))
        self.railgun_charge_check.setToolTip(tr("vitals.railgun_charge_tooltip"))
        self.railgun_charge_check.toggled.connect(self._on_railgun_charge_toggled)
        weapons_layout.addWidget(self.railgun_charge_check)
        self.haven_no_ash_check = QCheckBox(tr("vitals.haven_no_ash"))
        self.haven_no_ash_check.setToolTip(tr("vitals.haven_no_ash_tooltip"))
        self.haven_no_ash_check.toggled.connect(self._on_haven_no_ash_toggled)
        weapons_layout.addWidget(self.haven_no_ash_check)
        layout.addWidget(weapons_group)

        snake_group = QGroupBox(tr("vitals.snake_group"))
        snake_layout = QHBoxLayout(snake_group)
        self.untouchable_check = QCheckBox(tr("vitals.untouchable"))
        self.untouchable_check.setToolTip(tr("vitals.untouchable_tooltip"))
        self.untouchable_check.toggled.connect(self._on_untouchable_toggled)
        snake_layout.addWidget(self.untouchable_check)
        self.invisible_check = QCheckBox(tr("vitals.invisible"))
        self.invisible_check.setToolTip(tr("vitals.invisible_tooltip"))
        self.invisible_check.toggled.connect(self._on_invisible_toggled)
        snake_layout.addWidget(self.invisible_check)
        self.no_back_pain_check = QCheckBox(tr("vitals.no_back_pain"))
        self.no_back_pain_check.setToolTip(tr("vitals.no_back_pain_tooltip"))
        self.no_back_pain_check.toggled.connect(self._on_no_back_pain_toggled)
        snake_layout.addWidget(self.no_back_pain_check)
        # Evenements (2026-10-17) : MGS4Live.SNAKE_EVENTS, un choix par liste ;
        # places dans l'onglet Evenements (_build_events_page).
        self.snake_event_combo = QComboBox()
        for event in self.live.SNAKE_EVENTS:
            self.snake_event_combo.addItem(tr(f"vitals.snake_event_{event}"), event)
        for motion in self.live.SNAKE_MOTIONS:
            self.snake_event_combo.addItem(tr("vitals.snake_motion", name=tr(f"motion.{motion:#x}"),
                                              motion=f"{motion:#X}".replace("0X", "0x")), motion)
        self.snake_event_combo.setMaxVisibleItems(20)
        self.snake_event_combo.setToolTip(tr("vitals.snake_event_tooltip"))
        self.snake_event_button = QPushButton(tr("vitals.snake_event_trigger"))
        self.snake_event_button.setToolTip(tr("vitals.snake_event_tooltip"))
        self.snake_event_button.clicked.connect(self._on_snake_event)

        snake_layout.addStretch(1)
        layout.addWidget(snake_group)

        layout.addStretch(1)
        self._build_gauges_page()
        self._build_events_page()
        self._build_squad_page()
        self._build_appearance_page()

        # Minuteur dedie (AMMO_LOCK_REFRESH_MS, plus rapide que le cycle
        # general REFRESH_MS) pour "Munitions infinies"/"Pas de
        # rechargement" - voir _reassert_ammo_locks.
        self.ammo_lock_timer = QTimer(self)
        self.ammo_lock_timer.timeout.connect(self._reassert_ammo_locks)
        self.ammo_lock_timer.start(AMMO_LOCK_REFRESH_MS)

    def _build_appearance_page(self):
        """Onglet Apparence (2026-11-18) : tenue et visage de Snake, puis le
        corps d'un autre personnage avec ses pieces a cocher."""
        page = QWidget()
        page_layout = QVBoxLayout(page)

        variants_group = QGroupBox(tr("vitals.model_group"))
        model_row = QHBoxLayout(variants_group)
        model_row.addWidget(QLabel(tr("vitals.model_body")))
        model_row.addWidget(self.model_body_combo)
        model_row.addWidget(QLabel(tr("vitals.model_face")))
        model_row.addWidget(self.model_face_combo)
        model_row.addWidget(self.model_apply_btn)
        model_row.addStretch(1)
        page_layout.addWidget(variants_group)

        swap_group = QGroupBox(tr("vitals.model_swap_group"))
        swap_layout = QVBoxLayout(swap_group)
        search_row = QHBoxLayout()
        search_row.addWidget(self.model_search, 1)
        search_row.addWidget(self.model_filter)
        search_row.addWidget(self.model_swap_find_btn)
        swap_layout.addLayout(search_row)

        pieces_box = QWidget()
        pieces_layout = QVBoxLayout(pieces_box)
        pieces_layout.setContentsMargins(0, 0, 0, 0)
        pieces_layout.addWidget(QLabel(tr("vitals.model_pieces")))
        pieces_layout.addWidget(self.model_pieces_list, 1)
        pieces_row = QHBoxLayout()
        pieces_row.addWidget(self.model_piece_add_btn)
        pieces_row.addWidget(self.model_piece_drop_btn)
        pieces_row.addStretch(1)
        pieces_layout.addLayout(pieces_row)
        pieces_layout.addWidget(self.model_cost_label)
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self.model_list)
        splitter.addWidget(pieces_box)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        swap_layout.addWidget(splitter, 1)

        bottom_row = QHBoxLayout()
        bottom_row.addWidget(self.model_applied_label)
        bottom_row.addStretch(1)
        bottom_row.addWidget(self.model_memory_label)
        bottom_row.addWidget(self.model_free_btn)
        bottom_row.addWidget(self.model_reset_btn)
        bottom_row.addWidget(self.model_npc_btn)
        bottom_row.addWidget(self.model_swap_apply_btn)
        swap_layout.addLayout(bottom_row)
        page_layout.addWidget(swap_group, 1)
        self.appearance_page = page
        self._update_model_pending()

    def _build_events_page(self):
        """Page de l'onglet "Evenements" (self.events_page, ajoutee par la
        fenetre ; demande utilisateur 2026-11-11 : l'onglet Etat de jeu
        devenait brouillon) : apparition de PNJ et declencheurs. Les widgets
        sont crees dans __init__ (memes noms, memes connexions) ; la logique
        reste dans cet onglet."""
        content = QWidget()
        page_layout = QVBoxLayout(content)
        page_layout.addWidget(self.zone_group)

        spawn_group = QGroupBox(tr("vitals.spawn_group"))
        spawn_row = QHBoxLayout(spawn_group)
        spawn_row.addWidget(self.spawn_type_combo)
        spawn_row.addWidget(self.spawn_btn)
        spawn_row.addWidget(self.spawn_post_check)
        spawn_row.addWidget(self.ally_follow_check)
        spawn_row.addStretch(1)
        page_layout.addWidget(spawn_group)

        triggers_group = QGroupBox(tr("vitals.triggers_group"))
        triggers_layout = QVBoxLayout(triggers_group)
        event_row = QHBoxLayout()
        event_row.addWidget(QLabel(tr("vitals.snake_event")))
        event_row.addWidget(self.snake_event_combo)
        event_row.addWidget(self.snake_event_button)
        event_row.addStretch(1)
        triggers_layout.addLayout(event_row)

        page_layout.addWidget(triggers_group)

        page_layout.addStretch(1)
        self.events_page = QScrollArea()
        self.events_page.setWidgetResizable(True)
        self.events_page.setFrameShape(QFrame.NoFrame)
        self.events_page.setWidget(content)

    @staticmethod
    def _build_pill_toggle(left_text: str, right_text: str):
        """2 QPushButton cochables regroupes (exclusif) stylises en une
        seule "pilule" scindee en deux (coins arrondis uniquement sur les
        bords exterieurs, pas de bordure au milieu) - demande utilisateur
        2026-09-26, plus lisible qu'une paire de cases a cocher separees
        pour un choix mutuellement exclusif. Retourne (widget conteneur,
        bouton gauche, bouton droit, le QButtonGroup - a garder en vie
        c'est deja fait via le parent Qt, mais utile si l'appelant veut
        y toucher)."""
        container = QWidget()
        row = QHBoxLayout(container)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        left_btn = QPushButton(left_text)
        right_btn = QPushButton(right_text)
        base = (
            "QPushButton {{ {radius} border: 1px solid #808080;"
            " background: #808080; color: white; padding: 4px 10px; }}"
            " QPushButton:checked {{ background: #2ea3ff; border-color: #2ea3ff; }}"
        )
        left_btn.setStyleSheet(base.format(
            radius="border-top-left-radius: 13px; border-bottom-left-radius: 13px;"
                   " border-top-right-radius: 0px; border-bottom-right-radius: 0px;"
        ))
        right_btn.setStyleSheet(base.format(
            radius="border-top-right-radius: 13px; border-bottom-right-radius: 13px;"
                   " border-top-left-radius: 0px; border-bottom-left-radius: 0px;"
        ))
        for btn in (left_btn, right_btn):
            btn.setCheckable(True)
            btn.setMinimumHeight(26)
        group = QButtonGroup(container)
        group.setExclusive(True)
        group.addButton(left_btn)
        group.addButton(right_btn)
        left_btn.setChecked(True)
        row.addWidget(left_btn)
        row.addWidget(right_btn)
        return container, left_btn, right_btn, group

    # Onglet "Jauges" (2026-10-16 : le tableau unique devenait trop long et
    # cassait l'affichage d'"Etat de jeu") : toutes les jauges toujours
    # visibles (un verrou pose a l'avance sert quand on s'agrippe, plonge...),
    # rangees par groupe, page defilante. Grip, Oxygene, vehicules, allies :
    # pas dans linkvarbuf (voir MGS4Live.read_player_gauge).
    GAUGE_GROUPS = (
        ("gauges.snake_group", ("Sante", "Stamina", "Grip", "Oxygene", "Stress", "Batterie Solid Eye")),
        ("gauges.vehicles_group", ("Drebin 893", "Van", "Sante Metal Gear REX")),
        ("gauges.allies_group", ("Vie de Meryl", "Endurance de Meryl", "Vie de Johnny", "Endurance de Johnny",
                                 "Vie de Jonathan", "Endurance de Jonathan", "Vie d'Ed", "Endurance d'Ed")),
    )

    def _gauge_table(self, names, header: bool = True) -> QTableWidget:
        table = QTableWidget(len(names), 3)
        table.setHorizontalHeaderLabels([tr("table.field"), tr("table.live_value"), tr("table.lock")])
        table.horizontalHeader().setVisible(header)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        table.horizontalHeader().setMinimumSectionSize(60)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        for row, name in enumerate(names):
            self._build_row(table, row, name)
        return table

    @staticmethod
    def _fit_tables(tables, lock_width: int | None = None):
        """Memes largeurs de colonnes ; chaque tableau a la hauteur de ses
        lignes (c'est la page qui defile, pas lui)."""
        name_width = max(t.sizeHintForColumn(0) for t in tables) + 16
        lock_width = lock_width or max(t.horizontalHeader().sectionSizeHint(2) for t in tables)
        for table in tables:
            table.setColumnWidth(0, name_width)
            table.setColumnWidth(2, lock_width)
            header = 0 if table.horizontalHeader().isHidden() else table.horizontalHeader().sizeHint().height()
            table.setFixedHeight(header + sum(table.rowHeight(r) for r in range(table.rowCount()))
                                 + 2 * table.frameWidth())
        return lock_width

    def _build_gauges_page(self):
        """Page de l'onglet "Jauges", ajoutee par la fenetre principale
        (self.gauges_page) ; la logique reste dans cet onglet."""
        content = QWidget()
        content_layout = QVBoxLayout(content)
        tables, ally_tables = [], []
        for title, names in self.GAUGE_GROUPS:
            group = QGroupBox(tr(title))
            if title == "gauges.allies_group":
                group.setLayout(self._build_ally_boxes(ally_tables))
            else:
                group_layout = QVBoxLayout(group)
                table = self._gauge_table(names)
                group_layout.addWidget(table)
                tables.append(table)
            content_layout.addWidget(group)
        content_layout.addStretch(1)
        lock_width = self._fit_tables(tables)
        if ally_tables:
            self._fit_tables(ally_tables, lock_width)
        self.gauges_page = QScrollArea()
        self.gauges_page.setWidgetResizable(True)
        self.gauges_page.setFrameShape(QFrame.NoFrame)
        self.gauges_page.setWidget(content)
        self._build_boss_page(lock_width)

    def _build_boss_page(self, lock_width: int):
        """Page de l'onglet "Boss" (self.boss_page), ajoutee par la fenetre
        principale : vie et endurance de chaque boss (bete et Beauty), les
        phases de Liquid Ocelot."""
        content = QWidget()
        content_layout = QVBoxLayout(content)
        self.boss_groups: list[tuple[QGroupBox, str, set[str]]] = []
        tables = []
        for name, forms in BOSS_ROSTER:
            group = QGroupBox(name)
            row = QHBoxLayout(group)
            for key, form in forms:
                box = QGroupBox(tr(f"boss.{form}")) if form else QWidget()
                box_layout = QVBoxLayout(box)
                if not form:
                    box_layout.setContentsMargins(0, 0, 0, 0)
                gauges = boss_gauges(key)
                table = self._gauge_table(tuple(f"boss:{key}:{which}" for which in gauges), header=False)
                for index, which in enumerate(gauges):
                    table.item(index, 0).setText(tr("gauges.ally_life" if which == "life" else "gauges.ally_stamina"))
                box_layout.addWidget(table)
                if form == "beauty":
                    button = QPushButton(tr("vitals.white_room"))
                    button.setToolTip(tr("vitals.white_room_tooltip"))
                    button.clicked.connect(self._on_white_room)
                    box_layout.addWidget(button)
                if key == "liquid":
                    box_layout.addWidget(self._build_liquid_box())
                box_layout.addStretch(1)
                row.addWidget(box, 1)
                tables.append(table)
            self.boss_groups.append((group, name, {key for key, _form in forms}))
            content_layout.addWidget(group)
        content_layout.addStretch(1)
        self._fit_tables(tables, lock_width)
        self.boss_page = QScrollArea()
        self.boss_page.setWidgetResizable(True)
        self.boss_page.setFrameShape(QFrame.NoFrame)
        self.boss_page.setWidget(content)

    def _refresh_boss_titles(self):
        """Titre de l'encadre du boss present : « nom — en cours »."""
        try:
            present = self.live.boss_key()
        except OSError:
            present = None
        for group, name, keys in self.boss_groups:
            group.setTitle(tr("boss.present", name=name) if present in keys else name)

    # Rat Patrol (2026-10-18) : un encadre par membre en grille 2x2 : en tete
    # son etat en direct et le changement d'etat (MGS4Live.ally_status /
    # ally_set_state), dessous ses deux jauges ("Vie", "Endurance").
    ALLY_NAMES = {"meryl": "Meryl", "johnny": "Johnny", "jonathan": "Jonathan", "ed": "Ed"}

    def _build_ally_boxes(self, ally_tables: list) -> QGridLayout:
        grid = QGridLayout()
        self.ally_status_labels: dict[str, QLabel] = {}
        self.ally_action_combos: dict[str, QComboBox] = {}
        self.ally_action_buttons: dict[str, QPushButton] = {}
        for index, (ally, label) in enumerate(self.ALLY_NAMES.items()):
            box = QGroupBox(label)
            box_layout = QVBoxLayout(box)
            head = QHBoxLayout()
            status = QLabel("?")
            status.setStyleSheet("font-weight: bold;")
            head.addWidget(status, 1)
            combo = QComboBox()
            for action in self.live.ALLY_ACTIONS:
                combo.addItem(tr(f"ally.action.{action}"), action)
            head.addWidget(combo)
            button = QPushButton(tr("ally.apply"))
            button.clicked.connect(lambda _checked=False, a=ally: self._on_ally_action(a))
            head.addWidget(button)
            box_layout.addLayout(head)
            life_row, stamina_row = self.ALLY_LOCK_ROWS[ally]
            table = self._gauge_table((life_row, stamina_row), header=False)
            table.item(0, 0).setText(tr("gauges.ally_life"))
            table.item(1, 0).setText(tr("gauges.ally_stamina"))
            box_layout.addWidget(table)
            ally_tables.append(table)
            grid.addWidget(box, index // 2, index % 2)
            self.ally_status_labels[ally], self.ally_action_combos[ally] = status, combo
            self.ally_action_buttons[ally] = button
        return grid

    # Combat final contre Liquid Ocelot (2026-10-24) : phase en direct et
    # changement de phase (MGS4Live.liquid_status / liquid_set_phase).
    # « 3 derniers coups » : sequence finale (transition 9 du jeu).
    LIQUID_TARGETS = (1, 2, 3, 4, "last3")

    def _build_liquid_box(self) -> QGroupBox:
        box = QGroupBox(tr("boss.liquid_phases"))
        box_layout = QVBoxLayout(box)
        self.liquid_status_label = QLabel(tr("liquid.absent"))
        self.liquid_status_label.setStyleSheet("font-weight: bold;")
        box_layout.addWidget(self.liquid_status_label)
        row = QHBoxLayout()
        self.liquid_buttons: dict = {}
        for target in self.LIQUID_TARGETS:
            key = "liquid.last3" if target == "last3" else "liquid.phase"
            button = QPushButton(tr(key, number=target))
            button.setToolTip(tr(key + "_tooltip"))
            button.clicked.connect(lambda _checked=False, t=target: self._on_liquid_phase(t))
            button.setEnabled(False)
            row.addWidget(button)
            self.liquid_buttons[target] = button
        row.addStretch(1)
        box_layout.addLayout(row)
        return box

    def _on_liquid_phase(self, target):
        try:
            done = self.live.liquid_set_phase(target)
        except OSError:
            done = False
        if not done:
            warn_dialog(self, tr("boss.liquid_phases"), tr("liquid.failed"))
        self._refresh_liquid()

    def _refresh_liquid(self):
        try:
            status = self.live.liquid_status()
        except OSError:
            status = None
        if status is None:
            self.liquid_status_label.setText(tr("liquid.absent"))
        else:
            phase = status["phase"]
            name = (tr("liquid.status.phase", number=phase) if isinstance(phase, int)
                    else tr(f"liquid.status.{phase or 'other'}"))
            self.liquid_status_label.setText(tr("liquid.status", phase=name, life=status["life"],
                                                life_max=status["life_max"], stamina=status["stamina"],
                                                stamina_max=status["stamina_max"]))
        # Actifs en phase et pendant l'echange de coups final, pas pendant
        # une transition.
        phase = status["phase"] if status else None
        for target, button in self.liquid_buttons.items():
            button.setEnabled(isinstance(phase, int) or (phase == "final" and target != "last3"))

    def _on_ally_action(self, ally: str):
        try:
            self.live.ally_set_state(ally, self.ally_action_combos[ally].currentData())
        except OSError:
            pass

    def _refresh_ally_states(self):
        for ally, label in self.ally_status_labels.items():
            try:
                status = self.live.ally_status(ally)
            except OSError:
                status = "absent"
            if status.startswith("state:"):
                label.setText(tr("ally.status.state", value=status[6:]))
            else:
                label.setText(tr(f"ally.status.{status}"))
            self.ally_action_buttons[ally].setEnabled(status != "absent")

    def _build_row(self, table: QTableWidget, row: int, name: str):
        name_item = QTableWidgetItem(vital_display_name(name))
        name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
        table.setItem(row, 0, name_item)

        control = QWidget()
        control_layout = QHBoxLayout(control)
        control_layout.setContentsMargins(4, 0, 4, 0)
        control_layout.setSpacing(6)
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, 100)
        slider.valueChanged.connect(lambda value, n=name: self._on_slider_changed(n, value))
        slider.sliderReleased.connect(lambda n=name: self._on_slider_released(n))
        control_layout.addWidget(slider, 1)
        self.sliders[name] = slider
        value_label = QLabel("? %")
        value_label.setMinimumWidth(90)
        control_layout.addWidget(value_label)
        self.value_labels[name] = value_label
        control.setLayout(control_layout)
        table.setCellWidget(row, 1, control)

        lock = QCheckBox()
        lock.toggled.connect(lambda checked, n=name: self._on_lock_toggled(n, checked))
        lock_wrap = QWidget()
        lock_layout = QHBoxLayout(lock_wrap)
        lock_layout.setContentsMargins(0, 0, 0, 0)
        lock_layout.addWidget(lock)
        lock_layout.setAlignment(Qt.AlignCenter)
        table.setCellWidget(row, 2, lock_wrap)
        self.lock_checks[name] = lock

    # Lignes du tableau -> jauge MGS4Live.PLAYER_GAUGES (actives seulement
    # suspendu / sous l'eau). Maximum : 2000 (valeur de depart constatee,
    # et des champs voisins), ou la plus haute valeur vue si plus grande.
    PLAYER_GAUGE_ROWS = {"Grip": "grip", "Oxygene": "oxygen", "Drebin 893": "drebin", "Van": "van",
                         "Vie de Meryl": "meryl", "Endurance de Meryl": "meryl_stamina",
                         "Vie de Johnny": "johnny", "Endurance de Johnny": "johnny_stamina",
                         "Vie de Jonathan": "jonathan", "Endurance de Jonathan": "jonathan_stamina",
                         "Vie d'Ed": "ed", "Endurance d'Ed": "ed_stamina", **BOSS_ROWS}
    PLAYER_GAUGE_MAX = 2000

    def _on_lock_toggled(self, name: str, checked: bool):
        if checked:
            if name in self.PLAYER_GAUGE_ROWS and self._player_gauge_inactive(name):
                # Curseur fige sur la derniere valeur vue (il ne suit la jauge
                # que quand elle est active) : verrouiller a 100 % plutot que
                # sur ce reste, sinon la jauge baisse jusqu'a lui (2026-10-10).
                slider = self.sliders[name]
                slider.blockSignals(True)
                slider.setValue(100)
                slider.blockSignals(False)
            self.locked_percents[name] = self.sliders[name].value()
        else:
            self.locked_percents.pop(name, None)
        if name in self.GAUGE_FREEZE_PATCHES:
            self._apply_gauge_freezes()

    # Jauge verrouillee : le jeu ne l'ecrit plus du tout (patch de code, voir
    # MGS4Live.CODE_PATCHES), le trainer y ecrit la valeur verrouillee - plus
    # de petites variations entre deux reecritures.
    GAUGE_FREEZE_PATCHES = {
        "Sante": "health_freeze", "Stamina": "stamina_freeze",
        "Stress": "stress_freeze", "Batterie Solid Eye": "battery_freeze",
        "Drebin 893": "drebin_freeze", "Van": "drebin_freeze",
        "Sante Metal Gear REX": "rex_freeze",
    }

    def _apply_gauge_freezes(self):
        # Un patch peut servir a plusieurs lignes (Drebin 893 et Van) : pose
        # si au moins une de ses lignes est verrouillee.
        wanted: dict[str, bool] = {}
        for name, patch in self.GAUGE_FREEZE_PATCHES.items():
            if name in self.lock_checks:
                wanted[patch] = wanted.get(patch, False) or self.lock_checks[name].isChecked()
        for patch, enabled in wanted.items():
            try:
                self.live.set_code_patch(patch, enabled)
            except OSError:
                pass

    def _on_slider_released(self, name: str):
        """Vie (mort) ou endurance (K.O.) d'un boss relachee a 0 : le jeu
        l'acheve (MGS4Live.boss_kill)."""
        if name.startswith("boss:") and self.sliders[name].value() == 0:
            try:
                self.live.boss_kill(name)
            except OSError:
                pass

    def _on_slider_changed(self, name: str, value: int):
        if not (self.live.connected and self.live.sane):
            return
        if name.startswith("boss:") and value == 0 and not self.sliders[name].isSliderDown():
            self._on_slider_released(name)  # clic ou clavier, sans glisser
            return
        if name in self.PLAYER_GAUGE_ROWS:
            # Sans effet quand la jauge n'est pas active (pas suspendu, hors de l'eau).
            gauge = self.PLAYER_GAUGE_ROWS[name]
            try:
                current = self.live.read_player_gauge(gauge)
                if current is not None and current >= 0:
                    self.live.write_player_gauge(gauge, round(value / 100 * self._gauge_max[name]))
            except OSError:
                pass
            if name in self.locked_percents:
                self.locked_percents[name] = value
            return
        try:
            self.live.write_vital_percent(name, value)
        except OSError:
            self.value_labels[name].setText("erreur")
            return
        if name in self.locked_percents:
            self.locked_percents[name] = value

    SPEED_STEP_PERCENT = 10

    def speed_percent(self) -> int:
        return round(self._speed_from_slider(self.speed_slider.value()) * 100)

    def set_speed_percent(self, percent: int) -> int:
        """Regle la vitesse (10-300 %) via le curseur ; renvoie la valeur retenue."""
        percent = max(10, min(300, percent))
        speed = percent / 100
        if speed <= 1.0:
            value = (speed - 1.0) / (1.0 - self.SPEED_SLOWDOWN_FLOOR) * 100
        else:
            value = (speed - 1.0) / (self.SPEED_BOOST_CEILING - 1.0) * 100
        self.speed_slider.setValue(round(value))
        return self.speed_percent()

    def _on_speed_changed(self, value: int):
        speed = self._speed_from_slider(value)
        self.speed_value_label.setText(f"{round(speed * 100)} %")
        if not (self.live.connected and self.live.sane):
            return
        self.live.set_game_speed(speed)

    def _on_pause_toggled(self, checked: bool):
        if not (self.live.connected and self.live.sane):
            return
        self.live.set_paused(checked)

    def _on_haven_no_ash_toggled(self, checked: bool):
        try:
            self.live.set_code_patch("haven_no_ash", checked)
        except OSError:
            pass

    def _on_timer_freeze_toggled(self, checked: bool):
        try:
            self.live.set_code_patch("timer_freeze", checked)
        except OSError:
            pass

    def _on_white_room(self):
        try:
            done = self.live.beauty_to_white_room()
        except OSError:
            done = False
        if not done:
            warn_dialog(self, tr("vitals.white_room"), tr("vitals.white_room_none"))

    def _on_return_to_title(self):
        if not self.live.in_game():
            warn_dialog(self, tr("vitals.return_to_title"), tr("vitals.return_to_title_not_in_game"))
            return
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle(tr("vitals.return_to_title"))
        box.setText(tr("vitals.return_to_title_confirm"))
        yes = box.addButton(tr("button.yes"), QMessageBox.AcceptRole)
        box.addButton(tr("button.no"), QMessageBox.RejectRole)
        box.exec()
        if box.clickedButton() is not yes:
            return
        try:
            done = self.live.return_to_title()
        except OSError:
            done = False
        if not done:
            warn_dialog(self, tr("vitals.return_to_title"), tr("vitals.return_to_title_failed"))

    def sync_to_game(self):
        """La DLL reste dans le jeu apres la fermeture du trainer, avec ses
        drapeaux (constate 2026-10-04 : "Pas de rechargement" encore actif
        au lancement suivant, case decochee). A chaque accrochage, on lui
        renvoie l'etat reel des cases."""
        if not (self.live.connected and self.live.sane):
            return
        if self._pending_difficulty is not None:
            try:
                if self.live.write_difficulty(self._pending_difficulty):
                    self._pending_difficulty = None
            except OSError:
                pass
        self._on_speed_changed(self.speed_slider.value())
        self._on_pause_toggled(self.pause_check.isChecked())
        self._on_timer_freeze_toggled(self.timer_freeze_check.isChecked())
        self._on_haven_no_ash_toggled(self.haven_no_ash_check.isChecked())
        self._on_no_reload_toggled(self.no_reload_check.isChecked())
        self._on_infinite_ammo_toggled(self.infinite_ammo_check.isChecked())
        self._on_infinite_silencer_toggled(self.infinite_silencer_check.isChecked())
        self._on_no_alerts_toggled(self.no_alerts_check.isChecked())
        self._on_railgun_charge_toggled(self.railgun_charge_check.isChecked())
        self._on_untouchable_toggled(self.untouchable_check.isChecked())
        self._on_invisible_toggled(self.invisible_check.isChecked())
        self._on_no_back_pain_toggled(self.no_back_pain_check.isChecked())
        self._apply_gauge_freezes()
        self._on_alert_force_changed(self.alert_force_combo.currentIndex())
        self._apply_instant_kill_mode()

    def _apply_instant_kill_mode(self):
        """Appele par la case a cocher maitresse ET par le bouton pilule
        Letal/Non letal (les deux doivent se recalculer ensemble) - un
        seul des deux effets actif a la fois cote DLL, jamais les deux."""
        if not (self.live.connected and self.live.sane):
            return
        active = self.instant_kill_check.isChecked()
        lethal = self.lethal_btn.isChecked()
        # Soldats : patchs de code soldier_* depuis le 2026-10-13 ; l'ancien
        # hook de la DLL (motif "aob Damage") reste toujours eteint.
        self.live.set_one_shot_kill(False)
        self.live.set_non_lethal(False)
        # Ce qui n'a pas d'endurance (Gekko, tanks, vehicules, helicopteres,
        # mini Gekko, objets destructibles) est detruit dans les deux modes.
        self.live.set_machine_kill(active)
        try:
            self.live.set_code_patch("vehicles_one_shot_kill", active)
            self.live.set_code_patch("liquid_final_kill", active)
            # Les patchs Letal / Non letal partagent des sites (Crying Wolf) :
            # retirer d'abord ceux du mode inactif, puis poser ceux du mode actif.
            lethal_patches = ("soldier_one_shot_kill", "gekko_dart_kill", "minigekko_lethal", "boss_one_shot_kill")
            non_lethal_patches = ("soldier_non_lethal_kill", "gekko_non_lethal_sleep", "minigekko_non_lethal",
                                  "boss_non_lethal_kill")
            wanted = lethal_patches if active and lethal else non_lethal_patches if active else ()
            for name in lethal_patches + non_lethal_patches:
                if name not in wanted:
                    self.live.set_code_patch(name, False)
            for name in wanted:
                self.live.set_code_patch(name, True)
            self.live.set_code_patch("destructibles_one_shot_kill", active)
            self.live.set_code_patch("mantis_puppet_one_hit", active)
        except OSError:
            pass

    def _on_infinite_ammo_toggled(self, checked: bool):
        try:
            self.live.set_infinite_ammo(checked)
            self.live.set_code_patch("rex_infinite_missiles", checked)
        except OSError:
            pass

    def _on_no_reload_toggled(self, checked: bool):
        if not (self.live.connected and self.live.sane):
            return
        # Drapeau "chargeur infini" du jeu depuis le 2026-10-12 (reasserte
        # dans _reassert_ammo_locks) ; l'ancien hook de la DLL (motif "No
        # Reload") reste toujours eteint.
        self.live.set_no_reload(False)
        try:
            self.live.set_infinite_magazines(checked)
            self.live.set_code_patch("rex_gun_no_heat", checked)
        except OSError:
            pass

    def _on_zone_action(self, action: str):
        if self.live.connected and self.live.sane:
            self.live.zone_action(action, self.zone_target_combo.currentData())

    def _update_spawn_items(self):
        """Grise les apparitions sans recette, plantees ou propres a une
        autre version du jeu (la version n'est connue qu'apres connexion)."""
        model = self.spawn_type_combo.model()
        for row in range(self.spawn_type_combo.count()):
            item = model.item(row)
            enabled = self.live.spawn_available(self.spawn_type_combo.itemData(row))
            if item.isEnabled() != enabled:
                item.setEnabled(enabled)

    # Variantes connues (paquet ww/stage/slot -> nom), relevees en jeu.
    MODEL_BODY_NAMES = {0x1E38: "vitals.model_body_octocamo", 0x1863: "vitals.model_body_militia",
                        0x235E: "vitals.model_body_rebel", 0x43CF: "vitals.model_body_suit",
                        0x1: "vitals.model_body_civilian",
                        0x3E71: "vitals.model_body_nomad", 0x4A0: "vitals.model_body_burnt",
                        0xF35: "vitals.model_body_shirtless", 0x490E: "vitals.model_body_burnt_vest",
                        0x316F: "vitals.model_body_octocamo2", 0x5A25: "vitals.model_body_suit2",
                        0x53C8: "vitals.model_body_altair", 0x2974: "vitals.model_body_upper",
                        0x5E68: "vitals.model_body_upper", 0x6644: "vitals.model_body_upper"}
    MODEL_FACE_NAMES = {0x2f03: "vitals.model_face_bare_suit", 0x11f0: "vitals.model_face_burnt_bandana_eye", 0x1a4b: "vitals.model_face_burnt_hair", 0x26c6: "vitals.model_face_burnt_bandana", 0x402b: "vitals.model_face_bare_nomad", 0x432d: "vitals.model_face_burnt_nomad", 0xd15: "vitals.model_face_bare3", 0x4ef1: "vitals.model_face_burnt_bare2", 
                        0x320F: "vitals.model_face_altair_hood", 0x1572: "vitals.model_face_rebel",
                        0x6FB: "vitals.model_face_bandana_eye", 0x1CD2: "vitals.model_face_bandana",
                        0x39E7: "vitals.model_face_facecamo_eye", 0x3B7E: "vitals.model_face_young",
                        0x174A: "vitals.model_face_bare", 0x207: "vitals.model_face_burnt_eye",
                        0x48E7: "vitals.model_face_young2", 0x2BD9: "vitals.model_face_young_bandana",
                        0x2341: "vitals.model_face_bandana_eye2", 0x51F2: "vitals.model_face_bandana_eye2"}
    # Visage -> FaceCamo (ID d'objet) qui le donne : 62E970 (1.4.2), d'apres
    # linkvarbuf+0xB27 (voir MGS4Live.FACECAMO_EQUIP_INDEX) ; 16 = Snake
    # jeune avec la tenue civile.
    MODEL_FACECAMO_FACES = {0xA: 0x22, 0xB: 0x23, 0xC: 0x24, 0xD: 0x21, 0x14: 0x28, 0x15: 0x27,
                            0x16: 0x26, 0x17: 0x29, 0x18: 0x2A, 0x19: 0x2B, 0x1C: 0x2C}

    def _update_model_variant_items(self):
        """Remplit les listes de corps / visage une fois connecte."""
        filled = False
        for part, combo in (("body", self.model_body_combo), ("face", self.model_face_combo)):
            if combo.count() > 1:
                continue
            try:
                variants = self.live.model_variants(part)
            except OSError:
                continue
            for variant, pack in variants:
                key = (self.MODEL_BODY_NAMES if part == "body" else self.MODEL_FACE_NAMES).get(pack)
                facecamo = self.MODEL_FACECAMO_FACES.get(variant) if part == "face" and not key else None
                if key:
                    label = tr(key)
                elif facecamo is not None:
                    label = facecamo_name(facecamo)
                else:
                    label = tr("vitals.model_variant", n=variant)
                combo.addItem(f"{label} ({pack:#06x})", variant)
            filled = filled or bool(variants)
        if filled:
            self._update_model_face_items()

    def _update_model_face_items(self):
        """Grise les visages incompatibles avec le corps choisi (Automatique :
        le corps charge) - voir MGS4Live.model_face_compatible."""
        if not (self.live.connected and self.live.sane):
            return
        try:
            natural = self.live.model_natural_face()  # lu une fois
            # corps sans aucun visage compatible avec la tenue portee : grises
            faces = [self.model_face_combo.itemData(row) for row in range(1, self.model_face_combo.count())]
            body_model = self.model_body_combo.model()
            for row in range(1, self.model_body_combo.count()):
                candidate = self.model_body_combo.itemData(row)
                body_model.item(row).setEnabled(
                    any(self.live.model_face_compatible(candidate, f, natural) for f in faces))
            body = self.model_body_combo.currentData()
            if body is None:
                loaded = self.live.model_loaded_variants()
                body = loaded[0] if loaded else None
            model = self.model_face_combo.model()
            for row in range(1, self.model_face_combo.count()):
                face = self.model_face_combo.itemData(row)
                enabled = body is not None and self.live.model_face_compatible(body, face, natural)
                model.item(row).setEnabled(enabled)
            current = self.model_face_combo.currentIndex()
            if current > 0 and not model.item(current).isEnabled():
                self.model_face_combo.setCurrentIndex(0)
        except OSError:
            pass

    # Modeles connus (identifiant -> nom), releves en jeu
    MODEL_SWAP_NAMES = {0x313917: "vitals.model_swap_pmc_me", 0xE28B85: "vitals.model_swap_naomi_lab",
                        0x9D31A0: "vitals.model_swap_meiling_navy", 0x0C1AB6: "vitals.model_swap_akiba_groom",
                        0x1137D7: "vitals.model_swap_chicken", 0xC13923: "vitals.model_swap_little_gray",
                        0x2DA964: "vitals.model_swap_naomi_black", 0x6C29C2: "vitals.model_swap_naomi_scarf",
                        0xD8B3EE: "vitals.model_swap_naomi_hair", 0x5931A8: "vitals.model_swap_liquid",
                        0x313B67: "vitals.model_swap_vamp_shirtless", 0xD38F5A: "vitals.model_swap_vamp_coat",
                        0x1D31B4: "vitals.model_swap_raiden", 0x7731AA: "vitals.model_swap_otacon_white",
                        0x76300A: "vitals.model_swap_raven", 0x263008: "vitals.model_swap_raven_beast",
                        0x0F874D: "vitals.model_swap_raven_lava", 0x6FD0DB: "vitals.model_swap_biker",
                        0xA13175: "vitals.model_swap_big_mama", 0x01389B: "vitals.model_swap_dwarf_dummy",
                        0x575F27: "vitals.model_swap_naomi_hair_lab",
                        0x494A0D: "vitals.model_swap_liquid_hair",
                        0xB979AF: "vitals.model_swap_vamp_shirt",
                        0x313717: "vitals.model_swap_smp_act3",
                        0x315868: "vitals.model_swap_smp_act3",
                        0x315B95: "vitals.model_swap_smp_act3",
                        0x8EE46B: "vitals.model_swap_civilian_act3",
                        0x9EE46B: "vitals.model_swap_civilian_act3",
                        0xAEE46B: "vitals.model_swap_civilian_act3",
                        0xBEE46B: "vitals.model_swap_civilian_act3",
                        0xCEE46B: "vitals.model_swap_civilian_act3",
                        0xDEE46B: "vitals.model_swap_civilian_act3",
                        0xAFD4F3: "vitals.model_swap_rebel_act3",
                        0xAFD820: "vitals.model_swap_rebel_act3",
                        0xE969C7: "vitals.model_swap_rebel_act3",
                        0xBFD4F3: "vitals.model_swap_rebel_smp",
                        0xBFD820: "vitals.model_swap_rebel_smp",
                        0xE969C8: "vitals.model_swap_rebel_smp",
                        0x25DDE5: "vitals.model_swap_big_mama",
                        0xB531B9: "vitals.model_swap_old_snake",
                        0xE46845: "vitals.model_swap_rebel_act1",
                        0x8F84DB: "vitals.model_swap_rebel_act1",
                        0x8F8808: "vitals.model_swap_rebel_act1",
                        0x648648: "vitals.model_swap_rebel_act1_short",
                        0x9F84DB: "vitals.model_swap_rebel_act1_short",
                        0x9F8808: "vitals.model_swap_rebel_act1_short",
                        0xE46847: "vitals.model_swap_rebel_act1_long",
                        0xAF84DB: "vitals.model_swap_rebel_act1_long",
                        0xAF8808: "vitals.model_swap_rebel_act1_long",
                        0x513624: "vitals.model_swap_seagull", 0xF7A914: "vitals.model_swap_sunny_dress",
                        0xFD3205: "vitals.model_swap_raiden_hospital", 0x273008: "vitals.model_swap_mantis_beast",
                        0xE4B650: "vitals.model_swap_mantis_arms_left", 0xE4B656: "vitals.model_swap_mantis_arms_right",
                        0x043175: "vitals.model_swap_heli_pilot", 0x315D95: "vitals.model_swap_pmc_me",
                        0xF3A334: "vitals.model_swap_otacon_hair", 0x213917: "vitals.model_swap_rebel_act1",
                        0xBA1C58: "vitals.model_swap_old_snake", 0x33CBC5: "vitals.model_swap_otacon_low",
                        0x7137F2: "vitals.model_swap_frog", 0xF1379E: "vitals.model_swap_jonathan",
                        0x2A9FA2: "vitals.model_swap_old_snake_head", 0x51A499: "vitals.model_swap_old_snake_leg",
                        0x63F843: "vitals.model_swap_ghost", 0x43F843: "vitals.model_swap_ghost",
                        0xE3F5F9: "vitals.model_swap_ghost", 0x6EB366: "vitals.model_swap_ghost",
                        0x43FAC3: "vitals.model_swap_ghost",
                        0x205BD6: "vitals.model_swap_octopus_tentacles",
                        0x88811D: "vitals.model_swap_big_mama_wound",
                        0xEAD962: "vitals.model_swap_raven_wings", 0xE56F84: "vitals.model_swap_raven_missile",
                        0x213A57: "vitals.model_code_reb", 0xD84BA9: "vitals.model_swap_octopus_wet",
                        0x0AEFAB: "vitals.model_swap_octopus_cable",
                        0x673113: "vitals.model_swap_wolf_beauty", 0x4525E8: "vitals.model_swap_wolf_hair",
                        0xCE9BCD: "vitals.model_swap_red_water",
                        0x613932: "vitals.model_swap_admiral",
                        0xE74EB9: "vitals.model_swap_admiral",
                        0x846B09: "vitals.model_swap_ocelot_act5",
                        0x665346: "vitals.model_swap_ocelot_wound_belly",
                        0xFE1BB1: "vitals.model_swap_ocelot_wound_chest",
                        0x261C34: "vitals.model_swap_ocelot_wound_face_left",
                        0x258979: "vitals.model_swap_ocelot_wound_face_right",
                        0x4AA4CE: "vitals.model_swap_ocelot_hair_part",
                        0x013B33: "vitals.model_swap_soldier_act5",
                        0x4C1AB8: "vitals.model_swap_sunny_wedding",
                        0xEB9E27: "vitals.model_swap_sunny_wedding_hair",
                        0xC1451A: "vitals.model_swap_sunny_wedding_hat",
                        0x54095A: "vitals.model_swap_jonathan_wedding",
                        0xB77AB4: "vitals.model_swap_ed_wedding",
                        0xD34AB6: "vitals.model_swap_meryl_wedding",
                        0x637A6F: "vitals.model_swap_raiden_one_arm", 0xB9DCFD: "vitals.model_swap_raiden_shoulders",
                        0x63C031: "vitals.model_swap_naomi_head", 0x2A9F63: "vitals.model_swap_fx_bigboss_corpse",
                        0x2F2970: "vitals.model_swap_fx_snake_mgs1", 0xE3469F: "vitals.model_swap_otacon_hair_piece",
                        0x227C95: "vitals.model_swap_meiling_hat", 0xEC02C6: "vitals.model_swap_akiba_tails",
                        0x80758D: "vitals.model_swap_zero_oxygen",
                        0x862651: "vitals.model_swap_snake_hair",
                        0xF5ABDB: "vitals.model_swap_snake_suit_tails",
                        0x123B37: "vitals.model_swap_old_snake_face_burnt",
                        0x78DCCA: "vitals.model_swap_old_snake_face",
                        0x434ADE: "vitals.model_swap_act4_intro_face",
                        0x837F6C: "vitals.model_swap_act4_intro_face",
                        0x991CDC: "vitals.model_swap_act4_intro_face",
                        0xCAEB87: "vitals.model_swap_act4_intro_face",
                        0xF9569B: "vitals.model_swap_act4_intro_face",
                        0xF982D9: "vitals.model_swap_act4_intro_face",
                        0x0BEE33: "vitals.model_swap_act4_intro_body",
                        0x0BF86B: "vitals.model_swap_act4_intro_body",
                        0x86CE35: "vitals.model_swap_act4_intro_body"}
    # Groupes de la liste (2026-11-17) : Humains, Animaux, Pieces et
    # accessoires. Pieces = couches ou pieces d'un autre modele (cheveux,
    # foulard, torse) et petits modeles avec l'os de la tete (tetes, cheveux) ;
    # animaux = ANIMALS du catalogue (sans tete, peu d'os communs avec Snake :
    # poule, pigeon, corbeau) et ceux reconnus (le singe de Drebin a 126 os) ;
    # humains = le reste. Un modele nomme comme personnage reste humain
    # (rebelle 0xAFD4F3, couche d'un autre rebelle).
    MODEL_SWAP_ANIMALS = {0x1137D7, 0xC13923}
    # fantomes : silhouettes lumineuses (tout le squelette, une matiere, une
    # texture), plus des couches depuis le 2026-11-17
    MODEL_SWAP_PARTS = {0xD8B3EE, 0x575F27, 0x6C29C2, 0xF7A914, 0x2A9FA2, 0x51A499,
                        0x63F843, 0x43F843, 0xE3F5F9, 0x6EB366, 0x43FAC3, 0x205BD6,
                        0x88811D, 0xEAD962, 0xE56F84,
                        0x073440, 0x773388, 0xE4B650, 0xE4B656, 0xD84BA9, 0x0AEFAB,
                        0x4525E8, 0xCE9BCD, 0xB9DCFD, 0x63C031, 0x2A9F63, 0x2F2970, 0xE3469F, 0x227C95, 0xEC02C6, 0x80758D, 0x862651, 0xF5ABDB, 0x123B37, 0x78DCCA, 0x434ADE, 0x837F6C, 0x991CDC, 0xCAEB87, 0xF9569B, 0xF982D9,
                        0x665346, 0xFE1BB1, 0x261C34, 0x258979, 0x4AA4CE, 0xEB9E27, 0xC1451A}
    MODEL_SWAP_EMPTY = {0x83EEAF, 0xF8521D, 0x186F53, 0x18B5F8, 0x1C6614}  # rien a l'ecran (2026-11-18)
    MODEL_ANIMAL_CODES = ("hen", "pgn", "rvn", "mky")
    MODEL_SWAP_HUMAN_BONES = 60

    def _model_group(self, model: int, catalog) -> str:
        """"human", "animal" ou "part"."""
        from mgs4trainer.core.model_catalog import ANIMALS, GHOSTS, LIGHT, NAMES, WITH_HEAD
        original = NAMES.get(model, "")
        # pieces reconnues d'abord (robe de Sunny 0xF7A914 : sans tete, peu
        # d'os communs avec Snake, prise pour un animal)
        if model in self.MODEL_SWAP_PARTS or model in GHOSTS:
            return "part"
        if (model in self.MODEL_SWAP_ANIMALS or model in ANIMALS
                or original.split("_")[0] in self.MODEL_ANIMAL_CODES):
            return "animal"
        if model in self.MODEL_SWAP_NAMES:
            return "human"
        if model in self._model_attached(catalog) or model in LIGHT:
            return "part"
        # petit modele avec la tete : tete ou cheveux ; sans tete et hors des
        # animaux du catalogue : humain simplifie (civils de s02a90l, 32 os)
        entry = catalog.get(model)
        if entry is not None and entry[1] < self.MODEL_SWAP_HUMAN_BONES and model in WITH_HEAD:
            return "part"
        return "human"

    @staticmethod
    def _model_attached(catalog) -> set:
        """Modeles qui servent de piece ou de couche a un autre."""
        return {x for entry in catalog.values() for x in entry[3] + entry[4]}

    def _on_model_swap_find(self):
        if not (self.live.connected and self.live.sane):
            return
        self._show_model_memory()
        try:
            candidates = self.live.model_swap_candidates()
            catalog = self.live.model_swap_catalog()
        except OSError:
            return
        # modeles vides (rien a l'ecran, valide en jeu) : hors de la liste
        candidates = [m for m in candidates if m not in self.MODEL_SWAP_EMPTY]
        catalog = {m: e for m, e in catalog.items() if m not in self.MODEL_SWAP_EMPTY}
        models = set(catalog) | set(candidates)
        self._model_groups = {m: self._model_group(m, catalog) for m in models}
        names = self._model_names(models)
        current = self._model_selected()
        # zone courante d'abord, puis le catalogue par zone d'origine
        others = sorted((m for m in catalog if m not in candidates), key=lambda m: (catalog[m][0], m))
        self.model_list.blockSignals(True)
        self.model_list.clear()
        for model, here in [(m, True) for m in candidates] + [(m, False) for m in others]:
            name = names.get(model) or tr("vitals.model_swap_model" if here else "vitals.model_swap_other")
            zone = tr("vitals.model_here") if here else catalog[model][0]
            item = QListWidgetItem(f"{name} ({model:#08x}) — {zone}")
            item.setData(Qt.UserRole, model)
            self.model_list.addItem(item)
            if model == current:
                self.model_list.setCurrentItem(item)
        self.model_list.blockSignals(False)
        self._filter_model_list()
        self._on_model_selected()

    def _filter_model_list(self) -> None:
        """Recherche (nom, numero, zone) et filtre de groupe."""
        text = self.model_search.text().strip().lower()
        group = self.model_filter.currentData()
        for row in range(self.model_list.count()):
            item = self.model_list.item(row)
            model = item.data(Qt.UserRole)
            hidden = (group is not None and self._model_groups.get(model, "human") != group) \
                or (text and text not in item.text().lower())
            item.setHidden(bool(hidden))

    def _model_selected(self) -> int | None:
        item = self.model_list.currentItem()
        return item.data(Qt.UserRole) if item is not None else None

    def _on_model_list_menu(self, pos) -> None:
        item = self.model_list.itemAt(pos)
        if item is None:
            return
        menu = QMenu(self)
        add = menu.addAction(tr("vitals.model_piece_add_this"))
        if menu.exec(self.model_list.mapToGlobal(pos)) == add:
            self._add_model_piece(item.data(Qt.UserRole))

    # Pieces du corps choisi (2026-11-18) : pieces liees, couches du
    # catalogue, pieces ajoutees a la main ; cochees = posees. Pour le corps
    # deja applique, les cases reprennent ce qui est en jeu.
    PIECE_LINKED, PIECE_LAYER, PIECE_EXTRA = "linked", "layer", "extra"

    def _on_model_selected(self) -> None:
        source = self._model_selected()
        applied, a_pieces, a_layers, a_hide = self._model_applied
        rows = []
        if source is not None:
            linked = self.live.model_linked_pieces(source)
            layers = self.live.model_auto_layers(source)
            extras = [m for m in self._model_extras.get(source, []) if m not in layers]
            same = source == applied
            rows += [(m, self.PIECE_LINKED, (m in a_pieces) if same else True) for m in linked]
            rows += [(m, self.PIECE_LAYER, (m in a_layers) if same else True) for m in layers]
            # pieces ajoutees a la main : decochees tant qu'on ne les coche pas
            rows += [(m, self.PIECE_EXTRA, (m in a_layers) if same else (m in self._model_extra_checked))
                     for m in extras]
        # tetes a part (visages de Old Snake du costume) : une seule cochee
        # par defaut, la preferee sinon la premiere (2026-11-19)
        from mgs4trainer.core.model_catalog import HEADS
        if source is not None and source != applied:
            heads = [m for m, _kind, _checked in rows if m in HEADS]
            keep = self.MODEL_DEFAULT_HEAD.get(source) if self.MODEL_DEFAULT_HEAD.get(source) in heads else (
                heads[0] if heads else None)
            rows = [(m, kind, checked if m not in HEADS else m == keep) for m, kind, checked in rows]
        self.model_pieces_list.blockSignals(True)
        self.model_pieces_list.clear()
        for model, kind, checked in rows:
            item = QListWidgetItem(f"{self._model_piece_label(model, source)} — {tr('vitals.model_piece_kind_' + kind)}")
            item.setData(Qt.UserRole, (model, kind))
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked if checked else Qt.Unchecked)
            self.model_pieces_list.addItem(item)
        if not rows:
            item = QListWidgetItem(tr("vitals.model_pieces_none"))
            item.setFlags(Qt.NoItemFlags)
            self.model_pieces_list.addItem(item)
        self.model_pieces_list.blockSignals(False)
        self._show_model_cost(source)
        self._update_model_pending()

    def _on_model_piece_toggled(self) -> None:
        for row in range(self.model_pieces_list.count()):
            item = self.model_pieces_list.item(row)
            data = item.data(Qt.UserRole)
            if data and data[1] == self.PIECE_EXTRA:
                if item.checkState() == Qt.Checked:
                    self._model_extra_checked.add(data[0])
                else:
                    self._model_extra_checked.discard(data[0])
        self._update_model_pending()
        if self._model_selected() == self._model_applied[0]:
            self._model_auto_timer.start()

    def _model_auto_apply(self) -> None:
        """Pieces du modele en jeu changees : appliquees (apres l'application
        en cours, s'il y en a une)."""
        if self.live._equip_lock.locked() or not self.model_swap_apply_btn.isEnabled():
            self._model_auto_timer.start()
            return
        pending = self._model_pending()
        if pending[0] is not None and pending[0] == self._model_applied[0] and pending != self._model_applied:
            self._on_model_swap_apply()

    # tete par defaut quand le modele en a plusieurs (costume de Snake : le
    # visage de Old Snake plutot que sa version brulee)
    MODEL_DEFAULT_HEAD = {0xF40F6C: 0x78DCCA}

    def _model_pending(self):
        """(corps, pieces liees, couches dans l'ordre, tete masquee) des cases."""
        pieces, layers = [], []
        for row in range(self.model_pieces_list.count()):
            item = self.model_pieces_list.item(row)
            data = item.data(Qt.UserRole)
            if not data or item.checkState() != Qt.Checked:
                continue
            model, kind = data
            (pieces if kind == self.PIECE_LINKED else layers).append(model)
        # tete de Snake toujours masquee (comme l'ancienne case « Masquer sa
        # tete » toujours cochee), sauf pour un modele dont la tete est un
        # visage de Snake (camouflage lave de Raven : MODEL_SWAP_FACES)
        source = self._model_selected()
        hide = source is not None and source not in self.live.MODEL_SWAP_FACES
        return source, tuple(pieces), tuple(layers), hide

    def _update_model_pending(self) -> None:
        """Appliquer en gras quand les cases different de ce qui est en jeu."""
        pending = self._model_pending()
        changed = pending[0] is not None and pending != self._model_applied
        self.model_swap_apply_btn.setStyleSheet("font-weight: bold;" if changed else "")
        self.model_swap_apply_btn.setText(tr("vitals.model_apply_pending") if changed else tr("vitals.model_apply"))
        applied = self._model_applied[0]
        self.model_applied_label.setText(tr("vitals.model_applied").format(
            name=self._model_label(applied) if applied is not None else tr("vitals.model_applied_none")))

    def _show_model_cost(self, source) -> None:
        if source is None or not (self.live.connected and self.live.sane):
            self.model_cost_label.setText("")
            return
        try:
            cost = self.live.model_swap_textures(source)
        except OSError:
            cost = None
        if cost is None:
            self.model_cost_label.setText("")
            return
        needed, free = cost
        self.model_cost_label.setText(tr("vitals.model_cost").format(needed=needed, free=free))
        self.model_cost_label.setStyleSheet("color: #d04040;" if needed > free else "")

    def _add_model_piece(self, piece) -> None:
        source = self._model_selected()
        if source is None or piece is None or piece == source:
            return
        extras = self._model_extras.setdefault(source, [])
        if piece not in extras and piece not in self.live.model_auto_layers(source):
            extras.append(piece)
        self._on_model_selected()

    def _on_model_piece_add(self) -> None:
        if self._model_selected() is None:
            QMessageBox.information(self, tr("vitals.model_swap"), tr("vitals.model_layer_need_body"))
            return
        piece = self._pick_model_piece()
        if piece is not None:
            self._add_model_piece(piece)

    def _on_model_piece_drop(self) -> None:
        """Enleve de la liste une piece ajoutee a la main (les autres se decochent)."""
        item = self.model_pieces_list.currentItem()
        source = self._model_selected()
        data = item.data(Qt.UserRole) if item is not None else None
        if not data or data[1] != self.PIECE_EXTRA or source is None:
            return
        self._model_extras[source] = [m for m in self._model_extras.get(source, []) if m != data[0]]
        self._on_model_selected()

    def _pick_model_piece(self):
        """Fenetre de choix d'une piece : recherche sur toute la liste, pieces d'abord."""
        dialog = QDialog(self)
        dialog.setWindowTitle(tr("vitals.model_piece_add"))
        layout = QVBoxLayout(dialog)
        search = QLineEdit()
        search.setPlaceholderText(tr("vitals.model_search"))
        search.setClearButtonEnabled(True)
        listing = QListWidget()
        rows = [(self._model_groups.get(self.model_list.item(r).data(Qt.UserRole)) != "part", r)
                for r in range(self.model_list.count())]
        for _not_part, r in sorted(rows):
            source_item = self.model_list.item(r)
            item = QListWidgetItem(source_item.text())
            item.setData(Qt.UserRole, source_item.data(Qt.UserRole))
            listing.addItem(item)

        def refilter(text):
            text = text.strip().lower()
            for r in range(listing.count()):
                listing.item(r).setHidden(bool(text) and text not in listing.item(r).text().lower())
        search.textChanged.connect(refilter)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        listing.itemDoubleClicked.connect(lambda _item: dialog.accept())
        layout.addWidget(search)
        layout.addWidget(listing)
        layout.addWidget(buttons)
        dialog.resize(560, 480)
        if dialog.exec() != QDialog.Accepted or listing.currentItem() is None:
            return None
        return listing.currentItem().data(Qt.UserRole)

    def _model_room_ok(self, model: int) -> bool:
        """Assez de places de textures pour ce modele (sinon message)."""
        try:
            cost = self.live.model_swap_textures(model)
        except OSError:
            return False
        if cost is not None and cost[0] > cost[1]:
            QMessageBox.warning(self, tr("vitals.model_swap"),
                                tr("vitals.model_swap_no_room").format(needed=cost[0], free=cost[1]))
            return False
        return True

    def _model_label(self, model: int) -> str:
        name = getattr(self, "_model_name_cache", {}).get(model) or self._model_base_name(model)
        return f"{name} ({model:#08x})" if name else f"{model:#08x}"

    def _model_base_name(self, model: int, _depth: int = 0) -> str | None:
        """Nom d'origine d'abord (plus sur que les noms releves en jeu)."""
        from mgs4trainer.core.model_catalog import GHOSTS, KIN
        key = self.MODEL_SWAP_NAMES.get(model) or ("vitals.model_swap_ghost" if model in GHOSTS else None)
        name = self._model_original_label(model) or (tr(key) if key else None)
        if name or _depth > 1:
            return name
        # sans nom : celui du modele du catalogue qui a le plus de ses textures
        for other in KIN.get(model, ()):
            name = self._model_base_name(other, _depth=2)
            if name:
                return name
        return None if _depth else self._model_guessed_name(model)

    def _model_piece_label(self, piece: int, owner: int) -> str:
        """Piece sans vrai nom : nommee d'apres le modele choisi, pas d'apres
        le premier modele du catalogue qui la porte (une piece de Meryl
        s'appelait « Piece de FROG ? », 2026-11-19)."""
        if self._model_base_name(piece, _depth=1) is None:
            owner_name = self._model_base_name(owner)
            if owner_name:
                return f"{tr('vitals.model_guess_piece').format(name=owner_name)} ({piece:#08x})"
        return self._model_label(piece)

    def _model_guessed_name(self, model: int) -> str | None:
        """Nom deduit, avec un point d'interrogation (2026-11-18) : piece ou
        couche ajoutee d'office a un modele nomme -> « Piece de X » ; petite
        tete (moins de 60 os, os de la tete) qui partage des textures avec X
        -> « Tete de X » ; autre modele qui en partage au moins 30 % -> X."""
        from mgs4trainer.core.model_catalog import ALSO, MODELS, WITH_HEAD
        for owner, entry in MODELS.items():
            if model in entry[3] + entry[4]:
                name = self._model_base_name(owner, _depth=1)
                if name:
                    return tr("vitals.model_guess_piece").format(name=name)
        entry = MODELS.get(model)
        for other, share in ALSO.get(model, ()):
            name = self._model_base_name(other, _depth=1)
            if not name:
                continue
            if entry is not None and entry[1] < self.MODEL_SWAP_HUMAN_BONES and model in WITH_HEAD:
                return tr("vitals.model_guess_head").format(name=name)
            if share >= 30:
                return tr("vitals.model_guess_same").format(name=name)
            return None
        return None

    # Noms de la liste (2026-11-17) : noms d'origine decodes (niveau de
    # detail compris : _low, _mid) ; deux modeles encore au meme nom
    # (fantomes, civils de l'acte 3) sont numerotes dans l'ordre des
    # identifiants. La taille de la geometrie ne classe pas les versions
    # (civil sac_def_a, le plus fin, est plus leger que sac_def_a_low).
    @staticmethod
    def _model_name_with(name: str, extra: str) -> str:
        return f"{name[:-1]}, {extra})" if name.endswith(")") else f"{name} ({extra})"

    def _model_names(self, models) -> dict:
        names = {m: self._model_base_name(m) for m in models}
        same = {}
        for model, name in names.items():
            if name:
                same.setdefault(name, []).append(model)
        for name, group in same.items():
            if len(group) > 1:
                for n, model in enumerate(sorted(group), 1):
                    names[model] = self._model_name_with(name, tr("vitals.model_number").format(n=n))
        self._model_name_cache = names
        return names

    # Nom d'origine du modele (catalogue, NAMES : sna_def, otc_def_dmo...)
    # rendu lisible : code du personnage traduit, puis tenue / variante.
    MODEL_NAME_PARTS = {"dmo": "vitals.model_part_cutscene", "coat": "vitals.model_part_coat",
                        "low": "vitals.model_part_low", "armr": "vitals.model_part_arm_right", "arml": "vitals.model_part_arm_left",
                        "psy": "vitals.model_part_psycho_doll", "sor": "vitals.model_part_sorrow_doll",
                        "bst": "vitals.model_part_beast", "bty": "vitals.model_part_beauty",
                        "face": "vitals.model_part_face", "suit": "vitals.model_part_suit",
                        "mid": "vitals.model_part_mid"}

    @staticmethod
    def _model_original_name(model: int) -> str | None:
        from mgs4trainer.core.model_catalog import NAMES
        return NAMES.get(model)

    def _model_original_label(self, model: int) -> str | None:
        original = self._model_original_name(model)
        if not original:
            return None
        code, *parts = original.split("_")
        name = tr(f"vitals.model_code_{code}")
        extras = []
        for part in parts:
            if part in self.MODEL_NAME_PARTS:
                extras.append(tr(self.MODEL_NAME_PARTS[part]))
            elif len(part) == 1:
                extras.append(tr("vitals.model_part_variant").format(letter=part.upper()))
        for extra in extras:
            name = self._model_name_with(name, extra)
        return name

    def _apply_model(self, source, layers, pieces=None, hide=None) -> None:
        hide = bool(hide)
        if source is not None:
            # le modele rend au jeu le corps et le visage imposes
            self._appearance_wanted = (None, None)
            for combo in (self.model_body_combo, self.model_face_combo):
                combo.blockSignals(True)
                combo.setCurrentIndex(0)
                combo.blockSignals(False)
        if self.live.set_body_model(source, hide, layers, pieces):
            self._model_waiting = ((source, tuple(pieces or ()), tuple(layers), hide), 0)
            self.model_swap_apply_btn.setEnabled(False)
            QTimer.singleShot(300, self._check_model_applied)

    MODEL_WAIT_TICKS = 300  # x 0,3 s : 90 s au plus (balayage de la memoire en cinematique)

    def _check_model_applied(self) -> None:
        """Le changement tourne dans un fil : resultat lu a sa fin (avant le
        2026-11-17, un echec ne disait rien)."""
        state, ticks = self._model_waiting
        if self.live._equip_lock.locked() and ticks < self.MODEL_WAIT_TICKS:
            self._model_waiting = (state, ticks + 1)
            QTimer.singleShot(300, self._check_model_applied)
            return
        self.model_swap_apply_btn.setEnabled(True)
        error = self.live.equip_error
        if error is None:
            self._model_applied = state
            self._on_model_selected()
            QTimer.singleShot(4000, self._show_model_memory)
            return
        import os
        log = os.path.join(os.environ.get("TEMP", "."), "mgs4trainer_equip.log")
        key = "vitals.model_swap_failed_textures" if error == "textures" else "vitals.model_swap_failed"
        QMessageBox.warning(self, tr("vitals.model_swap"), tr(key).format(reason=error, log=log))

    def _show_model_memory(self) -> None:
        """Memoire des textures ajoutees ; au-dela du budget, en rouge."""
        if not (self.live.connected and self.live.sane):
            return
        try:
            added = self.live.model_added_textures()
        except OSError:
            return
        over = added > self.live.MODEL_TEXTURE_BUDGET
        self.model_memory_label.setText(tr("vitals.model_memory").format(mb=added // 2 ** 20))
        self.model_memory_label.setStyleSheet("color: #d04040; font-weight: bold;" if over else "")
        self.model_memory_label.setToolTip(tr("vitals.model_memory_over") if over else tr("vitals.model_free_memory_tooltip"))

    def _on_model_free_memory(self) -> None:
        if not (self.live.connected and self.live.sane):
            return
        if not self.live.reload_checkpoint():
            QMessageBox.warning(self, tr("vitals.model_free_memory"), tr("vitals.model_free_memory_failed"))
            return
        QTimer.singleShot(15000, self._show_model_memory)

    def _on_model_swap_apply(self):
        if not (self.live.connected and self.live.sane):
            return
        source, pieces, layers, hide = self._model_pending()
        if source is None:
            return
        if not all(self._model_room_ok(m) for m in (source,) + layers):
            return
        self._apply_model(source, list(layers), list(pieces), hide)

    # Actions de route proposees : celles des routes du jeu (releve du
    # 2026-12-06), sans 25 (retour en reserve : le PNJ disparait).
    ALLY_ACTIONS = tuple(a for a in range(0, 120) if a not in (25, 29, 30, 74, 75, 95, 103, 110, 111, 113))

    def _on_ally_wait(self, on: bool) -> None:
        """« Attendez ici » : signe Hold, puis Go a la reprise (allie le plus proche)."""
        self.live.ally_wait = on
        if self.live.connected and self.live.sane:
            try:
                if not on:
                    # reprise : actions et visee (« Visez ici ») effacees pour tous
                    self.live.set_ally_action(None, None)
                self.live.ally_signal(on)
            except OSError:
                pass

    def _refresh_ally_choices(self) -> None:
        combo = self.ally_pick_combo
        current = combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        combo.addItem(tr("vitals.ally_pick_all"), None)
        try:
            choices = self.live.ally_choices() if self.live.connected and self.live.sane else []
        except OSError:
            choices = []
        seen = {}
        for actor, kind in choices:
            seen[kind] = seen.get(kind, 0) + 1
            key = f"vitals.spawn_type_{kind}"
            name = tr(key) if tr(key) != key else kind
            combo.addItem(f"{name} {seen[kind]}", actor)
        index = combo.findData(current)
        combo.setCurrentIndex(index if index >= 0 else 0)
        combo.blockSignals(False)

    def _on_ally_action_send(self) -> None:
        if not (self.live.connected and self.live.sane):
            return
        action = self.ally_action_combo.currentData()
        if not self.live.set_ally_action(self.ally_pick_combo.currentData(), action):
            QMessageBox.warning(self, tr("vitals.ally_action_send"), tr("vitals.ally_action_refused").format(action=action))

    # ------------------------------------------------------------ onglet Escouade
    SQUAD_STATES = ("follow", "wait", "action", "aim", "combat")

    def _build_squad_page(self):
        """Onglet Escouade (2026-12-06) : nom, composition (rebelles d'Amerique
        du Sud, apparence au choix), membres, chef, ordres de groupe."""
        content = QWidget()
        page_layout = QVBoxLayout(content)

        name_group = QGroupBox(tr("squad.group"))
        name_row = QHBoxLayout(name_group)
        name_row.addWidget(QLabel(tr("vitals.ally_squad")))
        name_row.addWidget(self.ally_squad_edit)
        name_row.addSpacing(20)
        name_row.addWidget(QLabel(tr("squad.base")))
        name_row.addStretch(1)
        page_layout.addWidget(name_group)

        compo_group = QGroupBox(tr("squad.composition"))
        compo_layout = QGridLayout(compo_group)
        saved = squad_models()
        self._squad_models = (saved + [None] * self.SQUAD_SLOTS)[:self.SQUAD_SLOTS]
        self._squad_slot_labels = []
        for slot in range(self.SQUAD_SLOTS):
            label = QLabel()
            take = QPushButton(tr("squad.take_model"))
            take.setToolTip(tr("squad.take_model_tooltip"))
            take.clicked.connect(lambda _c=False, i=slot: self._squad_take_model(i))
            clear = QPushButton(tr("squad.no_model"))
            clear.clicked.connect(lambda _c=False, i=slot: self._squad_set_model(i, None))
            compo_layout.addWidget(QLabel(tr("squad.slot").format(n=slot + 1)), slot, 0)
            compo_layout.addWidget(label, slot, 1)
            compo_layout.addWidget(take, slot, 2)
            compo_layout.addWidget(clear, slot, 3)
            self._squad_slot_labels.append(label)
        compo_layout.setColumnStretch(1, 1)
        self.squad_form_btn = QPushButton(tr("squad.form"))
        self.squad_form_btn.setToolTip(tr("squad.form_tooltip"))
        self.squad_form_btn.clicked.connect(self._on_squad_form)
        self.squad_status = QLabel("")
        compo_layout.addWidget(self.squad_form_btn, self.SQUAD_SLOTS, 0, 1, 2)
        compo_layout.addWidget(self.squad_status, self.SQUAD_SLOTS, 2, 1, 2)
        page_layout.addWidget(compo_group)
        self._squad_refresh_slots()

        members_group = QGroupBox(tr("squad.members"))
        members_layout = QVBoxLayout(members_group)
        self.squad_table = QTableWidget(0, 6)
        self.squad_table.setHorizontalHeaderLabels([tr("squad.col_leader"), tr("squad.col_member"), tr("squad.col_life"),
                                                    tr("squad.col_distance"), tr("squad.col_state"), ""])
        self.squad_table.verticalHeader().setVisible(False)
        self.squad_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.squad_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self._squad_leader_group = QButtonGroup(self)
        self._squad_rows = []
        members_layout.addWidget(self.squad_table)
        page_layout.addWidget(members_group, 1)

        orders_group = QGroupBox(tr("squad.orders"))
        orders_layout = QVBoxLayout(orders_group)
        orders_row = QHBoxLayout()
        for widget in (self.ally_recall_btn, self.ally_wait_btn, self.ally_aim_btn):
            orders_row.addWidget(widget)
        orders_row.addWidget(QLabel(tr("squad.keys")))
        orders_row.addStretch(1)
        orders_layout.addLayout(orders_row)
        action_row = QHBoxLayout()
        action_row.addWidget(QLabel(tr("vitals.ally_pick")))
        action_row.addWidget(self.ally_pick_combo)
        action_row.addWidget(QLabel(tr("vitals.ally_action")))
        action_row.addWidget(self.ally_action_combo)
        action_row.addWidget(self.ally_action_btn)
        action_row.addStretch(1)
        orders_layout.addLayout(action_row)
        page_layout.addWidget(orders_group)

        self.zone_buttons += [self.squad_form_btn]
        self.squad_page = QScrollArea()
        self.squad_page.setWidgetResizable(True)
        self.squad_page.setFrameShape(QFrame.NoFrame)
        self.squad_page.setWidget(content)
        self._squad_timer = QTimer(self)
        self._squad_timer.setInterval(1000)
        self._squad_timer.timeout.connect(self._refresh_squad)
        self._squad_timer.start()

    SQUAD_SLOTS = 4

    def _squad_refresh_slots(self) -> None:
        for slot, label in enumerate(self._squad_slot_labels):
            model = self._squad_models[slot]
            label.setText(self._model_label(model) if model is not None else tr("squad.plain_rebel"))

    def _squad_set_model(self, slot: int, model) -> None:
        self._squad_models[slot] = model
        set_squad_models(self._squad_models)
        self._squad_refresh_slots()

    def _squad_take_model(self, slot: int) -> None:
        model = self._model_selected()
        if model is None:
            QMessageBox.information(self, tr("squad.take_model"), tr("squad.take_model_none"))
            return
        self._squad_set_model(slot, model)

    def _on_squad_form(self) -> None:
        if not (self.live.connected and self.live.sane):
            return
        try:
            count = self.live.squad_form(self._squad_models)
        except OSError:
            count = 0
        self.squad_status.setText(tr("squad.forming").format(n=count) if count else tr("squad.full_or_busy"))

    def _refresh_squad(self) -> None:
        if not self.squad_page.isVisible() or not (self.live.connected and self.live.sane):
            return
        try:
            members = self.live.squad_members()
        except OSError:
            return
        if self.live.squad_forming():
            self.squad_status.setText(tr("squad.forming_now"))
        actors = [m["actor"] for m in members]
        if actors != [row["actor"] for row in self._squad_rows]:
            self.squad_table.setRowCount(0)
            for button in self._squad_leader_group.buttons():
                self._squad_leader_group.removeButton(button)
            self._squad_rows = []
            for row, member in enumerate(members):
                self.squad_table.insertRow(row)
                radio = QRadioButton()
                radio.setEnabled(member["signals"])
                radio.setToolTip(tr("squad.leader_tooltip") if member["signals"] else tr("squad.leader_unknown"))
                radio.clicked.connect(lambda _c=False, a=member["actor"]: setattr(self.live, "squad_leader", a))
                self._squad_leader_group.addButton(radio)
                self.squad_table.setCellWidget(row, 0, radio)
                heal = QPushButton(tr("squad.heal"))
                heal.clicked.connect(lambda _c=False, a=member["actor"]: self._squad_heal(a))
                self.squad_table.setCellWidget(row, 5, heal)
                for col in (1, 2, 3, 4):
                    self.squad_table.setItem(row, col, QTableWidgetItem(""))
                self._squad_rows.append({"actor": member["actor"], "radio": radio})
        for row, member in enumerate(members):
            kind_key = f"vitals.spawn_type_{member['kind']}"
            kind = tr(kind_key) if tr(kind_key) != kind_key else member["kind"]
            name = self._model_label(member["look"]) if member["look"] is not None else kind
            self.squad_table.item(row, 1).setText(name)
            self.squad_table.item(row, 2).setText(f"{member['life']} / {member['life_max']}")
            self.squad_table.item(row, 3).setText(f"{member['distance'] / 1000:.1f} m")
            self.squad_table.item(row, 4).setText(tr(f"squad.state_{member['state']}"))
            radio = self._squad_rows[row]["radio"]
            if radio.isChecked() != member["leader"]:
                radio.setChecked(member["leader"])

    def _squad_heal(self, actor: int) -> None:
        try:
            self.live.squad_heal(actor)
        except OSError:
            pass

    def _on_ally_squad_name(self, text: str) -> None:
        """Lettres sans accent, chiffres, espace et ponctuation simple (police de
        l'oeil solide)."""
        clean = "".join(c for c in text if 32 <= ord(c) < 127)[:16]
        if clean != text:
            position = self.ally_squad_edit.cursorPosition()
            self.ally_squad_edit.setText(clean)
            self.ally_squad_edit.setCursorPosition(min(position, len(clean)))
        self.live.ally_squad_name = clean
        set_ally_squad_name(clean)

    def aim_allies(self) -> None:
        """Bouton et touche 5 du pave numerique : allies vers le point vise."""
        if not (self.live.connected and self.live.sane):
            return
        try:
            self.live.ally_aim_here()
        except OSError:
            pass

    def recall_allies(self) -> None:
        """Bouton et touche / du pave numerique : allies pres de Snake."""
        if not (self.live.connected and self.live.sane):
            return
        try:
            self.live.ally_recall()
        except OSError:
            pass

    def _on_model_npc_apply(self):
        """Modele selectionne donne au PNJ le plus proche de Snake (ESSAI
        2026-11-23 ; perdu au prochain chargement)."""
        if not (self.live.connected and self.live.sane):
            return
        source, pieces, layers, _hide = self._model_pending()
        if source is None:
            return
        if not all(self._model_room_ok(m) for m in (source,) + layers):
            return
        if self.live.set_npc_model(source, list(layers), list(pieces)):
            self.model_npc_btn.setEnabled(False)
            self._npc_model_ticks = 0
            QTimer.singleShot(300, self._check_npc_model)

    def _check_npc_model(self) -> None:
        if self.live._equip_lock.locked() and self._npc_model_ticks < self.MODEL_WAIT_TICKS:
            self._npc_model_ticks += 1
            QTimer.singleShot(300, self._check_npc_model)
            return
        self.model_npc_btn.setEnabled(True)
        error = self.live.equip_error
        if error is None:
            QTimer.singleShot(4000, self._show_model_memory)
            return
        import os
        log = os.path.join(os.environ.get("TEMP", "."), "mgs4trainer_equip.log")
        key = "vitals.model_swap_failed_textures" if error == "textures" else "vitals.model_swap_failed"
        QMessageBox.warning(self, tr("vitals.model_npc_apply"), tr(key).format(reason=error, log=log))

    def _on_model_swap_reset(self):
        """Snake neutre : combinaison OctoCamo, sans FaceCamo, tenue et
        visage automatiques, son vrai corps et son vrai visage."""
        if not (self.live.connected and self.live.sane):
            return
        if self.live.reset_snake_appearance():
            self._appearance_wanted = (None, None)
            for combo in (self.model_body_combo, self.model_face_combo):
                combo.blockSignals(True)
                combo.setCurrentIndex(0)  # Automatique
                combo.blockSignals(False)
            self._model_waiting = ((None, (), (), False), 0)
            self.model_swap_apply_btn.setEnabled(False)
            QTimer.singleShot(300, self._check_model_applied)

    def _on_model_apply(self):
        if not (self.live.connected and self.live.sane):
            return
        body, face = self.model_body_combo.currentData(), self.model_face_combo.currentData()
        self._appearance_wanted = (body, face)
        if self._model_applied[0] is None:
            self.live.set_model_variants(body, face)
            return
        # un modele est applique : il est retire au profit de l'apparence
        if self.live.apply_appearance(body, face):
            self._model_waiting = ((None, (), (), False), 0)
            self.model_swap_apply_btn.setEnabled(False)
            QTimer.singleShot(300, self._check_model_applied)

    def _reassert_appearance(self) -> None:
        """Corps / visage imposes perdus (changement de zone) : reimposes,
        hors cinematique, sans modele applique, sans equipement en cours."""
        body, face = self._appearance_wanted
        if (body is None and face is None) or self._model_applied[0] is not None:
            return
        if not (self.live.connected and self.live.sane) or self.live._equip_lock.locked():
            return
        try:
            if not self.live._octocamo_controller():
                return
            lost = (body is not None and self.live._model_forced_variant("body") != body) or (
                face is not None and face not in self.live.MODEL_FACECAMO_INDEX
                and self.live._model_forced_variant("face") != face)
        except OSError:
            return
        if lost:
            self.live.set_model_variants(body, face)

    def _on_spawn_soldier(self):
        if not (self.live.connected and self.live.sane):
            return
        # jamais en pause ni en cinematique (promis sur Nexus, 2026-11-12)
        if self.pause_check.isChecked() or self.photo_check.isChecked():
            reason = "pause"
        elif self.live.spawn_busy():
            reason = "busy"
        else:
            try:
                reason = self.live.spawn_blocked(self.spawn_type_combo.currentData())
            except OSError:
                reason = None
        if reason is not None:
            warn_dialog(self, tr("vitals.spawn_soldier"), tr(f"vitals.spawn_blocked_{reason}"))
            return
        self.live.spawn_enemy(self.spawn_type_combo.currentData())

    def _on_no_alerts_toggled(self, checked: bool):
        if not (self.live.connected and self.live.sane):
            return
        # Patch de code "no_alerts" depuis le 2026-10-12 ; l'ancien court-
        # circuit de la DLL (motif "aob No Alerts") reste toujours eteint.
        self.live.set_no_alerts(False)
        try:
            self.live.set_code_patch("no_alerts", checked)
        except OSError:
            pass

    def _player_gauge_inactive(self, name: str) -> bool:
        if not (self.live.connected and self.live.sane):
            return True
        try:
            value = self.live.read_player_gauge(self.PLAYER_GAUGE_ROWS[name])
        except OSError:
            return True
        return value is None or value < 0

    # Jauge d'allie verrouillee : le jeu ne l'ecrit plus (MGS4Live.
    # set_ally_write_locks, une garde par instruction d'ecriture). L'ancienne
    # invulnerabilite "coup entier" (les deux cases) n'est plus utilisee ; ses
    # listes sont videes si elle est encore posee dans le jeu.
    ALLY_LOCK_ROWS = {"meryl": ("Vie de Meryl", "Endurance de Meryl"),
                      "johnny": ("Vie de Johnny", "Endurance de Johnny"),
                      "jonathan": ("Vie de Jonathan", "Endurance de Jonathan"),
                      "ed": ("Vie d'Ed", "Endurance d'Ed")}

    def _reassert_player_gauges(self):
        self._refresh_ally_states()
        self._refresh_liquid()
        self._refresh_boss_titles()
        self.live.set_allies_invulnerable(set())
        self.live.set_ally_write_locks(
            {ally for ally, (life, _stamina) in self.ALLY_LOCK_ROWS.items() if life in self.locked_percents},
            {ally for ally, (_life, stamina) in self.ALLY_LOCK_ROWS.items() if stamina in self.locked_percents})
        for name, gauge in self.PLAYER_GAUGE_ROWS.items():
            label = self.value_labels[name]
            slider = self.sliders[name]
            value = self.live.read_player_gauge(gauge)
            if value is None:
                label.setText("?")
                continue
            if value < 0:
                label.setText(tr("boss.absent") if gauge.startswith("boss:") else tr(f"vitals.{gauge}_inactive"))
                continue
            real_max = self.live.player_gauge_max(gauge)
            maxi = self._gauge_max[name] = real_max or max(self._gauge_max[name], value)
            if getattr(self.live, "boss_finishing", None) == gauge:
                value = 0  # vie remise un instant a 5 % pour que le coup compte
            if name in self.locked_percents:
                target = round(self.locked_percents[name] / 100 * maxi)
                if value < target:
                    self.live.write_player_gauge(gauge, target)
                    value = target
            percent = value / maxi * 100
            label.setText(f"{value} / {maxi} ({percent:.1f}%)")
            if not slider.isSliderDown():
                slider.blockSignals(True)
                slider.setValue(round(percent))
                slider.blockSignals(False)

    def _on_infinite_silencer_toggled(self, checked: bool):
        try:
            self.live.set_code_patch("infinite_silencer", checked)
        except OSError:
            pass

    def _on_untouchable_toggled(self, checked: bool):
        try:
            self.live.set_code_patch("untouchable", checked)
        except OSError:
            pass

    def _on_invisible_toggled(self, checked: bool):
        try:
            self.live.set_code_patch("invisible", checked)
        except OSError:
            pass

    def _on_no_back_pain_toggled(self, checked: bool):
        try:
            self.live.set_code_patch("no_back_pain", checked)
        except OSError:
            pass

    def _on_snake_event(self):
        try:
            self.live.trigger_snake_event(self.snake_event_combo.currentData())
        except OSError:
            pass

    def _on_railgun_charge_toggled(self, checked: bool):
        if not (self.live.connected and self.live.sane):
            return
        self.live.set_railgun_force_charge(checked)
        try:
            self.live.set_code_patch("rex_laser_full_charge", checked)
        except OSError:
            pass

    # Profils (2026-10-09) : toute la configuration de l'onglet sauf la
    # pause - vitesse, difficulte, alerte, cases, Letal/Non letal, cible et
    # attitude des rebelles du groupe "Toute la zone" (2026-10-13), et pour
    # chaque jauge son verrou et le niveau verrouille.
    PROFILE_CHECKS = (
        "no_alerts", "infinite_ammo", "no_reload", "infinite_silencer", "instant_kill",
        "railgun_charge", "untouchable", "invisible", "no_back_pain", "rebels",
        "timer_freeze", "haven_no_ash",
    )

    def profile_settings(self) -> dict:
        settings = {
            "speed": self.speed_slider.value(),
            "difficulty": self.difficulty_combo.currentData(),
            "alert_force": self.alert_force_combo.currentIndex(),
            "lethal": self.lethal_btn.isChecked(),
            "rebels_hostile": self.rebels_hostile_btn.isChecked(),
            "zone_target": self.zone_target_combo.currentData(),
            "gauges": {name: {"locked": self.lock_checks[name].isChecked(),
                              "percent": round(self.locked_percents.get(name, self.sliders[name].value()))}
                       for name in self.sliders},
        }
        for key in self.PROFILE_CHECKS:
            settings[key] = getattr(self, f"{key}_check").isChecked()
        return settings

    def apply_profile(self, settings: dict):
        """Remplit l'onglet avec le profil puis le renvoie au jeu (tout de
        suite si accroche, sinon a l'accrochage via sync_to_game). Une cle
        absente vaut desactive."""
        widgets = [self.speed_slider, self.alert_force_combo, self.lethal_btn, self.non_lethal_btn]
        widgets += [getattr(self, f"{key}_check") for key in self.PROFILE_CHECKS]
        for widget in widgets:
            widget.blockSignals(True)
        self.speed_slider.setValue(int(settings.get("speed", 0)))
        self.speed_value_label.setText(f"{round(self._speed_from_slider(self.speed_slider.value()) * 100)} %")
        self.alert_force_combo.setCurrentIndex(max(0, min(int(settings.get("alert_force", 0)),
                                                          self.alert_force_combo.count() - 1)))
        (self.lethal_btn if settings.get("lethal", True) else self.non_lethal_btn).setChecked(True)
        (self.rebels_hostile_btn if settings.get("rebels_hostile") else self.rebels_neutral_btn).setChecked(True)
        target = self.zone_target_combo.findData(settings.get("zone_target", "enemies"))
        self.zone_target_combo.setCurrentIndex(max(0, target))
        for key in self.PROFILE_CHECKS:
            getattr(self, f"{key}_check").setChecked(bool(settings.get(key, False)))
        for widget in widgets:
            widget.blockSignals(False)

        gauges = settings.get("gauges", {})
        for name, slider in self.sliders.items():
            gauge = gauges.get(name, {})
            lock = self.lock_checks[name]
            if gauge.get("locked"):
                percent = max(0, min(int(gauge.get("percent", 100)), 100))
                if name in self.PLAYER_GAUGE_ROWS and percent == 0:
                    # Profil enregistre jauge inactive (curseur a 0) : un verrou
                    # a 0 % ne remonterait jamais la jauge (2026-10-10).
                    percent = 100
                slider.blockSignals(True)
                slider.setValue(percent)
                slider.blockSignals(False)
                lock.setChecked(True)
                self.locked_percents[name] = percent  # reecrit au prochain rafraichissement
            else:
                lock.setChecked(False)

        difficulty = settings.get("difficulty")
        self._pending_difficulty = difficulty if difficulty in mgs4save.DIFFICULTY_NAMES else None
        if self._pending_difficulty is not None:
            self.difficulty_combo.setCurrentIndex(self.difficulty_combo.findData(self._pending_difficulty))
        self.sync_to_game()

    def _on_difficulty_changed(self, index: int):
        try:
            self.live.write_difficulty(self.difficulty_combo.itemData(index))
        except OSError:
            pass

    def _on_alert_force_changed(self, index: int):
        """Liste : Automatique, puis les etats dans l'ordre de
        ALERT_STATE_NAMES (index - 1). Le jeu est place dans l'etape voulue
        de son propre deroule et maintenu par _reassert_ammo_locks (voir
        MGS4Live.hold_alert_state) ; en Automatique, plus aucune ecriture."""
        if not (self.live.connected and self.live.sane):
            return
        # Ancien forcage par court-circuit de la fonction de calcul (B5F120,
        # motif "Alert -- Ignore") : toujours desactive depuis le 2026-10-12.
        self.live.set_alert_mode_override(None)
        if index:
            try:
                self.live.hold_alert_state(index - 1)
            except OSError:
                pass

    def _reassert_ammo_locks(self):
        """Cycle dedie (AMMO_LOCK_REFRESH_MS, independant du
        rafraichissement general de l'UI) : certaines armes tirent assez
        vite pour vider plusieurs coups entre deux cycles a REFRESH_MS
        (750ms) avant correction, visible/genant (demande utilisateur
        2026-09-26)."""
        if not (self.live.connected and self.live.sane):
            return
        if self.infinite_ammo_check.isChecked():
            # Le jeu peut reconstruire la table des armes (chargement de
            # zone) : on reverifie le drapeau (une lecture, ecriture rare).
            try:
                self.live.set_infinite_ammo(True)
            except OSError:
                pass
        try:
            self._reassert_player_gauges()
        except OSError:
            pass
        if self.alert_force_combo.currentIndex():
            try:
                self.live.hold_alert_state(self.alert_force_combo.currentIndex() - 1)
            except OSError:
                pass
        if self.no_reload_check.isChecked():
            # Meme raison que les munitions infinies : table reconstruite
            # au chargement d'une zone.
            try:
                self.live.set_infinite_magazines(True)
            except OSError:
                pass

    def set_advanced(self, advanced: bool):
        pass  # pas de mode simple/avance distinct ici

    def refresh(self):
        if not (self.live.connected and self.live.sane):
            for label in self.value_labels.values():
                label.setText("?")
            self.alert_label.setText("?")
            self.speed_slider.setEnabled(False)
            self.pause_check.setEnabled(False)
            self.timer_freeze_check.setEnabled(False)
            self.haven_no_ash_check.setEnabled(False)
            self.title_btn.setEnabled(False)
            self.photo_check.setEnabled(False)
            self.infinite_ammo_check.setEnabled(False)
            self.no_reload_check.setEnabled(False)
            self.infinite_silencer_check.setEnabled(False)
            self.no_alerts_check.setEnabled(False)
            self.railgun_charge_check.setEnabled(False)
            self.untouchable_check.setEnabled(False)
            self.invisible_check.setEnabled(False)
            self.no_back_pain_check.setEnabled(False)
            self.snake_event_button.setEnabled(False)
            self.alert_force_combo.setEnabled(False)
            self.difficulty_combo.setEnabled(False)
            self.instant_kill_check.setEnabled(False)
            self.lethal_btn.setEnabled(False)
            self.non_lethal_btn.setEnabled(False)
            for button in self.zone_buttons:
                button.setEnabled(False)
            return
        self.difficulty_combo.setEnabled(True)
        if not self.difficulty_combo.view().isVisible():
            try:
                index = self.difficulty_combo.findData(self.live.read_difficulty())
            except OSError:
                index = -1
            self.difficulty_combo.setCurrentIndex(index)
        self.speed_slider.setEnabled(True)
        self.pause_check.setEnabled(True)
        self.timer_freeze_check.setEnabled(True)
        self.haven_no_ash_check.setEnabled(True)
        self.title_btn.setEnabled(True)
        self.photo_check.setEnabled(True)
        self.infinite_ammo_check.setEnabled(True)
        self.no_reload_check.setEnabled(True)
        self.infinite_silencer_check.setEnabled(True)
        self.no_alerts_check.setEnabled(True)
        self.railgun_charge_check.setEnabled(True)
        self.untouchable_check.setEnabled(True)
        self.invisible_check.setEnabled(True)
        self.no_back_pain_check.setEnabled(True)
        self.snake_event_button.setEnabled(True)
        self.alert_force_combo.setEnabled(True)
        self.instant_kill_check.setEnabled(True)
        self.lethal_btn.setEnabled(True)
        self.non_lethal_btn.setEnabled(True)
        for button in self.zone_buttons:
            button.setEnabled(True)
        self._update_spawn_items()
        self._update_model_variant_items()
        # tenue, FaceCamo ou variantes chargees changes : grises recalcules
        try:
            worn = (self.live.proc.read_bytes(self.live.linkvarbuf + self.live.OUTFIT_EQUIP_OFFSET, 2),
                    self.live.model_loaded_variants())
        except OSError:
            worn = None
        if worn != getattr(self, "_model_worn", None):
            self._model_worn = worn
            self._update_model_face_items()
        if self.rebels_check.isChecked():
            try:
                self.live.maintain_rebel_attitude("hostile" if self.rebels_hostile_btn.isChecked() else "neutral")
            except OSError:
                pass

        for name in VITALS:
            # Jauge verrouillee : le patch de gel (GAUGE_FREEZE_PATCHES)
            # empeche deja le jeu d'ecrire ; on n'ecrit que si la valeur s'est
            # ecartee (2026-10-18 : plus de reecriture a chaque rafraichissement).
            if name in self.locked_percents:
                try:
                    target = round(self.live.read_vital_max(name) * self.locked_percents[name] / 100)
                    if self.live.read_vital(name) != target:
                        self.live.write_vital(name, target)
                except OSError:
                    pass
            label = self.value_labels[name]
            slider = self.sliders[name]
            try:
                raw = self.live.read_vital(name)
                maxi = self.live.read_vital_max(name)
                percent = (raw / maxi * 100) if maxi else 0.0
            except OSError:
                label.setText("?")
                continue
            label.setText(f"{raw} / {maxi} ({percent:.1f}%)")
            if not slider.isSliderDown():
                slider.blockSignals(True)
                slider.setValue(round(percent))
                slider.blockSignals(False)

        try:
            alert = self.live.read_alert_state()
            self.alert_label.setText(alert_state_name(alert) if alert in ALERT_STATE_NAMES else tr("alert.unknown", value=alert))
        except OSError:
            self.alert_label.setText("?")

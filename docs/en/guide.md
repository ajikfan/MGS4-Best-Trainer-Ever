# Tabs and profiles guide

[← Back to the README](../../README.en.md) · *[Version française](../guide.md)*

What each tab and each setting does, and how to use profiles F1 to F11.

### Top bar (always visible)

- **Status**: connected to the game or not (the trainer attaches itself
  to `mgs4.exe` as soon as a save is loaded), with the detected game
  version (1.4.1 or 1.4.2).
- **Advanced mode (raw values)**: shows the "Raw Value" and "Set (raw)"
  columns in the tables, and the internal items hidden by default (some
  crash the game: only use it if you know what you are doing). The status
  bar also shows the current stage (area code and progress).
- **Refresh Now** / **(Re)connect**: reads everything again right away /
  re-attaches to the game (after restarting the game, for example).
- **Update**: looks for a new trainer version on GitHub (the button turns
  green when there is one). Only the changed files are downloaded,
  checked, then installed when the trainer restarts (**Restart now** or
  **Later**). A checkbox turns off the check at startup.
- **Help**: summary, compatible version and version history.
- **Profile**: the last applied profile, and **Save as Fx** to store the
  current setup under a key (see "Profiles F1 to F11" below).
- **Language**: French or English (the trainer restarts).

### Stats

The game's statistics, as stored in the save, sorted by theme:
**Combat** (enemies killed, headshots...), **Infiltration** (alerts,
enemies put to sleep...), **Movement**, **Items**, **Flashbacks**,
**Time** (in hours, minutes, seconds). Each value can be edited
directly.

At the top of the tab, the **Drebin Points**: current balance and total
sales, each with a field and an OK button.

### Game State

The live settings tab, in several groups:

- **Game Speed**: slider from 10 % to 300 % (100 % in the middle),
  **Pause** checkbox (in game, the game's own pause: the world is frozen
  but the game stays displayed; in the menus, full freeze), **Freeze
  Countdown** checkbox (the game's countdown no longer goes down: the 5
  minutes of the Metal Gear REX escape in act 4, the time limit of the
  Beauty fights), **Difficulty** list (Liquid to The Boss; changes the
  difficulty stored at the next save).
  On the keyboard, even with the game in front: **Pause** key for the
  pause, numpad **+** / **−** for ±10 % and **0** to go back to 100 %
  (a "Speed: x %" banner over the game).
- **Game Tools**: **Photo Mode** checkbox (or numpad *: free camera, see
  the **Photo Mode Controls…** button and what's new in V2.6.0 and V2.7.0),
  **Main Menu** button (back to the main
  menu at any time during a game, after confirmation: unsaved progress is
  lost). While the trainer is open, the cutscene pause menu gets a
  **Return to the title screen** line and the pause menu a **Load**
  entry (above Save).
- **Alert**:
  - **Real state**: the current alert state (Normal, Alert, Evasion,
    Caution);
  - **Force**: imposes the alert state of your choice, or "Automatic" to
    let the game decide. The game stays in the chosen phase until you go
    back to Automatic, then resumes its countdown where it is (Alert →
    Evasion → Caution → Normal). From Normal, Alert, Evasion and Caution
    make a real soldier of the area raise the alert (music,
    reinforcements, search); Normal ends the current alert. Without
    soldiers in the area, the game handles no alert: forcing has no
    effect;
  - **No Alerts**: the general alert never goes off, whatever the cause
    (sight, noise, body found, Dwarf Gekko lasers...). Enemies still react
    individually: a soldier who sees you shows his "!", aims and may shoot
    at you, but with no general alert, reinforcements or alert music.
- **Weapons & Combat**:
  - **Infinite Ammo**: the game's own infinite ammo on every weapon
    (infinity symbol on the HUD);
  - **No Reload**: the magazine no longer empties (and the Metal Gear
    REX machine gun no longer overheats);
  - **Unlimited Suppressors**: the mounted suppressor no longer wears
    out;
  - **One Shot, One Kill**, with the **Lethal / Non-lethal** choice,
    whatever the weapon: in Lethal, any enemy hit goes down in one shot;
    in Non-lethal, soldiers and Gekko are put to sleep at the first hit,
    and bosses are knocked out (stamina drained, health untouched).
    Other machines (tanks, helicopters, vehicles, Metal Gear RAY,
    destructible objects) are destroyed in both modes, Dwarf Gekko
    destroyed in Lethal and paralyzed in Non-lethal. Allies (Meryl, Rat
    Patrol) are spared. Bosses: see [the bosses page](boss.md);
  - **Rail Gun / Solar Gun Always Charged**: fully charged shot as soon
    as you pull the trigger (and Metal Gear REX's laser at level 5);
  - **No FROG Ashes**: a killed FROG stays on the ground and disappears
    later like a regular soldier, instead of turning to ashes.
- **Snake**:
  - **Untouchable**: no impact affects Snake (no damage, no knockback, no
    knockout); when piloting Metal Gear REX, REX ignores hits too (no
    damage, no reaction), and the Metal Gear Mk. II takes no hits at all;
  - **Invisible**: soldiers, Gekko and Dwarf Gekko no longer see him, even
    standing right in front of them, and an unsuppressed shot no longer
    puts them on alert (hold-ups still work). The Metal Gear Mk. II is
    no longer seen either. Combine with "No Alerts" so
    that nothing triggers the general alert;
  - **No Back Pain**: Snake no longer holds his back, neither after a high
    fall (normal landing, the fall damage remains) nor after crouching
    for a long time.

### Gauges

All the gauges, always visible, sorted by group (the page scrolls if the
window is small):

- **Snake**: Health, Stamina, **Grip** (hanging from a ledge), **Oxygen**
  (underwater), Stress, Solid Eye battery (shared with the Metal Gear
  Mk. II: when locked, the Mk. II no longer drains it either);
- **Vehicles**: **Drebin 893** (the act 2 vehicle), **Van** (the one to
  protect in act 3), Metal Gear REX health;
- **Rat Patrol Team 01**: one box per member (**Meryl**, **Johnny**,
  **Jonathan**, **Ed**; acts 1 and 5 for Meryl and Johnny, act 1 for
  Jonathan and Ed), with their live state (active, hit, asleep, knocked
  out, dead), a **Wake up / Put to sleep / Knock out / Kill** list and
  the **Apply** button, then their health and stamina.

For each one: a percentage slider to set it, and a **Lock** checkbox
that keeps it at that level (Health locked at 100 % = infinite health,
Grip at 100 % = infinite grip...). A locked gauge no longer moves at all:
the game no longer writes to it. Missing gauges show "not hanging", "not
underwater" or "not present"; locking them then locks them at 100 %,
ready for when they are used.

Rat Patrol: a locked gauge is no longer written by the game, for that
member only (health and stamina separately; the soldiers around take
their damage normally). Their health at 0 kills them (Meryl's death in
act 5 fails the mission), their stamina at 0 knocks them out at once.
Wake up gets them up right away; Put to sleep makes them fall slowly
("Z"s); Knock out makes them fall suddenly (stars); a teammate may come
and wake them up.

### Bosses

One box per boss, in game order: **Laughing Octopus**, **Raging Raven**,
**Crying Wolf** and **Screaming Mantis** (**Beast** and **Beauty**
columns, with the **White room** button on the Beauty side), **Vamp**,
**Metal Gear RAY** and **Liquid Ocelot** (with the **Final fight
phases**). Each form has its health and stamina, slider and **Lock**
checkbox as in the Gauges tab; the box of the current boss reads "in
progress", the others show "not present".

The on-screen bars follow the slider at once. The lock brings the gauge
back up at each refresh: a short dip remains visible after a hit. Releasing
the health slider at 0 finishes the boss, the stamina slider knocks it
out: the trainer makes it take a shot from Snake (lethal or not), and
the game plays the rest normally (Beauties included, whatever their
phase). For Laughing Octopus's beast, Screaming Mantis's
beast, Vamp and Liquid Ocelot, health and stamina never go below 1 (their
phases and scripts depend on health). Locked health prevents the phase
changes tied to health. Confirmed on Raging Raven and Laughing Octopus;
the other bosses are recognized by their class name in the game.

### Events

What acts on the area and the story:

- **Whole area**: acts in one click on the whole area, through the game's
  own functions, whatever the current state (a sleeping enemy can be
  killed).
  - **Target**: **Enemies**, **Rebels**, **All NPCs** (civilians, bosses
    and the Rat Patrol are never targeted) or **Rat Patrol** (Kill, Knock
    out and Sleep only);
  - **Kill**: soldiers, Gekko, Dwarf Gekko, vehicles, tanks,
    helicopters and Sliders (machines count as enemies, vehicles
    according to their side);
  - **Knock out**: soldiers fall unconscious, Gekko fall to the ground,
    Dwarf Gekko are paralyzed for a few seconds, the Gekko of the Metal
    Gear REX escape (act 4) crouch for a few seconds;
  - **Sleep**: soldiers and Gekko (neither Dwarf Gekko nor the Gekko of
    the REX escape sleep);
  - **Laugh**, **Cry**, **Rage**, **Scream**: the Beauties' emotions, on
    awake soldiers, for about thirty seconds;
  - **Rebels: Neutral / Hostile**: when checked, imposes the rebels'
    attitude towards Snake (an alert already under way runs its course).
- **NPC spawning**:
  - **Spawn (experimental)**: makes the character picked in the list
    appear next to Snake, even in an area with no soldiers (PMC soldier
    from the three regions, Middle East or South American rebel, Gekko,
    Meryl, and on 1.4.2 only Laughing Octopus, FROG, Chickens and Dwarf
    Gekko;
    greyed-out characters are not available yet, or not for the detected
    game version). Spawning no longer alerts the enemies. It is refused
    while paused (game menu, Pause key, photo mode) and during
    cutscenes. The Gekko appears in every area and
    shoots at Snake and at the rebels; PMCs and Gekko also appear in
    Screaming Mantis's arena. Limits: patrol not always followed; Gekko
    laser shown as a checkerboard outside Gekko areas, rebel rockets with
    no effect on it, a Gekko that falls through the floor of the
    Beauties' white room and of Laughing Octopus's arena. Save before
    trying.
  - Added characters have **all their animations**: each game area empties
    the ones it does not need (a rebel added in s02a20l could not put his
    hands on his head), the trainer loads the complete version. The first
    spawn in an area takes a few seconds; another one asked meanwhile is
    refused with a message.
  - **No route (on guard)**: when checked, the added character takes no
    patrol and stands guard where it appears, ready to receive a route
    (for example with MGS4 Route Editor). A free route of the area is used
    as a guard post; if none is left, it gets a patrol as usual.
  - **Laughing Octopus** (Beast form) appears outside her arena: she
    shoots at Snake in a loop and vanishes once defeated.
  - **Dwarf Gekko** (1.4.2): only in an area where the game already has
    some (Shadow Moses, Act 5); elsewhere spawning is refused with a
    message. It takes the dwarf Gekko route nearest to Snake.
  - **Ally (experimental)**: when checked at spawn time, the character
    joins your squad and follows you (see the **Squad** tab). A **PMC** or
    a **FROG** spawns as a rebel with their look; the **Dwarf Gekko**
    follows you without fighting; the combat **Gekko** joins your side
    without following. With this box, **No route** is ignored.
- **Triggers**: pick an action in the list and click **Trigger** to make
  Snake play it. At the top: **High fall**, **Crouching back pain**
  (only crouching and still) and **Vomit** (standing or crouching
  version depending on the posture), then 214 of the game's animations
  (hits, CQC, falls, wake-ups, ladders, hanging, electrocuted,
  "something stinks"...), each with its number. Actions start in any
  posture, with no damage or sound; Snake then goes back to his posture
  (crouching, prone, face down, on his back). Animations meant for
  another posture (ladder, hanging...) can look strange.
### Squad

Your allies, gathered in a squad of your own (experimental, save first):

- **Squad**: its **name**, shown by the Solid Eye instead of "No Name"
  (16 characters, no accents). The base type is the South American rebel.
- **Composition (4 members at most)**: for each member, **Model chosen in
  Appearance** takes the model selected in the Appearance tab list (Search
  button first); **No model** keeps the rebel's look. The composition is
  remembered. **Form the squad** spawns next to you, one by one, the
  missing members.
- **Members**: life, distance, state (following, waiting, action, aiming,
  combat), the **leader** to check (gives the signals; only South American
  rebels can lead for now) and **Heal**.
- **Orders**:
  - **Come to me** (numpad **/**): places your allies around Snake, to
    free those that are stuck;
  - **Wait here** (numpad **.**): the leader signals **Hold** (crouching if
    you are), then they all hold their position; turned off, he signals
    **Forward** and they all follow you again;
  - **Aim here** (numpad **5**): your allies stop and point their weapon at
    what you aim at (the NPC under your crosshair, which they track;
    otherwise a point ahead of you; horizontally only); they lower their
    weapon when the target dies;
  - **Allied NPC / Action / Send**: an ally (or all) stops and plays the
    chosen action; **None (follows you)** makes it follow you again.
    Identified actions are named (leader signals, postures: sitting
    wounded, kneeling, prone, hands on head…); those that make the ally
    disappear or freeze the game are removed.
- **Behavior**:
  - an ally is on your side: it does not shoot you, **Whole area** spares
    it, it has 30,000 life points;
  - it goes where you went, walks, runs, crouches or lies down like you,
    takes ladders, and stops at its spot behind you; beyond 30 m, it is
    placed back next to you;
  - **an enemy that sees one of your allies raises the alarm**, as if it
    saw you;
  - during an alert, your allies fight the PMCs (their AI acts on its
    own), then follow you again.
- Limits: an ally only crosses obstacles meant for NPCs (not a crate Snake
  can climb); the squad disappears when you change areas; the Middle East
  rebel's signals are not known yet.

### Appearance

- **Snake's outfit and face**: pick a body and face variant then click
  **Apply**; Snake keeps it whatever the worn outfit (15 bodies and 31
  faces named, game package in brackets). Combinations the game cannot
  assemble are greyed out. **Automatic (worn outfit)** hands control back
  to the game.
- **Another character's model (experimental)**:
  - The list fills itself when the tab opens (**Refresh list** after an
    area change): the area's models, then those of the whole game,
    followed by their area of origin and loaded on demand with their
    textures. The search field filters by name, number or area; the menu,
    by group (Humans, Animals, Parts).
  - Picking a model shows its **parts** on the right: linked pieces (coat,
    lab coat flaps, ponytail, cables…), placed where the game attaches
    them, layers (hair, scarf…) put on top, and added parts. Checked by
    default; an unchecked part stays in the list.
  - **Add a part…** (or right-click a model in the list) puts any model on
    the chosen model; it arrives unchecked. **Remove from list** removes
    an added part.
  - The model keeps its own head; Snake's is always hidden. When a model
    has several separate heads (Snake's costume), only one is checked.
  - For the model in game, checking or unchecking a part applies **right
    away**. For another model, set the boxes then
    click **Apply changes** (or double-click the model). **In game**
    reminds the worn model.
  - **Restore Snake**: OctoCamo suit, no FaceCamo, automatic outfit and
    face, with his real body and face (during a cutscene: only body and
    face).
  - A model and an imposed appearance (body and face above) exclude each
    other: applying one removes the other. Applying a model also removes
    the worn FaceCamo. The imposed body is applied
    again on its own after an area change.
  - The number of textures to load shows under the parts. Textures of
    applied models add up until the next load: **Free memory** reloads the
    last checkpoint (pause menu closed) and the model comes back on its
    own.
  - The model holds through loads, cutscenes and outfit changes, and can
    be changed during a cutscene (changing it several times in the same
    cutscene can crash the game). Small models (children, Little Gray) are brought to
    Snake's size, big ones (Psycho Mantis) scaled down.
  - Beast forms: Octopus's tentacles, Raven's wings and missiles, Mantis's
    arms and dolls are frozen in a pose from the fight.
  - Limits: an area full of textures refuses a model (a message says so);
    a separate head can show holes at the mouth and eyes up close; held
    items stay placed for Snake's hands.
  - ⚠️ **Experimental**: some combinations (model, outfit, FaceCamo, area
    changes) can give inconsistent results or **crash the game**. Save
    before trying.
- **On the nearest NPC (experimental)**: gives the chosen model to the
  character closest to Snake (within 3 m) instead of Snake: a rebel
  dressed as Meryl, a soldier as a FROG, as Naomi, as Raiden… It keeps its
  skeleton, animations, voice and behavior, and wears the model at any
  distance (its simplified far-away models are replaced too). Humans pass,
  FROGs and civilians included; animals and single parts are refused with
  a message. Limits: it gets its own look back at the next load or area
  change; it is always the **closest character** that is targeted, so get
  right next to the one you want.

### Weapons

All the game's weapons, sorted by category (handguns, assault rifles,
sniper rifles, explosives, accessories...). For each weapon:

- **State**: Not owned / Locked / Usable;
- **Ammo**: the reserve, editable;
- **Equip**: puts the weapon in hand immediately, without a menu. Only
  active for owned weapons;
- **Customize** (weapons with accessory slots): one choice per slot
  (suppressor, light, laser, sight, underbarrel), applied right away,
  even on the weapon in hand. Accessories you don't own are greyed out.

In the **Accessories** section, the **Ammo / Quantity** column gives the
number of suppressors and the grenade launchers' ammo (Masterkey, XM320,
GP-30), editable.

A name filter finds a weapon quickly.

### Items

Items (rations, medicine, Solid Eye, iPod, special items...), with their
state (Locked / Obtained) and, for consumables, the quantity. The Solid
Eye battery is shown on its row.

### OctoCamo

- **Equipped**: the OctoCamo pattern worn right now.
- **FaceCamo**: the faces, with their state and an **Equip** button.
- **Vest**: the vests, with an **Equip** button.
- **Octocamo**: the 21 patterns of the camouflage menu, with an
  **Equip** button (special patterns included). The patterns given from
  the start can be hidden from the game's menu.
- **Saved patterns**: the 10 slots of patterns captured on a surface and
  then saved, with their name when known (Concrete, Tile, Hand...), an
  **Equip** button, and a way to forget a pattern.

Equipping a pattern also works in the middle of a cutscene.

### Outfits

Outfits and disguises (Middle East, South America, Eastern Europe,
Snake's suit, Altaïr...), with their state and an **Equip** button. An
act's disguises work in the other acts.

### Figures, Songs, Unclassified

Figures and iPod songs to unlock or remove, and the items not identified
yet (research tab).

### Teleportation

- **Current location**: the current act and area (official names from
  the game).
- Snake's **Current position**, and **Save Here...** to keep it under a
  name.
- **X / Y / Z**: manual input, **Refresh From Game**, and **Teleport
  Here**.
- **List of points** in the current area (name, area, coordinates):
  double-click or **Teleport to Selected Point**, **Delete Selected
  Point**, **Link to current area** (for a point without an area).
- When piloting **Metal Gear REX**, teleporting moves REX itself (placed
  a little above the point, it falls back to the ground).
- **Show points from all areas**.
- **Export** / **Import** points as a JSON file.

Default points are provided on first launch.

## Profiles F1 to F11

A profile is a snapshot of the "Game State" tab stored under a keyboard
key, from F1 to F11.

**Creating a profile**

1. Set the "Game State" tab the way you want (checked boxes, Lethal or
   Non-lethal, locked gauges and their level, speed, difficulty, forced
   alert…) and mount the accessories you want on your weapons.
2. Click **Save as Fx** in the top bar.
3. Pick the key (F1 to F11), give a name ("godmode", "vanilla"…), then
   **Save**. A key already in use can be replaced (the trainer asks for
   confirmation) or freed with **Delete**.

What is saved: the speed, the difficulty, the forced alert, all the
checkboxes (No Alerts, Infinite Ammo, No Reload, Unlimited Suppressors,
One Shot One Kill, Rail Gun / Solar Gun Always Charged, Untouchable,
Invisible, No Back Pain), the Lethal / Non-lethal choice, each gauge's
lock and level, and the accessories mounted on each weapon. What is not:
the pause, the items and the weapons themselves (a profile doesn't give
you a weapon; when applied, only the accessories your game owns are
mounted).

**Using a profile**

- **When the trainer starts**, a window lets you pick the session's
  profile (or none).
- **In game**, press the profile's key: it applies right away, even with
  the game in front. Only the keys that have a profile are taken from the
  game; the other F keys stay with the game, and F12 stays free for Steam
  screenshots.
- **The same key a second time** turns the profile off and restores the
  setup you had before turning one on. Pressing another key switches
  directly to the other profile (and its key turns it off in turn, back
  to the starting setup).
- **Confirmation**: at each key press, the game itself plays its "GO"
  sound (the Solar Gun charged shot one, at the game's volume), and a
  banner shows for 2 seconds at the top of the game window: "F2 ·
  godmode — on" (green border) or "— off" (red border). The banner takes
  neither the keyboard nor the mouse. It shows in windowed and borderless
  fullscreen; exclusive fullscreen may hide it (not tested).
- The top bar shows the last applied profile.

**Two profiles are provided** as long as you haven't saved your own:
**F1 "Normal"** (everything off, no locked gauge: the original game) and
**F2 "God mode"** (all boxes checked, Non-lethal, all gauges locked full,
stress at 0). They touch neither the difficulty nor the accessories. You
can replace or delete them like the others.

Profiles are stored in `profiles.json`, next to the exe (or the script),
created at the first save.

## Keyboard shortcuts

- **Pause** (the keyboard key): checks or unchecks the Pause box (in
  game, the game's own pause; in the menus, full freeze).
- **Numpad +** / **−**: game speed +10 % / −10 % (from 10 % to 300 %;
  held key = repeated). **Numpad 0**: back to 100 %. The same banner shows
  "Speed: x %" over the game.
- **Numpad \***: turns photo mode on or off (the controls are listed in
  the **Photo Mode Controls…** window).
- **Numpad /**: **Come to me** (your allies are placed around Snake).
- **Numpad .**: **Wait here** (Hold signal, then your allies hold their
  position; again: Forward signal and following resumes).
- **Numpad 5**: **Aim here** (your allies point their weapon at what you
  aim at).

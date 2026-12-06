# What's new in each version

[← Back to the README](../../README.en.md) · *[Version française](../nouveautes.md)*

Details of the latest versions. The full history is also in the trainer's **Help** button and on the [releases](https://github.com/ajikfan/MGS4-Best-Trainer-Ever/releases) page.

## What's new in V2.9.7

### New Squad tab (experimental)

- A squad of your own: **name** shown by the Solid Eye, **composition** of
  4 South American rebels with the look of your choice, **Form the
  squad**, member table (life, distance, state, leader, Heal).
- **Aim here** (numpad **5**): your allies point their weapon at what you
  aim at and track the target.
- Crouching **Hold** / **Forward** signals when you crouch; your allies lie
  down when you do.
- **An enemy that sees one of your allies raises the alarm**; during the
  alert, your allies really fight the PMCs.
- Your allies follow you as soon as they spawn, with no box to check, and
  no longer target you while spawning.

### Fixes

- PMCs no longer shoot a vehicle of their own side (Act 1 Humvee) when
  your squad is around.
- More reliable following: no more detour after a teleport, 30 m leash,
  an action that crashed the game removed.

## What's new in V2.9.6

### Allies (experimental)

- New **Ally** box (replaces "Meryl follows me"): the character you spawn
  joins your side and follows you. A PMC or a FROG spawns as a rebel with
  their look; an allied soldier has 30,000 life points; **Whole area**
  spares your allies.
- Following reworked: each ally has its own route and spot behind Snake,
  no more backtracking, ladders are taken every time, and in combat the
  ally is left to its AI.
- New **Come to me** button (numpad **/**): your allies are placed around
  Snake when they are stuck.
- New **Wait here** button (numpad **.**): **Hold** signal, then your
  allies hold their position; again, **Forward** signal and they follow
  you.
- **Triggers**: new **Allied NPC / Action / Send** row to make an ally
  play an action (squad leader signals, postures…).

### Spawn

- The **Dwarf Gekko** is available (1.4.2), in areas where the game
  already has some.

### Fix

- No more game crash ("Fatal error") about a minute after a model change
  with **On the nearest NPC**.

## What's new in V2.9.5

### Spawn

- Added characters have **all their animations**: an added rebel can put
  his hands on his head even in an area where the game removed it
  (s02a20l).
- New **No route (on guard)** box: the added character stands guard where
  it appears, ready to receive a route.
- No more game crash when a **FROG** spawns outside its area, and its AI
  starts; no more false failures when spawning **animals**.
- A spawn asked while another one is in progress is refused with a
  message instead of being ignored.

### Appearance

- New **On the nearest NPC** button: gives the chosen model to a
  character instead of Snake (a rebel dressed as Meryl, a soldier as a
  FROG…), at any distance, until the next load.

## What's new in V2.9.4

### Combat

- New **No FROG Ashes** box (Weapons and combat): a killed FROG stays on
  the ground and disappears later like a regular soldier, instead of
  turning to ashes. Nothing changes for a FROG put to sleep or knocked
  out.
- **One Shot, One Kill** spares allies (Meryl, Rat Patrol): Meryl no
  longer dies at the start of the Screaming Mantis fight.

### Spawn

- New characters, on 1.4.2: **FROG (Haven Trooper)**, who fights like a
  soldier, and **Chickens** (a small flock next to Snake).
- Spawning is **refused while paused** (game menu, Pause key, photo mode)
  and **during cutscenes**, with a message.

### Appearance

- The **Head** section is gone: the model keeps its own head, and Snake's
  is always hidden, **including after an area change**.
- No more crash when **returning to the main menu**, at the **end of an
  act** or when **loading a save** after a model change.
- Faster model search (done by the DLL inside the game).
- Parts better attributed: Snake's hair no longer goes to Campbell,
  Meryl's weapon is no longer a part of her model; an unnamed part takes
  the name of the chosen model.
- ⚠️ Changing the model **several times** during the same cutscene can
  still crash the game.

### Misc

- **Advanced mode**: the status bar shows the current stage (area code
  and progress).
- The trainer's DLL changed: **restart the game** after the update.

## What's new in V2.9.3

### Appearance tab

- A tab of its own, after Events: Snake's **outfit and face** at the top,
  then **another character's model**.
- The model list fills itself when the tab opens, can be **searched**
  (name, number or area) and **filtered**: Humans, Animals, Parts.
- Picking a model shows its **parts to check**: linked pieces (coat,
  ponytail…), layers (hair, scarf…) and added parts. An unchecked part
  **stays in the list**. For the model in game, checking or unchecking
  applies **right away**; for another model, prepare it then click
  **Apply** (or double-click).
- **Add a part…** (or right-click the list) puts any model of the list on
  the chosen model: a wound, hair, an accessory. It arrives unchecked.
- **Head** section: Snake's head, the model's own head only, or a
  **separate head** (Old Snake's faces, Naomi's head).
- **Restore Snake**: OctoCamo suit, no FaceCamo, automatic outfit and
  face, real body and face, even after a load.
- A model and an imposed appearance exclude each other: applying one
  removes the other. The model also holds through outfit changes, and the
  imposed body comes back on its own after an area change.
- The number of textures to load shows before applying; **Free memory**
  reloads the last checkpoint to clear added textures (a counter tracks
  them).

### Complete Beast forms

- **Laughing Octopus** with her tentacles, **Raging Raven** with her wings
  and six missiles, **Screaming Mantis** with her six arms and two dolls.
  These parts are frozen in a pose taken during the fight: they follow
  Snake but do not animate.
- **Crying Wolf (Beauty)** has her hair on her head.
- **Big Mama**'s bullet wound comes with her.

### Names for (almost) everything

- The game's **original names** are recovered for 78 models, with their
  version: simplified, intermediate or full (civilians, militia, PMCs,
  rebels, Powered Suit soldiers…).
- An unnamed model takes the name of the character whose textures it
  shares; less certain guesses carry a **?**.
- Ghosts, effects (water, wounds, faces of the act 4 cutscene) and
  accessories are sorted with the parts; empty models are no longer
  listed.

### Fixes

- A message says when a model could not be applied.
- Models load fewer textures (Octopus's no longer load the whole area's
  file).
- Launched from a console, the trainer closes properly.
- Known limit: a separate head (Old Snake's face) can show holes at the
  mouth and eyes up close, when the game animates the face.

> ⚠️ **Experimental features**: another character's model and the imposed
> appearance change how the game loads Snake. Some combinations (model,
> outfit, FaceCamo, area changes) can still give inconsistent results or
> **crash the game**. Save before trying.

## What's new in V2.9.2

### Body model: complete characters

- **Linked pieces**, added automatically and placed where the game
  attaches them: Vamp's coat, Naomi's lab coat flaps, Raging Raven's
  ponytail and cables, Big Mama's hair.
- **Layers**, put on top of the body: hair, Naomi's scarf, Vamp's shirt,
  the cutscene Old Snake's head.
- Under the body model, the new **On top** list shows the added layers:
  pick one and click **Remove** to take it off. The **Add on top** button
  puts the model chosen in the list over the applied body (a scarf,
  hair…).
- **Raging Raven in lava camo** gets her face, the Raging Beauty FaceCamo
  one.
- About forty models named (Naomi, Vamp, Raiden, Otacon, Liquid, Big Mama,
  Raging Raven, soldiers, civilians and rebels…), sorted in two groups:
  **Humans**, then **Animals, parts and others**.

## What's new in V2.9.1

### Snake's appearance (Events tab)

- **Body** and **Face**: impose on Snake the body and face of an outfit
  variant, whatever the worn outfit (15 bodies and 31 faces named:
  suit, Nomad, shirtless, Altaïr, young Snake, FaceCamo…). Combinations
  the game cannot assemble are greyed out; **Automatic** hands control
  back to the game.
- **Body model (experimental)**: Snake takes another character's body.
  **Find** lists the compatible models, humans then animals and others:
  the area's first, then 187 models from the whole game, loaded on
  demand with their textures (soldiers, Naomi in her lab coat, Mei Ling
  in military uniform, Akiba in his wedding suit, Little Gray, a
  chicken…).
  - **Hide his head**: Snake's head disappears to show the model's own.
  - The model holds through loads and cutscenes, and can also be changed
    during a cutscene (about ten seconds of waiting when Snake drives the
    Mk. II in a briefing).
  - Small models (children, Little Gray) are scaled up to Snake's size so
    they don't float.
  - Limits: an outfit change gives Snake his body back; an area already
    full of textures refuses the model (a message says so); held items
    stay placed for Snake's hands.

### Spawn (experimental)

- **Gekko**: it appears in every area, with its real textures, spots
  Snake and the rebels and shoots at them. Limits: its laser shows as a
  checkerboard outside Gekko areas, rebel rockets don't damage it, and it
  falls through the floor of Laughing Octopus's arena.
- **Screaming Mantis's arena**: PMCs and Gekko appear there too. Johnny,
  woken up in the arena, no longer freezes the game.

### Fixes

- **White Room**: the button finds the Beauty again even after NPC
  spawns.

## What's new in V2.9.0

### New Events tab

**Whole area**, **NPC spawning** and **Triggers** (the action Snake
plays) leave the Game state tab for a tab of their own. The **White
room** button now only lives in the Bosses tab. The **Drebin Points**
move to the top of the Stats tab, and the status shows the detected game
version (1.4.1 or 1.4.2).

### Metal Gear Mk. II

- **Invisible**: soldiers no longer see the Mk. II either.
- **Untouchable**: the Mk. II takes no hits at all.
- **Locked battery** (Gauges, Solid Eye battery, shared with the Mk. II):
  it no longer drains while the Mk. II moves; before, the trainer topped
  it up without stopping the drain.

### Spawn (experimental)

- **Laughing Octopus** (Beast form, 1.4.2 only): she appears outside her
  arena, shoots at Snake in a loop and vanishes once defeated. These
  changes also affect her real fight until the game is closed.
- **Meryl follows me**: an added Meryl follows Snake. She goes where he
  went, walks, runs or crouches like him, and stops about ten meters
  behind him. Outside alerts, enemies ignore her; during an alert, added
  rebels fight the PMCs. Limits: she does not defend herself yet and may
  sometimes run into a wall.
- No more alert when a character appears, no more group crash in some
  areas.
- Characters not available for the detected game version are greyed
  out.

## What's new in V2.8.1

### Crying Wolf

With **One Shot One Kill**, a shot on her armor in Beast form now
finishes her too (Lethal) or knocks her out (Non-lethal). Before, only
shots on her body counted.

### Cutscene pause menu

- The **Return to title screen** confirmation opens in every cutscene:
  in some of them (Act 4), nothing happened.
- Returning to the title screen no longer crashes the game.
- On 1.4.2, the selection bar moves under the line again.

### Spawn (experimental)

- No more crash when reloading a game (**Continue**) after a spawn.
- New: **South American rebel**.
- Meryl and the rebels no longer run into a wall when no character of
  the same type is in the area: they take another one's route.
- Meryl appears but stays on guard where she is: an ally only acts on
  the story's orders. Avoid shooting her (a crash was seen).

## What's new in V2.8.0

### Compatible with MGS4 1.4.2

The Steam update of November 5, 2026 (MGS4 1.4.2) recompiled the game:
every address moved, differently from one place to another. The trainer
now recognizes the game version when it connects and uses the matching
addresses; 1.4.1 is still supported. Every feature works in both
versions.

### Spawn (experimental)

In the Game state tab, **Whole area** group: pick a character in the
list, then **Spawn**; it appears next to Snake, even in an area with no
soldiers. Available: PMC soldier (Middle East, South America, Eastern
Europe), Middle East rebel (it follows the **Rebels: Neutral / Hostile**
setting), Gekko and Meryl. The trainer reads their resources from the
installed game files (nothing is modified) and creates them through the
game's own commands.

This is a first version: the patrol is not always followed, a rebel does
not fight the PMCs, a Gekko falls through the floor of the Beauties'
white room. The greyed-out characters (bosses, other allies, vehicles…)
will come later. Save before trying.

### Shortcuts only in game

The trainer's shortcuts (profile F keys, Pause, speed, * and the photo
mode's Space) are only taken while the game window is in front: in other
programs, those keys work normally (Space in Discord during photo mode,
for example).

### Fixes

- **Screaming Mantis** with **One Shot, One Kill**: a bullet on a doll
  again only makes her drop it, without ending the fight; a possible
  crash at the moment of her defeat is fixed.
- The **Update** window shows what's new in the trainer's language.

The trainer DLL changed: restart the game after updating.

## What's new in V2.7.0

### Bosses tab

New tab: one box per boss, in game order. Laughing Octopus, Raging
Raven, Crying Wolf and Screaming Mantis have their **Beast** and
**Beauty** forms side by side (with the **White room** button on the
Beauty side); then **Vamp**, **Metal Gear RAY** (health only, he has no
stamina) and **Liquid Ocelot**, with the **Final fight phases** (phases 1
to 4 and last 3 punches, through the game's transitions), moved from the
Gauges tab.

Each form has its health and stamina, slider and **Lock** checkbox. The
box of the current boss reads "in progress", and its on-screen bars
follow the slider. Releasing **health at 0** finishes the boss,
**stamina at 0** knocks it out: the trainer makes it take a shot from
Snake and the game plays the rest normally (Beauties included, whatever
their phase; Vamp: down, then the syringe triggers by itself). Liquid and
Mantis's beast stay at 1 minimum.

### Load from the pause menu

The pause menu gets a **Load** entry, right above Save (in place of
Database). It opens the game's load screen; after loading, a fade to
black, the menu closes, and the game resumes without counting a continue.

### One Shot, One Kill

- **Laughing Octopus**: defeated by the first shot, her phases are
  skipped (Lethal and Non-lethal).
- **Screaming Mantis**: one bullet on a doll makes her drop it, one
  bullet on Mantis defeats her, no Mantis doll needed.
- **Vamp**: down on the first shot, then defeated without the syringe
  once he is on the ground (Non-lethal too).
- **Liquid Ocelot**: the first hit ends the fight.

### Untouchable

Against Screaming Mantis, her strings no longer hold Snake, as after the
syringe.

### Whole area

Kill also targets the SMP and Gekko of the bike chase, the mounted
soldiers and the SMP on the van in act 3, and the **Sliders** (bike chase
and Raging Raven). Vehicles are filtered by side: the escort's allied
bikes are spared. Mini Gekko are now called **Dwarf Gekko**.

### Cutscene pause menu

The line now shows the game's own text, "Return to the title screen", in
the game's language. The game's confirmation opens in front of the menu,
a fade to black comes before returning to the main menu, and the line
disappears together with the menu.

### Photo mode

Left click to **go down**, right click to **go up**. W and S no longer
zoom in some cutscenes, a click is no longer taken for a game key, and
the banner color is fixed. The DLL changed: restart the game after
updating.

### Misc

- Load and the cutscene menu line work again after the trainer was
  closed abruptly.
- English documentation, and an **Online guide** button in the help.

## What's new in V2.6.0

### Photo mode

New checkbox in the **Game Tools** group, or numpad **\***: a free
camera, driven with the game's controls, with a controller as well as
with keyboard and mouse (the **Photo Mode Controls…** button lists
them):

- **left stick** (WASD): move;
- **right stick** (mouse): aim the camera;
- **RB or RT** (left click): go up;
- **LB or LT** (right click): go down;
- hold **X** (**Q** or **Shift** on the keyboard): go fast;
- **Ctrl** + WASD: go slow;
- **D-pad up / down** (wheel): zoom, the cutscene zooms being
  neutralized during the mode;
- **Y** (**E** or **Pause** on the keyboard): freeze or resume time;
- **A** (**Space** on the keyboard): teleport Snake to the camera's
  position, without leaving photo mode, time frozen or not (not during
  cutscenes).

Time is frozen when the mode starts (the world stops but the camera
moves); Y resumes it to shoot a moving scene, cutscenes included. When
leaving, the Pause box goes back to its previous state. While the mode is
on, Snake receives no input and the game's HUD (health, radar, weapons,
items) is hidden. The camera is moved by the trainer's DLL, at every game
frame: after the update, restart the game to load the new DLL.

### Pause

In game, the **Pause** key (or the box of the same name) now uses the
game's own pause instead of freezing the whole process: the world is
frozen, but the game stays displayed and responsive, and photo mode
works while paused. In the menus, the game is frozen as before.

### Cutscene pause menu

The cutscene pause menu (SKIP / CONTINUE) gets a **QUIT** line:
selecting it takes you back to the main menu. No game file is modified:
the trainer adds the line in memory while it is open (the game handles
the navigation and the selection bar, the trainer draws the word on top).

### Metal Gear REX

- **Teleportation**: when you pilot REX (act 4 escape, fight against
  Ray), it moves REX itself, Snake in the cockpit. It is placed a little
  above the point and falls back to the ground, with no fall damage.
  Points are taken as REX: save them while piloting it.
- **Untouchable**: attacks no longer cause REX any damage or reaction
  (only contact pushes, Ray shoving it, remain).

### Freeze Countdown

New checkbox in the Game Speed group: the game's countdown no longer
goes down: the 5 minutes to get out of the tunnel during the REX escape,
or the time limit of the Beauty fights (white room). It resumes from the
same value once the box is unchecked. The invisible 3-minute delay that
leads to the white room keeps running, though.

### White Room

New button in the Game Tools group: against a Beauty, after the Beast
form, the fight moves to the white room right away, without waiting for
the 3 minutes. In the white room itself, it does nothing (the same
counter is used as the timer there: setting it to 0 would kill the
Beauty).

### Main Menu

New button in the Game Tools group: back to the game's main menu at any
time during a game, even during a cutscene, like the pause menu's "Yes".
A confirmation reminds you that anything unsaved will be lost; outside a
game (main menu, loading), the button does nothing.

### Whole area

- The Gekko of the REX escape are finally targeted: **Kill** blows them
  up, **Knock out** makes them crouch for a few seconds (they get up by
  themselves, as with One Shot, One Kill in Non-lethal). They don't
  sleep: Sleep ignores them.

## What's new in V2.5.3

### Rat Patrol Team 01

- New: **Jonathan** and **Ed** (act 1).
- One box per member: their live state (active, hit, asleep, knocked
  out, dead) and the **Wake up**, **Put to sleep**, **Knock out**,
  **Kill** actions, above their health and stamina.
- A locked gauge is no longer rewritten constantly: the game no longer
  writes to it at all, for that member only.

### Whole area

- Kill, Knock out and Sleep work on act 1 PMCs.
- New **Rat Patrol** target (Kill, Knock out, Sleep); **All NPCs** never
  targets the Rat Patrol anymore.

### Misc

- Locked Snake gauges: no more rewriting at every refresh, the game
  freeze is enough.

## What's new in V2.5.2

### No Back Pain

New checkbox in the Snake group: Snake no longer holds his back, neither
when landing from a high fall (normal landing, the fall damage remains)
nor after crouching for a long time. Saved in profiles F1 to F11.

### Trigger an action

New list in the Snake group, with a **Trigger** button:

- **High fall**, **Crouching back pain** (only crouching and still) and
  **Vomit** (standing or crouching depending on the posture);
- then 214 of the game's animations, with their number: hits, CQC,
  falls, wake-ups, ladders, hanging, electrocuted, "something stinks"…

Actions start in any posture, with no damage or sound, and Snake then
goes back to his posture (crouching, prone, face down, on his back).
Animations meant for another posture can look strange.

## What's new in V2.5.1

### Gauges tab

The gauges leave the "Game State" tab, which had become too long, for a
tab of their own, sorted by group (Snake, Vehicles, Allies), always
visible and on a scrolling page.

### Allies: Meryl and Johnny

- Health and stamina of **Meryl** and **Johnny** (acts 1 and 5), "not
  present" when they aren't there.
- Both their gauges locked: the game ignores the hits they take. Only
  they are protected, the soldiers around take their damage normally.
- Health at 0: they die (in act 5, Meryl's death fails the mission).
  Stamina at 0: knocked out at once, without waiting for a hit.

### Misc

- Whole area: Knock out (soldiers) and Rage confirmed in game.
- First update by small files: since V2.5, the "Update" button installs
  this version without downloading everything again.

## What's new in V2.5

### Whole area

New group in the "Game State" tab: one action on the whole area in one
click, through the game's own functions, whatever the current state (a
sleeping enemy can be killed, a sleeping Gekko destroyed).

- **Target**: Enemies, Rebels or All NPCs (never civilians or bosses).
  Machines count as enemies.
- **Kill**: soldiers, Gekko, mini Gekko, vehicles, tanks and
  helicopters.
- **Knock out**: soldiers knocked out, Gekko on the ground, mini Gekko
  paralyzed.
- **Sleep**: soldiers and Gekko (mini Gekko don't sleep).
- **Laugh, Cry, Rage, Scream**: the Beauties' emotions on awake soldiers,
  for about thirty seconds.
- **Rebels: Neutral / Hostile**: imposes the rebels' attitude towards
  Snake while the box is checked.
- Settings saved in profiles F1 to F11.

To be confirmed in game: Knock out on soldiers, and Rage.

### Built-in update

New **Update** button (green when a newer version exists). The trainer
only downloads the changed files, a few hundred KB instead of the full
zip, checks their fingerprint, then installs them at restart. The check
at startup can be turned off in the same window. For this, the exe now
only contains the engine (Python and the interface); the trainer's code
is next to it, in `app/`. This V2.5 is therefore still downloaded in
full; the next ones won't be. Details in the
[FAQ](faq.md#how-does-the-update-work).

### One Shot, One Kill and alert redone

- **One Shot, One Kill** is now entirely our own code: in Non-lethal,
  soldiers and Gekko are put to sleep at the first hit, whatever the
  weapon; the Mosin-Nagant also destroys Gekko.
- **Forced alert**: back to Automatic, the game resumes its countdown
  where it is (before: immediate return to Normal).
- **No Alerts** and **No Reload** go through the game's own mechanisms
  (the latter uses its infinite magazine).
- The trainer no longer uses any code taken from the MGS4.CT Cheat
  Engine table (see the README credits).

## What's new in V2.4.1

- **Mini Gekko fix**: in Non-lethal "One Shot, One Kill", walking into a
  group of mini Gekko could crash the game. Snake's contact sent them a
  paralysis restarted at every frame; they now flinch normally, and a
  shot still paralyzes them.
- **OctoCamo fix**: patterns with their own colours (Corpse and special
  patterns) looked washed out when equipped from the trainer: the trainer
  replaced their tints with those of the save's table. They are now
  identical to the menu's.
- **Invisible**: an unsuppressed shot no longer puts enemies on alert.
  They can still hear and come to look, and hold-ups still work.
- **Code**: the trainer is now split into several files (`mgs4trainer/`
  package); `python live_trainer.py` starts as before.

## What's new in V2.4

### Profiles F1 to F11 and keyboard shortcuts

The whole setup of the "Game State" tab (and the weapons' accessories)
stored under a key F1 to F11, usable even with the game in front, with
the game's "GO" sound and a banner over the game; Pause key and numpad
+ / − / 0 for the speed. Full instructions in the
[guide](guide.md#profiles-f1-to-f11).

### Weapons: customize the accessories

- New **Accessories** column in the Weapons tab, with a **Customize**
  button on each weapon that has slots. It opens a window with one list
  per slot, like the game's menu: Suppressor, Light, Laser, Sight,
  Underbarrel (with "None"). The choice applies right away, even on the
  weapon Snake holds, and the game's customization menu updates if it is
  open. Accessories your game doesn't own are greyed out.
- In the **Accessories** section, the **Ammo / Quantity** column shows
  and edits the number of suppressors you own and the ammo of the
  mounted grenade launchers (Masterkey, XM320, GP-30).
- New **Unlimited Suppressors** checkbox ("Game State" tab): the mounted
  suppressor no longer wears out with each shot, whatever the weapon.

### Forced alert: a real alert

Forcing **Alert** now makes a real soldier of the area raise the alert:
music, reinforcements, search, as if Snake had been spotted, and the
countdown stays at 99.99 while the alert is forced (before, it showed
0.00). Back to **Automatic**, the game takes over and goes through
Evasion, Caution then Normal as usual. In an area without any soldier,
the game handles no alert: forcing it has no effect.

### Gauges: locked for good, and two new ones

- **No more fluctuation**: before, a locked gauge was rewritten by the
  trainer at every refresh, and the game had time to move it in between
  (stress going from 0 to 0.1, health dropping and coming back up when
  Snake is hit). Now, locking health, stamina, stress, the Solid Eye
  battery, the Drebin 893, the Van or Metal Gear REX prevents the game
  itself from writing to the gauge: it no longer moves at all.
- **Drebin 893**: the health of the act 2 vehicle. **Van**: the health
  of the van to protect in act 3. Two new lockable rows, showing "not
  present" outside their sequence.
- **Grip and oxygen**: a lock can no longer stay stuck at 0 % (which
  happened with a profile saved while the gauge was inactive, and let
  the bar go down). Locking one of these gauges while it is inactive
  locks it at 100 %.

### One Shot, One Kill: whatever the weapon, in both modes

The rule is now the same everywhere, as for soldiers:

- **Lethal**: every hit kills, with any weapon, including the Mk.2
  tranquilizer pistol;
- **Non-lethal**: every hit knocks out by draining stamina, never
  touching health, even with a lethal weapon.

What has no stamina is **destroyed in both modes**: Gekko, tanks,
helicopters, Millennium Park vehicles, Metal Gear RAY and destructible
objects. The Mk.2 now hits them too (helicopters, Gekko, gates
confirmed; tanks prepared but not tested for lack of a tank).

**Mini Gekko**: destroyed outright at the first hit in Lethal (Mk.2
included, without going through paralysis); **paralyzed** in
Non-lethal, with any weapon (before, a Mk.23 bullet destroyed them).

**Gates and destructible objects**: they fall in one hit, but only when
the game allows it. Some gates are protected by the story until the
planned sequence has happened; forcing them earlier blocked progress
(script trigger never reached). The trainer therefore respects this
lock: the gate resists while the game protects it, then gives way at the
first shot once the time has come.

**Bosses**, still through the kill planned by the game (phase
transitions and fight endings handled by the game):

| Boss | Lethal | Non-lethal |
|---|---|---|
| Laughing Octopus | one hit per phase | stamina drained, one hit per phase (confirmed) |
| Raging Raven | one hit | stamina drained in one hit, Beast and Beauty forms (confirmed) |
| Crying Wolf | one hit, any weapon (confirmed) | stamina drained in one hit, Beast and Beauty forms (confirmed) |
| Screaming Mantis | one hit with the doll (confirmed) | stamina drained in one hit with the doll (confirmed) |
| The four Beauties | one hit (Screaming Beauty confirmed) | stamina drained in one hit (confirmed) |
| Metal Gear RAY | destroyed in one hit (confirmed) | destroyed in one hit (confirmed) |
| Vamp | down in one shot, the syringe is still needed | not covered |
| Liquid Ocelot | see below | see below |

For Octopus, Raven and the Beauties, the "any weapon" Lethal (Mk.2
included) is prepared but has not been checked again in game.

**Liquid Ocelot** (final fight, with fists, so the same in both modes):
at the first hit, his health **and** stamina drop to the phase floor;
the next hit starts the next phase. The last 7 scripted hits are not
covered.

### Metal Gear REX

- **Health**: lockable ("Metal Gear REX Health" row), it no longer goes
  down at all.
- **Machine gun**: with **No Reload**, it no longer overheats. Heat
  normally rises with each shot, and the weapon locks for a while at
  100 %; the trainer prevents the heat from rising.
- **Missiles**: with **Infinite Ammo**, always 15/15. REX has 15 tubes,
  each with its own reload time after a shot (that's why the counter
  goes back up by itself); the tubes always stay ready.
- **Laser**: with **Rail Gun / Solar Gun Always Charged**, it goes to
  level 5 (the maximum, with its sound) as soon as you start charging,
  instead of going through levels 1 to 5. The laser also has an energy
  reserve (the HUD's "x/100") that each shot uses: it no longer goes
  down, so every shot fires at level 5. The beam keeps its normal
  duration.
- Teleportation didn't move REX (only the camera): fixed since, it moves
  REX itself.

### Invisible: mini Gekko too

Mini Gekko no longer detect Snake: their lasers no longer recognize him
(no red laser, no alert), and neither proximity nor contact makes them
react (no more "!"). A switch to Caution remains if Snake stays still
among them; "No Alerts" blocks it.

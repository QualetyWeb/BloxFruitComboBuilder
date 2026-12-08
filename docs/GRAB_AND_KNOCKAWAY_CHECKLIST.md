# Grab and knock-away moves: verification list

Generated 2026-12-08 from the wiki text stored in `data/move_characteristics.json` (`wiki_reference`), cross-checked against the 4,226 distinct archived community combos. The candidate tables list only moves that are still undecided: tick what you confirm in game, then the flags can be set.

- **Knock-away** = `is_projecting_enemy_away`. After one, the engine requires a grab, a max-stun projectile, or a projectile as the last move.
- **Grab** = `can_catch_enemy_when_projected`. A move that can continue a combo after a knock-away.
- Evidence is paraphrased from the wiki; the full text is in each move's `wiki_reference` block.
- A web search found no list of grab or knock-away moves outside the wiki, so the wiki and the combo archive are the only sources.

| Section | Moves |
|---|---|
| 1. Knock-away: already logged | 103 |
| 2. Knock-away: new candidates, clear wording | 0 |
| 3. Knock-away: new candidates, knockback of unstated strength | 0 |
| 4. Knock-away: weak, conditional or carried | 0 |
| 5. Launches the enemy upward | 23 |
| 6. Knock-away: logged as no, wiki mentions knockback | 5 |
| 7. Grab: already logged | 39 |
| 8. Grab: new candidates, goes to the target or pulls it in | 0 |
| 9. Grab: new candidates, dash or short-range pull | 40 |
| 10. Grab: homing projectiles and weak evidence | 13 |
| 11. Grab: logged as no, wiki describes a dash or pull | 13 |

## Decided on 2026-12-08

You reviewed sections 2, 3, 4, 8 and 11. Those decisions are now in `data/move_characteristics.json`, each with a dated note on the move, and the decided moves have left the candidate tables below. Sections 5, 9 and 10 were set aside and are unchanged.

- **Marked as knock-away (80):** Flame X, Sand V, Dark V, Eagle Z, Quake Z, Quake C, Buddha C, Buddha V, Love Z, Pain X, Pain C, Mammoth Z, Control F, Gas Z, Gas X, Yeti Z, Dragon Z, Buddy Sword X, Cutlass X, Katana X, Dragon Trident Z, Dual Katana X, Hallow Scythe Z, Oroshi Z, Midnight Blade Z, Tushita Z, Tushita X, Wardens Sword Z, Dragonstorm X, Magma Blaster X, Combat Z, Combat X, Electric Claw X, Dragon Talon Z, Dragon Talon C, Rocket Z, Spin C, Spring Z, Spring X, Bomb C, Rubber Z, Magma X, Sound X, Sound C, Gravity Z, T-Rex X, Blizzard X, Dragon C, Dough Z, Hallow Scythe X, Iron Mace Z, Longsword Z, Midnight Blade X, Saishi X, Shark Saw Z, Shark Saw X, Shizu X, Trident X, Cannon Z, Refined Slingshot X, Slingshot X, Water Kung Fu Z, Dragon Breath X, Death Step Z, Death Step X, Dragon Talon X, Yeti X, Blizzard V, Dual Katana Z, Bazooka Z, Mammoth C, Koko X, Dragon Trident X, Oroshi X, Kitsune Z, Kitsune X, Phoenix X, Pipe X, Magma C, Spike C.
- **Marked as not a knock-away (20):** Magnet F, Magnet X, Skull Guitar Z, Kabucha X, Ghost C, Buddy Sword Z, Venom Bow Z, Rubber X, Ghost X, Godhuman Z, Creation V, Creation X, Eagle V, Portal Z, Light C, Dragonheart Z, Yama X, Dual Flintlock Z, Gravity Blade X, Gravity Blade Z.
- **Marked as grab (14):** Shadow C, Fox Lamp X, Phoenix C, Light C, Gas Z, Dark Z, Oroshi X, Saishi Z, Dragon Talon Z, Love C, Control C, Trident Z, Trident X, Twin Hooks X.
- **Marked as not a grab (5):** Hallow Scythe X, Electric Claw C, Magnet C, Gravity Blade Z, Magnet Z.
- **Maximum stun instead of knock-away:** Kabucha X (already tier 3) and Skull Guitar Z (set to tier 3).
- **Gravity Blade Z:** starter, usable inside combos, breaks Ken, pulls the enemy toward the player, not a grab. The file already had the first four; only the grab and knock-away flags changed.

## How to read the combo-archive columns

- **Ends combo** (knock-away tables): how often the move is the last move in an archived combo, out of all its appearances. Knock-away moves are often used as finishers, so a high share supports the flag. It is a hint, not proof.
- **After a knock-away** (grab tables): how often the move comes directly after a move you already logged as a knock-away, with more moves following, out of all the times it follows anything. For moves you logged as grabs the typical share is about 29%; for moves you logged as not grabs it is about 9%.
- The archive is unreliable on its own: it contains `Godhuman C > Godhuman Z` 57 times, which you have confirmed does not work.

## 1. Knock-away: already logged

"You confirmed" means the move's record is marked user-confirmed; the others were set from wiki text or the combo archive and have not been checked by you.

| OK | Move | Wiki name | You confirmed | Grab logged | Ends combo |
|---|---|---|---|---|---|
| [ ] | Rocket Z | Missile Fist | yes | — | 11 of 22 |
| [ ] | Spin C | Air Slasher | yes | — | 2 of 30 |
| [ ] | Spring Z | Knock | yes | — | 0 of 5 |
| [ ] | Spring X | Spring Snipe | yes | — | 0 of 8 |
| [ ] | Bomb C | Land Mines | yes | — | 0 of 3 |
| [ ] | Spike C | Spiky Ball | yes | — | 0 of 22 |
| [ ] | Flame X | Prominence Burst | yes | — | 16 of 60 |
| [ ] | Ice X (not combo-viable) | Glacial Surge | no | — | 79 of 123 |
| [ ] | Sand V | Deep Sand | yes | — | 9 of 55 |
| [ ] | Dark V | World of Darkness | yes | — | 16 of 40 |
| [ ] | Eagle Z | Wind Burst | yes | — | 10 of 26 |
| [ ] | Rubber Z | Cannon | yes | — | 15 of 34 |
| [ ] | Magma X | Volcanic Assault | yes | — | 11 of 75 |
| [ ] | Magma C | Great Magma Hound | yes | — | 11 of 72 |
| [ ] | Quake Z | Fatal Demolisher | yes | — | 40 of 80 |
| [ ] | Quake C | Spatial Shockwave | yes | — | 6 of 19 |
| [ ] | Buddha C | Light of Annihilation | yes | — | 10 of 17 |
| [ ] | Buddha V | Twilight of the Gods | yes | — | 9 of 19 |
| [ ] | Love Z | Heart Shot | yes | — | 10 of 34 |
| [ ] | Creation Z | Batter Up | yes | — | 6 of 39 |
| [ ] | Sound X | Fortissimo | yes | — | 4 of 27 |
| [ ] | Sound C | Symphonic Radiance | yes | — | 2 of 35 |
| [ ] | Phoenix X | Blue Flames | yes | — | 0 of 2 |
| [ ] | Pain X | Rage Release | yes | yes | 6 of 63 |
| [ ] | Pain C | Agony Nuke | yes | — | 6 of 46 |
| [ ] | Blizzard X | White Out | yes | — | 5 of 89 |
| [ ] | Blizzard V | Blizzard Domain | yes | — | 3 of 109 |
| [ ] | Gravity Z | Singularity | yes | — | 2 of 61 |
| [ ] | Mammoth Z | Ancient Cutter | yes | — | 6 of 27 |
| [ ] | Mammoth C | Colossal Crusher | yes | — | 1 of 40 |
| [ ] | T-Rex X | Predatory Screech | yes | — | 1 of 120 |
| [ ] | Dough Z | Missile Jab | yes | — | 128 of 267 |
| [ ] | Shadow C | Nightmare Leech | yes | yes | 8 of 71 |
| [ ] | Control F | Transmutation | yes | yes | 24 of 61 |
| [ ] | Gas Z | Suffocating Fumes | yes | yes | 0 of 44 |
| [ ] | Gas X | Bursting Vapor | yes | — | 1 of 54 |
| [ ] | Tiger Z | Finger Revolver | no | — | 2 of 20 |
| [ ] | Tiger X | Spiraling Kick | no | — | 7 of 19 |
| [ ] | Tiger F | Body Flicker | yes | yes | 1 of 18 |
| [ ] | Yeti Z | Arctic Clap | yes | — | 11 of 29 |
| [ ] | Yeti X | Frostbite Boulder | yes | — | 6 of 25 |
| [ ] | Yeti C | Glacial Execution | yes | yes | 5 of 33 |
| [ ] | Yeti F | Tundra Rush | yes | yes | 1 of 32 |
| [ ] | Kitsune Z | Accursed Enchantment | yes | — | 30 of 135 |
| [ ] | Kitsune X | Tails of Burning Agony | yes | — | 11 of 146 |
| [ ] | Dragon Z | Heatwave Cannon | yes | — | 77 of 102 |
| [ ] | Dragon X | Infernal Pincer | yes | yes | 5 of 113 |
| [ ] | Dragon C | Scorching Downfall | yes | — | 3 of 117 |
| [ ] | Buddy Sword X | Lightning Wave | yes | — | 34 of 51 |
| [ ] | Cursed Dual Katana Z | Revolving Ravager | yes | — | 14 of 551 |
| [ ] | Cutlass X | Air Slash | yes | — | 1 of 5 |
| [ ] | Dark Dagger Z | Proficient Impale | no | — | 4 of 52 |
| [ ] | Dragon Trident Z | Sea Dragon Fury | yes | — | 16 of 42 |
| [ ] | Dragon Trident X | Water Dragon Shower | yes | — | 4 of 106 |
| [ ] | Dual Katana Z | Whirlwind | yes | — | 2 of 19 |
| [ ] | Dual Katana X | Tornado | yes | — | 4 of 23 |
| [ ] | Fox Lamp X | Infernal Firestorm | yes | yes | 4 of 102 |
| [ ] | Hallow Scythe Z | Death Cyclone | yes | — | 5 of 34 |
| [ ] | Hallow Scythe X | Soul Execution | yes | no | 7 of 26 |
| [ ] | Iron Mace Z | Mace Smash | yes | — | 2 of 5 |
| [ ] | Katana X | Air Slash | yes | — | 2 of 10 |
| [ ] | Koko X | Injection Shot | yes | — | 5 of 15 |
| [ ] | Longsword Z | Annihilate | yes | — | 0 of 9 |
| [ ] | Midnight Blade Z | Portal Opening | yes | — | 6 of 98 |
| [ ] | Midnight Blade X | Crescent Dash | yes | — | 3 of 93 |
| [ ] | Oroshi Z | Continuous Slashing | yes | — | 4 of 28 |
| [ ] | Oroshi X | Dragon Gust | yes | yes | 5 of 16 |
| [ ] | Pipe X | Dragon Blast | yes | — | 3 of 13 |
| [ ] | Saishi X | True Air Slash | yes | — | 5 of 18 |
| [ ] | Shark Saw Z | Consecutive Slashes | yes | — | 3 of 8 |
| [ ] | Shark Saw X | Execution | yes | — | 1 of 5 |
| [ ] | Shizu X | Focus Shot | yes | — | 1 of 20 |
| [ ] | Spikey Trident Z | Dough Hurricane | yes | no | 38 of 255 |
| [ ] | Trident X | Water Pulse | yes | yes | 3 of 13 |
| [ ] | True Triple Katana Z | Wolf Fang Rush | no | yes | 16 of 102 |
| [ ] | True Triple Katana X | Dragon Hurricane | no | no | 15 of 111 |
| [ ] | Tushita Z | Heavenly Lunges | yes | — | 1 of 31 |
| [ ] | Tushita X | Celestial Ravager | yes | — | 14 of 32 |
| [ ] | Wardens Sword Z | Multi-Target Slash | yes | — | 0 of 1 |
| [ ] | Yama Z | Hellish Slash | yes | no | 14 of 76 |
| [ ] | Bazooka Z | Heat Wave | yes | no | 0 of 5 |
| [ ] | Cannon Z | Chain Detonation | yes | no | 0 of 4 |
| [ ] | Dragonstorm X | Infernal Comet | yes | no | 17 of 35 |
| [ ] | Magma Blaster X | Magmatic Pressure | yes | no | 3 of 18 |
| [ ] | Refined Slingshot X | Cluster Bomb | yes | no | 0 of 4 |
| [ ] | Slingshot X | Proximity Bomb | yes | no | 5 of 22 |
| [ ] | Combat Z | Quick Tackle | yes | — | 3 of 23 |
| [ ] | Combat X | Ground Smash | yes | — | 7 of 22 |
| [ ] | Water Kung Fu Z | Steam-Charged Fist | yes | — | 4 of 26 |
| [ ] | Water Kung Fu C | Heavy Water Punch | no | — | 13 of 25 |
| [ ] | Dragon Breath X | Dragon Flames | yes | — | 1 of 12 |
| [ ] | Superhuman C | Conqueror Gun | no | yes | 52 of 194 |
| [ ] | Death Step Z | Rocket Kick | yes | — | 19 of 196 |
| [ ] | Death Step X | Wind Bullet | yes | — | 91 of 172 |
| [ ] | Electric Claw X | Lightning Thrust | yes | no | 178 of 480 |
| [ ] | Sharkman Karate Z | Twelve Water Palms | no | no | 45 of 299 |
| [ ] | Sharkman Karate C | Great Sea Spear | yes | yes | 81 of 299 |
| [ ] | Dragon Talon Z | Talon Lighter | yes | yes | 43 of 277 |
| [ ] | Dragon Talon X | Ember Annihilation | yes | — | 17 of 319 |
| [ ] | Dragon Talon C | Infernal Vortex | yes | — | 174 of 218 |
| [ ] | Godhuman C | Sixth Realm Gun | yes | no | 243 of 1485 |
| [ ] | Sanguine Art Z | Bloodbane Drain | yes | yes | 42 of 668 |
| [ ] | Sanguine Art X | Scarlet Tear | yes | no | 236 of 554 |

## 2. Knock-away: new candidates, clear wording

The wiki says plainly that the enemy is knocked, launched or pushed away, or lists high knockback.

All decided; see the summary at the top.

## 3. Knock-away: new candidates, knockback of unstated strength

The wiki mentions knockback without saying how far. Whether it is enough to break a combo needs checking.

All decided; see the summary at the top.

## 4. Knock-away: weak, conditional or carried

Slight knockback, knockback only in a special case, or the enemy is dragged along with the move. Probably not knock-away moves, listed so nothing is missed.

All decided; see the summary at the top.

## 5. Launches the enemy upward

The wiki says the enemy is sent up rather than away. Decide whether an upward launch counts as a knock-away for the grab rule; if it does, these all qualify.

| OK | Move | Wiki name | What the wiki says | Grab logged | Ends combo |
|---|---|---|---|---|---|
| [ ] | Spin X | Tornado Assault | knocks the target up; cons: makes it hard to land combos | — | 14 of 26 |
| [ ] | Blade X | Blade Dance | launches enemies a medium distance upward at the end | — | 3 of 20 |
| [ ] | Spring C | Spring Cannon | knocks enemies into the air | — | 1 of 8 |
| [ ] | Bomb Z | Targeted Bomb | explosion knocks opponents upward | — | 1 of 12 |
| [ ] | Smoke Z | Smoke Slam | launches enemies up | — | 3 of 37 |
| [ ] | Spike Z | Spike Summon | launches hit enemies into the air; cons: quite high knockback when charged | — | 7 of 13 |
| [ ] | Flame C | Flaming Vortex | launches the user and nearby enemies into the air | — | 2 of 64 |
| [ ] | Sand Z | Desert Blade | launches anyone hit up into the air | — | 21 of 39 |
| [ ] | Sand X | Sand Coffin | levitates the trapped enemy for 3 seconds | — | 1 of 67 |
| [ ] | Sand C | Sandstorm | cons: knocks opponents really high, worse for combos | — | 2 of 63 |
| [ ] | Lightning C | Sky Judgement | pulls enemies upward and stuns them for 1 second | — | 3 of 75 |
| [ ] | Blizzard C | Howling Wind | slightly sends enemies up; pros: no knockback | — | 3 of 109 |
| [ ] | Mammoth X | True Prehistoric Punt | jabs the target up; pros: good knockback | — | 11 of 34 |
| [ ] | Fox Lamp Z | Scorching Azure | propels the enemy into the air; cons: trajectory makes combos harder | — | 10 of 130 |
| [ ] | Koko Z | Electric Stab | launches enemies upward; cons: weird knockback, hard to use in combos | — | 0 of 14 |
| [ ] | Longsword X | Glorious Smash | launches the target upward | — | 1 of 10 |
| [ ] | Saishi Z | Swords Dance | launches enemies upward; pros: decent knockback | yes | 0 of 37 |
| [ ] | Shark Anchor Z | Typhoon Toss | tornado throws the target upward; cons: high knockback | no | 9 of 233 |
| [ ] | Twin Hooks X | Prehistoric Punt | launches the target into the air | yes | 3 of 38 |
| [ ] | Wardens Sword X | Tornado Slash | tornado launches enemies into the air; cons: high knockback | — | 0 of 2 |
| [ ] | Dragonstorm Z | Draconic Cascade | ground version grabs nearby enemies up into the sky and stuns them | no | 4 of 32 |
| [ ] | Electric Claw C | Thunderclap and Flash | bounces the opponent into the air, sideways if they were airborne | no | 38 of 644 |
| [ ] | Godhuman X | Heaven and Earth | tap explodes and launches the target upward | no | 408 of 1316 |

## 6. Knock-away: logged as no, wiki mentions knockback

| OK | Move | Wiki name | What the wiki says | Ends combo |
|---|---|---|---|---|
| [ ] | Ice Z | Cold Storm | pros: can push players and enemies away | 7 of 235 |
| [ ] | Tiger C | Afterimage Assault | roar deals damage and knockback | 4 of 15 |
| [ ] | Dark Blade X | Dark Air Slash | a little knockback | 17 of 82 |
| [ ] | Superhuman Z | Beast Owl Pounce | final punch knocks back slightly | 13 of 226 |
| [ ] | Superhuman X | Thunder Clap | its knockback is called very bad for grinding | 61 of 89 |

Not combo-viable moves with knockback wording, left out of the tables: Buddha Z, Yeti V, Kitsune V, Blizzard F, Dragon F, Eagle F, Rubber F, Mammoth F, T-Rex F.

## 7. Grab: already logged

| OK | Move | Wiki name | You confirmed | Knock-away logged | After a knock-away |
|---|---|---|---|---|---|
| [ ] | Dark Z | Dimensional Slash | yes | — | 10 of 55 |
| [ ] | Eagle C | Bone Crusher | yes | — | 7 of 34 |
| [ ] | Light C | Lightspeed Destroyer | yes | no | 41 of 169 |
| [ ] | Love C | Irresistible Attraction | yes | — | 0 of 34 |
| [ ] | Phoenix C | Flame Exodus | yes | — | 2 of 30 |
| [ ] | Pain X | Rage Release | yes | yes | 12 of 61 |
| [ ] | Shadow C | Nightmare Leech | yes | yes | 9 of 71 |
| [ ] | Control F | Transmutation | yes | yes | 8 of 61 |
| [ ] | Control X | Slice N' Dice | yes | — | 23 of 76 |
| [ ] | Control C | Gamma Blade | yes | — | 4 of 88 |
| [ ] | Gas Z | Suffocating Fumes | yes | yes | 10 of 38 |
| [ ] | Tiger F | Body Flicker | yes | yes | 6 of 15 |
| [ ] | Yeti C | Glacial Execution | yes | yes | 14 of 32 |
| [ ] | Yeti F | Tundra Rush | yes | yes | 17 of 29 |
| [ ] | Kitsune F | Wild Assault | yes | — | 42 of 116 |
| [ ] | Dragon X | Infernal Pincer | yes | yes | 22 of 108 |
| [ ] | Magnet F | Polarity Drive | yes | no | 6 of 19 |
| [ ] | Cursed Dual Katana X | Slayer of Goliath | yes | — | 224 of 516 |
| [ ] | Dark Dagger X | Shaming Slash | no | no | 20 of 52 |
| [ ] | Fox Lamp X | Infernal Firestorm | yes | yes | 28 of 90 |
| [ ] | Gravity Blade X | Lunar Blitz | yes | no | 32 of 253 |
| [ ] | Oroshi X | Dragon Gust | yes | yes | 2 of 15 |
| [ ] | Saishi Z | Swords Dance | yes | — | 1 of 30 |
| [ ] | Shark Anchor X | Armor Breaker | yes | — | 58 of 224 |
| [ ] | Soul Cane Z | Soul Beam | no | — | 9 of 98 |
| [ ] | Spikey Trident X | Flying Trident Pull | no | — | 324 of 686 |
| [ ] | Trident Z | Trident Throw | yes | — | 1 of 12 |
| [ ] | Trident X | Water Pulse | yes | yes | 0 of 13 |
| [ ] | Triple Katana Z | Air Slashes Barrage | no | — | 0 of 7 |
| [ ] | True Triple Katana Z | Wolf Fang Rush | no | yes | 38 of 98 |
| [ ] | Twin Hooks Z | Sky Cyclone | no | — | 1 of 52 |
| [ ] | Twin Hooks X | Prehistoric Punt | yes | — | 3 of 35 |
| [ ] | Kabucha X | Dragon Tempest | yes | no | 102 of 479 |
| [ ] | Skull Guitar Z | Soul Shaker | yes | no | 70 of 318 |
| [ ] | Superhuman C | Conqueror Gun | no | yes | 6 of 190 |
| [ ] | Sharkman Karate C | Great Sea Spear | yes | yes | 99 of 282 |
| [ ] | Dragon Talon Z | Talon Lighter | yes | yes | 23 of 268 |
| [ ] | Sanguine Art Z | Bloodbane Drain | yes | yes | 112 of 644 |
| [ ] | Sanguine Art C | Devourer of Worlds | no | — | 292 of 549 |

## 8. Grab: new candidates, goes to the target or pulls it in

The wiki describes the same behaviour as the grabs you confirmed: the user dashes or teleports to the target and grabs it, or the enemy is pulled to the user.

All decided; see the summary at the top.

## 9. Grab: new candidates, dash or short-range pull

A dash or lunge that hits on contact, or a pull that is short-range or part of a longer move. You have marked several similar dashes as not grabs (section 11), so wording alone does not settle these.

| OK | Move | Wiki name | What the wiki says | Knock-away logged | After a knock-away |
|---|---|---|---|---|---|
| [ ] | Blade Z | Razor Cyclone | launches the user toward the cursor while cutting | — | 1 of 16 |
| [ ] | Spring X | Spring Snipe | leaps toward the cursor | yes | 0 of 7 |
| [ ] | Bomb X | Bomb Grab | propels the user toward the cursor; explodes on direct contact | — | 3 of 13 |
| [ ] | Spike C | Spiky Ball | rolls forward, stunning enemies and pulling them along | yes | 2 of 18 |
| [ ] | Eagle V | Soaring Talon | lunges violently at the target | no | 5 of 26 |
| [ ] | Ghost Z | Shivering Possession | dashes forward; enemies hit are frozen for 1.3 seconds | — | 2 of 21 |
| [ ] | Magma X | Volcanic Assault | dashes; on hitting an opponent fires continuous blasts | yes | 4 of 68 |
| [ ] | Quake Z | Fatal Demolisher | starts by pulling the opponent toward the user | yes | 11 of 79 |
| [ ] | Creation Z | Batter Up | launches the user from a cannon; smashes the enemy on collision | yes | 5 of 35 |
| [ ] | Blizzard V | Blizzard Domain | sucks in nearby enemies before the dome | yes | 4 of 72 |
| [ ] | Gravity Z | Singularity | pulls enemies in and stuns them about 1.5 seconds | yes | 5 of 52 |
| [ ] | Mammoth C | Colossal Crusher | dashes forward and slams the target down | yes | 7 of 29 |
| [ ] | T-Rex X | Predatory Screech | starts by pulling opponents in a frontal cone toward the user | yes | 9 of 78 |
| [ ] | Dough C | Piercing Clothesline | arm swings around catching any enemies nearby | — | 14 of 424 |
| [ ] | Spirit Z | Frostfire Grasp | flies toward the cursor position, then bursts an ice block | — | 3 of 37 |
| [ ] | Spirit C | Wrath of Shu | dashes swiftly to the cursor location, then stomps | — | 5 of 33 |
| [ ] | Kitsune X | Tails of Burning Agony | zig-zag dash that ends on the target; stuns about 0.65 s | yes | 12 of 142 |
| [ ] | Bisento X | — | pulls in nearby enemies, then expands | — | 4 of 19 |
| [ ] | Canvander Z | Piercing Dash | dashes in the cursor direction, slashing enemies in the path | — | 0 of 8 |
| [ ] | Canvander X | Scattering Gust | dashes forward and launches five air slashes | — | 4 of 12 |
| [ ] | Cursed Dual Katana Z | Revolving Ravager | tornado captures and drags enemies in its path | yes | 26 of 531 |
| [ ] | Cutlass Z | Quiet Rush | dashes forward in a teleport-like fashion | — | 0 of 6 |
| [ ] | Dark Dagger Z | Proficient Impale | rushes forward from a stance | yes | 8 of 46 |
| [ ] | Dragonheart Z | Draconic Blitz | lunges forward carrying the enemy along | no | 7 of 33 |
| [ ] | Dual-Headed Blade Z | Assassinate | dashes forward in a slow spinning motion | — | 0 of 2 |
| [ ] | Flail X | Smoke Apparition | teleports to the cursor location and releases smoke | — | 1 of 11 |
| [ ] | Katana Z | Quiet Rush | dashes forward in a teleport-like fashion | — | 1 of 8 |
| [ ] | Koko Z | Electric Stab | charges forward; cons: not an instant dash | — | 1 of 14 |
| [ ] | Longsword Z | Annihilate | dashes toward the cursor, then sends a slash | yes | 2 of 9 |
| [ ] | Midnight Blade X | Crescent Dash | dashes forward; on hit pulls in nearby enemies | yes | 15 of 85 |
| [ ] | Pipe Z | Pipe Ignition | on hit, a short swift dash toward the enemy | — | 0 of 11 |
| [ ] | Shark Saw X | Execution | enemies hit get pulled in | yes | 0 of 3 |
| [ ] | Shizu Z | True Quiet Rush | dashes in the cursor direction | — | 11 of 23 |
| [ ] | Tushita X | Celestial Ravager | dashes with incredible speed creating slashes | yes | 3 of 32 |
| [ ] | Combat Z | Quick Tackle | dashes forward tackling nearby enemies | yes | 0 of 21 |
| [ ] | Dark Step Z | Flying Kick | launches toward the cursor | — | 0 of 37 |
| [ ] | Water Kung Fu C | Heavy Water Punch | lunges a punch in the cursor direction | yes | 1 of 25 |
| [ ] | Dragon Breath Z | Dragon Rush | dashes forward twice; pros: easy to catch people with | — | 0 of 9 |
| [ ] | Death Step Z | Rocket Kick | dashes forward at high speed in the cursor direction | yes | 9 of 186 |
| [ ] | Sharkman Karate X | Pressure Vortex | pros: grabs on contact with the shark, even if Instinct-tricked | no | 63 of 274 |

## 10. Grab: homing projectiles and weak evidence

Auto-aiming or dragging projectiles. These may simply fall under the projectile exceptions instead of being grabs.

| OK | Move | Wiki name | What the wiki says | Knock-away logged | After a knock-away |
|---|---|---|---|---|---|
| [ ] | Flame Z | Blue Fire Bullets | pros: powerful auto-aim, weaker at range | — | 5 of 48 |
| [ ] | Dark V | World of Darkness | sphere pulls targets toward it | yes | 0 of 34 |
| [ ] | Diamond V | Prismatic Reflection | pros: auto-aims | — | 0 of 42 |
| [ ] | Magma C | Great Magma Hound | pros: can grab and stun enemies; drags them a distance | yes | 1 of 68 |
| [ ] | Love Z | Heart Shot | arrow grabs any enemies in its path, then explodes | yes | 7 of 31 |
| [ ] | Sound C | Symphonic Radiance | disco ball beams auto-aim at all nearby enemies | yes | 1 of 30 |
| [ ] | Sound V | Glorious Harmony | black hole attracts nearby enemies; cons: small range | — | 0 of 23 |
| [ ] | Pain C | Agony Nuke | ball drags nearby enemies in | yes | 1 of 40 |
| [ ] | Gravity C | Gravitational Prison | tap orb pulls in enemies caught in its path | — | 7 of 55 |
| [ ] | Shadow X | Shade Nest | crows have slight auto-aim toward nearby targets | — | 15 of 90 |
| [ ] | Venom X | Noxious Shot | aim-assist; pros: strong auto-aim to the nearest enemy | — | 1 of 65 |
| [ ] | Gas C | Smog Demons | pros: auto-aims to the nearest enemy in the pointed direction | — | 4 of 51 |
| [ ] | Kitsune Z | Accursed Enchantment | pros: auto-aim | yes | 6 of 127 |

## 11. Grab: logged as no, wiki describes a dash or pull

| OK | Move | Wiki name | What the wiki says | After a knock-away |
|---|---|---|---|---|
| [ ] | Portal Z | Portal Dash | teleport-like dash forward | 20 of 273 |
| [ ] | Shadow Z | Somber Rebellion | dashes as a shadow orb toward the cursor | 8 of 65 |
| [ ] | Rengoku Z | Demon Slayer | dashes forward leaving a trail of flames | 18 of 82 |
| [ ] | Saber Z | — | charges up and dashes forward | 1 of 52 |
| [ ] | Spikey Trident Z | Dough Hurricane | dashes forward and drills into an enemy it collides with | 8 of 242 |
| [ ] | Yama Z | Hellish Slash | spinning slash while moving toward the cursor | 8 of 69 |
| [ ] | Yama X | Infernal Hurricane | dashes forward on release | 31 of 272 |
| [ ] | Electric X | Electrical Tackle | dashes forward where the cursor points | — |
| [ ] | Superhuman Z | Beast Owl Pounce | travels a decent distance and punches on collision | 17 of 201 |
| [ ] | Electric Claw Z | Electric Rampage | slashes, then dashes forward | 8 of 498 |
| [ ] | Electric Claw X | Lightning Thrust | dashes, pushing the enemy | 23 of 470 |
| [ ] | Godhuman Z | Soaring Beast | propels forward in the cursor direction (you confirmed it is not a grab) | 152 of 1408 |
| [ ] | Godhuman C | Sixth Realm Gun | tap dashes forward at near-teleport speed | 44 of 1158 |

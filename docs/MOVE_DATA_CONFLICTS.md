# Move data: wiki conflicts and open questions

Generated 2026-12-08 while filling `data/move_characteristics.json` from the Blox Fruits Wiki item pages.

Only empty values (null, 0 or an empty string) were filled. Nothing below was written into the file: each row is a place where the wiki disagrees with a value you already have, or where the wiki's wording was too weak to trust. Check these in game and edit the file by hand.

The wiki values come from the awakened (V2) fruit moveset, V2 swords and untransformed forms, matching the file's policy. Each move's full wiki text is in its `wiki_reference` block in the JSON.

| Section | Rows |
|---|---|
| 1. Ken-break conflicts | 73 |
| 2. Other conflicts with values you filled | 8 |
| 3. Wiki says knockback, community combos continue anyway | 54 |
| 4. Wiki statements left out as weak or ambiguous | 65 |
| 5. Movesets that disagree with each other on Ken-break | 18 |
| 6. Moves with a held version on the wiki | 49 |

## 1. Ken-break conflicts

The file's policy records moves missing from the wiki's Instinct/Break chart as non-breaking. The item pages carry their own yes/no flag per move, and that flag is what is compared here. The two wiki sources sometimes disagree with each other, so neither is proof.

### 1a. You have "does not break", the wiki item page says it breaks (59)

| Move | Wiki name | Wiki condition |
|---|---|---|
| Spin C | Air Slasher | Can be dodged on the edge of the explosions. |
| Blade X | Blade Dance | Can be dodged at the edges. |
| Spring Z | Knock | Breaks Instinct if too close. Can be dodged on the edge or if far enough. |
| Spring X | Spring Snipe | Direct impact breaks Instinct. Can be dodged if hit indirectly or if far enough. |
| Spring V | Spring Emperor | Only breaks Instinct on direct impact when close. Can be dodged if hit indirectly or if far enough. |
| Bomb X | Bomb Grab | The initial grab will not break instinct, but the planted bomb will. |
| Bomb V | Self Destruct | Only breaks instinct very close to the explosion. |
| Smoke Z | Smoke Slam | Can be dodged on the edge. |
| Smoke X | Smoke Blast | Can be dodged on the edge. |
| Spike Z | Spike Summon | The main spike can be dodged on the edge. The smaller spikes when held can be dodged too. |
| Spike C | Spiky Ball | Breaks Instinct no matter what. |
| Spike V | Spike Barrage | Can be dodged on the edge. |
| Ice Z | Cold Storm | Breaks Instinct if the enemy is very close to it. Otherwise, it can be dodged. |
| Sand V | Deep Sand | The initial hit breaks Instinct. Can be dodged after the initial hit and when grabbed by the projectile. (The player will still get pulled by the projectile. |
| Diamond Z | Encrust | Can be dodged on the edge. |
| Ghost V | Ghost Busters | The ghosts cannot break Instinct itself. However, triggering a move that can break Instinct, such as [X] can break Instinct. |
| Magma X | Volcanic Assault | Direct hit breaks Instinct. Can be dodged if hit indirectly and after the initial hit. |
| Buddha Z | Shift | The shift can break Instinct. |
| Mammoth Z | Ancient Cutter | Only breaks Instinct if too close to the user. It can be dodged otherwise. |
| T-Rex C | Hunter's Rage | Breaks Instinct at certain ranges. However, it cannot be dodged if too close to the user, but the attack can be dodged on the edge. Always breaks Instinct once grabbed. |
| Shadow X | Shade Nest | Only breaks Instinct if aimed properly. |
| Tiger C | Afterimage Assault | The first few dashes can be dodged with Instinct. The slam (roar) after them can be dodged on the edge. |
| Yeti V | Transformation | The roar breaks Instinct, but it can be dodged on the edge. |
| Kitsune F | Wild Assault | Only breaks Instinct if grabbed. Initial hit can be dodged. |
| Kitsune V | Transformation | Can be dodged on the edge while transforming. The small explosion can break Instinct. |
| Dragon F | Draconic Soar | Always breaks Instinct. |
| Dragon V | Imperial Evolution | Transforming into West: the explosion breaks Instinct. Transforming into East: the lightning bolts are dodgeable. |
| Magnet Z | Scrap Arsenal | Held version smaller beams breaks instinct, but the final larger beam can be dodged. |
| Magnet V | Maximum Overdrive | Breaks instinct no matter what. |
| Canvander Z | Piercing Dash | Breaks Instinct on direct hit, but it is possible to dodge indirect ones. |
| Canvander X | Scattering Gust | Breaks Instinct no matter what. |
| Cursed Dual Katana Z | Revolving Ravager | Always breaks Instinct when it is held. |
| Cursed Dual Katana X | Slayer of Goliath | Breaks Instinct on direct hit, but can be dodged otherwise. The second impact can also be dodged. |
| Dark Blade Z | One Thousand Slices | Initial ticks break Instinct at close range, but can be dodged after that or at a distance. |
| Dark Blade X | Dark Air Slash | Held only breaks Instinct on direct hits. Tap and Held (when hit indirectly) can be dodged with Instinct. |
| Dark Dagger Z | Proficient Impale | Breaks Instinct. |
| Dual Katana X | Tornado | Breaks Instinct. |
| Hallow Scythe Z | Death Cyclone | Breaks Instinct if close, but can be dodged from afar. The cyclone can be Instinct-tricked when someone is caught inside. |
| Iron Mace Z | Mace Smash | Breaks Instinct. |
| Iron Mace X | Killer Combo | Breaks Instinct. |
| Longsword X | Glorious Smash | The slam breaks Instinct. |
| Oroshi Z | Continuous Slashing | The barrage breaks Instinct. |
| Pole (2nd Form) X | Electric Prison | Breaks Instinct. |
| Saishi Z | Swords Dance | The initial grab breaks Instinct, but the slashes can be dodged. |
| Twin Hooks X | Prehistoric Punt | The initial grab can be dodged, but the second hit breaks Instinct. |
| Wardens Sword Z | Multi-Target Slash | Breaks Instinct. |
| Bazooka Z | Heat Wave | The beam breaks Instinct on a direct hit, but an indirect one could be dodged. |
| Bazooka X | Flaring Missiles | Breaks Instinct no matter what. |
| Bizarre Revolver X | Dimensional Surge | The blasts break Instinct. |
| Dual Flintlock Z | Splitting Beam | The beams break Instinct. |
| Dual Flintlock X | Bullet Storm | The bullets break Instinct. |
| Dragonstorm X | Infernal Comet | The projectile and the explosion can be dodged on the edge. The explosion can also be dodged when grabbed by the projectile. Ground flames can be dodged. Tick damage breaks Instinct no matter what. |
| Magma Blaster X | Magmatic Pressure | Can be dodged on the edge. |
| Musket X | Torching Shot | The explosion breaks Instinct if it is a direct hit. |
| Skull Guitar Z | Soul Shaker | Only breaks Instinct if aimed properly. |
| Dark Step X | Breakdance | Can be dodged on the edge. |
| Superhuman Z | Beast Owl Pounce | Can break if close. Cannot otherwise break instinct. |
| Electric Claw Z | Electric Rampage | Can dodge at the edge when slashing and dash if not hit directly. |
| Godhuman Z | Soaring Beast | Only breaks Instinct if too close. |

### 1b. You have "breaks", the wiki item page says it does not (14)

| Move | Wiki name | Wiki condition |
|---|---|---|
| Diamond V | Prismatic Reflection | Cannot break Instinct in any way. |
| Rubber X | Smash | Cannot break Instinct in any way. |
| Rubber F | Slingshot | Cannot break Instinct in any way. |
| Ghost C | Cries of the Underworld | Cannot break Instinct in any way. |
| Creation X | Sleight of Hand | Cannot break Instinct in any way. |
| Venom F | Serpent's Wrath | Only breaks instinct at the explosion. |
| Oroshi X | Dragon Gust | Cannot break Instinct in any way. |
| Cannon X | Incendiary Ammo | The explosions do not break Instinct. |
| Kabucha Z | Blazing Phoenix | Does not break Instinct. |
| Dark Step C | Barrage | Cannot break instinct in any way. |
| Electric C | Electrical Floor | Cannot break instinct. |
| Water Kung Fu X | Deadly Shower | Cannot break instinct in any way. |
| Dragon Breath X | Dragon Flames | Cannot break instinct in any way. |
| Dragon Talon X | Ember Annihilation | Can be dodged most of the time. |

## 2. Other conflicts with values you filled

| Move | Field | Your value | Wiki suggests | Wiki sentence |
|---|---|---|---|---|
| Gravity F | Is a projectile | no | yes | If tapped: The user summons three meteorites that are then shot from the sky in the direction of their cursor, highlighted by purple circles on a solid surface. |
| Tiger C | Knocks enemy away | no | yes | The user teleports a couple of times in their cursor's direction, then lets out a roar that deals damage and knockback. |
| Cursed Dual Katana Z | Pulls enemy closer | no | yes | Afterwards, the user will unleash the tornado, which pulls enemies away and captures and drags any enemies in its path, and then explodes, which will fling enemies towards the user. |
| Pole (2nd Form) Z | Move name | Explosive Cloud | Hand of God | wiki move name |
| Pole (2nd Form) X | Move name | Lightning Rain | Electric Prison | wiki move name |
| Kabucha Z | Stun tier | 1 (low) | 2 (medium) | Anyone hit by this will receive a 1 second hard stun. |
| Sharkman Karate Z | Moves the user | no | yes | The user summons six water bodies and rushes forward. |
| Godhuman C | Moves the user | no | yes | If tapped, the user dashes forward in the direction of the cursor, moving at a very fast speed, as if they were teleporting. |

Kabucha Z: your tier 1 matches the August 2026 balance patch (0.5 s stun); the wiki page text looks older.

## 3. Wiki says knockback, community combos continue anyway

The wiki describes each of these moves as knocking the enemy back. Writing that as `is_projecting_enemy_away: true` would make the engine allow only catcher moves afterwards, and it rejected about 730 archived community combos when tried. So the field was left empty for all of them. "Continues" counts archived combos where the next move is not marked as a catcher; most moves still have an empty catcher flag, so a high count can mean either that the knockback is too small to matter or that the follow-up is a catcher you have not marked yet.

| Move | Wiki sentence | Combos that continue | Most common next moves |
|---|---|---|---|
| Kabucha X | The user fires a long, cylindrical blast of wind that knocks enemies back, stuns, and breaks Instinct. | 386 of 504 | Dough Z (34), Dough V (22), Godhuman X (20) |
| Skull Guitar Z | The beam hard stuns upon hitting an enemy, dealing high damage and knocking them away, similar to Kabucha's [X] move but more instant. | 191 of 279 | Godhuman X (16), Godhuman Z (8), Light V (8) |
| Dragon Talon Z | If the user collides with an enemy, the user will grab them and force-light their flames that turn from orange to blue inside of the enemy, before ending the attack with… | 174 of 234 | Dragon Talon C (30), Dragon Talon X (28), Light C (6) |
| T-Rex X | The user pulls opponents from a frontal cone-shaped area towards them with the force of a raging wind, then roars and repels, similar to Sharkman Karate [C] and Awakened… | 99 of 119 | T-Rex C (71), T-Rex Z (11), Kabucha X (2) |
| Blizzard V | The user charges and sucks in nearby enemies before expanding and summoning a massive snow dome, pushing back enemies, causing high damage to enemies within its boundari… | 84 of 106 | Blizzard C (31), Blizzard X (7), Gravity Blade Z (6) |
| Death Step X | The user pulls their left leg back and, upon releasing the move, kicks the air, creating a very fast wind bullet which explodes into an AoE wind blast upon contact with… | 76 of 81 | Death Step Z (21), Death Step C (8), Death Step X (3) |
| Midnight Blade X | The user dashes forward, leaving behind a blue trail, which on hitting an enemy will pull in nearby enemies before making the player spin around then creating an AoE exp… | 69 of 90 | Midnight Blade Z (17), Godhuman Z (9), Kabucha X (5) |
| Magma X | The user dashes, leaking magma onto the ground If they hit an opponent, they will fire multiple continuous blasts of searing hot magma from their palm, and then finish i… | 52 of 64 | Magma C (10), Magma Z (8), Magma V (6) |
| Buddy Sword Z | Upon hitting an enemy, they will be rapidly damaged as they are enveloped in a flaming sphere that then explodes, knocking them back while burning them, which deals tick… | 50 of 56 | Buddy Sword X (16), Godhuman Z (5), Sanguine Art X (3) |
| Gravity Z | The singularity then explodes in an AoE blast, knocking the enemies back. | 47 of 59 | Gravity C (13), Godhuman Z (10), Gravity X (7) |
| Pain X | If tapped, the user dashes forward, and upon connection with an enemy, grabs them and starts a short combo, with an energy burst that knocks the enemy away. | 40 of 57 | Pain Z (13), Yama X (5), Pain V (4) |
| Dragon Talon C | The explosion deals heavy knockback to anyone within its range. | 36 of 44 | Dragon Talon Z (9), Dragon Talon X (5), Dragon Talon C (4) |
| Flame X | The user fires an extremely fast beam of fire from their hands in the direction of their cursor which explodes on contact with a surface, dealing damage and knocking bac… | 35 of 44 | Flame Z (21), Flame C (3), Flame V (3) |
| Pain C | If tapped, the user releases a fast, concentrated ball of energy that drags nearby enemies in, which quickly expands upon contact, with Pain Ghosts fueling it, exploding… | 32 of 40 | Pain V (12), Pain Z (12), Venom Bow Z (1) |
| Dragon C | Upon impact, the projectiles explode, damaging enemies caught in the vicinity, knocking them back, and stunning them for a brief moment. | 31 of 114 | Godhuman X (6), Fox Lamp Z (4), Electric Claw C (3) |
| Control F | If hit, the user unleashes a series of skillful slashes, knocking the enemy away and disassembling their body. | 25 of 37 | Sanguine Art X (5), Control Z (5), Control V (3) |
| Quake Z | The user pulls their opponent towards them, dealing very low damage at first, then punches them, leaving cracks on both parties' screen and turning their screen blue, an… | 24 of 40 | Quake X (10), Skull Guitar Z (5), Godhuman C (3) |
| Hallow Scythe Z | This move causes knockback to entities hit by the tornado, dealing multiple ticks of damage in one attack. | 23 of 29 | Hallow Scythe X (9), Electric Claw X (4), Godhuman Z (2) |
| Oroshi Z | After the move concludes, the sword slashes expand, knocking back enemies. | 23 of 24 | Oroshi X (7), Rocket C (2), Godhuman X (2) |
| Tushita Z | It then ends with a strong large stab which has a longer range, does more damage, and knocks enemies away. | 23 of 30 | Tushita X (12), Electric Claw X (3), Godhuman C (3) |
| Dragon Trident Z | This move has high knockback. | 22 of 26 | Dragon Talon X (4), Dragon Trident X (2), Godhuman X (2) |
| Dark V | Afterwards, the sphere pulls targets towards it before imploding and launching them away, dealing damage. | 20 of 24 | Dark Z (4), Dark X (4), Dark C (3) |
| Dragon Z | The user fires a beam of scorching hot energy, knocking enemies back. | 20 of 25 | Sanguine Art X (4), Dragon F (3), Dragon C (2) |
| Buddha Z | During the transformation, a lightning bolt strikes the ground at the user's location, knocking back all nearby enemies and dealing damage. | 19 of 21 | Buddha V (6), Skull Guitar X (3), Gravity Blade Z (2) |
| Dual Katana X | The user unleashes a violently rotating whirlwind attack that damages and flings away all enemies within its radius. | 19 of 19 | Dual Katana Z (5), Blade Z (1), Spin Z (1) |
| Ghost C | The user starts screaming, spitting ghosts that stun and push the enemy back. | 18 of 24 | Ghost Z (4), Yama Z (2), Dragon Talon Z (1) |
| Shizu X | It slightly stuns and causes knockback when hit. | 18 of 19 | Shizu Z (5), Dark Z (2), Godhuman X (2) |
| Sound X | The user generates a large cone of music notes, dealing AoE damage and knocking back enemies. | 17 of 23 | Sound Z (4), Sound V (4), Skull Guitar Z (3) |
| Buddy Sword X | The user fires a purple lightning beam at high speed in the direction of their cursor that deals damage and knocks back enemies in its path. | 16 of 17 | Godhuman X (6), Sand Z (1), Sanguine Art X (1) |
| Dual Katana Z | The user sends out a medium-range, spherical slicing attack formed by arcs which carry and knock back its targets. | 16 of 17 | Dual Katana X (5), Superhuman Z (2), Combat Z (2) |
| Hallow Scythe X | The user dashes forward, grabbing the nearest enemies, before ending the move with a strike, dealing knockback. | 16 of 19 | Hallow Scythe Z (4), Sanguine Art X (2), Godhuman C (2) |
| Combat Z | The user dashes forward, tackling any enemies nearby, knocking them back quite far, while leaving behind a whirlwind of air from the swiftness of their attack. | 16 of 20 | Combat X (8), Smoke X (2), Dragonstorm X (1) |
| Rubber Z | Upon releasing the respective button, the user springs their arms forward, dealing knockback as well as damage. | 15 of 19 | Rubber X (8), Rubber F (3), Rubber C (2) |
| Eagle Z | dealing damage and knocking enemies backwards while leaving scorch marks on the ground. | 14 of 16 | Eagle V (3), Godhuman X (2), Sanguine Art X (2) |
| Quake C | After 0.75 seconds, the user creates a large shockwave around themselves which deals heavy damage and high knockback. | 12 of 13 | Quake X (4), Quake Z (3), Kabucha X (1) |
| Yeti Z | When released, the user compiles a large amount of snow on their hands and slams them together, causing a straight-line explosion of ice, knocking away enemies a good di… | 12 of 18 | Yeti X (6), Godhuman Z (2), Sanguine Art X (1) |
| Combat X | The user stomps their foot on the ground with devastating force, creating a medium shockwave that will knock away anyone within radius, leaving a huge crack on the floor… | 12 of 15 | Spike Z (2), Combat Z (2), Spin X (1) |
| Water Kung Fu Z | The user fires a blue ring that releases steam, inflicting knockback. | 12 of 22 | Water Kung Fu C (5), Kabucha X (2), Shark Saw Z (1) |
| Magma Blaster X | The user shoots out a beam made out of scorching hot magma that locks and pushes targets away from the user. | 11 of 15 | Magma Blaster Z (3), Light Z (1), Dragon Talon Z (1) |
| Buddha V | After 3 seconds, the user sends down a big, column-like golden light ray, knocking away all nearby enemies and dealing damage to them. | 10 of 10 | Buddha C (8), Electric Claw C (2) |
| Dragon Breath X | The user fires two fire dragons from their fists, spiraling them in front of them and doing damage and knockback. | 10 of 11 | Dragon Breath Z (4), Spin Z (1), Light X (1) |
| Rocket Z | The user creates a small rocket on their right arm, then creates a target in the direction of the cursor and fires the rocket, which explodes on contact with an opponent… | 9 of 11 | Katana X (4), Dark Step Z (1), Bisento Z (1) |
| Trident X | Simultaneously, a blue circle appears in an area around the player and explodes in a burst of bubble shortly after, knocking enemies back. | 9 of 10 | Rocket X (2), Eagle Z (1), Ice Z (1) |
| Spring X | The user turns their knees into springs, leaping towards their cursor, dealing damage to enemies & knocking them back. | 8 of 8 | Spring Z (2), Spring C (2), Godhuman Z (1) |
| Katana X | The user slashes through the air, unleashing a short-range air slash that strikes all enemies in its path, forcefully knocking them back. | 8 of 8 | Katana Z (4), Rocket X (3), Slingshot X (1) |
| Longsword Z | If an enemy is hit by the dash, they become briefly stunned, take some extra damage and deal decent knockback. | 6 of 9 | Control C (1), Longsword X (1), Death Step X (1) |
| Cutlass X | The user slashes through the air, unleashing a short-range air slash that strikes all enemies in its path, forcefully knocking them back. | 4 of 4 | Cutlass Z (3), Combat Z (1) |
| Shark Saw Z | The user swings the sword two times diagonally before releasing a heavy slash vertically, knocking the enemy back. | 4 of 5 | Spike C (1), Dark Step C (1), Ice V (1) |
| Shark Saw X | When the move finishes, the player does a small horizontal slash, dealing knockback and damage to the enemies caught in by the attack. | 4 of 4 | Shark Saw Z (3), Dark Step C (1) |
| Spring Z | The user turns their right forearm into a spring, launching a punch at their cursor, dealing damage to enemies & knocking them back. | 3 of 5 | Spring X (2), Spring V (1) |
| Refined Slingshot X | The user fires a small spiked bomb in an arc shape that, once it hits a target or when 4 seconds have passed from its first contact with a surface, blows up and splits i… | 3 of 4 | Light Z (1), Katana Z (1), Godhuman Z (1) |
| Yeti V | The user roars, causing ice spikes to pierce out of the ground, dealing damage and knockback to any nearby enemies, before transforming into an upright, huge Yeti with r… | 2 of 4 | Yeti X (1), Skull Guitar X (1) |
| Wardens Sword Z | The user smashes their blade into the ground, creating a blue shockwave that damages all enemies around them and knocks them back. | 1 of 1 | Spin C (1) |
| Bazooka Z | The user fires a flaming orange beam toward their cursor, damaging and providing knockback toward targets hit, as well as leaving a flaming trail and flames at the end o… | 1 of 5 | Bazooka X (1) |

## 4. Wiki statements left out as weak or ambiguous

These matched a keyword but the sentence does not clearly support the value, so nothing was written.

### Attack appears at a location rather than being shot (8)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Bomb Z | Is a projectile | empty | The user summons a bomb on their cursor, which explodes upon releasing the move. |
| Diamond V | Is a projectile | empty | Each mirror releases a blue beam of concentrated light, dealing continuous damage to enemies caught in its radius. |
| Light V | Is a projectile | empty | The user summons a huge barrage of light beams on their cursor, falling from the air that create explosions upon impact in a radius shown by a circle that appears upon activating the move. |
| Buddha V | Is a projectile | empty | After 3 seconds, the user sends down a big, column-like golden light ray, knocking away all nearby enemies and dealing damage to them. |
| Spider C | Is a projectile | empty | The user summons large, white spears of strings that leave the ground and hit wherever the cursor is located. |
| Gravity V | Is a projectile | empty | If tapped: The user launches a beam of gravitational force up towards the sky, pulling down a large asteroid that lands at the user's cursor highlighted by a shrinking purple-bordered circle, leaving… |
| Dual Flintlock X | Is a projectile | empty | The user fires a multitude of orange and blue bullets that rapidly move around the user, ending with an explosion at the end, dealing AoE damage to enemies around them. |
| Superhuman X | Is a projectile | yes | The user charges up an attack and summons a tornado (if held down, the tornado does not deal damage), and when released or used, the user stomps the ground and releases a ring of power horizontally w… |

### Ambiguous whether this counts as a shot projectile (2)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Sand C | Is a projectile | empty | The user creates a large cone-shaped tornado made of sand that slowly moves forward. |
| Diamond Z | Is a projectile | empty | Tapping the move will cause the user to fire diamond shards in all directions. |

### Pull happens only on the held version (1)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Dark X | Pulls enemy closer | empty | Thus, stunning and pulling in targets when holding the move. |

### Move pulls first but ends by pushing the enemy away (9)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Dark V | Pulls enemy closer | empty | Afterwards, the sphere pulls targets towards it before imploding and launching them away, dealing damage. |
| Quake Z | Pulls enemy closer | empty | The user pulls their opponent towards them, dealing very low damage at first, then punches them, leaving cracks on both parties' screen and turning their screen blue, and then finally launches the op… |
| Pain C | Pulls enemy closer | empty | If tapped, the user releases a fast, concentrated ball of energy that drags nearby enemies in, which quickly expands upon contact, with Pain Ghosts fueling it, exploding soon after and knocking pulle… |
| Blizzard V | Pulls enemy closer | empty | The user charges and sucks in nearby enemies before expanding and summoning a massive snow dome, pushing back enemies, causing high damage to enemies within its boundaries. |
| Gravity Z | Pulls enemy closer | empty | The user creates a singularity within their hand, distorting spacetime, pulling in and stunning enemies for around 1.5 seconds whilst simultaneously distorting both parties' screens. |
| T-Rex X | Pulls enemy closer | empty | The user pulls opponents from a frontal cone-shaped area towards them with the force of a raging wind, then roars and repels, similar to Sharkman Karate [C] and Awakened Quake's [Z] move. |
| Midnight Blade X | Pulls enemy closer | empty | The user dashes forward, leaving behind a blue trail, which on hitting an enemy will pull in nearby enemies before making the player spin around then creating an AoE explosion and throwing the enemie… |
| Shark Saw X | Pulls enemy closer | empty | When hitting an enemy, they get pulled in and receive continuous damage. |
| Trident X | Pulls enemy closer | empty | The user spins the trident, creating a suction force that pulls nearby enemies towards them. |

### Pull is toward a point or along the move, not toward the user (10)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Eagle C | Pulls enemy closer | empty | If hit, the user will grab the target, drag them up high in the air, before slamming them down to the floor with devastating amounts of force. |
| Quake V | Pulls enemy closer | empty | If this move is used in the air, the user will come down onto the ground at a high speed and then smash the ground, pulling anyone in their way down with them. |
| Portal V | Pulls enemy closer | empty | The user creates a rift to a separate dimension that attracts and pulls in the user along with other nearby enemies within its proximity. |
| Gravity C | Pulls enemy closer | empty | If tapped: The user creates a large orb in their hands, quickly releasing it in the direction of their cursor whilst pulling in enemies caught in its path. |
| Longsword X | Pulls enemy closer | empty | If there is a player on top of them at the start of the leap, the user will drag the player that is in contact with them alongside the leap. |
| Midnight Blade Z | Pulls enemy closer | empty | The user shoots a virtual image of themselves in the direction of the mouse, which the user will then slash (which the virtual version of themselves copies), and on hit will trigger a small AoE domai… |
| Pole (2nd Form) X | Pulls enemy closer | empty | The user forms a small electric sphere at the location of their cursor, stunning enemies and pulling them in towards the centre of the sphere. |
| Yama X | Pulls enemy closer | empty | Upon releasing the button, the user swiftly dashes forward, executing a rapid tornado of slashes on the opponent, dealing decent damage while the tornado drags the enemy forward in a stun. |
| Bizarre Revolver Z | Pulls enemy closer | empty | If it hits an enemy, it stuns them for a short time, and pulls them in toward the portal. |
| Dragonstorm X | Pulls enemy closer | empty | The player shoots a red fire, dragon-that pulls anyone in its way with it and then explodes into particles upon contact or once it has reached maximum range, leaving flames on the ground after explod… |

### Knockback is conditional or not from the hit itself (4)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Eagle V | Knocks enemy away | empty | If they collide with a solid surface, it will create a small AoE blast where the user collided, knocking back any nearby enemies. |
| Creation X | Knocks enemy away | empty | If facing upward, the hand punches enemies into the sky and sends them flying. |
| Phoenix X | Knocks enemy away | empty | The bubble will also act as a barrier that damages and knocks back anything that comes close enough. |
| Superhuman X | Knocks enemy away | no | Holding the move does not increase damage or knockback. |

### Wiki describes only slight/brief knockback (11)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Eagle F | Knocks enemy away | empty | The user flies up into the air, spins, and begins to flap their wings, gaining the ability to hover and soar in the air, and then unleashes a few explosive feathers around themselves, dealing minor d… |
| Rubber X | Knocks enemy away | empty | The user stretches their right leg upwards, and upon releasing the respective button they launch their leg down, dealing damage as well as a small amount of knockback. |
| Rubber F | Knocks enemy away | empty | If they hit a player/NPC, the user will launch towards the player/NPC, dealing damage and slight knockback. |
| Ghost X | Knocks enemy away | empty | The user shrieks, creating a whirlwind of ghosts which revolve around them, trapping the enemy and pushing them back slightly. |
| Dark Blade X | Knocks enemy away | no | The user launches a thin, tall, vertical slash of green energy toward the direction they are facing, which deals high damage and has a little knockback. |
| Dragon Trident X | Knocks enemy away | empty | This has a really short knockback, producing an effect almost like a stun. |
| Koko X | Knocks enemy away | empty | When released, a swift lightning projectile shoots out of the sword (does not have projectile mechanics), which damages and shocks any opponents hit by it, while also knocking them back slightly. |
| Oroshi X | Knocks enemy away | empty | The user dashes forward, grabs the opponent and shoots a ball of wind that deals slight knockback upon impact. |
| Slingshot X | Knocks enemy away | empty | The user fires a bomb that explodes and slightly knockbacks enemies that are near it. |
| Superhuman Z | Knocks enemy away | no | The user travels a decent amount of distance in any direction (can move in different directions while using the move), and if the user collides with an enemy, they will rapidly punch the target 20+ t… |
| Godhuman Z | Knocks enemy away | empty | This barrage ends with a punch that delivers brief knockback. |

### The number in the sentence is the blind duration; the stated stun is 1 second, which matches your tier (1)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Diamond C | Stun tier | 2 (medium) | The user uses their body to reflect concentrated light, releasing a large AoE blast of light and dealing medium damage while simultaneously blinding hit enemies for 3 seconds, while stunning them for… |

### Sentence is not about hitting several times (6)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Diamond V | Multi-hit | empty | The user creates a barrage of floating diamond mirrors in the air surrounding themselves. |
| Sound Z | Multi-hit | empty | The user needs to press this key 3 times. |
| Portal C | Multi-hit | empty | Up until the portal lasts, the user, their allies and enemies can repeatedly go from the origin to the destination back and forth. |
| Spirit V | Multi-hit | empty | The two beams then merge, creating a large AoE frozen explosion, leaving behind a flurry of sparks and snowflakes. |
| Tiger X | Multi-hit | empty | The user creates and sends a large, powerful air-blade in the shape of a swirl with their legs, which is impelled at the cursor like a razor blade and slashes the target several times upon hitting, w… |
| Godhuman C | Multi-hit | empty | Upon colliding with an enemy, the user delivers a rapid punch that sends the enemy flying backward with knockback. |

### Multi-hit only on the held version (1)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Light X | Multi-hit | empty | This move can be held with the aforementioned hotkey, similar to the unawakened [X] move (multi-hit). |

### Sentence is not about this move moving the user (4)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Creation V | Moves the user | empty | Enemies are damaged and bounced away upon touching them, while the user phases through the pillars and teleports to another pillar upon contact. |
| Venom V | Moves the user | empty | The user also gains a jump boost, but their dash distance and walking speed are significantly reduced. |
| Gas V | Moves the user | empty | The user also leaves behind bluish smog when dashing or sky jumping. |
| Cursed Dual Katana Z | Moves the user | no | The user spins around, zooming their view out and forming a red and black tornado that stuns and damages targets that are near it. |

### Wording is about lifting/trapping, not pushing away (2)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Gas X | Knocks enemy away | empty | The user summons rings of violet gas and vapor around them to form a rotating cage of gas, flinging the target aggressively within the range and simultaneously suffocating them. |
| Gravity Blade X | Knocks enemy away | empty | The user reverses gravity and flings the target in the air, slashing them and dealing constant damage, before finally slamming them back into the ground. |

### Sentence is about the user, not the enemy (3)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Trident Z | Pulls enemy closer | empty | Upon hitting terrain, the user is pulled towards the trident. |
| Twin Hooks X | Pulls enemy closer | empty | Upon hitting an enemy, the user pulls themselves towards the target as a large dark spectral mammoth head with red glowing eyes appears behind them and rushes forward, launching the target into the a… |
| Death Step X | Pulls enemy closer | empty | The user pulls their left leg back and, upon releasing the move, kicks the air, creating a very fast wind bullet which explodes into an AoE wind blast upon contact with a solid surface or reaching it… |

### Cursor mention is incidental (3)

| Move | Field | Your value | Wiki sentence |
|---|---|---|---|
| Tushita X | Needs aiming | empty | This move has two separate slashes; if the player's cursor is facing a different direction after the first slash, they will slash in that direction instead of straight. |
| Flintlock X | Needs aiming | empty | (Cursor impact) |
| Electric Z | Needs aiming | empty | This can be aimed by holding a direction key on startup (i.e. |

## 5. Movesets that disagree with each other on Ken-break

The file keeps one record per key. For these moves the wiki gives a different answer for another moveset of the same item.

| Move | Moveset used | Breaks Ken there | Other movesets |
|---|---|---|---|
| Ice X | Moveset (V2) | yes | Moveset (V1): No |
| Sand Z | Moveset (V2) | yes | Moveset (V1): No |
| Dark X | Moveset (V2) | yes | Moveset (V1): No |
| Light X | Moveset (V2) | yes | Moveset (V1): no |
| Light V | Moveset (V2) | no | Moveset (V1): yes |
| Rubber Z | Moveset | no | Moveset (Transformed): yes |
| Rubber X | Moveset | no | Moveset (Transformed): yes |
| Rubber C | Moveset | no | Moveset (Transformed): yes |
| Magma F | Moveset (V2) | yes | Moveset (V1): no |
| Buddha Z | Moveset (V2) | yes | Moveset (V1): No |
| Phoenix C | Untransformed | yes | Transformed: No; Transformed: Yes |
| T-Rex Z | Moveset | no | Moveset (Transformed): yes |
| Venom F | Moveset | no | Moveset (Transformed): yes |
| Gas C | Moveset | yes | Moveset (Transformed): no |
| Tiger F | Moveset (Normal) | no | Moveset (Transformed - Blazing Form): yes; Moveset (Transformed): no |
| Kitsune Z | Moveset | no | Moveset (Transformed): yes |
| Kitsune X | Moveset | no | Moveset (Transformed): yes |
| Dark Blade X | Moveset (V2) | yes | Moveset (Slayer Skin): yes; Moveset (V1): no |

## 6. Moves with a held version on the wiki

`is_holdable` stays `false` by policy (routes use the tap version). These moves have a separate held description on the wiki, stored as `second_description` in the JSON.

Flame V, Love C, Creation F, Creation X, Portal F, Portal V, Lightning Z, Lightning V, Pain Z, Pain F, Pain X, Pain C, Pain V, Blizzard Z, Gravity F, Gravity C, Gravity V, Mammoth F, Dough X, Shadow C, Control Z, Gas F, Gas C, Spirit X, Tiger Z, Dragon Z, Dragon F, Dragon X, Magnet F, Magnet X, Magnet C, Cursed Dual Katana Z, Cursed Dual Katana X, Dark Blade Z, Dark Blade X, Dragonheart X, Fox Lamp X, Rengoku X, Dragonstorm Z, Dark Step C, Death Step Z, Death Step C, Electric Claw Z, Electric Claw X, Sharkman Karate C, Dragon Talon Z, Dragon Talon X, Godhuman X, Godhuman C

## 7. Fields the wiki pull flags changed in the engine

Six pull moves were filled as `is_projecting_enemy_closer: true` (Love C, Control C, Gas V, Magnet Z, Bisento X, Sanguine Art C). The engine's rule that a gun or non-ending projectile cannot follow a pull now rejects 10 archived combos, for example Control C → Dual Flintlock X and Sanguine Art C → Fox Lamp Z. Check those pulls first.

## 8. Merged from the BloxFruitsComboBuilder copy

On 2026-12-08 the hand edits in `BloxFruitsComboBuilder/move_characteristics.json` were merged into `data/` before the wiki fill. That copy was then removed: the app now always reads the shipped `data/move_characteristics.json`, from source and in the built app, so it is the only file to edit. Where both copies had a value, the BloxFruitsComboBuilder one was newer and won.

| Move | Field | data/ had | Merged value | What happened |
|---|---|---|---|---|
| Dark Dagger X | `is_starter` | true | false | replaced by other copy (newer) |
| Dark Dagger Z | `is_kenbreaking` | true | false | replaced by other copy (newer) |
| Dark Dagger Z | `is_starter` | true | false | replaced by other copy (newer) |
| Dark Dagger Z | `stun_strength` | 2 | 0 | replaced by other copy (newer) |
| Superhuman C | `can_catch_enemy_when_projected` | false | true | replaced by other copy (newer) |
| Superhuman X | `is_starter` | true | false | replaced by other copy (newer) |
| Superhuman X | `is_projectile` | false | true | replaced by other copy (newer) |
| Superhuman Z | `is_kenbreaking` | true | false | replaced by other copy (newer) |
| Superhuman Z | `is_starter` | true | false | replaced by other copy (newer) |
| Superhuman Z | `is_ender` | true | false | replaced by other copy (newer) |
| Tiger F | `is_starter` | false | true | replaced by other copy (newer) |
| Dark Dagger X | `stun_strength` | null | 1 | filled from other copy |
| Dark Dagger X | `can_catch_enemy_when_projected` | null | true | filled from other copy |
| Dark Dagger X | `is_projecting_self.bool` | null | true | filled from other copy |
| Dark Dagger X | `is_projecting_enemy_away` | null | false | filled from other copy |
| Dark Dagger X | `is_projecting_enemy_closer` | null | true | filled from other copy |
| Dark Dagger Z | `is_projecting_self.bool` | null | true | filled from other copy |
| Dark Dagger Z | `is_projecting_enemy_away` | null | true | filled from other copy |
| Ice V | `is_projecting_enemy_away` | false | false | kept data/ (other copy empty) |
| Ice V | `is_projectile` | false | false | kept data/ (other copy empty) |
| Superhuman C | `is_projecting_self.is_phase_enemy` | null | false | filled from other copy |
| Superhuman C | `is_projecting_enemy_away` | null | true | filled from other copy |
| Superhuman X | `is_projecting_self.bool` | null | false | filled from other copy |
| Superhuman X | `is_projecting_self.is_phase_enemy` | null | false | filled from other copy |
| Superhuman X | `is_projecting_enemy_away` | null | false | filled from other copy |
| Superhuman Z | `is_projecting_self.is_phase_enemy` | null | false | filled from other copy |
| Superhuman Z | `is_projecting_enemy_away` | null | false | filled from other copy |
| Superhuman Z | `is_projecting_enemy_closer` | null | false | filled from other copy |
| Tiger C | `can_catch_enemy_when_projected` | null | false | filled from other copy |
| Tiger C | `is_projecting_enemy_away` | null | false | filled from other copy |
| Tiger C | `is_projecting_enemy_closer` | null | false | filled from other copy |
| Tiger X | `is_starter` | null | false | filled from other copy |
| Tiger X | `is_projecting_enemy_away` | null | true | filled from other copy |
| Tiger Z | `is_starter` | null | false | filled from other copy |
| Tiger Z | `is_projecting_enemy_away` | null | true | filled from other copy |
| Tiger Z | `is_projectile` | null | true | filled from other copy |

### Ken-break flag and count disagree inside your own records

`ken_break_count` should be 1 when `is_kenbreaking` is true and 0 when it is false. These records do not match; they were left as they are.

| Move | `is_kenbreaking` | `ken_break_count` |
|---|---|---|
| Dragon F | false | 1 |
| Dark Blade Z | false | 1 |
| Dark Dagger Z | false | 1 |
| Fox Lamp Z | true | 0 |
| Fox Lamp X | true | 0 |
| Superhuman Z | false | 1 |
| Electric Claw Z | false | 1 |

## 9. No wiki entry

- Control V: no wiki move block for this key in tab 'Moveset (Base Mode)' (tabs: Moveset (Base Mode), Moveset (Dagger Mode), Moveset (Fist Mode)).

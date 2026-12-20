# The Complete Single-Source Compendium of Valorant Gameplay Mechanics (2025–2026 Meta)

This reference encyclopedia documents the low-level engine physics, aiming and ballistic rules, utility interactions, teamplay micro-tactics, macro round structures, and economic systems of competitive Valorant as of Season 2026 Act 6 (Patch 13.11, December 2026)1. It cross-references official Riot Games patch notes and netcode documentation—covering the Regen Shield (Patch 9.10), Ping & Smoke Overhaul (Patches 9.10–9.11), Recoil & Debuff Standardization (Patch 11.08), Bandit Sidearm (Patches 12.00 & 13.00), Shotgun & Rope Movement Nerfs (Patch 12.09), Outlaw Second-Shot Nerf (Patch 13.01), and the Warden 2x-Scope Rifle (Patches 13.06, 13.09 & 13.11)—with the verified frameworks, terminology, and VOD-review mistake diagnoses of eight leading Valorant coaches: Woohoojin, zasko III, CHARLATAN (@Charla7an, @Charla7anLive), w0rthyTV, Dopai, Slayerkey, OD26, and Konpeki3.

Every mechanic across Sections 1 through 9 follows a consistent six-part operational schema (Aliases, Underlying Rule / Engine Behavior, Optimal Execution, Decision Criteria, Common VOD-Review Mistakes, and Coach Sources & Terminology), separating permanent engine constants from patch-variable values marked with [PATCH FLAG]. Section 10 catalogs the twelve highest-frequency ranked VOD-review failure modes from Iron through Immortal and maps six substantive philosophical disagreements among these coaches. Where Riot Games does not publish an internal engine constant (such as exact fall-damage height onset meters or non-Spike audio distances), empirical community testing is labeled explicitly rather than stated as official specification.

## 1. Movement & Peeking Mechanics

Movement in Valorant governs bullet spread, lateral target speed across enemy screens, and exposure timing. Compared to Counter-Strike, Valorant combines slower maximum run speeds with faster ground deceleration and harsher bullet tagging, shifting optimal dueling toward perpendicular horizontal pathing, disciplined velocity cutoffs, and structured burst-movement cycles11.

### Acceleration, Deceleration & Deadzone Velocity Thresholds

Aliases: Deadzone speed, movement error cutoff, stop threshold.

Underlying Rule / Engine Behavior: Base running speed with a Melee equipped is a permanent constant of 6.75 m/s, with weapons, abilities, stances, and scopes applying multiplicative speed penalties14. Classic, Frenzy, Ghost, Stinger, and Spectre run at 5.73 m/s (85% of melee); Bulldog, Guardian, Phantom, Vandal, Warden (standard rifle mobility), Sheriff, Bandit, and Shorty run at 5.40 m/s (80%); Ares, Odin, and unscoped Operator run at 5.13 m/s; Bucky and Judge run at 5.06 m/s; Marshal runs at 6.075 m/s unscoped and 5.468 m/s (90%) scoped; and Liquipedia lists the Outlaw at 4.32 m/s15. [PATCH FLAG: Patches 0.50 & 3.0] Weapons fire with full standing accuracy once velocity drops below the deadzone threshold: 27.5% of maximum equipped weapon speed for standard firearms (1.485 m/s for rifles) and 15% for a scoped Operator (0.554 m/s, since scoped Operator run speed is 72% of 5.13 m/s = 3.694 m/s)14. Patch 0.50 permanently eliminated the intermediate "walking accuracy" transition state during run-to-stop deceleration, so firing prior to crossing the 27.5% cutoff incurs full running inaccuracy28.

Optimal Execution: Approach contested corners strictly perpendicular to the enemy's sightline using only A or D—never W or S—so 100% of your movement vector translates into lateral screen speed29. Take 2–3 steps behind cover before clearing the wall edge so you swing out at full velocity rather than mid-acceleration, then bring velocity cleanly below 27.5% before pulling the trigger29.

Decision Criteria: Build full perpendicular running speed whenever swinging contested lanes or Operator holds. Avoid running into corners only when stealthing for lurk timing or slow-slicing an angle where you hold clear angle advantage29.

Common VOD-Review Mistakes: Pressing W+A or W+D diagonally into an angle (geometrically reducing perpendicular screen speed to roughly 70% and making your head trivial to track)29, or firing 1–3 frames before velocity dips under 27.5%—spotted immediately by blue "movement error" spikes on the in-game Shooting Error Graph13.

Coach Sources & Terminology: Woohoojin popularized auditing blue movement-error spikes on the Shooting Error Graph throughout Movement Mastery31; w0rthyTV formalizes clean stopping discipline as the M.A.S.S. Protocol (Move–Aim–Stop–Shoot)33; Charla7an drills pure A/D horizontal swinging in How to Get INSANE MOVEMENT35.

### Deadzoning vs. Counter-Strafing vs. Release-to-Stop

Aliases: Tap-strafing, A-D reversal, CS counter-strafe.

Underlying Rule / Engine Behavior: Three distinct stopping inputs operate across the same deceleration curve36. Release-to-stop lifts off A or D and relies on Valorant's high ground friction; Counter-strafing releases A and briefly taps D to cancel momentum; Deadzoning releases A while immediately pressing and holding D, firing a single accurate bullet as velocity passes through zero between −27.5% and +27.5%36. Riot does not publish official tick-by-tick deceleration tables, but community 128-tick replay and 120 FPS frame tests on a Vandal measure ~18 ticks (~140 ms) to full zero velocity and ~13 ticks (~102 ms) to accuracy via key release versus ~14 ticks (~109 ms) to zero and ~10 ticks (~78 ms) to accuracy via a frame-perfect counter-strafe—a practical margin of roughly 9–23 ms to accuracy (up to ~31–33 ms to a full stop), leaving an ~75 ms accurate window before counter-acceleration turns inaccurate past ~183 ms37.

Optimal Execution:

Deadzoning: Hold A, then seamlessly release A while pressing and holding D (without overlapping both keys simultaneously), firing exactly one shot inside the zero-crossing before accelerating right36.

Bursting (Release-to-Stop or Counter-Strafe): Strafe laterally with A, release A cleanly (or crisply tap D if carrying ingrained CS2 muscle memory), confirm alignment once velocity drops under 27.5%, fire a 2-bullet burst, and immediately initiate your next strafe36.

Decision Criteria: Deploy deadzoning for long-range cover pokes, pre-firing common spots, and challenging snipers where stationary time must stay minimal36. Use release-to-stop (or counter-strafing only if already automatic from CS) for standard 2-bullet bursts and committed sprays. Do not force tap counter-strafing from scratch if you have no CS background—slightly over-holding the opposite key accelerates you out of deadzone accuracy for a sub-25 ms theoretical gain36.

Common VOD-Review Mistakes: Pressing A and D simultaneously to brake (creating stiff overlaps and delayed resets)35; firing 2–3 bullets during a single deadzone pass (shots 2 and 3 fire past 27.5% velocity); or deadzoning at 5 meters where a committed burst or spray wins faster36.

Coach Sources & Terminology: Woohoojin built tiered Beginner/Intermediate/Expert Deadzone Benchmarks in the Practice Range32; Konpeki details four targeted scenarios where counter-strafing remains beneficial (Jiggle Peeks, Slicing the Pie, Flicks + Strafes, and Scoped Weapons)41.

### Strafe-Shoot-Strafe (Bursting) & Movement Aiming (Mirroring vs. Anti-Mirroring)

Aliases: 2SS (Two-Strafe Slayer), burst-strafing, overaiming, strafe-aiming.

Underlying Rule / Engine Behavior: Firing a 2-bullet rifle burst keeps both shots inside the protected pre-yaw-switch accuracy window ([PATCH FLAG: Patch 11.08] protected bullets raised to 6 on Vandal and 8 on Phantom)42. Strafing between bursts fills the 0.35–0.375 s gun recovery reset43 while sliding your head laterally at 5.40 m/s (~38°/s angular velocity at 10 m)13. Movement aiming blends keyboard strafing with mouse input to align the head: Mirroring moves in the same screen direction as a strafing target (dropping relative velocity near zero for trivial aim, while giving the enemy the exact same easy shot), whereas Anti-Mirroring moves opposite to the enemy's strafe (maximizing angular velocity to dodge shots at the cost of harder mouse tracking)44.

Optimal Execution: Begin strafing laterally as you spot a mid-to-long-range opponent, aligning your crosshair with combined mouse micro-correction and body movement; stop cleanly, fire 2 bullets at head height, then strafe 2–3 full steps while recoil resets and micro-adjust onto their shifted position for burst #239. Vary strafe lengths and occasionally extend twice in the same direction to disrupt enemy rhythm prediction45.

Decision Criteria: Default to strafe-bursting at 15 m+, whenever fighting multiple visible targets, or after missing shot 1. Apply mirroring when holding an HP advantage to guarantee a lethal finish; use anti-mirroring or extended unidirectional strafes when low HP or dodging an active duel45. Abandon burst-strafing and commit to a crouch-spray once you confirm a body tag inside ~5–15 m against an isolated target49.

Common VOD-Review Mistakes: Robotic equal-length A–D–A–D metronome shuffling where enemies hold still and wait for your head to re-enter their crosshair; shuffling only 10–15 cm (barely moving the hitbox)31; or automatically burst-strafing when stopping decisively once would end the fight in under 300 ms51.

Coach Sources & Terminology: Slayerkey coaches the 2SS (Two-Strafe Slayer) (2-burst -> strafe -> 2-burst) for ~80% of Vandal/Phantom fights up to Ascendant39; Woohoojin designed the Overaim Drill (placing the crosshair past the target while strafing away so body movement carries it onto the head) specifically to break static low-elo freezing31; Dopai's 2026 analyses of top Radiants (ion2x, florescent) counter that mechanical burst-strafing becomes overrated once decisive stopping and aim confirmation outpace it52.

### Wide Swing & Poppin Swing

Aliases: Wide peek, extended swing, full-commit swing.

Underlying Rule / Engine Behavior: A wide swing moves perpendicularly past cover at full 5.40 m/s rifle speed well past an angle holder's tight crosshair placement, combining 40–70 ms average Peeker's Advantage with forced horizontal tracking29. The Poppin Swing extends that horizontal A or D hold for an extra ~0.2–0.4 s past standard wide-swing depth, exploiting high-elo holders who instinctively arrest their mouse and fire where a normal wide swing halts11.

Optimal Execution: Position back from the wall when space allows, pre-aim head level through cover, press pure A or D at full speed past the expected hold offset, smoothly track the defender's head during the extended slide, and halt to burst cleanly once their premature shot whiffs29.

Decision Criteria: Wide swing when contesting a confirmed single defender holding tight, trading a teammate, or swinging off flashes/audio cues. Use a Poppin Swing specifically against disciplined Diamond–Radiant holders who fire on initial sight57. Never wide swing or Poppin swing into multi-angle sites, crossfires, or an un-flashed Operator60.

Common VOD-Review Mistakes: Poppin swinging in Iron–Gold lobbies where slower body-level aimers simply spray late as you slide across their bullets; swinging wide before clearing close pockets; or holding W+A/W+D diagonally during the swing29.

Coach Sources & Terminology: Woohoojin and Konpeki categorize Poppin Swings as conditioning counters to tight holders61; OD26 breaks down deliberate swing selection in Learn How To SWING62.

### Tight / Short Peek & Ferrari Peek

Aliases: Micro-peek, close peek, running-headshot illusion.

Underlying Rule / Engine Behavior: A tight/short peek breaks cover by only centimeters to isolate a single slice of an angle before halting or snapping back. A Ferrari Peek is not a hidden speed state—it occurs when a peeker hits full perpendicular run speed behind cover (2-step run-up), crosses below the 27.5% deadzone threshold with exact pre-aim, and delivers an instant first-bullet headshot; Riot's technical netcode team explains that the 7.8125 ms interpolation desync between movement and damage packets plus stop-animation blending makes this appear like a mid-run headshot on the victim's screen56.

Optimal Execution: For a tight peek, pre-aim the exact spot through the wall, tap A/D just past the seam to expose only that single angle, fire a deadzone tap or 2-round burst, and step back behind cover. For a Ferrari peek, take 2 full perpendicular steps behind cover to hit 5.40 m/s, maintain locked head-height pre-aim on a known stationary spot, stop instantaneously on visual contact, and click29.

Decision Criteria: Chain tight peeks when clearing multi-angle sites systematically from angle advantage. Execute a Ferrari peek when possessing concrete info on a stationary defender holding a common angle. Never tight peek into an Operator or shotgun holding flush on the corner edge.

Common VOD-Review Mistakes: Tight-peeking while hugging the wall at severe angle disadvantage (exposing your shoulder well before your camera clears cover)64; or attempting blind Ferrari peeks without pre-aimed crosshair placement30.

Coach Sources & Terminology: Charla7an contrasts chained tight peeks with single wide swings in How to Get INSANE MOVEMENT35; zasko III emphasizes decisive clean stops over anxious post-peek stutter-stepping51.

### Jiggle Peek & Jump Spot / Air-Strafe Jump Peek

Aliases: Shoulder peek, info jiggle, jump peek, knife jump-spot.

Underlying Rule / Engine Behavior: A jiggle peek executes quick 20–40 cm A–D shoulder flashes at a corner edge to gather vision or bait shots without exposing the chest to 72.5% bullet tagging13. Because Valorant emits no footstep audio during the first 1–2 rapid steps, tight jiggle peeks are completely silent48. A jump spot (air-strafe jump peek) leaps at knife speed (6.75 m/s) off a corner and bends mid-air back behind cover by releasing W, holding the return strafe key (A or D), and smoothly sweeping the camera 90°–180° back toward safety67. A silent jump spot adds Crouch immediately before jumping and uncrouches mid-air, reducing apex height enough to eliminate landing sound69.

Optimal Execution:

Jiggle Peek: Stand slightly back from cover, tap D just until your outer shoulder clears the angle (optionally deadzoning 1 shot), and immediately snap back with A.

Air-Strafe Jump Spot: Equip Melee (or primary if close enemies can rush during the 1.0 s equip), run angled toward the corner, jump before clearing cover, release W, hold the return strafe key (A/D), and turn the mouse smoothly back into cover to arc out of sight67.

Decision Criteria: Jiggle peek to check common angles, bait sniper shots, or stall post-plant defuses safely without committing to a 50/50 fight71. Jump spot specifically against Operators, Outlaws, Chambers, or multi-man holds—especially paired with Regen Shield to absorb incidental chip damage73. Never jump spot with knife equipped if an enemy can swing within your 1.0 s rifle draw window, and never repeat an identical jump rhythm.

Common VOD-Review Mistakes: Holding W mid-air during a jump spot (canceling air-strafe curve and sailing straight into enemy crosshairs); over-exposing the torso during a jiggle and getting locked by 72.5% tagging26; or jump spotting without relaying enemy counts and utility sightings to teammates.

Coach Sources & Terminology: Community and high-elo guides emphasize silent crouch-uncrouch jump spotting and vertical-delta jiggle mixups (jiggling deep then swinging tight on uneven elevations like Bind B Long)48; zasko III warns against habitual "stutter-step" jiggles after committing to an actual peek51.

### Double / Triple Swing (Synchronized Peeking)

Aliases: Swing together, buddy swing, trade swing, double-peek.

Underlying Rule / Engine Behavior: Because rifles require 91 ms (Phantom) to 143 ms (Warden) between shots plus target-acquisition flick time and spray-transfer control74, two players breaking a corner within the same ~150 ms window at staggered depths (one wide, one tight) split a single defender's crosshair, virtually guaranteeing at least a 1-for-1 trade and heavily favoring a 2-for-0 win.

Optimal Execution: Stage side-by-side or offset behind cover (never stacked single-file in one bullet trajectory); synchronize via verbal countdown or contact call; Player A swings wide to drag the holder's crosshair outward while Player B swings tight immediately behind so both weapons engage simultaneously60.

Decision Criteria: Mandatory in 2v1/3v2 man-advantages, retakes against isolated post-plant pockets, and breaking Operators without utility76. Avoid tightly grouped double swings down narrow hallways against a Phantom, Judge, Odin, or live flash/molly without staggered depth.

Common VOD-Review Mistakes: "Consecutive peeking" (Player B waits 1.5 seconds until Player A dies, handing the enemy two clean 1v1s)76; running single-file into collat sprays or Operator doubles60; or Player A stopping right in front of Player B's barrel and blocking both vision and retreat75.

Coach Sources & Terminology: Slayerkey insists on pairing teammates to avoid dry 50/50s77; OD26 (Learn How To SWING) and Dopai routinely flag staggered solo peeking during retakes as a primary ranked throw62.

### Crouch Peek & Walk Peek

Aliases: Crab peek, shift peek, slow-clear.

Underlying Rule / Engine Behavior: A crouch peek drops standing head height (188 cm) by ~30–40 cm right at the stop point78. [PATCH FLAG: Patches 9.10 & 12.09] Crouch-moving inaccuracy jumped 0.1 >>> 0.5 on all pistols except Shorty (Patch 9.10) and 0.05 >>> 0.5 on all shotguns (Patch 12.09), alongside 0.8 crouch-moving error on rifles (Patch 2.02)—meaning moving while crouched is unreliable past point-blank4. A walk peek holds Shift (~50% run speed, 100% silent)13. [PATCH FLAG: Patch 9.10] Walking inaccuracy increased on Rifles (2 >>> 3), Classic/Ghost (0.84 >>> 1.1), and Machine Guns (2.4 >>> 3), punishing walk-spraying at range4.

Optimal Execution: For a crouch peek, swing perpendicularly at full run speed first and tap Crouch only as you halt to fire—never crawl around cover pre-crouched. For a walk peek, slow-clear exclusively when holding clear angle advantage (far from the pivot wall) with pre-aim locked tight on the corner edge29.

Decision Criteria: Deploy crouch peeks sparingly in Ascendant–Radiant lobbies against disciplined head-level holders79; avoid them in Iron–Platinum where body-level aimers receive free headshots when you duck67. Walk peek only during stealth lurks/clutches when holding angle advantage—never walk peek at angle disadvantage29.

Common VOD-Review Mistakes: Shift-walking around tight corners at angle disadvantage (showing half your torso in slow motion before seeing the defender)30; or crab-walking pre-crouched around corners.

Coach Sources & Terminology: w0rthyTV teaches direct counters to crouchers (How To Beat Crouching Players)83; Charla7an and Woohoojin prohibit walk-peeking angles lacking perspective advantage30.

### Silent Walking, Silent Dropping & Fall-Damage Thresholds

Aliases: Shift-walking, crouch-uncrouch silent drop, noise masking.

Underlying Rule / Engine Behavior: Holding Walk (~50% speed) silences footsteps completely13. Running displays a white minimap ring representing audible reach (~35 m, matching Spike blast radius)84, except on the first 1–2 micro-steps48. Silent dropping / silent jumping leverages how landing audio evaluates vertical fall distance: crouching before stepping off a ledge (or crouching -> jumping -> uncrouching mid-air) lowers starting elevation so flat jumps and moderate drops land silently69. Extreme drops always produce landing sound and inflict fall damage directly to base HP, bypassing Light, Heavy, and Regen Shields entirely87. (Evidence caveat: Riot does not publish official meter constants for fall-damage onset; player testing indicates evaluation from airborne vertical delta between launch and landing, which causes jumping immediately before Omen/Yoru teleports to still inflict fall damage upon landing89, while Jett's Drift and timed Raze satchels reset fall velocity90.)

Optimal Execution:

Silent Jump / Moderate Drop: Hold Crouch, jump or step off the ledge, immediately release Crouch mid-air, and land silently standing69.

Masking High Drops: On drops too tall to silence (e.g., Haven A Heaven), fire a single shot or time your impact with teammate gunfire, explosions, or Brimstone's Orbital Strike to mask the landing thud66.

Stealth Rotation Boundary: Sprint at knife speed until the outer edge of your white minimap ring nears contested territory, then hold Walk84.

Decision Criteria: Silent drop in clutches and lurks whenever opponents hold audio cues to time their peek (such as waiting for a heaven drop before swinging)91. Never shift-walk through cleared safe territory while teammates need fast rotation support84.

Common VOD-Review Mistakes: Shift-walking all the way from spawn (arriving too late to trade or defuse); accidentally clipping a contested zone with one loud running step; or eating 15–20 HP of avoidable fall damage that makes long-range Sheriff headshots (145) or Phantom/Outlaw hits (140) lethal through Heavy Armor90.

Coach Sources & Terminology: Konpeki teaches concise Silent Drop mechanics (MASTER Silent Drop in 30 Seconds)92; OD26 highlights unnecessary sound leaks and over-walking in VOD reviews.

### Bunny Hopping (Utility & Engine Limits) & Air Strafing

Aliases: Bhopping, scroll-wheel jumping, air-control strafing.

Underlying Rule / Engine Behavior: Valorant caps airborne horizontal velocity so bunny hopping does not outrun standard knife sprinting (6.75 m/s) over flat ground. Its true utility is momentum preservation and hazard mitigation: chaining timed scroll-wheel jumps with smooth air-strafes (A + left mouse sweep / D + right mouse sweep, releasing W) minimizes ground-contact ticks across Sage Slow Orbs, damaging mollies (120 jump height clearance since Patch 0.50), and Vyse Razorvines, and preserves momentum while checking Cypher cams or deploying abilities mid-rotate28. [PATCH FLAG: Patch 12.09] Jumping with Neon's High Gear active no longer grants any airborne speed bonus (air speed now matches standard melee speed)7.

Optimal Execution: Bind secondary Jump to Mouse Wheel Down. Build knife speed, jump, release W, press A while smoothly turning left, scroll on the exact landing tick, swap to D turning right, and repeat smoothly.

Decision Criteria: Bunny hop across Sage Slow Orbs (reducing slow ticks and glass audio), damaging mollies, and safe rotation utility checks93. Never bunny hop into contested angles with a gun—jump spread is punishing across rifles, pistols, and post-Patch 12.09 shotguns (4.0 jump spread)7.

Common VOD-Review Mistakes: Mindlessly bhopping with a knife through unchecked Mid lanes and dying mid-air; or holding W while air-strafing, which cancels lateral curve control.

Coach Sources & Terminology: zasko III covers scroll-wheel binds and directional bhop execution94; Konpeki and Sero frame bhopping strictly as a niche utility-evasion tool67.

### Rope / Zipline Movement, Accuracy & Silent Attach

Aliases: Ascenders, vertical jiggling, rope silent-drop.

Underlying Rule / Engine Behavior: Ascender ropes move players at approximately Operator running speed (~5.13 m/s) with near-instant acceleration and deceleration, enabling sharp vertical jiggles95. Attaching while holding Walk or Crouch is silent; holding Walk while climbing/descending keeps traversal silent at lower speed. Shooting accuracy on ropes is heavily penalized: [PATCH FLAG: Patches 6.11 & 12.09] Bulldog min rope spread is 1.3, Spectre/Stinger min rope spread is 0.65, and Patch 12.09 drastically nerfed all shotgun rope spread (standing 0.075 >>> 0.75, walking 0.09 >>> 1.5, running 0.1 >>> 3.0)7.

Optimal Execution:

Silent Rope Drop: Descend a vertical rope by falling and pressing Interact (F) while holding Walk right above the floor to catch the rope silently, then releasing F at ground level for zero drop audio70.

Silent Horizontal Rope Catch: Combine a crouch-jump-uncrouch silent jump with Walk + F mid-air to attach to horizontal ziplines (e.g., Icebox A Belt) without making sound70.

Decision Criteria: Use silent rope drops to reposition vertically without alerting enemies. Avoid taking mid-range rifle or shotgun duels while attached to ropes—especially post-Patch 12.097.

Common VOD-Review Mistakes: Zipping loudly down ropes at full speed during stealth flanks; or swinging into full gunfights while hanging on ropes despite heavy spread penalties7.

Coach Sources & Terminology: Konpeki teaches dedicated Silent Drop on Ropes tech99.

### Bullet Tagging (Slow-on-Hit) & Equip / Pull-Out Animation Times

Aliases: Hit-stun, tag slow, pullout delay, knife-out syndrome.

Underlying Rule / Engine Behavior: Tagging applies a steep movement slow whenever bullets land. [PATCH FLAG: Patches 3.0 & 11.08] Standard direct-hit tagging slows movement speed by 72.5% (adjusted from 75% in Patch 3.0)14. Exceptions include shotguns firing beyond 10 m (30% slow smoothing off over 0.5 s)21, Killjoy's Turret ([PATCH FLAG: Patch 11.08] buffed 29.5% >>> 50% slow per bullet)6, and wall-penetration hits (which apply softer tagging than unobstructed hits, matching the lighter wallbang tag Iso receives when his Double Tap shield breaks)101. Verified equip times lock firing after swapping from knife or utility: Classic, Shorty, Ghost, Bandit = 0.75 s; Frenzy, Guardian, Phantom, Vandal, Warden = 1.0 s (Warden also supports 0.6 s fast / 0.2 s instant contexts); Marshal, Odin = 1.25 s; Operator = 1.5 s3. [PATCH FLAG: Patch 11.08] Standardized Combat Stims (Brimstone Stim Beacon, KAY/O NULL/CMD, Reyna Empress) speed up weapon draw time by 10% (0.9x multiplier)6. [PATCH FLAG: Patch 13.01] Iso equips his weapon instantaneously after unequipping Double Tap10.

Optimal Execution: Re-equip your primary weapon at least 1.0–1.5 s before reaching any live sightline. In mid-range rifle fights, read hit confirmation immediately: once you tag an opponent (slowing them 72.5%), convert the kill via controlled follow-up burst or crouch-spray49. If you get tagged in open space, abandon sprinting for distant cover—stop cleanly and take the fight immediately110.

Decision Criteria: Equip Melee only inside space 100% cleared by teammates or utility where enemies cannot appear within 1.0–1.5 s. Avoid compulsive quick-switching with slow-equip snipers (Operator 1.5 s)107.

Common VOD-Review Mistakes: Walking around corners holding utility or Melee; trying to sprint away across open space while tagged 72.5% instead of returning fire110; or quick-switching mid-rotation right as an enemy swings on timing.

Coach Sources & Terminology: Woohoojin ties mid-range crouch-spray commitment directly to confirming a tag49; Charla7an, OD26, and Konpeki rank dying with utility or knife equipped among the highest-frequency avoidable ranked deaths111.

### Section 1 Quick-Reference: Peek Type & Movement Decision Matrix

| Peek / Movement Technique | Speed / Audio Profile | Primary Purpose | Ideal Situation | Fatal Mistake / When NOT to Use |
| --- | --- | --- | --- | --- |
| Deadzone Peek | Full speed -> 0-crossing (<27.5%) -> reverse; silent if 1–2 steps26 | Single-bullet accurate poke with minimal exposure | Long-range duels, pre-firing common angles, peeking snipers36 | Firing 2–3 bullets (shots 2–3 fire past 27.5% velocity) |
| Wide Swing | Full perpendicular run (5.40 m/s rifle); loud past 2 steps25 | Break tight crosshair placement; maximize Peeker's Advantage | Isolated 1v1s, trading teammates, swinging off flashes/cues29 | Swinging into multi-angle sites, crossfires, or Operators |
| Poppin Swing | Extended full-speed strafe (+0.2–0.4 s hold)57 | Bait and out-time high-elo first-shot clicks | Against disciplined Diamond–Radiant holders on common angles57 | Low-elo lobbies (running straight into delayed body sprays) |
| Tight / Short Peek | Brief tap past corner; silent on 1–2 micro-steps48 | Isolate one angle at a time ("slicing the pie") | Clearing deep sites systematically with angle advantage30 | Hugging the wall at angle disadvantage; peeking tight Ops |
| Ferrari Peek | 2-step run-up -> instant stop + headshot29 | Exploit 40–70 ms Peeker's Advantage + interp desync56 | Pre-aiming known stationary defenders on common angles | Blind peeks without exact pre-aimed head location |
| Jiggle / Jump Spot | 20–40 cm A-D arc or knife air-strafe (6.75 m/s)13 | Safe info gathering; bait Operator/Outlaw shots72 | Checking Op lines, stalling post-plant defuse71 | Holding W mid-air; over-exposing chest to 72.5% tagging26 |
| Double Swing | Dual synchronized swings (1 wide, 1 tight)60 | Overwhelm single crosshair; guarantee trade | Man-advantage (2v1), retaking pockets, breaking Ops76 | Running single-file (collat risk) or peeking 1.5 s apart75 |
| Crouch Peek | Full run -> crouch at stop (drops head ~30–40 cm)79 | Duck under disciplined head-level pre-aim | High-elo duels against crisp head-level holders79 | Iron–Platinum lobbies (crouching directly into chest aim)67 |
| Walk Peek | ~50% run speed; 100% silent13 | Stealth clearing without sound cues | Lurks/clutches only with strong angle advantage30 | Angle disadvantage (enemy sees shoulder before you see them)82 |
| Silent Drop / Rope | Crouch -> jump/drop -> uncrouch; or Walk + F catch69 | Drop vertical elevation silently | Clutches when enemy holds drop audio cue91 | Fighting while on ropes (nerfed spread; shotguns gutted in 12.09)7 |

## 2. Aiming, Crosshair Placement & Gunfight Hygiene

Because a single Vandal, Guardian, or Warden headshot terminates a duel instantaneously74, aim consistency depends far more on pre-aimed crosshair placement, target confirmation, and range-appropriate firing cadence than raw flick speed. Calculating first-shot spread cone radii () reveals exactly where hip-fire randomness begins overriding pixel-perfect crosshair placement25.

### Target Confirmation

Aliases: Confirming before clicking, anti-rush aiming, click timing.

Underlying Rule / Engine Behavior: Target confirmation is the perceptual checkpoint verifying that your reticle physically overlaps the enemy's head hitbox prior to firing bullet 1. Because average human visual reaction time sits near ~247 ms56 and rifle recoil recovery runs 0.35–0.375 s43, clicking 30 ms prematurely burns the highest-accuracy first bullet, triggers spread bloom, and lengthens total time-to-kill far more than spending an extra 40–60 ms confirming alignment113.

Optimal Execution: Follow a clean active-peek rhythm: Peek -> Acquire target -> Stop moving -> Micro-adjust onto head -> Visually confirm crosshair-on-head -> Click115. Lock visual attention on the enemy's head rather than staring stiffly at your own reticle during the micro-correction, firing the instant the two converge113.

Decision Criteria: Enforce strict target confirmation at 15 m+, with high-punishment semi-autos (Bandit, Sheriff, Guardian), and throughout low-to-mid elo lobbies where opponents rarely punish an extra 50 ms of composure113. The key exception is holding a pre-placed off-angle passively, where pausing to re-adjust loses the click-timing edge—instead, click the moment the head enters your stationary reticle82.

Common VOD-Review Mistakes: "Shooting on sight" (clicking left mouse button the instant pixels change while your crosshair still sits off-target, gambling on an in-click flick)113; or swinging to the opposite extreme of sluggish "calm aim" hesitation where you take 600 ms in Diamond–Immortal lobbies and die before firing116.

Coach Sources & Terminology: zasko III centers his 1-on-1 mechanical reviews on eliminating rushed shots (You'll Never RUSH Your Shots Again, End Your Gunfights In 300ms) while explicitly critiquing slow "calm aim" misconceptions (why "calm aim" is the biggest lie in valorant)65; he trains progressive micro-adjustment speed via Tayden's Reflex Micro Flick (250ms) on KovaaK's targeting 75–85%+ accuracy51.

### Passive Aim vs. Active Aim vs. Flicking & Micro-Adjustments

Aliases: Crosshair-placement clicking, reactive tracking, compound arm/wrist aiming.

Underlying Rule / Engine Behavior: Aiming splits into three distinct motor modes: Passive Aim relies on pre-positioned crosshair placement so minimal or zero mouse motion is required (pure click-timing); Active Aim dynamically moves the crosshair to trace angles, adjust across elevation shifts, and track movers; Flicking & Micro-Adjustments combine a rapid gross arm/wrist swipe (ideally landing on target or slightly under-flicking) with a fine fingertip/wrist micro-adjustment onto the ~14–18 cm head hitbox55. Valorant heavily favors moderate-to-low sensitivities—community and coaching consensus typically recommends 200–400 eDPI (DPI × in-game sensitivity; zasko III plays at 160 eDPI [0.2 × 800], OD26 plays at 240–312 eDPI [0.3–0.39 × 800]) because duels hinge on tiny head micro-adjustments rather than rapid 180° turns121.

Optimal Execution: Use passive aim when holding an off-angle with an accurate read on enemy swing width—keep grip tension relaxed, maintain peripheral focus on the crosshair, and click cleanly as the target crosses82. Use active aim via smooth compound arm-and-wrist motion when clearing corners, tracking strafers, or transferring across targets120. For flicks, snap quickly toward the target, decelerate smoothly without wrist tremor ("shaky aim"), micro-adjust cleanly, and click55.

Decision Criteria: Rely on passive aim on off-angles and read swings; switch immediately into active micro-adjustments whenever an opponent stops short, crouches, or jumps. Treat large flicks purely as emergency recovery tools, never as a substitute for disciplined pre-aim125.

Common VOD-Review Mistakes: Trying to drag your crosshair after an enemy crossing a held angle before taking your first click-timed shot82; running excessively high sensitivity (500–1,200+ eDPI) that destabilizes head-level micro-adjustments125; or repeatedly tapping beside the head without completing the final micro-adjustment30.

Coach Sources & Terminology: Charla7an separates pre-aiming from active aim in his O.F.A. (One For All) routine and Crosshair Placement Guide, stressing accuracy before speed120; zasko III advises holding off-angles with zero initial mouse drift—click-time first, then step behind cover82; Woohoojin's Voltaic x WHJ routine isolates micro-corrections (VT 1w2ts Smallflicks VALORANT)129.

### Crosshair Placement (Head Level, Horizontal Offset & Elevation)

Aliases: Head-height landmarks, wall gap, swing-width adjustment.

Underlying Rule / Engine Behavior: Game-file measurements place a standing agent's head at 188 cm off the floor, aligning closely with standardized architectural trims, Radianite crate tops, doorway seams, and standing teammates' heads on flat ground78. Because human visual reaction time averages ~200–250 ms37 and a wide-swinging rifler moves at 5.40 m/s25, placing your crosshair 1 pixel off a corner ensures a running opponent travels ~1.1–1.35 meters past your reticle before your shot registers.

Optimal Execution: Anchor vertical aim strictly to true head height—above the neck/collarbone—using wall seams and boxes as constant height cues, pre-tilting vertically whenever traversing ramps, stairs, or Heaven/Rafter elevations77. Calibrate horizontal gap dynamically from audio reads: if enemies are running/loud, hold wide (~1–1.5 player widths off the corner) so they run directly into your crosshair; if enemies are silent/lurking, pull your crosshair tighter toward the edge117.

Decision Criteria: Hold wide by default on defense against loud executes, Duelist entries, and wide-swingers. Pull tight only when holding Operators on narrow slivers, expecting a slow-walk lurk, or holding deep off-angles where attackers slow-slice cover117.

Common VOD-Review Mistakes: Aiming at neck/chest level (producing chronic 120-damage deaths)130; holding 1 pixel tight to corners so every wide swing flies past your reticle82; dropping the crosshair toward the floor while rotating114; and forgetting vertical compensation on elevation deltas.

Coach Sources & Terminology: Slayerkey summarizes both errors bluntly: "The neck is not the head. The head is the head," and "No human has a 1 pixel reaction time. Hold wider, way wider than you'd expect"130; Charla7an teaches head-height landmark drills in How to Get PERFECT Crosshair Placement120; zasko III maps hold gap directly to enemy audio cues (loud = wide, silent = close)117.

### Slicing the Pie vs. Angle Tracing / Pre-Aiming Through Walls

Aliases: Corner tracking, pre-aiming, micro-clearing.

Underlying Rule / Engine Behavior: Clearing defended terrain relies on two complementary crosshair techniques. Pre-Aiming Through Walls (Slicing the Pie) positions your reticle through solid cover onto the exact anticipated defender location before stepping perpendicularly out one thin angular wedge at a time, eliminating reactive flicks when the spot clears30. Angle Tracing (Corner Tracking) glues the crosshair smoothly to the peeling edge of an intervening corner while strafing around it, continuously tracking newly revealed space along the arc131.

Optimal Execution: When clearing structured sites, map defensive pockets behind cover (Close Left -> Default Box -> Back Site -> Heaven), align at head height through the wall on Spot 1, step perpendicularly with A/D until Spot 1 clears, pause briefly to verify empty, snap through cover to Spot 2, and repeat30. When clearing unpredictable off-angles or curved halls where stopping six times is too slow, smoothly trace the peeling corner edge slightly wide at head height ready to click on contact131.

Decision Criteria: Use slicing the pie / pre-aiming for structured common-angle checks and deep site pockets30. Use angle tracing for close cubbies, curved corridors, and unknown off-angle sweeps. Never stare into a solid wall away from both the peeling corner and the next angle.

Common VOD-Review Mistakes: Swinging past three unchecked angles at once (dying to close pockets while looking back-site)30; staring into solid walls mid-peek and forcing panicked wide flicks133; or slicing corners while aiming chest-high.

Coach Sources & Terminology: zasko III breaks down both methods in How (And When) To ACTUALLY Trace Angles and How to clear angles FAST but PROPERLY125; Konpeki integrates counter-strafing with slicing the pie41.

### Gunfight Hygiene by Range (Close vs. Mid vs. Long-Range Decision Trees)

Aliases: Range-bracket firing rules, duel commitment rules.

Underlying Rule / Engine Behavior: As distance rises, enemy hitboxes shrink angularly while spread cones widen linearly (), dividing optimal rifle firing cadence into three practical brackets25. At close range (0–5 m, extending up to ~8–10 m), the target occupies a wide angle, making mobile spraying/run-and-gun and close crouch-sprays effective50. At mid range (~5–20 m), crisp 2-bullet bursts paired with strafing dominate, transitioning into a crouch-spray commitment only after landing a tag (triggering 72.5% slow) or when fighting an isolated enemy with zero escape cover49. At long range (20 m+), horizontal spray RNG overwhelms raw DPS, making deadzone taps and 2-bullet strafe-bursts (optionally ADS past 25–30 m) vastly superior71.

Optimal Execution: Gauge angle distance before swinging. Inside 5 m, stay mobile while spraying chest-to-head. At 10–15 m, open with a standing 2-bullet head burst; if shot 1 or 2 tags the body, drop into a controlled 4–6 bullet crouch-spray to finish immediately; if both bullets whiff cleanly, do not crouch—strafe and reset49. Past 20–25 m, avoid sprays beyond 2–3 bullets unless spamming smoke or a packed choke; rely on strafe-bursts or ADS taps71.

Decision Criteria: Commit to a spray inside 10 m, upon tagging an isolated enemy inside ~18 m, or when caught tagged out in the open49. Stay mobile with taps/bursts past 20 m, when multiple enemies can trade you, or after whiffing your opening burst49.

Common VOD-Review Mistakes: Using one static habit across all distances—crouch-spraying 40-meter duels137 or slow-tapping single Vandal bullets at 3 meters against a running SMG/Phantom71—and dropping into crouch before confirming shot 1 connected50.

Coach Sources & Terminology: Woohoojin codified this range-bracket tree in Your Movement is the Real Problem | Gunfight Hygiene and Gunfight Hygiene for Every Gun (later adding in his pinned note that high-elo duels demand greater contextual nuance)71; Slayerkey teaches 2SS as an updated execution backbone39; Dopai cautions high-elo players against letting rigid burst-strafe rules delay clean stops and spray finishes52.

### Recoil, Bloom, First-Shot Inaccuracy & Reset Timers

Aliases: FSA, yaw switch, protected bullets, tap efficiency, gun recovery time.

Underlying Rule / Engine Behavior: Gun accuracy blends five engine parameters: first-shot inaccuracy (FSA) (angular spread cone half-angle on bullet 1), vertical (pitch) climb, horizontal (yaw) RNG sway, gun recovery time (seconds for complete spread reset), and tap efficiency (resistance to inaccuracy buildup when refiring before full recovery—higher numbers yield crisper rapid tapping)6. Verified standing FSA cones tighten dramatically on ADS: Guardian 0.10° hip -> 0.00° ADS; Warden 0.15° hip -> 0.04° ADS; Phantom 0.20° hip (and 0.11° ADS in community weapon models); Vandal 0.25° hip -> 0.157° ADS; Bandit 0.275° hip; Ghost 0.30° hip; Classic 0.40° hip; Odin 0.80° hip; Operator 5.0° hip -> 0.00° scoped25. Because circular error area scales with , the Vandal's 0.25° hip-fire spread covers 56.25% more error area than the Phantom's 0.20°112.

Gun recovery and tap efficiency create distinct weapon rhythms: Vandal recovers in 0.375 s with Tap Efficiency 6, whereas Phantom recovers faster (0.35 s) but with lower Tap Efficiency (4), explaining why rapid Vandal tapping stays tighter than Phantom tapping43. Guardian recovers in 0.35 s (0.2925 s after 3 bullets)143, and [PATCH FLAG: Patch 13.00] Bandit recovery dropped 0.45 s >>> 0.40 s, Tap Efficiency rose 3 >>> 4, and max downward pitch recoil fell 4 >>> 39. [PATCH FLAG: Patch 11.08] Riot overhauled rifle and SMG spray predictability: Bulldog, Phantom, and Vandal yaw switch time lengthened 0.37 s >>> 0.60 s (more time to counteract horizontal flips), switch chance rose 6% >>> 10%, and protected bullet count (shots fired before random yaw flips can begin) increased on Phantom (6 >>> 8), Vandal (4 >>> 6), and Spectre (4 >>> 5, yaw time 0.18 s >>> 0.28 s, Tap Efficiency 2 >>> 3), while Stinger full-auto spread widened 1.3 >>> 1.5 (ramping after 6 bullets instead of 7)6. [PATCH FLAG: Patch 13.09] Warden follow-up spread tightened on bullet 2 (0.25 >>> 0.20) and bullet 3 (0.60 >>> 0.50)145. [PATCH FLAG: Patch 9.10] Movement inaccuracies increased globally on Rifles (2 -> 3 walk, 5 -> 6 run), Machine Guns (2.4 -> 3 walk, 6 -> 6.5 run), Classic/Ghost (0.84 -> 1.1 walk, 2 -> 2.3 run), and crouch-move (0.1 -> 0.5 across all pistols except Shorty)4.

Optimal Execution: Keep mid-range rifle bursts inside the protected bullet window (2–4 shots on Vandal, up to 6–8 on Phantom post-Patch 11.08), pulling vertically downward first and visually tracking your rifle barrel sway after bullet 6–8 to mirror horizontal yaw shifts rather than memorizing fixed CS patterns6. Match your strafe pause between bursts cleanly to the ~0.35–0.40 s reset clock43.

Decision Criteria: Utilize the full 6–8 protected spray window inside 0–15 m, through smokes, or on penetrable walls. Reset recoil via strafing before bullet 6 on Vandal whenever fighting past ~18 m42.

Common VOD-Review Mistakes: Tapping faster than gun recovery (e.g., ~175+ BPM on Vandal), silently accruing full-spray bloom despite single-clicking146; committing to 15-bullet RNG sprays at 25 m+; or clicking before movement spread clears.

Coach Sources & Terminology: Konpeki analyzes exact first-shot accuracy, tap efficiency, and recoil RNG in ALL Valorant Gun Mechanics in 33 Minutes and How to Beat Valorant's RNG147.

### ADS vs. Hip-Fire Trade-Offs

Aliases: Aiming down sights, scoping, zoom firing.

Underlying Rule / Engine Behavior: Aiming Down Sights trades movement speed, peripheral FOV, and (on most automatic rifles/SMGs) fire rate for magnification, tighter FSA, reduced recoil, and crosshair-follows-recoil tracking74. On Phantom, 1.25x ADS lowers fire rate 11.0 -> 9.9 RPS (-10%)18; on Vandal, 1.25x ADS lowers fire rate 9.75 -> 8.32 RPS (-14.7%) while tightening FSA 0.25° -> 0.157°18; on Warden ([PATCH FLAG: Patches 13.06–13.11]), the 2.0x scope tightens FSA from 0.15° to 0.04° (2.09 cm cone radius at 30 m) while retaining its full 7.0 RPS post-Patch 13.11 rate of fire (note: one launch-day Sept 2026 guide cited a 92% scoped rate on the old 6.5 RPS, whereas later game-file and Patch 13.11 breakdowns confirm full 7.0 RPS scoped)8. Guardian (1.5x zoom) achieves pinpoint 0.00° FSA with zero ADS fire-rate penalty (5.25 RPS since Patch 4.0)112; Bulldog (1.25x 3-round burst) and Stinger (1.15x 4-round burst) convert to high-accuracy bursts with a slight raise-delay before firing (Patch 4.07)80; and Odin (1.15x–1.25x) jumps immediately to maximum 15.6 RPS, bypassing hip-fire spin-up109. Crucially, toggling ADS or sniper scopes is 100% silent to enemies66.

Optimal Execution: Hip-fire inside 0–25 m on Vandal/Phantom to keep full 5.40 m/s strafe speed, wide FOV, and peak fire rate74. Engage ADS purposefully on 25–50 m sightlines, against head-glitches (where 0.25° hip-fire Vandal suffers ~30% RNG misses at 50 m according to community range testing)25, for Bulldog/Stinger mid-range bursts, and for Odin/Warden/Guardian angle holds8.

Decision Criteria: Always ADS on Guardian and Warden along 25 m+ lanes, always ADS on Odin when anchoring chokes or wallbanging, and ADS Bulldog for mid-long bursts8. Never ADS inside 15 m on Vandal/Phantom, and unscope Warden immediately whenever close flank corners open up74.

Common VOD-Review Mistakes: Reflexively holding right-click during 5–12 m panic fights (crippling strafe speed and Vandal/Phantom DPS)135; or stubbornly hip-firing Vandals at 45 meters on Breeze and losing duels to 0.25° spread RNG25.

Coach Sources & Terminology: Konpeki covers ADS breakpoints in 1 Tip for Every Gun and ALL Valorant Gun Mechanics148; Charla7an evaluates Warden's 2x scope close-range drawbacks in The New Gun Warden Has a BIG Problem...153.

### Crouch-Spray Timing & Anti-Crouch Habits

Aliases: Insta-crouching, crouch commitment, spray anchoring.

Underlying Rule / Engine Behavior: Stationary crouching drops head height ~30–40 cm and provides a 15% reduction in horizontal recoil and spread on rifles ([PATCH FLAG: Patch 12.09] also standardized to 15% on all shotguns; 25% on Ares)7. However, it slows movement to a crawl, deleting strafe evasion and exposing you to instant refrags13.

Optimal Execution: Keep your opening 2 bullets standing to preserve immediate strafe mobility. Drop into crouch only after confirming shot 1 or 2 tagged an isolated opponent inside ~15 m, or mid-duel on bullet 3–4 to dip beneath a high-elo enemy's head-height micro-flick49. To cure reflexive insta-crouching, run Deathmatches with Crouch unbound (or drill strictly with Guardian, which gains zero practical spray benefit from crouching) while focusing on 2-burst strafes—then rebind Crouch once voluntary control returns137.

Decision Criteria: Crouch-spray upon confirming a tag on an isolated enemy inside ~15–18 m, when trapped out of cover in an all-in 1v1, or against crisp head-level aimers mid-burst49. Never insta-crouch on bullet 1 past 20 m, against multiple opponents, or in Iron–Gold lobbies where opponents aim at chest level67.

Common VOD-Review Mistakes: Firing and pressing Ctrl simultaneously out of reflex on every single engagement regardless of range or miss state137; or permanently unbinding Crouch and forfeiting close all-in wins and crouch-jumps onto boxes137.

Coach Sources & Terminology: Woohoojin stresses confirming a tag before crouch-spraying50; Slayerkey uses 2SS to replace mindless crouching39; w0rthyTV teaches punishing habitual crouchers by strafing wide as they root themselves in place83.

### Section 2 Quick-Reference: Gunfight Hygiene & Range Decision Table

| Engagement Range | Primary Rifle Hygiene (Vandal / Phantom) | Warden / Guardian Hygiene | Crouch Commitment Rule | ADS Usage Rule |
| --- | --- | --- | --- | --- |
| Close (0–5 m) | Mobile spray / run-and-gun; prioritize evasive motion + DPS50 | Hip-fire rapid taps; avoid close multi-target brawls74 | Acceptable to anchor spray only in isolated 1v149 | Never ADS (cripples FOV & speed)135 |
| Short-Mid (5–15 m) | 2-bullet burst -> strafe; commit to crouch-spray only upon confirming tag49 | Strafe 1–2 taps; Warden 3-body kills 150 HP in 286 ms74 | Commit on confirmed tag or no-cover 1v149 | Hip-fire default; ADS only on narrow tight holds |
| Mid-Long (15–30 m) | 2-bullet strafe-bursts (2SS); Phantom 1-tap drops off at 20 m (140 HS)4 | Hip or ADS 1–2 taps; Warden/Guardian punish missed sprays74 | Avoid crouching on shot 1; reset burst via strafe49 | Optional ADS at 25 m+ for head-glitches / narrow angles135 |
| Extreme (30–50 m) | 1-tap deadzones or 2-burst strafes; ADS strongly reduces Vandal 0.25° RNG25 | ADS dominant (Guardian 0.00°, Warden 0.04° at 2x zoom)25 | Never crouch-spray (spray RNG guarantees loss)137 | Strongly recommended on Vandal, Guardian, Warden74 |

## 3. Weapon, Ballistics & Penetration Mechanics

Valorant's 2026 arsenal spans 20 firearms plus Melee across six classes, reshaped across 2024–2026 by the Outlaw, Regen Shield, Bandit, and Warden, alongside Patch 11.08 spray standardization and Patch 12.09 shotgun movement nerfs3. All firearm shots resolve via instantaneous hitscan (zero projectile flight time)21.

### Sidearms Mechanics (Classic, Shorty, Frenzy, Ghost, Bandit & Sheriff)

Aliases: Pistols, eco weapons, secondary slot.

Underlying Rule / Engine Behavior: Sidearms occupy Slot 2 and do not drop upon death if a primary is equipped88. The Classic (free, 12 mag, 6.75 RPS LMB / 2.22 RPS 3-pellet RMB, 0.75 s equip, 1.75 s reload, Low pen, 5.73 m/s) deals 78/26/22 (0–30 m) and 66/22/19 (30–50 m); [PATCH FLAG: Patch 9.10] nerfed its RMB running (1.3 >>> 1.5), RMB jumping (2.1 >>> 2.25), walking (0.84 >>> 1.1), running (2.0 >>> 2.3), and crouch-move (0.1 >>> 0.5) inaccuracies4. The Shorty (300 cr, 2 mag / 6 reserve, 15 pellets/shot, 0.75 s equip, 1.75 s reload, Low pen, 5.40 m/s) deals 22/11/9 per pellet at 0–7 m, 12/6/5 at 7–15 m, and 6/3/3 beyond 15 m; [PATCH FLAG: Patch 12.09] cut its fire rate (3.33 >>> 3.0 RPS), reduced its crouch bonus (25% >>> 15%), and imposed harsh standardized shotgun movement spreads (walk 1.0, run 2.0, crouch-walk 0.5, jump 4.0)7. The Frenzy (450 cr, full-auto 10 RPS, 1.0 s equip, 1.5 s reload, Low pen, 5.73 m/s) deals 78/26/22 (0–20 m) and 63/21/18 (20–50 m), retaining stronger mobile accuracy while receiving a [PATCH FLAG: Patch 9.10] magazine buff (13 >>> 15) and crouch-move nerf (0.1 >>> 0.5)4.

The Ghost (500 cr, silenced/tracerless, 6.75 RPS, 0.75 s equip, 1.5 s reload, Med pen, 5.73 m/s, 0.30° FSA) deals 105/30/26 (0–30 m) and 88/25/21 (30–50 m), nerfed in [PATCH FLAG: Patch 9.10] from 15 >>> 13 rounds alongside walk (0.84 >>> 1.1), run (2.0 >>> 2.3), and crouch-move (0.1 >>> 0.5) inaccuracy increases4. The Bandit ([PATCH FLAG: Added Patch 12.00; Buffed Patch 13.00], 600 cr, no attachments, 8 mag / 24 reserve, 5.1 RPS semi-auto, 0.75 s equip, 1.5 s reload, Med pen, 5.40 m/s, 0.275° FSA) bridges the Ghost and Sheriff: dealing 152/39/33 (0–10 m), 128/39/33 (10–30 m), and 112/34/28 (30–50 m), it one-taps Heavy Armor within 10 m and Light/Regen Shields within 30 m with slightly tighter first-shot accuracy than the Ghost3. Patch 13.00 further buffed Bandit recovery (0.45 >>> 0.40), Tap Efficiency (3 >>> 4), and max downward pitch recoil (4 >>> 3)9. The Sheriff (800 cr, 6 mag / 24 reserve, 4.0 RPS, 2.25 s reload, High pen, 5.40 m/s) deals 159–160/55/46–47 (0–30 m) and 145/50/42–43 (30–50 m), one-tapping Heavy Armor up to 30 m and Light/Regen Shields at all ranges19.

Optimal Execution: Pair a single Classic LMB shot into an immediate RMB burst inside 7 m, avoiding running/jumping RMB bursts past point-blank post-Patch 9.104. Play strict deadzone/strafe-tap discipline with Ghost, Bandit, and Sheriff—respecting Bandit's 10 m Heavy and 30 m Light lethal cutoffs and leveraging its Medium penetration on corners15. Hold Shorty strictly stationary in tight smoke pockets or cubbies post-Patch 12.097.

Decision Criteria: Pick Ghost (500 cr) on pistols for 300-cr utility budgets, 13-round spam, and tracerless smoke shots; pick Bandit (600 cr) for 1-tap lethality against Light/Regen shields ≤30 m (and Heavy ≤10 m) while still affording 200 cr of utility; pick Sheriff (800 cr) for 0–30 m Heavy-armor 1-taps and High-penetration wallbang counter-spam15.

Common VOD-Review Mistakes: Clicking Ghost/Bandit/Sheriff faster than recoil resets (producing severe vertical bloom); buying zero-utility Sheriff on utility-dependent Initiators/Controllers on Round 115; or jump-spraying Shorty/Classic post-Patches 9.10 and 12.094.

Coach Sources & Terminology: Charla7an published a dedicated 2026 Radiant Bandit Guide163; OD26's Sheriff Only to Immortal series highlights pure crosshair placement and reset pacing62; Konpeki details Classic LMB->RMB finishing cadence152.

### SMG Mechanics (Stinger & Spectre)

Aliases: Run-and-gun guns, anti-eco/bonus primaries.

Underlying Rule / Engine Behavior: Both SMGs run at 5.73 m/s and were exempted from Patch 9.10's global movement inaccuracy nerfs to preserve close-quarters mobility97. The Stinger (1,100 cr, 20 mag / 60 reserve, 16.0 RPS hip / 8.47 RPS 4-round burst ADS at 1.15x, 2.25 s reload, Low pen) deals 67–68/27/22–23 (0–15 m) and 57–62/23/19–21 (15–50 m), shredding close quarters (250 ms body TTK vs 125 EHP; 312.5 ms vs 150 EHP)25. [PATCH FLAG: Patch 11.08] Nerfed Stinger full-auto: total spread increased 1.3 >>> 1.5, spread ramps after 6 bullets instead of 7, and vertical pitch recoil rises more steeply6. The Spectre (1,600 cr, silenced/tracerless, 30 mag / 90 reserve, 13.33 RPS hip / 12.0 RPS ADS 1.15x, 2.25 s reload, Med pen) deals 78/26/22 (0–15 m), 66/22/19 (15–30 m), and 60/20/17 (30–50 m)98. [PATCH FLAG: Patch 11.08] Buffed Spectre significantly: total spread fell 1.5 >>> 1.3, Tap Efficiency increased 2 >>> 3, yaw switch time lengthened 0.18 s >>> 0.28 s, and protected bullets rose 4 >>> 56.

Optimal Execution: Use smokes, flashes, or dashes to force sub-15 m duels. On Stinger, mobile full-auto inside 0–12 m (pulling sharply down past bullet 3) and shift to stationary ADS 4-round bursts aimed at upper chest for 15–25 m fights97. On Spectre, exploit tracerless smoke spamming and controlled 5-bullet bursts inside 15 m6.

Decision Criteria: Buy Stinger on Round 2 forces, bonuses, and low-budget close holds to preserve next-round full buys; buy Spectre on Round 2 anti-ecos for multi-kill 30-round safety and smoke play6. Avoid forcing SMGs into Regen Shield or long-lane rifle setups—both require 7 body shots to kill through full 175 round Regen EHP25.

Common VOD-Review Mistakes: Contesting 30-meter rifle sightlines with an SMG72; full-auto spraying a Stinger past 15 m post-Patch 11.0842; or failing to reload Stinger's 20-round magazine (emptied in 1.25 s) in cover.

Coach Sources & Terminology: Konpeki historically recommended skipping the Spectre in favor of Stinger/Bulldog/Marshal upgrades—a trade-off narrowed by Patch 11.08's Spectre buff and Stinger nerf42; Woohoojin details mobile run-and-gun range control for Frenzy/Stinger139.

### Shotgun Mechanics (Bucky & Judge)

Aliases: Pump shotgun, airburst, auto-shotgun, smoke rats.

Underlying Rule / Engine Behavior: Both shotguns run at 5.06 m/s—slower than even the Operator and Odin (5.13 m/s), trailing only the Outlaw's listed 4.32 m/s unscoped run speed on Liquipedia—inflict reduced headshot aimpunch, and apply softer 30% 0.5-second tagging past 10 m21. [PATCH FLAG: Patch 12.09] Riot overhauled shotgun movement physics globally to curb aggressive jumping/running shotgun play: walk spread 1.0, run spread 2.0, crouch-walk spread 0.5, jump spread 4.0, standardized 15% crouch accuracy bonus (Bucky 10% -> 15%, Judge/Shorty 25% -> 15%), and heavy rope spread (0.75 standing, 1.5 walk, 3.0 run)7.

The Bucky (850 cr, 5 mag / 10 reserve, 1.1 RPS, 0.5 s/shell or 2.5 s full reload, Low pen, 15 pellets LMB / 5 pellets RMB) had its [PATCH FLAG: Patch 12.09] close-range (0–8 m) damage nerfed 40/20/17 >>> 34/17/14 and min spread widened 2.6 >>> 3.0, alongside 26/13/11 (8–12 m) and 18/9/8 (12–50 m)7. Its right-click fires a hitscan canister that airbursts at ~7.5 m into just 5 pellets (falloff measured from the burst point), dealing negligible single-pellet damage if fired closer than ~7.5 m21. The Judge (1,850 cr, 5 mag / 15 reserve since Patch 7.09, 3.5 RPS full-auto, 2.2 s reload, Med pen, 12 pellets/shot) deals 34/17/14 (0–10 m), 20/10/8–9 (10–15 m), and 14/7/6 (15–50 m), with [PATCH FLAG: Patches 12.09/12.11] min spread widened 2.25 >>> 2.57.

Optimal Execution: Post-Patch 12.09, treat shotguns strictly as stationary, deliberate defensive and smoke-pocket anchors—halt completely and tap Crouch (+15% tightness) right as you shoot rather than running or jump-peeking7. Aim upper-chest/collarbone so maximum pellets impact torso and head simultaneously. Rely almost exclusively on Bucky LMB inside 0–9 m, reserving RMB only for ~9–12 m finishes on chipped enemies166.

Decision Criteria: Deploy Bucky/Judge on close site pockets, inside Controller smokes/one-ways, and tight chokes when opponents must walk into you169, optionally paired with a Bandit secondary for mid-range versatility171. Avoid open lanes and airborne jump-shots post-Patch 12.097.

Common VOD-Review Mistakes: Playing run-and-jump Judge/Bucky with outdated pre-Patch 12.09 habits (pellets scatter across 2.0–4.0 spread)7; accidentally right-clicking Bucky at 4 meters165; or aiming at the top of the scalp so half the pellet spread sails harmlessly overhead.

Coach Sources & Terminology: Woohoojin emphasizes anchoring untradable close pockets with shotguns139; Konpeki stresses forcing attackers into sub-8 m angles instead of chasing them into open sightlines152.

### Rifle Mechanics (Bulldog, Guardian, Phantom, Vandal & Warden)

Aliases: Core primaries, 2,900-credit trinity, force rifles.

Underlying Rule / Engine Behavior: All five rifles move at 5.40 m/s, reload in 2.5 s, equip in 1.0 s (verified on Guardian, Phantom, Vandal, Warden), and share Patch 9.10 walk (3.0) and run (6.0) movement inaccuracies4. The Bulldog (2,050 cr, 24 mag, 10.0 RPS hip post-Patch 4.0 [older Liquipedia infobox still lists 9.5] / 1.25x 3-round burst ADS, Med pen) deals 115–116/35/29–30 across 0–50 m ([PATCH FLAG: Patch 11.08] yaw time 0.37 s >>> 0.60 s)42. The Guardian (2,250 cr, 12 mag, 5.25 RPS semi-auto hip & ADS, 1.5x zoom, High pen, 0.10° hip / 0.00° ADS FSA) deals 195/65/49 at all ranges—one-tapping even through many walls and killing Light/Regen Shields in 2 body shots (130 dmg, 191 ms)25.

The 2,900-credit rifle tier now features a three-way tactical split. The Phantom (30 mag, silenced/no tracers, 11.0 RPS hip / 9.9 RPS ADS, Med pen, 0.20° hip FSA) received a transformative [PATCH FLAG: Patch 9.10] falloff buff—156/39/33 (0–20 m) and 140/35/30 (20–50 m), removing 124-dmg headshots completely and extending 1-tap range to 20 m—plus [PATCH FLAG: Patch 11.08] 8 protected spray bullets and 0.60 s yaw switch time4. The Vandal (25 mag, unsilenced/visible tracers, 9.75 RPS hip / 8.32 RPS ADS, Med pen, 0.25° hip / 0.157° ADS FSA, Tap Efficiency 6) deals flat 160/40/34 across 0–50 m with [PATCH FLAG: Patch 11.08] 6 protected spray bullets and 0.60 s yaw time18. The Warden ([PATCH FLAG: Added Patch 13.06; Buffed Patches 13.09 & 13.11], 18 mag / 36 reserve, 7.0 RPS full-auto hip & ADS, 2.0x scope, High wall penetration, 0.15° hip / 0.04° ADS FSA) deals flat 200/50/42 across 0–50 m—killing 150 EHP in 1 headshot or 3 body shots (286 ms TTK—faster than Vandal's 308 ms) and unarmored foes in 2 body shots8. Note that Phantom and Vandal reserve magazines were reduced in earlier reserve-ammo nerfs relative to legacy 3-magazine wiki tables170.

Optimal Execution: Let your planned first engagement dictate your 2,900-credit buy74. Equip Phantom on Controllers, close sites, smoke fights, and 0–20 m sprays135; equip Vandal for versatile all-range entrying, 2-burst strafing, and guaranteed 20 m+ 1-taps74; equip Warden on long defensive holds (such as Breeze), post-plant long lanes, and High-penetration wallbang spots where its 2x scope, 0.04° ADS accuracy, and 3-body kill shine—always paired with a retreat path to protect its tiny 18-round mag and slower 143 ms shot gap8.

Decision Criteria: Buy Bulldog for budget full-auto force rounds; buy Guardian on long lanes or against Light/Regen shields (191 ms 2-body kill + High pen)25. Skip Warden for solo close-range site entries or chaotic retakes where Phantom's 30 rounds and 91 ms shot interval dominate8.

Common VOD-Review Mistakes: Spraying smokes with an unsilenced Vandal (drawing tracers back to your position)174; forcing Warden into close multi-enemy brawls8; or ignoring Phantom despite Patch 9.10's 20-meter 1-tap buff4.

Coach Sources & Terminology: Charla7an broke down Warden's close-quarters limitations (The New Gun Warden Has a BIG Problem...)153; Woohoojin and Konpeki emphasize matching rifle selection directly to role and engagement distance139.

### Sniper Rifle Mechanics (Marshal, Outlaw & Operator)

Aliases: Eco sniper, double-barrel anti-light, Op / AWP.

Underlying Rule / Engine Behavior: Snipers offer 0.00° stationary scoped accuracy and extreme single-hit burst27. The Marshal (950 cr, 5 mag / 15 reserve, 1.5 RPS hip / 1.2 RPS ADS at 3.5x, 1.25 s equip, 2.5 s reload, Med pen, 6.075 m/s unscoped / 5.468 m/s [90%] scoped) deals 202/101/85 across 0–50 m, one-shotting unarmored targets to the body with strong close-range unscoped accuracy23. The Outlaw ([PATCH FLAG: Nerfed Patch 13.01], 2,400 cr, 2 slugs / 10 reserve, 2.75 RPS, 3.5x zoom, dual reload: 2.3 s for 1 shell / 3.8 s empty, High pen, 4.32 m/s listed on Liquipedia) deals 238/140/119 (older Liquipedia lists 110 leg) across 0–50 m—specifically engineered to one-shot body-kill 125 EHP Light Armor and Regen Shields22. Patch 13.01 nerfed back-to-back double-taps: post-first-shot recovery slowed 0.1 >>> 0.15, spread jumped 0 >>> 2.25, and recoil jumped 0 >>> 4.010. The Operator (4,700 cr, 5 mag / 10 reserve, 0.6 RPS, 2.5x / 5.0x dual zoom, 1.5 s equip, 3.7 s reload, High pen, 5.13 m/s unscoped / 3.694 m/s [72%] scoped, 5.0° hip spread) deals 255/150/120 (unique 0.8x leg multiplier), one-shotting Heavy Armor to the body while enforcing a tight 15% scoped deadzone (0.554 m/s)14.

Optimal Execution: Hold angles wide enough for human click-timing, fire one decisive shot, and immediately dash, teleport, or fall behind cover—never re-peek the same seam while rechambering164. On Outlaw post-Patch 13.01, allow a brief micro-settle (~0.15 s+) and pull down slightly before firing shot 2 at range, and tactically reload after firing 1 slug (2.3 s) instead of emptying both (3.8 s) whenever safe10.

Decision Criteria: Buy Marshal on Round 2 anti-ecos (against unarmored foes) or budget forces on open maps. Buy Outlaw on Round 2 anti-ecos, bonuses, or whenever scoreboard tracking reveals 3+ enemies on Light/Regen Shields22. Buy Operator mainly on defense (or Jett/Chamber/Waylay attack picks) only when team economy supports 4,700 credits without starving teammate rifles164.

Common VOD-Review Mistakes: Buying Outlaw against full Heavy-shield buys152; nudging movement past 0.554 m/s (15% deadzone) when firing a scoped Operator14; or solo-lurking with an Operator and donating 4,700 credits182.

Coach Sources & Terminology: Charla7an breaks down high-elo angle cycling in This is How Radiants ABUSE the Operator183; Konpeki explicitly warns against buying Outlaws into Heavy-armor lobbies152.

### Machine Gun Mechanics (Ares & Odin)

Aliases: LMGs, wallbang cannons, spam weapons.

Underlying Rule / Engine Behavior: Both machine guns feature High wall penetration, 5.13 m/s run speed, and [PATCH FLAG: Patch 9.10] nerfed walking (2.4 >>> 3.0) and running (6.0 >>> 6.5) inaccuracy4. The Ares (1,600 cr, 50 mag / 100 reserve, flat 13.0 RPS since Patch 4.0 removed spin-up, 3.25 s reload, 25% crouch benefit) deals 75/30/26 (0–30 m) and 70/28/24 (30–50 m), with spread tightening from 1.0° >>> 0.7° over its first 13 bullets17. The Odin (3,200 cr, 100 mag / 200 reserve, 12.0 -> 15.6 RPS hip ramp / instant 15.6 RPS when ADS, 1.25 s equip, 5.0 s reload, 3.899 m/s [76%] ADS speed, 0.8° FSA) deals 95/38/32 (0–30 m) and 77–78/31/26 (30–50 m), killing 150 EHP in 4 body shots (192.3 ms ADS)25.

Optimal Execution: Always ADS and crouch with Odin to unlock instant 15.6 RPS and tight spray control109. Sync wallbang streams with recon utility (Sova Recon/Drone, Fade Haunt, Cypher trips) or suppress chokepoints during executes and post-plants162.

Decision Criteria: Deploy Odin on High-penetration wallbang lanes (Ascent B/A Main, Lotus, Sunset—accounting for [PATCH FLAG: Patch 12.00] wall-pen nerfs on Haven Mid Window and Corrode A/B walls)3. Avoid open long-range duels against Vandals, Wardens, or Operators186.

Common VOD-Review Mistakes: Hip-firing Odin at mid range (suffering slow 12 RPS spin-up); reloading a 100-round belt with 55 rounds remaining (triggering a 5.0 s vulnerability lock)186; or staying stationary in the exact same wallbang spot while enemy Sheriffs/Guardians/Wardens trace your stream back162.

Coach Sources & Terminology: Woohoojin and Konpeki frame Odin strictly as a macro space-denial and wallbang weapon rather than a dry aim-duel rifle139.

### Wall Penetration Tiers, Visual Decals & Smoke Tracers

Aliases: Wallbanging, black bullet holes, bullet trails.

Underlying Rule / Engine Behavior: Weapons belong to three strict wall-penetration tiers governing both pierceable thickness and retained damage ratio11: Low (Classic, Shorty, Frenzy, Stinger, Bucky), Medium (Ghost, Bandit, Spectre, Judge, Bulldog, Phantom, Vandal, Marshal), and High (Sheriff, Guardian, Warden [PATCH FLAG: Patch 13.11], Outlaw, Operator, Ares, Odin)3. Three engine laws govern every wallbang: bullets can never pierce two separate surfaces regardless of material162; shooting perpendicular (90°) maximizes penetration whereas oblique angles thicken effective depth162; and almost all wall corners, wood structures, and Radianite crates are penetrable162. Visual feedback is immediate: a crisp black bullet hole decal proves penetration succeeded, while a shallow dent/spiderweb with red sparks proves the wall stopped the shot162. Regarding smoke visibility, unsilenced guns display bright bullet tracers through smokes, whereas silenced weapons (Ghost, Spectre, Phantom) hide enemy-visible bullet tracers completely and suppress directional sound beyond ~40 m135.

Optimal Execution: Follow retreating targets for 2–4 extra bullets through corners, wood walls, or Radianite boxes while they decelerate190. Confirm black bullet holes immediately; if sparks appear, stop wasting ammo162. When spamming smokes with unsilenced rifles (Vandal/Warden), burst 2–3 shots then sidestep 2 meters so tracer-tracking counter-fire misses174.

Decision Criteria: Spam smokes freely with Phantom/Spectre/Ghost; burst-and-shift with Vandal/Odin. Carry a Sheriff secondary (or buy Warden/Guardian) on wallbang-heavy maps to shoot back through High-pen walls against Odin anchors8.

Common VOD-Review Mistakes: Mag-dumping an unsilenced Vandal through smoke while standing motionless174; emptying magazines into non-penetrable stone while red sparks fly162; and stopping fire the instant an enemy steps behind a paper-thin box edge190.

Coach Sources & Terminology: w0rthyTV teaches disciplined smoke-spamming vectors191; Charla7an and Konpeki emphasize Phantom's tracerless smoke spam as a Controller cornerstone152.

### Damage Falloff, Hitbox Multipliers & Armor Absorption Mechanics

Aliases: EHP math, 66% vs. 100% absorption, shield breakpoints.

Underlying Rule / Engine Behavior: Hitbox multipliers vary by weapon (~3.0x–4.0x head on most rifles/sidearms, 1.7x on Operator, 0.85x legs across almost all buyable guns except Operator's 0.80x leg multiplier)15, and falloff steps across discrete meter brackets182. Light Armor (400 cr, 25 HP) and Heavy Armor (1,000 cr, 50 HP) absorb 66% of incoming damage into armor and pass 33% directly to base HP until broken, yielding 125 or 150 total EHP87. Regen Shield [PATCH FLAG: Added Patch 9.10] (650 cr, 25 active + 50 reserve pool) absorbs 100% of incoming damage before base HP takes a single point4. Instant EHP caps at 125 (meaning 140-dmg Outlaw body shots and 20 m+ Phantom headshots kill immediately)193, but after 3 seconds without taking damage, depleted active shield refills from the 50-point reserve—delivering up to 175 total round EHP73. Crucially, Regen Shield is immune to Decay (Viper/Fade decay affects base HP only)73, unused reserve pool carries across survived rounds196, and fall damage bypasses all three armor types completely87.

Optimal Execution: Pair Regen Shield with skirmishing, jump-spotting, or chip-utility duels and tuck completely behind cover for 3 full seconds after eating chip damage to convert 100% absorption into free EHP regeneration73. Alongside healers (Sage, Skye, Miks), Regen Shield lets you heal back to 100 HP plus 25 regenerated shield = 125 EHP194.

Decision Criteria: Buy Heavy Armor against enemy Outlaws, long-range Phantoms, Sheriffs, or anti-eco SMGs/shotguns, or whenever sitting above 5,000+ credits194. Buy Regen Shield on Round 2 anti-ecos (carrying reserve into Round 3 Bonus)196, low-util Pistol rounds, or eco-preserving Vandal gun rounds when no enemy Outlaw is active194. Buy Light Armor only when credits strictly block Regen/Heavy.

Common VOD-Review Mistakes: Buying Regen Shield with 6,500+ credits banked199; forgetting to repair a chipped 12–20 HP Heavy Shield into an enemy Outlaw199; or re-peeking at 2.5 seconds just prior to the 3-second Regen tick195.

Coach Sources & Terminology: Modern 2025–2026 coaching (Charla7an, Dopai, Konpeki) evaluates armor dynamically round-by-round against scoreboard Outlaw/Phantom counts and bonus-round retention164.

### Section 3 Quick-Reference: Complete 2026 Valorant Arsenal & Ballistics Master Table

(Note: Equip times list only officially or wiki-verified figures; — denotes unverified values omitted rather than estimated. Reserve ammo counts are noted in weapon entries where verified under current patches.)

| Weapon | Class | Cost (cr) | Mag | Fire Rate (Hip / ADS) | Equip / Reload (s) | Run Speed (m/s) | Wall Pen | Damage by Range (Head / Body / Leg) | Key 2024–2026 Patch Flags |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Classic | Sidearm | 0 | 12 | 6.75 / 2.22 (3-burst) | 0.75 / 1.75 | 5.73 | Low | 0–30m: 78/26/22; 30m+: 66/22/19104 | [9.10] Run/walk/jump/crouch-move acc nerfed4 |
| Shorty | Sidearm | 300 | 2 | 3.0 (15 pellets) | 0.75 / 1.75 | 5.40 | Low | 0–7m: 22/11/9; 7–15m: 12/6/5; 15m+: 6/3/3156 | [12.09] RoF 3.33->3.0; move/jump/rope nerfed7 |
| Frenzy | Sidearm | 450 | 15 | 10.0 Auto | 1.0 / 1.5 | 5.73 | Low | 0–20m: 78/26/22; 20m+: 63/21/1819 | [9.10] Mag 13->15; crouch-move 0.1->0.54 |
| Ghost | Sidearm | 500 | 13 | 6.75 Semi (Silenced) | 0.75 / 1.5 | 5.73 | Med | 0–30m: 105/30/26; 30m+: 88/25/21108 | [9.10] Mag 15->13; walk/run/crouch-move nerfed4 |
| Bandit | Sidearm | 600 | 8 | 5.1 Semi | 0.75 / 1.5 | 5.40 | Med | 0–10m: 152/39/33; 10–30m: 128/39/33; 30m+: 112/34/2815 | [12.00] Added; [13.00] Recov 0.40, Tap Eff 43 |
| Sheriff | Sidearm | 800 | 6 | 4.0 Semi | — / 2.25 | 5.40 | High | 0–30m: 159/55/46; 30m+: 145/50/4219 | [9.10] Crouch-move inaccuracy 0.1->0.54 |
| Stinger | SMG | 1,100 | 20 | 16.0 / 8.47 (4-burst) | — / 2.25 | 5.73 | Low | 0–15m: 67/27/22; 15m+: 57–62/23/19–2197 | [11.08] Full-auto spread 1.3->1.5, steeper pitch42 |
| Spectre | SMG | 1,600 | 30 | 13.33 / 12.0 (Silenced) | — / 2.25 | 5.73 | Med | 0–15m: 78/26/22; 15–30m: 66/22/19; 30m+: 60/20/17156 | [11.08] Spread 1.5->1.3, Tap Eff 3, 5 prot. bullets6 |
| Bucky | Shotgun | 850 | 5 | 1.1 (15 LMB / 5 RMB) | — / 2.5 | 5.06 | Low | 0–8m: 34/17/14; 8–12m: 26/13/11; 12m+: 18/9/87 | [12.09] 0–8m dmg nerfed; move/jump/rope nerfed7 |
| Judge | Shotgun | 1,850 | 5 | 3.5 Auto (12 pellets) | — / 2.2 | 5.06 | Med | 0–10m: 34/17/14; 10–15m: 20/10/9; 15m+: 14/7/6100 | [12.09/12.11] Min spread 2.25->2.5; move/rope nerfed7 |
| Bulldog | Rifle | 2,050 | 24 | 10.0 / 6.32 (3-burst) | — / 2.5 | 5.40 | Med | 0–50m: 115–116/35/29–3080 | [9.10] Walk/run acc nerfed; [11.08] Yaw time 0.6s42 |
| Guardian | Rifle | 2,250 | 12 | 5.25 / 5.25 (1.5x) | 1.0 / 2.5 | 5.40 | High | 0–50m: 195/65/49105 | [9.10] Walk/run acc nerfed143 |
| Phantom | Rifle | 2,900 | 30 | 11.0 / 9.9 (Silenced) | 1.0 / 2.5 | 5.40 | Med | 0–20m: 156/39/33; 20m+: 140/35/304 | [9.10] 20m 1-tap & no 124 HS; [11.08] 8 prot. bullets4 |
| Vandal | Rifle | 2,900 | 25 | 9.75 / 8.32 (1.25x) | 1.0 / 2.5 | 5.40 | Med | 0–50m: 160/40/3418 | [9.10] Walk/run acc nerfed; [11.08] 6 prot. bullets42 |
| Warden | Rifle | 2,900 | 18 | 7.0 / 7.0 (2.0x Scope) | 1.0 / 2.5 | 5.40 | High | 0–50m: 200/50/428 | [13.06] Added; [13.09] Spray buff; [13.11] 7 RPS + High pen8 |
| Marshal | Sniper | 950 | 5 | 1.5 / 1.2 (3.5x) | 1.25 / 2.5 | 6.075 | Med | 0–50m: 202/101/8523 | High scoped speed (90% = 5.47 m/s)23 |
| Outlaw | Sniper | 2,400 | 2 | 2.75 / 2.75 (3.5x) | — / 2.3–3.8 | 4.32 | High | 0–50m: 238/140/11922 | [13.01] 2nd-shot recov 0.15, spread 2.25, recoil 4.010 |
| Operator | Sniper | 4,700 | 5 | 0.6 / 0.6 (2.5x / 5x) | 1.5 / 3.7 | 5.13 | High | 0–50m: 255/150/12027 | 15% deadzone scoped (0.554 m/s); 0.8x leg mult14 |
| Ares | Heavy | 1,600 | 50 | 13.0 / 13.0 (1.25x) | — / 3.25 | 5.13 | High | 0–30m: 75/30/26; 30m+: 70/28/2417 | [9.10] Walk 3.0 / Run 6.5 inaccuracy17 |
| Odin | Heavy | 3,200 | 100 | 12->15.6 / 15.6 ADS | 1.25 / 5.0 | 5.13 | High | 0–30m: 95/38/32; 30m+: 78/31/26109 | [9.10] Walk 3.0 / Run 6.5 inaccuracy184 |

## 4. Angle Geometry & Spatial Mechanics

Gunfights are frequently decided milliseconds prior to visual contact by two distinct forces: Euclidean perspective geometry (Angle Advantage) and 128-tick client-server latency (Peeker's Advantage)56. Knowing how to separate, create, and neutralize both converts coin-flip duels into repeatable advantages.

### Angle Advantage (Distance-to-Wall Geometry)

Aliases: Perspective advantage, geometry advantage, far-wall rule.

Underlying Rule / Engine Behavior: Because each agent's first-person camera sits at the lateral center of the torso while shoulders extend outward, whichever player stands farther from the shared intervening corner wall sees the nearer player's shoulder first—prior to the nearer player's camera clearing cover64.

Optimal Execution: Identify the exact dividing corner before holding or peeking and step back from that wall whenever map geometry permits64. When forced into angle disadvantage (close to cover), never walk-peek or slow-slice; swing perpendicularly at full speed to invoke Peeker's Advantage, or break the hold using a flash, smoke, or jump-spot29.

Decision Criteria: Claim far-wall angle advantage whenever passively holding lanes or slow-clearing with Walk30. Accept close-wall positioning intentionally only when (a) anchoring a shotgun/close pocket, (b) hugging cover on elevation deltas to throw off vertical pre-aim (e.g., Split B Main toward B Heaven)48, or (c) using the close wall as immediate duck-back safety after baiting utility64.

Common VOD-Review Mistakes: Hugging a corner while holding defensively (handing attackers a free shoulder silhouette and pre-fire)82; or slow-walking around tight interior corners against deep holders82.

Coach Sources & Terminology: Woohoojin teaches both core far-wall geometry and its deliberate exceptions (Why do pros get close to the wall?)64; Charla7an grounds How to ACTUALLY Hold Angles directly in eliminating angle-disadvantage static holds202.

### Peeker's Advantage (128-Tick Netcode & Ping Mechanics)

Aliases: Swing advantage, online peek advantage, interp advantage.

Underlying Rule / Engine Behavior: Per Riot Games' technical netcode breakdown (04: On Peeker's Advantage), Peeker's Advantage measures the duration a swinging peeker renders a stationary holder before the holder's client displays the peeker56. On 128-tick servers:

Under typical conditions (Riot targets <17.5 ms one-way lag for ~70% of players), Peeker's Advantage averages 40–70 ms, meaningful against ~247 ms average human reaction time56. Importantly, Peeker's Advantage is symmetric across high-ping disparity lobbies: both the high-ping player swinging the low-ping holder and the low-ping player swinging the high-ping holder receive the exact same enlarged window56.

Optimal Execution: Avoid holding common, pre-aimed angles motionless when expecting a swing. Counter Peeker's Advantage by (1) standing on an off-angle so the peeker's pre-aim misses and forces a reactive flick, (2) jiggle-holding on timing ("re-peeking the peeker") so you become the moving swinger82, or (3) tucking behind cover and swinging off audio or teammate contact205. In high-ping disparity games, proactively play aggressively and swing first56.

Decision Criteria: Hold statically only on off-angles, wide-offset sniper holds with angle advantage, or bait-and-switch crossfires. Swing proactively on common angles, high-ping lobbies, or audible enemy approaches56.

Common VOD-Review Mistakes: Freezing statically on textbook default spots while attackers wide-swing with pre-aim and Peeker's Advantage82; or blaming angle-disadvantage shoulder exposure on "netcode"82.

Coach Sources & Terminology: zasko III (How to ACTUALLY angle hold properly, why you're getting destroyed when angle holding) teaches passive off-angle click-timing followed by immediate cover retreat116; Charla7an pairs positioning with anti-peeker timing202.

### Angle Taxonomy: Common Angles, Off-Angles & One-and-Done Angles

Aliases: Default holds, unexpected angles, commitment spots.

Underlying Rule / Engine Behavior: Angles divide by enemy crosshair expectation and post-contact escape geometry. Common Angles hug standard cover landmarks that disciplined attackers pre-aim through walls and clear with utility automatically30. Off-Angles position a defender in open space or unorthodox depths between standard clearing checkpoints, forcing attackers into slow reactive flicks while the defender executes zero-movement passive clicks207. One-and-Done Angles sit in deep cubbies or exposed corners with no safe exit once revealed; non-mobility agents get one kill (rarely two) before eating an unavoidable trade or molly, whereas mobility agents (Jett, Chamber, Reyna, Waylay, Yoru) convert them into repeatable get-out-of-jail picks164.

Optimal Execution: Anchor early rounds on escape-capable off-angles (one sidestep from cover or backed by Tailwind/Dismiss/Rendezvous/Refract/Shrouded Step) to score an untraded pick and fall back207. Rotate your exact angle every round so opponents never pre-aim your pattern. Commit to true one-and-done spots without mobility only when high variance is required (eco rounds, man-disadvantage, or crossfire baits).

Decision Criteria: Play off-angles on gun rounds when opponents must dry-slice a lane or when piloting mobility agents164. Avoid exposed non-mobility off-angles against heavy recon (Sova Drone, Fade Prowler, Skye Dog) or 5-man execute floods. Avoid one-and-done cubbies when carrying critical live utility (Controller smokes/Sentinel anchor) in a man-advantage round.

Common VOD-Review Mistakes: Holding the exact same "off-angle" three straight rounds (turning it into a pre-fired common spot); playing exposed far-from-cover off-angles without mobility into a 5-man rush208; or defaulting to a textbook corner when stepping 1 meter wide creates a clean off-angle.

Coach Sources & Terminology: w0rthyTV (You've Been Playing Off Angles WRONG) stresses escape paths and round-to-round variety208; Slayerkey maps exact site off-angles across his 2026 map guides211.

### Elevation Geometry: Head-Glitch Angles, Vertical Off-Angles & One-Way Gaps

Aliases: Pixel angles, box boosts, verticality shifts.

Underlying Rule / Engine Behavior: Because weapon rays fire from eye height, standing behind cover shielding everything below the neck creates a head-glitch angle, reducing the defender's exposed hitbox to a ~15–20 cm head while firing unimpeded. Vertical off-angles elevate agents above the standard 188 cm eye plane (boxes, Sage walls, Jett Updraft, Omen TP, Raze Satchel, map ledges), forcing compound horizontal-plus-vertical flicks78. One-way gaps occur beneath low ceilings, overhangs, or elevated smokes where the lower player spots the upper player's feet while the upper player's camera remains occluded.

Optimal Execution: Hold long head-glitches using ADS (Guardian, Warden, Vandal/Phantom) to shrink first-shot spread inside the small head hitbox74. Against an enemy head-glitch, never crouch-spray into the cover—flush with mollies/stuns/smokes or challenge with pre-aimed 1–2 bullet head bursts. Mix in box boosts once every 3–4 rounds for surprise value.

Decision Criteria: Deploy vertical off-angles and head-glitches during retakes, pistols, and anti-ecos to break head-level pre-aim. Avoid wood/Radianite head-glitches against High-penetration guns (Guardian, Warden, Odin, Sheriff, Operator) that shred straight through the cover8.

Common VOD-Review Mistakes: Playing behind penetrable Radianite head-glitches against Odin/Guardian wallbangers190; or repeating the same box boost every round until attackers pre-aim it automatically.

Coach Sources & Terminology: Charla7an teaches vertical off-angle generation (How Radiants UNLOCK Angles in Valorant)213; high-elo elevation depth mixups (shifting distance from cover on sloped lanes like Bind B Long or Haven C Long) further disrupt static head-height alignment48.

### Angle Isolation & Pathing Discipline

Aliases: Slicing into 1v1s, minimizing exposure, clearing in layers.

Underlying Rule / Engine Behavior: Surviving 1vX clutches and site entries requires turning simultaneous 1v2/1v3 crossfires into sequential 1v1s72. Pillars, crates, walls, and smokes function as dynamic line-of-sight blinders restricting exposure to a single threat vector at a time76.

Optimal Execution: Route your movement before swinging so foreground cover blocks back-site or Heaven sightlines while you duel the nearest threat60. Divide every site take or retake into three explicit depth bands—Front Danger (close pockets) -> Mid Danger (site cover) -> Back Danger (CT/Heaven/deep post-plant)—fully clearing each band before exposing yourself to the next60.

Decision Criteria: Enforce angle isolation on every clutch, solo lurk, entry, and retake72. Break isolation deliberately only as an entry Duelist dashing into smoke/site specifically to pull multiple crosshairs away from trailing teammates215.

Common VOD-Review Mistakes: Walking down the center of wide corridors exposed to 3–4 angles simultaneously ("tunnel vision")126; or challenging deep back-site angles while leaving close pockets unchecked60.

Coach Sources & Terminology: Slayerkey partitions sites into "Danger Squares" tied to minimap enemy counts130; OD26 identifies multi-angle exposure as a core mid-elo death pattern126; Woohoojin and Dopai evaluate pathing by counting unchecked live sightlines at the moment of death.

### Section 4 Quick-Reference: Angle Geometry & Holding Protocol Matrix

| Spatial Concept | Underlying Mechanic | Who Wins the Fight? | Optimal Counterplay |
| --- | --- | --- | --- |
| Angle Advantage | Camera centered; farther player sees nearer shoulder first82 | Player farther from the dividing corner | Don't slow-peek at disadvantage; wide-swing fast, flash, or smoke29 |
| Peeker's Advantage | 40–70 ms avg online latency + 7.8125 ms interp56 | Moving peeker vs. stationary common-angle holder | Play off-angles, jiggle-hold on timing, or swing aggressively on high ping56 |
| Off-Angle | Unorthodox position off pre-aimed clearing paths207 | Holder (forces reactive flick from peeker) | Angle tracing, recon drones/darts, flashes, and tracking enemy habits132 |
| One-and-Done Angle | Deep corner with zero escape once spotted | Holder gets 1st kill, immediately traded | Double-swing for instant trade or flush with molly/stun/recon60 |
| Head-Glitch / Vertical | Only head exposed or shifted off standard 188 cm height78 | Holder (small hitbox / vertical flick required) | Wallbang through penetrable cover (High pen), ADS-tap, or flush with utility190 |
| Angle Isolation | Blocking secondary sightlines with cover/smokes76 | Player forcing sequential 1v1s | Crossfires, synchronized double-swings, and utility layering60 |

## 5. Utility, Ability & Status Mechanics

Valorant's 2025–2026 balance patches reshaped ability combat: Patch 11.08 standardized debuffs (Nearsight radius 5 m -> 7 m, basic Concuss 2.5 s, unified 10% Combat Stims) and raised cooldowns to restore gunplay prominence, while Patch 13.00 pulled Initiator signature cooldowns back to 50 s and buffed Sentinel setups6. Across the roster, friendly-fire damaging abilities deal 1/3 damage to teammates, whereas debuffs (flashes, slows, concusses) affect allies at full strength217.

### Vision Denial & Smokes: Flush, Protruding, One-Way & Lurk Smokes

Aliases: Defensive choke smokes, bulge smokes, elevation one-ways.

Underlying Rule / Engine Behavior: Spherical smokes (Omen Dark Cover, Brimstone Sky Smoke, Astra Nebula, Clove Ruse, Viper Poison Cloud) and linear walls (Viper Toxic Screen, Harbor High Tide, Phoenix Blaze) form hard-edged vision blockers11. [PATCH FLAG: Patch 9.11] In-world pings are now blocked by smokes (landing on the outer smoke face rather than piercing through) and map pings render solely on the minimap, curtailing blind ping-guided smoke kills5. Flush Smokes align level with a chokepoint doorframe facing your team, forcing exiting enemies directly into open sightlines with zero lateral cover219. Protruding (Bulge) Smokes spill out into open space—a major error when defending a choke (giving attackers 180° of curved exit space), yet an intentional lurk/attack smoke tool when you want multi-angle exit cover inside site219. One-Way Smokes sit elevated on ledges or overhangs so defenders farther back spot enemy legs beneath the smoke lip while attackers looking upward remain blinded.

Optimal Execution: Pull defensive choke smokes back slightly into the attacker corridor so the inner rim sits dead-flush with the doorframe219. On attack executes, smoke CT/Heaven/Link flush to their doorways on verbal countdowns so Duelists scale the instant vision drops219. Use lurk smokes on site or Mid to isolate 1v1s and mask rotates.

Decision Criteria: Default to flush smokes on defensive chokes and attack sightline cuts219. Deploy protruding/lurk smokes intentionally for shotgun/flash pockets, post-plant play space, or directly atop the Spike during retakes (forcing attackers to either blind-spam or push through smoke into your crossfire)215.

Common VOD-Review Mistakes: Leaving sliver gaps along choke edges; bulging defensive smokes out onto site219; smoking off a flanking teammate during retake215; or smoking a choke after 2–3 attackers have already leaked through219.

Coach Sources & Terminology: OD26 (You're Playing Smokes WRONG!), Konpeki (Have you been smoking wrong this whole time?), and Dopai (Mastering Controller Until I hit Radiant) treat flush geometry and retake Spike-smoking as core Controller rules62.

### Smoke Timing, Fade Cues, Pushing Through & Spamming Smokes

Aliases: Flashing through smoke, timing the fade, smoke-edge discipline.

Underlying Rule / Engine Behavior: [PATCH FLAG: Patch 9.10] Riot added matching interior smoke fade visual cues inside Astra, Brimstone, Omen, and Clove smokes so players seated inside can time exits precisely as vision returns4. [PATCH FLAG: Patch 11.08] Omen Dark Cover (30 s >>> 40 s) and Astra Nebula (25 s >>> 35 s) cooldown increases heightened the reward for timing smoke gaps6. Crucially, a player walking dry out of a smoke becomes visible to external holders slightly before their own smoke blind-overlay clears.

Optimal Execution: Never freeze passively staring at a choke smoke for 15–19 seconds while defenders rotate224. Select an active response: (1) Pop-flash through the smoke so the flash detonates just outside the rim as you swing; (2) Time the fade by locking head-height pre-aim 1 second before dissipation and swinging synchronized with a teammate; or (3) Default/rotate immediately to exploit empty space elsewhere. When spamming smokes, aim head-level through the choke center, using silenced weapons (Phantom/Spectre/Ghost) freely or bursting and sidestepping 2 meters with unsilenced guns174.

Decision Criteria: Push through smoke paired with a flash, recon reveal, or distracted audio timing. Dry-walk through smoke only in low-probability clutches or when enemy attention is verified elsewhere.

Common VOD-Review Mistakes: Five attackers stalling motionless in Main watching one smoke until rotations arrive224; dry-walking center-smoke into pre-aimed crosshairs; or standing still mag-dumping Vandal tracers174.

Coach Sources & Terminology: Woohoojin directly targets passive smoke stalls in Stop losing rounds slowly while staring at smokes224; w0rthyTV covers disciplined smoke-spamming protocols191.

### Flashes & Blinds: Pop-Flashing, Placement, Blind Tiers & Nearsight

Aliases: Instant flash, right-click pop flash, half-blind, micro-flash.

Underlying Rule / Engine Behavior: Blinding abilities divide into Full Flashes (complete opaque screen loss) and Nearsights (Omen Paranoia, Reyna Leer, Fade Prowler, Skye Seekers, Harbor Storm Surge), which cap vision radius—[PATCH FLAG: Patch 11.08] globally expanded from 5 m >>> 7 m—meaning Nearsighted enemies still see and kill anyone entering 7 meters3. [PATCH FLAG: Patches 11.08 & 12.00] Initiator flashes standardize at 2.25 s max (Breach Flashpoint 2.0 -> 2.25 s, projectile speed +20% 2000 -> 2400 in 12.00; KAY/O overhand 2.25 s / underhand buffed 1.5 -> 2.25 s; Skye Guiding Light 1.0–2.25 s, non-regenerating)3. Duelist flashes run shorter: Phoenix Curveball 1.5 s (signature with 2-kill reset since Patch 9.10)4; Yoru Blindside nerfed 1.75 -> 1.5 s and Fakeout 3.0 -> 2.0 s in Patch 11.08 with standardized off-screen falloff228; Hush Flashbulb (Patch 13.09) redirects toward crosshair mid-flight145. Looking away degrades a full blind to a half-blind (~0.5 s) or micro-flash (single frame), yet audio hit-confirms (Skye hawk, Vyse flash) still trigger on micro-flashes229. Flash assists persist for 3 seconds after blindness ends230.

Optimal Execution: Throw pop-flashes so detonation occurs the instant the projectile clears cover or smoke—zero travel warning231. Never flash at head level—flash high (pulling crosshairs upward and catching wide areas) or low (effective close up) so blind spammers miss head height231. For self-peeks (KAY/O right-click, Phoenix, Yoru), bank behind your own shoulder or tight off the corner so you swing unblinded on pop231.

Decision Criteria: Use pop-flashes for close corners and choke swings; use high overhand lineups behind scaling teammates to clear open sites without team-flashing231. Swing immediately on detonation—never assume an audio confirm equals a full 2.25 s blind230.

Common VOD-Review Mistakes: Telegraphing flashes across open air for 1+ second231; flashing from 15 meters behind cover so half-blinds wear off before arrival230; flashing at head level; or team-flashing entry Duelists without calling it232.

Coach Sources & Terminology: Dopai teaches high/reverse Phoenix pop-flashes (Start Flashing Like this on Phoenix)234; OD26 highlights underutilized ranked flash coordination235.

### Anti-Flash Positioning, Dodging & Tucking

Aliases: Playing anti-flash, flash turning, tucked contact.

Underlying Rule / Engine Behavior: Turning away from a flash's detonation vector shrinks a 2.25 s blind down to a ~0.5 s half-blind or zero-blind micro-flash229. Anti-flash positioning either physically tucks behind cover or faces into a solid wall so incoming choke flashes lack line of sight to your camera, allowing an immediate post-pop swing on the overconfident peeker236, or pairs two defenders where Player 1 dodges while tucked Player 2 swings cleanly to trade.

Optimal Execution: Against flash agents (Breach, Phoenix, KAY/O, Skye, Yoru, Hush), tuck tight or turn 90°–180° off the choke upon hearing footsteps/cast cues, then snap your crosshair straight back to head height the millisecond the flash pops230. Against Reyna Leer (60 HP post-Patch 11.08), either tuck out of LOS or shoot it immediately (2 rifle shots) if positioned safely outside her swing angle6.

Decision Criteria: Play anti-flash when defending executes against known flash agents or anchoring crossfires236. Balance tucked holds with quick jiggles if attackers are contact-walking silently.

Common VOD-Review Mistakes: Staring directly down a choke hoping to react-dodge a 0.5 s Phoenix pop-flash225; or failing to recenter smoothly to head height after a 180° turn.

Coach Sources & Terminology: Woohoojin, Charla7an, and w0rthyTV consistently coach tucked anti-flash site holds to punish predictable flash-peeks207.

### Info & Recon Utility: Clearing Space, Breaking Recon Safely & Baiting Utility

Aliases: Info-denial, shooting darts/drones, util baiting.

Underlying Rule / Engine Behavior: Info tools span Reveals (Sova Recon, Fade Haunt, Tejo Stealth Drone [PATCH FLAG: Patch 12.00 changed to full Reveal, radius 30 m -> 16 m]), Snapshots ([PATCH FLAG: Patch 13.09 official term] static silhouettes like Cypher Neural Theft/Spycam), and Controllable Drones/Dogs (Sova Drone, Skye Trailblazer 80 HP, Gekko Wingman 60 HP post-Patch 11.08)3. Shooting recon denies enemy scans, but pulling your crosshair off the choke creates a classic swing-timing window for attackers.

Optimal Execution: Break recon darts/eyes strictly from off-choke cover angles—or let the back-site/support teammate shoot the dart while the front anchor stays locked on the choke. Bait utility early by jiggling or firing 1–2 shots to draw out 50-second Initiator signatures or Controller smokes, then immediately retreating to waste enemy cooldowns216.

Decision Criteria: Shoot recon darts immediately when intending to hold your site position. Deliberately hide behind cover without shooting the dart during stealth lurks where gunfire/tracers would expose your hidden angle.

Common VOD-Review Mistakes: Flicking 60° skyward to spray a Sova dart while standing exposed to Main; or firing a 50-second signature recon blindly at 1:38 with nobody staged to capitalize77.

Coach Sources & Terminology: Slayerkey's solo-queue rule: "Refrain from using abilities if you do not know where the enemy is"77; OD26 coaches purposeful scouting in What The SKYE Dog Doing??? and How to PERFECT Your Utility Usage62.

### Utility Layering, Combos, Counter-Utility & Signature Cooldown Management

Aliases: Util stacking, exec combos, anti-exec stall, default util cycling.

Underlying Rule / Engine Behavior: Solo abilities are easily dodged; utility layering stacks Vision Denial (smoke) + Crowd Control/Displacement (tether, pull, stun, slow) + Lethal Damage/Vulnerable (molly, nade, shock dart, fragile) so trapped defenders cannot escape60. [PATCH FLAG: Patches 11.08, 13.00 & 13.10] Initiator signature cooldowns (Sova, Fade, Breach, KAY/O, Skye) went 40 s -> 60 s in Patch 11.08, then dropped to 50 s in Patch 13.00 (Gekko reclaim 20 s -> 15 s), while destroyed Sentinel gadgets shifted 45 s -> 60 s in 11.08 (with faster post-destruction resets tuned in Patch 13.10)42. Omen smokes recharge in 40 s, Astra stars in 35 s6. Deploying a 50-second signature within the opening 10 seconds of a 100-second round guarantees a second charge by ~0:40.

Optimal Execution: Layer executes sequentially: (1) Smoke deepest sightlines -> (2) Clear close anchors with recon -> (3) Stack stun/molly/pull onto confirmed pockets -> (4) Flash entry angle as Duelist and trade player swing together -> (5) Save at least one utility piece for post-plant60. On defense, throw counter-utility (molly, slow, flash, smoke into the choke) the moment execute utility pops to split the dashing entry Duelist from trailing teammates60.

Decision Criteria: Spend rechargeable 50 s signatures early only during structured defaults fighting for neutral space so they recharge for the execute. Hold finite basic abilities until commitment or enemy locations are verified77.

Common VOD-Review Mistakes: Dumping all five players' utility onto one box in 3 seconds (leaving zero post-plant/retake util); letting all five attackers stream uncontested behind an entry Duelist with zero defensive counter-utility; or throwing solo debuffs (e.g., Clove Meddle) from 30 m away with zero swing follow-up242.

Coach Sources & Terminology: Woohoojin and Dopai emphasize choke counter-utility to strand enemy Duelists; Slayerkey ties ability usage directly to creating tradable teammate advantages77.

### Status Effects & Interactions (Complete 2026 Mechanics)

Aliases: Buffs, debuffs, crowd control, heal interruption.

Underlying Rule / Engine Behavior: As of Patch 13.11, Valorant regulates combat status modifiers across 15 standardized effects—including Hindered (2025, Waylay) and formalized Haste and Snapshot terms (Patch 13.09)239. Critical mechanical interactions include Concuss & Slow vs. Dashes ([PATCH FLAG: Patches 9.10 & 9.11] Concuss, Sage Slow Orb, and Vyse Razorvine all slash Jett Tailwind and Neon Slide speed by 50%, while Concuss also slows move speed and fire rate, induces aim sway, and blocks ADS/re-scoping)4; Hindered ([PATCH FLAG: 2025 / 11.08] slows six attributes simultaneously: fire rate, recoil recovery, equip time, reload speed, move speed, and jump speed)6; Decay vs. Regen Shield (Viper Toxin [PATCH FLAG: Patch 11.08] initial contact reduced 30 >>> 10 HP, then 10 HP/s to 1 HP min; Fade Nightfall flat 75 HP decay; Regen Shield is immune to Decay)6; and Heal Interruption: taking any damage during Sage's Healing Orb (ally 100 HP over 5 s; self-heal buffed 30 >>> 50 HP in Patch 9.10, and reported by community patch tracking as buffed to 100 HP during June 2026's Patch 13.00 Sentinel update) or Skye's Regrowth (100 pool healing all allies in AOE simultaneously for 1 point/HP) pauses heal ticks while the timer keeps expiring, wasting total heal value4. No heal restores shields (only Regen Shield self-restores armor, while Reyna Devour/Clove Pick-Me-Up add temporary overheal HP)197.

Optimal Execution: Tuck safely behind cover for the full 5-second heal duration whenever receiving Sage/Skye healing246. When Concussed or Hindered, avoid spraying—settle your crosshair patiently for single taps or duck behind cover for the 2.5 s window6. When suppressing Sentinels with KAY/O, immediately exploit deactivated Cypher/Killjoy setups before suppression expires243.

Decision Criteria: Drop unified 10% Combat Stims (Brimstone Stim, KAY/O ult, Reyna Empress) immediately ahead of multi-man site hits6. Pair Vulnerable (2x damage: Viper Snake Bite, KJ Alarmbot, Iso Undercut, Astra Gravity Well 2.5 s) with wallbangs, mollies, or trades6.

Common VOD-Review Mistakes: Re-peeking mid-Sage heal and eating 15 chip damage (wasting 60+ HP of healing)246; attempting to dash cleanly out of a Sage Slow or Concuss despite the 50% dash slow4; or assuming a Nearsighted enemy cannot spot you inside 7 meters6.

Coach Sources & Terminology: High-elo coaches incorporate Patch 11.08's uniform 2.5 s concuss and 7 m nearsight baselines directly into coordinated swing calls6.

### Section 5 Quick-Reference: 2026 Status Effects, Durations & Interactions Table

| Status Effect | Mechanical Engine Effect | Standard 2026 Duration / Radius | Primary Sources | Recent Patch Flags (2024–2026) |
| --- | --- | --- | --- | --- |
| Flash (Full Blind) | Complete opaque vision loss; scales down to ~0.5 s half-blind on turn-away229 | 2.25 s (Initiators); 1.5 s (Duelists)42 | Breach, KAY/O, Skye, Phoenix, Yoru, Vyse, Hush | [11.08] Breach/KAY/O 2.25s; Yoru 1.5s; [12.00] Breach speed +20%3 |
| Nearsight | Caps vision cone radius; often paired with Deafen243 | 7 m vision radius6 | Omen Paranoia, Reyna Leer (60 HP), Fade Prowler, Skye Seekers, Harbor Storm Surge | [11.08] Radius 5m->7m, Leer 80->60 HP; [12.00] Harbor no LoS needed3 |
| Concuss (Daze) | Reduces move speed & fire rate, sways crosshair, blocks ADS/rescope, -50% dash speed4 | 2.5 s (basic); 4 s (Breach Ult)6 | Breach, Astra, Neon, Gekko, Deadlock, Tejo, Harbor, Skye Dog, Miks, Hush | [9.10] -50% dash speed; [11.08] 2.5s standard; [12.00] Tejo 2.5s + dmg3 |
| Hindered | Slows fire rate, recoil recovery, equip, reload, move speed, jump speed244 | 6 s (Ult) / Basic duration6 | Waylay (Saturate, Convergent Paths)244 | [2025] Added; [11.08] Ult 7s->6s, width 18m->13.5m6 |
| Vulnerable (Fragile) | Target takes 2x (200%) damage from all sources243 | 2.5 s (Astra Pull); lingers 2 s (Viper Molly)6 | Viper Snake Bite, KJ Alarmbot, Iso Undercut, Astra Gravity Well | [11.08] Astra Fragile 5s->2.5s6 |
| Suppress | Blocks ability casts & deactivates deployed Sentinel gear243 | Ability-specific | KAY/O ZERO/POINT, NULL/CMD | [11.08/13.00] ZERO/POINT CD 40s->60s->50s42 |
| Decay | Temporary HP drain (min 1 HP); Regen Shield immune73 | Regenerates 25 HP/s after 1.5 s exit218 | Viper Toxin, Fade Seize/Nightfall, Clove Meddle | [11.08] Viper initial 30->10 HP; Fade Ult flat 75 decay6 |
| Detain | Severe slow, crushed jump height, unequips weapons/abilities217 | Ult-specific | Killjoy Lockdown, Gekko Thrash (180 HP) | [11.08] Thrash HP 200->1806 |
| Tether | Restricts movement radius; pulls or zaps6 | Ability-specific | Fade Seize, Cypher Trapwire, Deadlock GravNet | [11.08/13.00] Cypher trip no longer concusses (50% slow + 1s reveal; 0.7s windup)6 |
| Slow | Reduces move speed (~50%) & jump height; -50% dash speed on Sage/Vyse4 | 7 s (Sage), 2 s (Harbor)3 | Sage Slow Orb, Chamber Trademark/Ult, Harbor, Vyse Razorvine | [9.10/9.11] -50% dash speed; [12.00] Harbor slow 0.6s->2s3 |
| Deafen | Mutes footsteps/reloads/shots & obscures minimap243 | 8 s (Fade Ult)6 | Omen Paranoia, Fade Prowler/Nightfall | [11.08] Fade Nightfall 12s->8s6 |
| Combat Stim / Haste | Stim: +10% fire rate, draw, reload, recovery; Haste: +10% move speed6 | Standardized | Brimstone Stim, KAY/O Ult, Reyna Empress, Clove Pick-Me-Up | [11.08] Unified 10% stims; [13.09] Haste formalized, Clove 15%->10%6 |
| Heal / Overheal | Restores base HP only (pauses on damage); never restores armor197 | 5 s (Sage); channel (Skye)246 | Sage, Skye, Phoenix, Reyna, Clove, Miks | [9.10/2026] Sage self-heal 30->50 (community tracked 100 in 13.00); Phoenix HoT4 |

## 6. Audio, Information & Minimap Mechanics

Valorant's audio engine follows a binary audibility philosophy: Riot Audio Director Peter Zinda confirmed footsteps utilize a flatter attenuation curve than Counter-Strike so players inside the audible boundary reliably hear threats with time to cast utility or re-equip guns11. Optimal audio configuration sets Stereo output + HRTF enabled, Sound Effects at 100%, Music at 0–10%, and disables external 7.1 virtual surround software (which degrades Riot's native stereo HRTF spatialization)250.

### Sound Radius Mechanics & Minimap Audio Circle

Aliases: White sound ring, footstep circle, audible vs. silent actions.

Underlying Rule / Engine Behavior: Running footsteps (after the first 1–2 silent micro-steps), loud landings, and Spike actions render a white/gray minimap circle showing exact enemy hearing reach48. Community ping-measured radii place running footsteps at ~35 m (closely matching the Spike blast sphere; add ~2 extra steps of safety margin on level ground), Spike plant/defuse start cues at ~60 m, and Spike floor drops at ~50 m84. (Evidence caveat: Riot does not publish exact meter constants for reloads, orb captures, or knife slashes; all broadcast locally across adjacent site corridors, whereas unsilenced gunshots travel map-wide and silenced Phantom/Spectre/Ghost gunfire dampens directionally past ~40 m66.)

Strict engine audibility boundaries separate silent actions from sound leaks. Actions audible to enemies include running past step 2, weapon reloads (mechanical gun sound only—not agent reload voicelines), dropping a weapon or Spike onto the ground (including swapping guns off the floor), knife swings against air or walls, graffiti sprays, Ultimate Orb captures, Spike plants/defuses/taps, ultimate activation voicelines, and utility casts/teleports66. Actions 100% silent to enemies include Shift-walking, swapping among equipped guns/knife/abilities, scoping in/out or toggling ADS (major contrast to CS2), picking up a gun or Spike directly into an empty slot (or catching a teammate's mid-air drop before ground contact), and non-ultimate character dialogue66.

Optimal Execution: Sprint with Melee during flanks and retakes until your white minimap ring approaches the nearest plausible enemy zone, then hold Walk84. To silently upgrade from a sidearm to a fallen rifle while lurking, drop your old gun outside enemy hearing range first (or pick up directly into an empty primary slot), and pass the Spike hand-to-hand mid-air so it never strikes the floor66. Read material acoustics—sharp rings on metal versus deeper resonance on wood—to pinpoint exact lane and height240.

Decision Criteria: Enforce strict silent-pickup and reload discipline in clutches and lurks. Scope snipers and toggle ADS freely from stealth—it leaks zero sound66.

Common VOD-Review Mistakes: Swapping guns directly off the ground mid-clutch (clattering your old gun beside an enemy)66; reloading with 10–15 bullets left during a 1v1 (broadcasting location and a 2.5 s lock)255; or knifing walls/spraying while flanking254.

Coach Sources & Terminology: OD26 (Read Your Map Like Dora The Explorer) and Charla7an repeatedly penalize avoidable reload and drop-clatter leaks in clutch VODs241.

### Information Discipline (Intentional Noise, Stealth & Combat Report Rules)

Aliases: Info leaks, silence as information, commitment cues.

Underlying Rule / Engine Behavior: Audio cues narrow the enemy's mental map across four categories: Location Cues (steps, drops, ropes), Timing Cues (reloads, orb channels, ability equips), Commitment Cues (multi-player steps + layered execute util), and Deception Cues (manufactured fake noise)240. Critically, abrupt silence is also information—a loud lane going quiet often signals enemies walking into a timing window rather than rotating away240. [PATCH FLAG: Patch 9.10] Combat Report Utility Delay: Utility impact statistics (enemies flashed, concussed, or utility-damaged) are now hidden behind an hourglass until the round concludes, preventing dead players from feeding exact blind/hit counts mid-round81.

Optimal Execution: Eliminate accidental "free info" (running through spawn during a silent split, tossing random zero-follow-up utility). Conversely, generate intentional noise during defaults or fakes—stomp deliberately and spend one default ability in A Main to anchor 2 defenders while teammates silently take Mid or B240.

Decision Criteria: Stay silent on contact plays, flanks, late lurks, clutches, and post-plant shifts240. Make loud intentional noise to draw rotations, sell fakes, anchor defaults, or cover a teammate's high drop or teleport240.

Common VOD-Review Mistakes: One lagging teammate running loudly behind four walking teammates on a contact play; abandoning a site off one isolated footstep with zero layered utility240; or treating radio silence in a lane as proof attackers left240.

Coach Sources & Terminology: Slayerkey and Dopai train defenders to demand layered commitment cues before full-rotating240; OD26 details believable deception cues in How to Sell Fakes In Valorant241.

### Minimap Reading (Question Marks, Vision Cones, Pings & Safe Glancing)

Aliases: Radar awareness, minimap timing, safe glance windows.

Underlying Rule / Engine Behavior: The minimap streams live team intel: teammate vision cones (revealing unwatched gaps), live enemy icons in allied LOS, question-mark icons marking last-spotted enemy locations, and Spike-carrier / dropped-Spike markers. [PATCH FLAG: Patch 9.11] Map pings now display exclusively on the minimap (never in-world), and in-world pings stop on smoke surfaces—making rapid minimap reading essential to interpret teammate pings5. Configure your minimap with Keep Player Centered disabled and zoom pulled wide enough to display the entire map simultaneously230.

Optimal Execution: Glance at the minimap strictly during safe micro-windows—tucked behind solid cover, immediately after ducking out of a burst, mid-rotation inside cleared territory, or right after hearing a teammate's gunfire/death257. Check teammate vision cones before checking enemy dots: if a teammate turns away from Mid, instantly register that lane as unwatched.

Decision Criteria: Scan the minimap every 2–3 seconds while safe in defaults and mid-rounds—especially on Controller and Sentinel219. Never look top-left while holding a live exposed angle or crossing an uncleared corner257.

Common VOD-Review Mistakes: Dying on exact "minimap timing" while staring top-left on an open angle; playing on default zoomed-in radar settings that crop the far site230; or ignoring question marks and losing track of unspotted lurkers130.

Coach Sources & Terminology: OD26 addresses radar discipline directly (When Should I be Looking At My MiniMap?, Read Your Map Like Dora The Explorer)241; Slayerkey links minimap sightings straight to his Danger Squares threat model130.

### Audio Deception, Fake Cues & Conditioning

Aliases: Fake reload, fake TP, fake tap, half-defuse audio tell, conditioning.

Underlying Rule / Engine Behavior: Decoupling audio triggers from physical commitment creates high-EV mind-games. Pressing R and immediately quick-switching (Q or 3 -> 1) plays the full reload audio cue in Valorant while keeping your weapon loaded to bait impatient swings254. Pressing 4 for even one frame triggers the full ~60 m plant/defuse cue; once a defender passes the 3.5-second half-defuse checkpoint, every subsequent defuse tap shifts to a higher audio pitch and leaves the outer Spike casing halfway raised86. [PATCH FLAG: Patches 11.08 & 13.00] Yoru's Gatecrash plays audio from Yoru's origin location on both real and fake teleports (Patch 11.08)228, while Omen's Shrouded Step arrival audio was made noticeably clearer/louder in Patch 13.00 (reported as +5 dB in community testing), requiring gunfire, Paranoia (Deafen), or smoke-bloom audio to mask aggressive teleports9.

Optimal Execution: In close 1v1 clutches, fire 1–2 shots then hit a crisp fake reload (R -> quick-swap) while holding pre-aimed cover to punish the rush254. On retakes, briefly tap the Spike and snap crosshair immediately onto the attacker's expected peek line; on post-plant, listen carefully for the higher-pitched half-defuse tap so you know they need only 3.5 s86. Across rounds, condition enemies by running an identical pattern twice (e.g., loud A pressure into A hit) before breaking it on round three (loud A pressure into silent B split).

Decision Criteria: Use fake reloads and fake taps when an enemy is within swing range and you hold clean pre-aim. Skip fake-tapping when 4.5 seconds remain and sticking is your sole win condition.

Common VOD-Review Mistakes: Missing the higher-pitched half-defuse sound and waiting 4 seconds before peeking (losing at 3.5 s)86; fake-reloading from 30 meters away (just leaking free coordinates); or running silent-room Omen teleports post-Patch 13.00256.

Coach Sources & Terminology: Charla7an dissects multi-round conditioning and clutch audio traps (You NEED To Abuse These Timings in Valorant, This is What Radiant Clutching Looks Like)163; OD26 teaches fake commitment setups241.

### Section 6 Quick-Reference: Audio Visibility & Sound Radius Reference Table

| Action / Cue | Audible to Enemies? | Approx. Audible Radius / Indicator | Tactical Implication / Deception Mechanic |
| --- | --- | --- | --- |
| Running Footsteps | Yes (after step 2)48 | ~35 m (White Minimap Ring; ping-tested)85 | Ring diameter closely matches Spike blast safety distance84 |
| Shift-Walking / Crouch-Walk | No (100% Silent) | 0 m (No minimap ring)66 | Safe stealth approach; never walk-peek at angle disadvantage30 |
| Weapon / Knife / Ability Swap | No (100% Silent)66 | 0 m | Free to swap knife/pistol/rifle silently behind cover |
| ADS / Sniper Scoping | No (100% Silent)66 | 0 m | Unlike CS2, scoping Operator/Outlaw/Warden leaks zero info |
| Gun Pick-Up (Empty Slot / Mid-Air) | No (100% Silent)66 | 0 m | Catch teammate drops mid-air or drop old gun far away first |
| Weapon / Spike Drop on Ground | Yes66 | ~50 m (Spike drop; community ping-tested)86 | Avoid swapping floor weapons in clutches; reveals exact spot66 |
| Weapon Reload | Yes (gun click, no VO)254 | Local combat radius | Fake-reload (R + quick-swap) still plays full audio to bait swings254 |
| Knife Slash (Air/Wall) & Sprays | Yes254 | Local combat radius | Never slash walls or spray while flanking or clutching |
| Spike Plant / Defuse / Tap | Yes (even 1-frame tap)86 | ~60 m (community ping-tested)86 | Higher pitch after 3.5 s half-defuse checkpoint86 |
| Unsilenced vs. Silenced Gunfire | Yes (Silenced dampened)174 | Map-wide vs. ~40 m directional fade | Phantom/Spectre/Ghost hide tracers & suppress long-range audio174 |
| Omen Shrouded Step | Yes (Origin + clearer Dest)256 | Origin ring + nearby Dest [Patch 13.00] | Mask arrival audio with gunfire, Paranoia, or smoke bloom256 |

## 7. Teamplay & Micro-Tactical Mechanisms

Ranked consistency above Gold depends heavily on converting isolated 50/50 duels into guaranteed trades, opposing crossfires, and synchronized site scaling60. Even in silent solo-queue lobbies, reading teammate cones and movement tempo on your minimap lets you manufacture high-elo teamplay organically.

### Trade Spacing (Anti-Collat Distance & Synchronized Speed)

Aliases: Refrag spacing, chain spacing, buddy system.

Underlying Rule / Engine Behavior: A trade (refrag) kills an enemy during the ~200–400 ms window immediately following their kill on your teammate, while their recoil is bloomed, crosshair is displaced, or gun is cycling60. Optimal trade spacing meets three criteria: Accessibility (reaching LOS within ~0.3–0.5 s), Separation (positioned ~3–5 m behind at a slight lateral angle—never stacked directly behind your teammate's back so sprays, Operator shots, or explosives cannot collate both players and the lead player can safely back up), and Synchronized Speed (matching running vs. walking tempo)60.

Optimal Execution: Follow your lead player like "a chain, not a pile"60. Trail at a slight lateral offset with weapon drawn and crosshair pre-aimed onto the contested angle or secondary pocket75. Swing immediately upon your teammate's contact or death—never wait behind cover to watch whether they win the 1v1 first60.

Decision Criteria: Maintain tight trade spacing during executes, mid pushes, retakes, and man-advantages60. Break spacing deliberately only when lurking, holding flank, or spreading out against active AOE ultimates (Raze Showstopper, Breach Rolling Thunder).

Common VOD-Review Mistakes: Trailing 15 meters behind an entry Duelist (arriving 2.5 seconds late)60; stacking nose-to-back in one bullet corridor (blocking retreat and eating collats)75; or shift-walking while your lead player sprints75.

Coach Sources & Terminology: Slayerkey makes "don't take fights without abilities or a teammate" a foundational climbing rule77; OD26 (Your Duelists Arent The Problem) and Charla7an heavily diagnose passive chokepoint baiting241; Dopai stresses trade participation as the key driver of high-winrate low-ACS Radiants260.

### Crossfires & Bait-and-Switch Setups

Aliases: Double setup, contact play, trigger discipline, off-angle trade.

Underlying Rule / Engine Behavior: A crossfire positions two players across opposing geometric vectors (ideally 90°–180° apart) watching the same entry so an opponent cannot aim at both simultaneously. A bait-and-switch pairs a contact holder (Player A jiggling or shooting to pull enemy crosshairs) with a hidden off-angle teammate (Player B staying tucked until the enemy commits onto Player A)205. Trigger discipline withholds fire on an unaware first enemy (lurking behind a push or tucked in a bait pocket) to wipe multiple trailing enemies or spring a clean crossfire.

Optimal Execution: During Buy Phase or post-plant, check your partner's spot and immediately claim the opposing 90°–180° angle rather than stacking the same box. Call "Play off my contact"—or silently tuck watching your partner's minimap cone and swing wide the instant they fire205. Apply trigger discipline only when the first enemy clearly bypasses your corner and audio confirms 2–3 teammates close behind.

Decision Criteria: Default to crossfires and bait-and-switch setups on eco rounds (compensating for weaker guns via 2v1 damage), site holds, and 2vX post-plants60. Break trigger discipline immediately if an enemy begins turning toward you, threatens an isolated teammate you must save, or deploys clearing utility.

Common VOD-Review Mistakes: Both teammates peeking early before attackers fully enter the choke; over-holding trigger discipline until spotted by a trailing attacker; or standing side-by-side behind identical cover.

Coach Sources & Terminology: Woohoojin, Charla7an, and w0rthyTV all coach effortless solo-queue crossfires simply by adjusting your own Buy Phase angle relative to where your random teammate stands60.

### Swing Timing (Contact, Utility & Audio-Cue Swings)

Aliases: Playing off contact, util swing, reload swing, timing abuse.

Underlying Rule / Engine Behavior: Dry 50/50 swings pit equal crosshairs against each other. Swing timing tilts duels heavily in your favor by swinging strictly inside enemy forced distraction windows: Contact Swings (the instant an opponent engages your teammate or shoots a recon dart/dog), Utility Swings (the exact pop of an allied flash, stun, or smoke), and Audio-Cue Swings (immediately upon hearing an enemy reload [2.25–3.7 s lock], ability equip/cast, Spike tap, or orb channel)215.

Optimal Execution: Pre-aim through cover with your gun already drawn while waiting for the cue215. Swing as allied flashes pop (not 1 second later after half-blinds wear off)230. When hearing a close enemy reload in a retake or clutch, swing decisively before the reload completes240.

Decision Criteria: Anchor every swing to teammate contact, utility, or enemy audio whenever available77. Against Immortal+ clutchers, jiggle-check suspicious reloads or taps first to guard against fakes254.

Common VOD-Review Mistakes: Deciding whether to swing only after a flash pops (peeking into unblinded crosshairs)230; hearing a close reload and freezing passively240; or staring at teammates throwing utility instead of pre-aiming the target angle.

Coach Sources & Terminology: Charla7an breaks down distraction timing in You NEED To Abuse These Timings in Valorant163; Slayerkey frames swing timing around stacking fight advantages77.

### Scaling (Taking Space as a Unit vs. Chokepoint Baiting)

Aliases: Flooding, site scaling, map expansion, anti-baiting.

Underlying Rule / Engine Behavior: Scaling is the unified advance of multiple attackers out of a chokepoint into site territory to clear layered pockets and prevent defenders from bottling all five attackers inside one doorway60. Because an entry Duelist's initial disruption expires within 2–3 seconds, failing to scale immediately wastes the entry's life for zero space gained60.

Optimal Execution: The moment execute utility blooms and your path opener breaks in, every supporting attacker pushes past the choke in layered formation—taking front cover, splitting clearing arcs (left vs. right), and capturing back-site/CT control rather than stopping in the doorway to rush a cramped default plant60.

Decision Criteria: Scale decisively whenever execute utility lands, your Duelist creates entry space, or an opening pick lands. Stabilize and hold crossfires once you secure enough safe site territory to plant and lock retake lanes—avoid over-scaling blindly into defender spawn60.

Common VOD-Review Mistakes: "Chokepoint traffic jams" (four teammates frozen in Main while their Jett dies 1v3 on site)60; or sprinting past uncleared close corners60.

Coach Sources & Terminology: Woohoojin, OD26 (Your Duelists Arent The Problem), and Dopai repeatedly identify failure to scale behind Duelists as the premier attacker bottleneck from Silver through Ascendant60.

### Role-Specific Execution Mechanics

Aliases: Role identity, class fundamentals (Duelist, Initiator, Controller, Sentinel).

Underlying Rule / Engine Behavior: Valorant's four classes carry distinct mechanical jobs in every phase60. Duelists (Jett, Raze, Neon, Reyna, Phoenix, Yoru, Iso, Waylay, Hush) serve as path openers breaking the first defensive layer and pulling crosshairs away from the choke60. Initiators (Sova, Fade, Skye, Breach, KAY/O, Gekko, Tejo) clear pockets via recon/drones, flush anchors, pop-flash behind scaling Duelists without team-blinding, and cycle 50 s signatures ([PATCH FLAG: Patch 13.00])60. Controllers (Omen, Brimstone, Astra, Viper, Harbor, Clove, Miks) place flush countdown smokes ahead of contact, anchor minimap macro as 2nd/3rd player in, and prioritize staying alive for post-plant/retake Spike smokes215. Sentinels (Killjoy, Cypher, Sage, Chamber, Deadlock, Vyse, Veto) leverage defensive setups—substantially buffed in [PATCH FLAG: Patch 13.00] (Cypher windup 0.7 s, KJ Turret +50% RoF / Nanoswarm 5 s, Veto Crosscut 30 m / 0.75 s arm)—to punish reckless site hits, anchor solo for +1 value, space anti-flank trips, and time rotation-cutting lurks9.

Optimal Execution: Commit to one main role and 1–2 agents instead of randomly filling235. Give concise pre-round execution comms ("Flashing A Main on your dash", "Smoking Heaven/CT in 3, 2, 1", "Flank tripped, lurking Mid") so all four roles fire on one unified clock219.

Decision Criteria: Play upfront with the team as Duelist/Initiator; safeguard your life first as Controller (dead smokes—except Clove—cripple post-plant/retake) and Sentinel (surviving preserves active traps).

Common VOD-Review Mistakes: Duelists lurking passively while Controllers entry; Initiators blinding teammates or dumping util 10 seconds before scaling215; Controllers dying first ego-peeking Mid; and Sentinels recycling identical setups every round258.

Coach Sources & Terminology: Konpeki (How to Play Every Role in Valorant, How to Find Your Main Role & Agent), Charla7an (How to Find Your PERFECT ROLE & MAIN AGENT), and Slayerkey (3 TIPS to DOMINATE on EVERY ROLE) all enforce strict role mastery over flex-filling263.

### Section 7 Quick-Reference: Teamplay & Role Execution Matrix

| Mechanism / Role | Primary Objective | Timing Trigger | Fatal Ranked Mistake |
| --- | --- | --- | --- |
| Trade Spacing | Convert 1v1 death into instant 1-for-1 or 2-for-060 | Swing on exact contact/gunshot (~0.3–0.5 s) | Standing 15 m back or stacked single-file (collat)75 |
| Crossfire / Bait-Switch | Split enemy crosshair across 90°–180° opposing angles | Player B swings only after enemy commits on Player A205 | Both peeking simultaneously early or stacking same box |
| Scaling | Flood past choke together to capture layered site space60 | Immediate follow-up behind entry + execute smokes | All 4 teammates freezing in choke staring at smoke114 |
| Duelist | Break first defensive layer & draw crosshairs60 | On Initiator flash / Controller smoke bloom | Lurking solo or dashing in 3 seconds before team arrives |
| Initiator | Recon pockets & flash enemies without blinding allies | Right before entry contact; recycle 50 s signature216 | Flashing allies; dumping blind util with zero info77 |
| Controller | Flush vision denial, minimap macro & Spike smokes215 | Countdown ahead of hit; stay alive for post-plant | Bulging defensive smokes; dying first mid219 |
| Sentinel | Punish dry hits, hold site/stall, watch flank / lurk9 | Mid-round flank traps + adaptive setups per round | Repeating identical setups; abandoning site without +1 value207 |

## 8. Macro, Round Flow & Spike Mechanics

Macro play structures the 100 s pre-plant clock and 45 s post-plant timer into repeatable win conditions262. High-elo reviews consistently show mid-elo teams dropping won rounds by violating man-advantage math, misreading Spike audio/visual cues, and failing to structure defaults and retakes72.

### Defaulting (Map Control, Drawing Utility & Punishing Aggression)

Aliases: 1-3-1 / 2-1-2 spread, playing slow, info default.

Underlying Rule / Engine Behavior: A default distributes attackers across 2–3 lanes at round start to achieve three objectives: claim neutral map control (especially Mid, slashing rotate times and unlocking splits), draw defensive stall utility (smokes, trips, mollies, recon) early, and punish aggressive defender peeks via passive holds72.

Optimal Execution: Spend the first 25–40 seconds spread across lanes: hold passive anti-aggression angles for 5–8 seconds, capture neutral Mid space with 2–3 teammates using rechargeable 50-second signatures (which reset by ~0:40 since Patch 13.00)216, bait out Sentinel/Controller cooldowns, and convert cleanly into an execute or split by ~0:45–0:35.

Decision Criteria: Default by habit on gun rounds against heavy Sentinel/Controller stall, Operator anchors, or fast-rotating defenses72. Bypass defaults on grouped anti-eco/pistol hits or when exploiting overly passive defenses with surprise fast hits.

Common VOD-Review Mistakes: Standing AFK in spawn claiming to "default" while ceding free map control to pushing defenders; taking solo untradable lurk duels at 1:30; or defaulting until 0:15 remains and rushing blindly without clearing corners.

Coach Sources & Terminology: Woohoojin (What if a low rated team mastered a pro default?)267 and Charla7an (The Ranked Playbook, Attack Side Game Sense) teach defaults as the foundation of structured attack rounds191.

### Executes, Splits, Contact Plays & Fakes

Aliases: Set hit, pinch, silent contact, conditioning fake.

Underlying Rule / Engine Behavior: Four attack conversion plays translate map control into site takes. Executes hit one primary lane with 4–5 players backed by layered smokes, recon, flushes, and flashes60. Splits hit one bombsite simultaneously across two separate lanes (e.g., Main + Mid/Link), physically breaking defensive crossfires. Contact Plays advance 100% silently with zero preemptive utility until visual/gunfire contact occurs, erupting instantly to deny early defender rotates60. Fakes spend deliberate noise and 1–2 visible abilities on Site A to pull defender rotations while the Spike pivots into empty Site B240.

Optimal Execution: Set six decisions before every execute: target site, first utility layer, opener vs. trader, primary threat angle, plant spot, and post-plant holds60. Sell fakes with genuine commitment cues (a smoke + flash/recon) while anchoring the fake lane briefly so defenders cannot push straight through and expose the bluff240. Synchronize both prongs of a split to break cover within the same 2–3 second window.

Decision Criteria: Run splits whenever owning Mid control; contact plays when utility-starved or countering audio-reactive defenses240; fakes against over-rotating teams240; executes with utility/ultimate advantages.

Common VOD-Review Mistakes: Mis-timed splits (Mid players dying 8 seconds before Main emerges); abandoning a fake immediately without maintaining presence; or throwing loud utility during a called silent contact.

Coach Sources & Terminology: OD26 (How to Sell Fakes In Valorant) and Dopai (Valorant Fundamentals 101) stress synchronized timing and believable commitment cues223.

### Mid-Rounding & Adaptive Decision-Making

Aliases: Calling mid-round, reading rotations, pivoting.

Underlying Rule / Engine Behavior: Mid-rounding continuously recalculates your round plan between 1:15 and 0:25 from live deaths, minimap portraits, expended enemy ultimates, and rotation audio60. Because defenders split across sites (2-1-2 or 2-3), confirming 3 defenders on Site A guarantees Site B holds at most 1–2 defenders.

Optimal Execution: Maintain a running 5-agent mental roster from minimap clues130. Upon encountering heavy triple-stall utility, Killjoy Lockdown, or 3+ spotted defenders, call a decisive pivot through Mid or spawn toward the thin site. On defense, reclear empty extremities (e.g., 2-man pushing silent A Main at 0:50) to shrink the map and unlock confident early rotations.

Decision Criteria: Pivot whenever facing 3+ defenders or heavy counter-utility with >=30 seconds remaining and a clear lane. Commit through anyway below ~20 seconds or after securing an opening kill on the site anchor.

Common VOD-Review Mistakes: "Sunk-cost rushes" slamming 5 players into a confirmed 4-stack just because someone called "Rush A" in buy phase; or indecisively shuffling back and forth until 0:08 remains.

Coach Sources & Terminology: Charla7an (How Radiants Make Decisions in Valorant, How to Think Like a Radiant) and Dopai treat adaptive mid-round pivoting and proactive defensive reclears as core Radiant separators265.

### Lurking Mechanics (Early vs. Late Flank & Cutting Rotations)

Aliases: Hard lurk, passive lurk, rotation cut, flank timing.

Underlying Rule / Engine Behavior: A lurker separates from the main 4-man unit on attack to (1) cut rotating defenders caught with knives out through Mid/Link, (2) claim an empty opposite site for a clean Spike pivot, or (3) late-flank retakers from defender spawn60.

Optimal Execution: Anchor every step to your main pack's noise and execute cues240. Remain completely silent until your four teammates trigger combat on the far site, pulling anchor crosshairs off your lane; walk smoothly into Mid or the vacated site to catch rotators mid-sprint, then immediately reposition after kill #1 to deny trades240.

Decision Criteria: Lurk primarily on global-utility Sentinels/Controllers (Cypher, Vyse, Astra, Omen, Viper)—never on your sole entry Duelist or primary execute Initiator60. Stop lurking if enemies consistently counter-push your lane or keep an anti-lurk anchor posted.

Common VOD-Review Mistakes: "Bait lurking" (waiting passively across the map until all 4 teammates die 4v5, then farming 2 meaningless 1v4 exit frags)270; leaking footsteps prior to your team's hit; or lurking identically every single round.

Coach Sources & Terminology: Slayerkey, Charla7an, and OD26 (Match MVP wont win you games) sharply separate round-winning rotation cuts from K/D-padding bait lurks62.

### Attack vs. Defense Win Conditions & Numbers Protocols

Aliases: Playing numbers, man-advantage / man-disadvantage rules, risk calibration.

Underlying Rule / Engine Behavior: Defenders win by expiring the 100 s pre-plant timer or completing a 7 s defuse; Attackers win by surviving 45 s post-plant or eliminating all defenders262. Numbers advantage dictates variance strategy: in man-advantage (5v4, 4v3, 3v2, 2v1), suppress variance by grouping up, holding crossfires, guarding dropped Spikes, and refusing solo 1v1s72; in man-disadvantage (4v5, 3v5, 2v4, 1vX), embrace controlled proactive risk—hunting an isolated 1v1 pick, pushing a smoke, or seizing timing before the enemy groups up to double-swing you72.

Optimal Execution: Read the top HUD player count after every kill. Up a body, immediately call "Play numbers / stay together / don't overheat" and lock into tradable crossfires72. Down a body, proactively hunt the cleanest isolated 1v1 timing to equalize numbers72.

Decision Criteria: Never chase solo kills in a 4v2 or 5v3; never hide passively in a corner during a 2v5 waiting to get utility-dumped72.

Common VOD-Review Mistakes: Overheating after an opening kill (wide-swinging greedily and throwing away a 5v4); hunting the final defender 1-by-1 with Spike planted72; and freezing passively in 2v4s.

Coach Sources & Terminology: Slayerkey (Advantage-based play), Woohoojin, OD26, and Dopai all highlight reversing man-advantage/disadvantage aggression as a universal ranked ceiling72.

### Spike Mechanics & Post-Plant Protocols

Aliases: Safe vs. open plant, default plant, playing time, sticking vs. tapping, jiggling the spike.

Underlying Rule / Engine Behavior: Permanent Spike engine rules86: planting takes 4.0 s (planter is rooted, may cancel anytime, and may rotate body orientation to fine-tune placement)253; detonation takes 45.0 s; defusal takes 7.0 s full with a permanent 3.5 s half-defuse checkpoint (leaving the outer casing half-raised and shifting subsequent defuse taps to a higher pitch)86. Audio and visual countdown stages progress predictably: 45–20 s = 1 beep/s; 20–10 s = 2 beeps/s; 10–5 s = 4 beeps/s; 7.0 s remaining = white expanding orb/ring around the Spike (12 ticks into the 4-beeps/s phase), marking the final instant a full 7.0 s defuse can start; 5–0 s = rapid beeps; 0.0 s = instant-kill blast (~35 m sphere closely matching the minimap footstep ring; awards 0 ult points)86. Safe Plants tuck behind solid cover to protect the planter during live site contests, whereas Open Plants expose the Spike toward Main/Long so attackers can retreat off-site and deny defuses from crossfires or mollies.

Optimal Execution: Plant Open for your living teammates' angles whenever site is clear; plant Safe/Default only while actively contested273. In 1v1 or man-up post-plants, play time: stay hidden until the defuse tap sounds, count 2.5–3.0 s (1.5–2.0 s if halved), jiggle-peek quickly to verify stick vs. bait without committing to a wide 50/50, and tap them off the Spike71. As defender, tap briefly to pull peeks when >=15 s remain with teammate coverage; stick to half (3.5 s) inside a Spike smoke or against distant attackers; hard-stick full 7.0 s when smoking the Spike in chaotic 1v1s or against the 7-second clock76.

Decision Criteria: Play time and jiggle whenever low HP, holding stall utility, or holding clear Spike sightlines. Swing early before a tap only when defenders are closing with flashes/smokes that will trap your pocket.

Common VOD-Review Mistakes: Mindlessly planting "default" behind cover after killing 3 defenders (blocking your own Main teammates from seeing the defuser)273; wide-swinging immediately on a defender's 0.1 s fake tap; dying to Spike blast by failing to align the minimap footstep ring outside the Spike icon84; or leaving site before confirming the 7-second white ring271.

Coach Sources & Terminology: w0rthyTV explicitly drills breaking mindless default plants (DONT PLANT DEFAULT)273; community breakdowns of Woohoojin's post-plant hygiene emphasize Spike jiggling as a premier 1v1–1v3 clutch win condition71.

### Retake Sequencing (Flooding vs. Playing Retake)

Aliases: 5-step retake sequence, flood retake, retake utility isolation.

Underlying Rule / Engine Behavior: Defenders losing site face two structured responses: Flooding (pouring nearby rotators immediately onto site before attackers finish clearing corners, planting, and anchoring crossfires) versus Playing Retake (conceding site alive when outnumbered or utility-overwhelmed, regrouping 4v4 or 5v5, and retaking together with layered utility)76.

Optimal Execution: Follow a clean five-step retake sequence76:

Regroup (Stop the Bleed): Call "Wait—regroup, don't peek"; stop dripping in 1v3 while rotators are still running76.

Information: Use one recon tool or safe jiggle to locate at least one post-plant threat76.

Isolation: Smoke the strongest attacker sightline—or smoke directly atop the Spike to force attackers to blind-spam or push into your crossfires—shrinking the site into slices76.

Synchronized Entry: Clear Priority 1 (the angle stopping your entry/defuser) first using flash/stun + synchronized multi-man swing76.

Protected Defuse: Assign clear roles: one defuser, one close-swing protector, one pocket clearer, one flank watch76.

Decision Criteria: Flood when attackers hit dry/sloppily, 2–3 defenders sit nearby, or the planter is stuck mid-channel. Play Retake when solo-anchoring against a full execute or holding decisive retake ultimates (Killjoy Lockdown, Breach Rolling Thunder, Fade Nightfall).

Common VOD-Review Mistakes: Solo-peeking staggered 1v3s from CT/Heaven ("Hero Retaking")76; smoking off your own flanking teammate215; or tapping the Spike while the strongest defuse-stopping angle stays wide open76.

Coach Sources & Terminology: High-elo retake coaching across Dopai, Charla7an, and w0rthyTV consistently prioritizes regroup discipline and Spike-smoking over solo ego peeks76.

### Ultimate Economy (Orb Control, Farming & Win-Condition Ults)

Aliases: Ult tracking, orb farming, over-ulting, win-con ults.

Underlying Rule / Engine Behavior: Ultimates (6–9 points) charge via +1 per kill, +1 per death, +1 per Ultimate Orb, and +1 per completed Spike plant or defuse4. [PATCH FLAG: Patch 13.09] Killing Clove after they cast Not Dead Yet now awards an ultimate point and signature kill credit145. Dying to Spike detonation grants 0 ultimate points86.

Optimal Execution: Inspect glowing enemy ultimate icons on the scoreboard every Buy Phase and build your round plan directly around enemy win-condition ultimates (Killjoy Lockdown, Breach Rolling Thunder, Raze Showstopper, Viper's Pit). On eco rounds, aggressively farm Ultimate Orbs and hand Spike plants to teammates 1 point shy of round-winning ultimates. Spend ultimates proactively on close 50/50 gun rounds, bonus steals, and enemy economy-reset rounds rather than hoarding for five rounds274.

Decision Criteria: Deploy win-condition ultimates to win contested gun rounds or break an enemy team that just reset its loss bonus274. Never over-ult an already-decided 5v1 or a lost 1v4 eco.

Common VOD-Review Mistakes: Hoarding 100% ultimate charge across 5 straight round losses; panic-ulting unwinnable 1v4s; or forgetting enemy Killjoy/Raze/Neon ultimates exist during Buy Phase130.

Coach Sources & Terminology: Slayerkey notes enemy ult tracking as a major Gold–Diamond blocker130; high-elo economy coaching prioritizes investing ultimates specifically on enemy loss-bonus reset rounds274.

### Section 8 Quick-Reference: Macro Round-Flow & Spike Timers Table

| Macro Element / Timer | Exact Engine / Tactical Rule | Win Condition / Optimal Play | Common Ranked Failure |
| --- | --- | --- | --- |
| Round Clock | 100 s pre-plant; 4.0 s plant253 | Default 1:40–0:45; hit/split by 0:35–0:25 | Standing passive until 0:12 then dry-rushing |
| Spike Detonation | 45.0 s (beeps speed up at 20 s, 10 s, 5 s)86 | Play time, jiggle taps, layer post-plant mollies71 | Ego-swinging first fake tap in 1v1 post-plant |
| Defuse Cutoff | 7.0 s full (white ring at 7s); 3.5 s half checkpoint86 | Listen for higher pitch after half-defuse86 | Peeking 4s after high-pitch half-defuse tap |
| Man-Advantage (+1/+2) | Higher win probability via trades & crossfires | Group up, hold crossfires, guard dropped Spike72 | Overheating for solo frags; hunting 1-by-1 |
| Man-Disadvantage (-1/-2) | Passive play loses to synchronized floods | Take proactive isolated 1v1 or timing push72 | Hiding corner-tucked waiting to get double-swung |
| Retake Protocol | Regroup -> Info -> Isolate -> Swing Together -> Defuse76 | Smoke Spike or main lane; clear priority pocket first76 | Dripping in solo 1v3; smoking flanking ally215 |
| Ultimate Economy | +1 kill/death/orb/plant/defuse; 0 on Spike blast86 | Spend on 50/50 gun rounds & enemy econ-reset rounds274 | Hoarding ult 5 rounds or panic-ulting lost 1v4 |

## 9. Economy & Buy-Phase Mechanics (Current 2025–2026 Rules)

Valorant's economy is a team-synchronized resource puzzle decided before Buy Phase barriers drop274. Between 2024 and 2026, the Regen Shield (650 cr), Bandit (600 cr), Outlaw (2,400 cr), and Warden (2,900 cr) created a sharp counter-buying triangle between armor cost efficiency and exact lethal damage thresholds3.

### Credit Income, Loss-Bonus Escalation & Survival-Loss Penalty

Aliases: Credit math, loss streak, Min Next Round, 1,000-credit save trap.

Underlying Rule / Engine Behavior: Permanent Unrated/Competitive economy constants274: players begin Round 1 and Round 13 with 800 cr, cap at 9,000 cr (surplus vanishes), and reset to 5,000 cr every Overtime round274. Income events award +3,000 cr for a round win, +1,900 / +2,400 / +2,900 cr for 1, 2, or 3+ consecutive losses (resetting immediately to 1,900 upon any round win), +200 cr per kill, and +300 cr to every attacker for planting the Spike (paid win or lose), while defusing grants 0 separate credits (receiving the 3,000 win payout + 1 ult point; note some secondary blogs erroneously list +300 for defuse, but the official wiki and economy trackers confirm only Planting awards +300)218. Under the Survival-Loss Penalty, Attackers who survive a loss without planting (or after timer expiration) and Defenders who survive after Spike detonation receive only 1,000 cr with zero loss-streak bonus—forfeiting 900–1,900 credits275. Unused abilities persist through death, whereas weapons and armor reset to Classic275.

Optimal Execution: Inspect the Buy Menu's "Min Next Round" readout every buy phase274. To lock in a 3,900-credit Rifle + Heavy floor next round on an eco, hold at least 2,000 cr (before +1,900 loss), 1,500 cr (before +2,400), or 1,000 cr (before +2,900)—or 350 cr less when planning a 3,550-credit Rifle + Regen buy25. Whenever losing a round with only a pistol or cheap SMG (<1,900–2,900 cr value), die to enemies or the Spike blast rather than taking the 1,000-credit penalty277.

Decision Criteria: Survive a lost round intentionally only when carrying equipment (Rifle 2,900, Outlaw 2,400, Odin 3,200, Operator 4,700) worth substantially more than the 900–1,900 cr loss-bonus penalty forfeited274. Never save a Classic, Ghost, Sheriff, or Stinger on a lost round277.

Common VOD-Review Mistakes: Hiding alive with a Classic/Ghost on a lost Pistol Round (receiving 1,000 cr instead of 1,900 cr and landing at just 3,400 cr in Round 3)25; sitting at 9,000 credits without dropping teammates275; or solo tilt-forcing on an eco and desyncing team buys for three rounds181.

Coach Sources & Terminology: All eight coaches treat synced team buys and "Min Next Round" tracking as fundamental zero-mechanics RR gains181.

### Core Buy Cycles (Pistol Round, Round 2 Force/Anti-Eco & Round 3 Bonus)

Aliases: Opening 3-round script, anti-eco conversion, bonus round.

Underlying Rule / Engine Behavior: Opening rounds follow tight credit progression25. On Round 1 (800 cr), optimal 2026 buys span Ghost (500) + 300 util, Bandit (600) + 200 util (1-tapping Light/Regen shields ≤30 m and Heavy ≤10 m), Classic + Light Armor (400) + 400 util, Classic + Regen Shield (650) + 150 util (high sustain on low-util agents), Frenzy (450) + 350 util, or Sheriff (800)15. On Round 2 (Post-Pistol Win), winners start at 3,000+ cr and must buy full weapons + armor (Spectre, Stinger, Bulldog, Guardian, Outlaw, Marshal + Heavy or Regen Shield) to secure the 2-0 advantage25. On Round 2 (Post-Pistol Loss), losers hold 1,900 cr (or 2,200 cr with a R1 plant): the standard play is a Full Eco keeping >=1,500–1,900 cr to guarantee 4,300+ cr in Round 3, though a synchronized 5-man Round 2 Force (Bandits/Sheriffs/Stingers/Buckys) is viable—particularly after a 2,200-cr plant-loss—understanding that losing pushes the full buy to Round 425. On Round 3 (Bonus Round), R1+R2 winners carry forward surviving Round 2 guns and shields with minimal spending, aiming to kill 2–3 enemy rifles and enter Round 4 rich (5,000+ cr) regardless of outcome.

Optimal Execution: After winning R1, strongly consider Regen Shield on R2 anti-eco—leftover reserve carries directly into your R3 Bonus Round for free196. On R3 Bonus, play close-range chaos or grouped trades with surviving SMGs/Shotguns/Outlaws to shred enemy rifle economy rather than taking dry 35 m Spectre fights.

Decision Criteria: Never buy rifles in R3 while 3+ teammates are bonusing SMGs. Always force R2 as 5 or eco R2 as 5—never split 2 force / 3 eco274.

Common VOD-Review Mistakes: Saving Classics in Round 2 after winning Pistol Round; buying Vandal + Heavy solo on Round 3 Bonus while teammates keep Spectres (breaking R4 sync); or taking passive long duels on a Bonus round.

Coach Sources & Terminology: Macro coaches (Dopai, Charla7an, Woohoojin, Konpeki) treat the Pistol -> Anti-Eco -> Bonus script as mandatory ranked literacy274.

### Mid-Match Buy Archetypes (Full Buy, Half/Light Buy, Eco/Thrifty & Hero Rifle)

Aliases: Light buy, save round, thrifty, hero buy.

Underlying Rule / Engine Behavior: Standard mid-match team buy structures25: a Full Buy (3,900–4,500+ cr) pairs a 2,900-cr Rifle + Heavy Armor (or Regen Shield at 3,550–4,050 cr) + core utility25; a Half / Light Buy (1,500–2,500 cr) spends only surplus credits above your exact next-round full-buy floor on Bandits, Sheriffs, Stingers, Buckys, or Marshals + Light/Regen25; an Eco / Thrifty (0–800 cr) invests minimally to farm ult orbs, secure +300 × 5 = 1,500 team plant credits, steal rifles, or stack one close site for an upset60; and a Hero Rifle puts one rich teammate (5,500+ cr, still full-buying next round on loss) on a Vandal/Phantom while four eco teammates flash, trade, and recover the rifle if they fall.

Optimal Execution: On ecos/light buys, never default slowly down long lanes—stack 3–4 defenders on one close site (playing tight crossfires/Buckys/Bandits inside 10 m) or execute a fast 5-man utility flood onto one pocket to steal guns60. On Round 12 (halftime) or Opponent Match Point, force 100% of credits because unspent credits disappear274.

Decision Criteria: Buy a Hero Rifle only if the buyer retains >=3,900 cr next round even after losing. Never solo-force mid-half while teammates eco181.

Common VOD-Review Mistakes: Spreading 2-1-2 on eco rounds and getting picked off at 35 meters; hoarding 2,500 credits unspent on Round 12; or refusing to buy a Bandit/utility when sitting 800 cr above your next-round floor25.

Coach Sources & Terminology: Konpeki, Charla7an, and Dopai advocate aggressive close-range site stacking ("gambling") on eco rounds to maximize Thrifty win rates and economic damage60.

### The 2025–2026 Shield, Bandit, Outlaw & Warden Economy Meta

Aliases: Light/Regen shield meta, Outlaw check, Bandit eco power, Warden anchor buy.

Underlying Rule / Engine Behavior: Four interacting items define 2026 buy-phase counterplay8. Regen Shield (650 cr) saves 350 cr over Heavy, absorbs 100% of chip damage, and carries leftover reserve across rounds—frequently rivaling or beating Heavy against Vandals (since Vandals 1-tap all shields and 4-body-shot both 125 and 150 EHP in 308 ms)25—unless opponents counter with Outlaws (140 body = instant kill on 125 EHP), Phantoms past 20 m (140 HS = instant kill), Guardians (2 body = 130 dmg in 191 ms), or Bandits at 10–30 m (128 HS = instant kill)4. The Outlaw (2,400 cr) remains the economy police even after Patch 13.01's second-shot nerf (0.15 recovery, 2.25 spread, 4.0 recoil) because one body slug still deletes Light/Regen buyers10. The Bandit (600 cr, buffed Patch 13.00) reshapes eco rounds by delivering 10 m Heavy and 30 m Light 1-taps (152 / 128 HS), 0.275° FSA, and Medium pen while leaving 200 cr more than a Sheriff for abilities (Bandit + Light + 200 util = 1,200 cr; Bandit + Regen + 200 util = 1,450 cr)9. Finally, the Warden (2,900 cr, buffed Patch 13.11) gives defensive long-lane anchors 3-body kills on both 125 and 150 EHP (286 ms), 0.04° 2x ADS accuracy, and High penetration without unseating Vandal/Phantom for close-quarters flexibility8.

Optimal Execution: Read enemy credits and last-round loadouts on Tab every Buy Phase274. When enemies cluster near 3,300–3,700 cr (forced onto Light/Regen + Rifle), immediately buy Outlaw, Phantom, or Guardian to exploit the 125 EHP cap25. When spotting an enemy Outlaw, immediately upgrade from Regen/Light to Heavy Armor (1,000 cr) to survive body hits at 10 HP25.

Decision Criteria: Favor Regen Shield in Vandal-heavy, Outlaw-free lobbies, jump-spot roles, and R2->R3 bonuses73. Upgrade to Heavy Armor against Outlaws, multiple Phantoms, anti-eco SMGs/shotguns, or when banking 5,000+ credits194.

Common VOD-Review Mistakes: Autopilot-buying Light/Regen Shields repeatedly into an active Outlaw152; or buying Outlaw against rich opponents all wearing Heavy Shields152.

Coach Sources & Terminology: Charla7an (Radiant Bandit Guide, Warden analysis), Konpeki (1 Tip for Every Gun warning against Outlaws into Heavy Shields), and 2026 economy guides stress dynamic scoreboard-driven shield/weapon counter-buying152.

### Weapon Dropping, Saving vs. Exit Frags & Breaking Enemy Economy

Aliases: Requesting buys, exit fragging, resetting enemy loss bonus.

Underlying Rule / Engine Behavior: Rich teammates (6,000–9,000 cr) can buy requested guns cleanly without stopping movement (and sold requested guns refund credits since Patch 2.01)275. Saving a 2,900-cr rifle + 1,000-cr armor in an unwinnable 1v4 retains 3,900 cr of loadout value—far exceeding the 900–1,900 cr survival penalty274. Exit frags strip 3,900+ cr of enemy rifles right before detonation to break their next buy. Crucially, whenever a losing team snaps a 3-loss streak with a single round win, its loss bonus crashes from 2,900 cr down to 1,900 cr—making the immediately following round prime territory to break their economy completely274.

Optimal Execution: Buy rifles for broke teammates before purchasing a luxury Operator or Odin181. When saving in a 1v4, position outside the Spike blast sphere (align minimap footstep ring outside the Spike icon) and take only low-risk isolated exit frags85. Whenever enemies just reset their loss bonus back to 1,900, spend ultimates and full utility to smash them straight back onto an eco274.

Decision Criteria: Save primaries worth >=2,400 cr in <15% win-chance clutches274. Never risk a saved 4,700-cr Operator on a low-odds exit duel274.

Common VOD-Review Mistakes: Sitting on 7,500+ cr while refusing to drop a broke teammate (capping out at 9,000 next round and wasting income)181; donating an Operator in a hopeless 1v4 retake274; or failing to invest ultimates on enemy loss-bonus reset rounds274.

Coach Sources & Terminology: High-elo economy guides and macro coaches highlight targeting enemy loss-bonus reset rounds with ultimates as one of the sharpest strategic levers in Immortal–Radiant274.

### Section 9 Quick-Reference: 2026 Economy, Credit Math & Shield Breakpoints Table

| Economic Rule / Loadout Tier | Exact Credit Cost / Floor | Armor / Weapon Interaction | Optimal Deployment Timing |
| --- | --- | --- | --- |
| Round Win / Kill / Plant | +3,000 / +200 / +300 (team)274 | Defuse = 0 extra cr (+1 ult pt); Cap 9,000 cr274 | Always plant on lost attack rounds (+1,500 team cr)274 |
| Loss-Bonus Streak (1 / 2 / 3+) | +1,900 / +2,400 / +2,900275 | Resets to 1,900 upon winning 1 round274 | Target enemy reset round with ultimates274 |
| Survival-Loss Penalty | 1,000 cr flat (no loss bonus)275 | Costs 900–1,900 cr vs. dying25 | Only survive to keep gear worth >=2,400 cr274 |
| Eco Floor for Next Full Buy | Keep 2,000 (L1) / 1,500 (L2) / 1,000 (L3+)25 | Guarantees 3,900 cr Rifle + Heavy (-350 cr for Regen)25 | Spend only surplus credits above exact floor25 |
| Pistol Loadouts (800 cr) | Bandit (600)+Util / Ghost (500)+Util / Classic+Regen (650)25 | Bandit 1-taps Light/Regen ≤30m; Regen gives 175 round EHP15 | Match to agent utility cost & duel range15 |
| Full Buy (Heavy vs. Regen) | 3,900–4,500 cr (Heavy) vs. 3,550–4,050 cr (Regen)25 | Heavy survives Outlaw 140 / Phantom 20m+ HS; Regen saves 350 cr + regens chip193 | Heavy vs. Outlaw/Phantom/SMG; Regen vs. Vandals/chip194 |
| Eco-Steal / Force Threats | Bandit+Light (1,000), Bandit+Regen (1,250), Outlaw+Regen (3,050)25 | Punishes Light/Regen buys & narrow chokes | Stack close sites; force 100% on Round 12 / Match Point274 |

## 10. Coaching Diagnostics: Top VOD-Review Failure Modes & Coach Disagreements

Cross-examining public VOD reviews across Woohoojin, zasko III, CHARLATAN, w0rthyTV, Dopai, Slayerkey, OD26, and Konpeki reveals two decisive takeaways: twelve recurring mechanical and cognitive habits account for the majority of avoidable ranked losses from Iron through Immortal, yet these coaches also maintain six genuine philosophical disagreements rooted in elo bracket, mechanical ceiling, and learning progression.

### Catalog of Top Recurring Ranked VOD-Review Failure Modes (Iron–Immortal)

Autopilot Positioning & Zero Pre-Round Intent (Iron–Immortal): Repeating identical passive angles or running down the same corridor with no plan, failing to adapt to enemy habits, and skipping pre-round comms. Replay tell: You cannot explain why you stood there or where your exit lay 3 seconds before dying. Diagnostic owners: OD26 (This Raze Couldn't Stop Auto Piloting, pre-round intent comms), w0rthyTV (Grey Area Protocol)62.

Diagonal Peeking (W+A / W+D) & Shift-Walking at Angle Disadvantage (Iron–Diamond): Cutting horizontal velocity to ~70% with W or slow-peeking close to cover so enemies shoot your shoulder before your camera sees them. Replay tell: Dying instantaneously before the enemy appears fully on screen. Diagnostic owners: Woohoojin, Charla7an, Konpeki, zasko III29.

Rushing Shot 1 Without Target Confirmation / Shooting While Moving (Iron–Ascendant): Clicking left-click before micro-adjustment finishes or before velocity crosses under 27.5% deadzone. Replay tell: Blue movement-error bars on the Shooting Error Graph or bullet 1 whiffs beside the head followed by panic spray. Diagnostic owners: zasko III (You'll Never RUSH Your Shots Again), w0rthyTV (M.A.S.S. Protocol), Woohoojin31.

Reflexive Insta-Crouching Before Confirming a Hit (Iron–Diamond): Mentally linking left-click to Ctrl on every engagement regardless of range (25 m+), enemy count, or hit confirmation—ducking straight into low-elo body aim and erasing escape mobility. Replay tell: Dropping into crouch on shot 1 even when completely missing. Diagnostic owners: Woohoojin, Slayerkey (replaced via 2SS), Konpeki39.

Crosshair Placed Too Tight to Walls & Neck-Level Aim (Bronze–Ascendant): Holding 1 pixel off corners (unreactable at ~247 ms human reaction time against wide swings) or aiming at the collarbone instead of the 188 cm head line. Replay tell: Chronic 120-in-3 deaths and enemies running past your reticle before shot 1 fires. Diagnostic owners: Slayerkey ("The neck is not the head. Hold way wider"), Charla7an, zasko III82.

Dying With Utility or Knife Equipped in Live Sightlines (Iron–Immortal): Holding abilities or Melee while rounding uncleared corners or mid-round timing lanes (1.0–1.5 s pullout penalty). Replay tell: Death frame shows utility or knife in hand. Diagnostic owners: Charla7an, OD26, Konpeki (13 Most Common Low Elo Mistakes)111.

Staring at Defensive Smokes & Chokepoint Baiting (Silver–Ascendant): Four attackers stalling motionless in Main watching one smoke instead of flashing through, scaling behind their entry Duelist, or rotating. Replay tell: Duelist dies on site while three teammates stand frozen 15 m back. Diagnostic owners: Woohoojin (Stop losing rounds slowly while staring at smokes), OD26 (Your Duelists Arent The Problem), Dopai224.

Blind Utility Dumping With Zero Info or Follow-Up (Bronze–Diamond): Burning flashes, stuns, or mollies reflexively at 1:38 with zero confirmed enemy locations and nobody staged to swing. Replay tell: Entering post-plant/retake empty-handed after zero utility impact. Diagnostic owners: Slayerkey (refrain from using abilities without enemy info), OD26 (How to PERFECT Your Utility Usage)62.

Overheating in Man-Advantage & Playing Scared in Man-Disadvantage (Silver–Immortal): Hunting solo frags after securing a 5v4 pick or chasing 1-by-1 post-plant, while conversely hiding corner-tucked in 2v4s until double-swung. Replay tell: Dropping 5v3 / 4v2 leads via staggered solo deaths. Diagnostic owners: Dopai, Slayerkey, Charla7an, Woohoojin72.

Poor Trade Spacing & Staggered Retakes (Silver–Immortal): Peeking 1.5–2 seconds after an ally dies instead of swinging on contact, or running single-file into collat sprays. Replay tell: Killfeed displays three allied deaths spaced 2–3 seconds apart with zero trades. Diagnostic owners: Dopai, OD26, w0rthyTV60.

Unfocused Crosshair While Rotating & Unsafe Minimap Glances (Iron–Diamond): Letting the crosshair droop into walls/floors during rotates and staring top-left while exposed to live sightlines. Replay tell: Dying mid-rotate to a lurker before lifting the crosshair. Diagnostic owners: OD26 (When Should I be Looking At My MiniMap?), Charla7an, Konpeki114.

Economic Desynchronization & Outlaw/Shield Blindness (Bronze–Ascendant): Tilt-forcing solo on team ecos, surviving lost pistol rounds for the 1,000 cr penalty, buying Outlaws into Heavy Shields, or autopilot-buying Light/Regen into enemy Outlaws. Replay tell: Teammates enter Round 4 split between Vandals and Classics. Diagnostic owners: Konpeki, Charla7an, Dopai152.

### Six Major Philosophical Disagreements Across the Eight Coaches

1. Burst-Strafing Orthodoxy vs. Decisive Stop-and-Commit Gunplay

Woohoojin (foundational Gunfight Hygiene) and Slayerkey (2SS: Two-Strafe Slayer, targeting 2-burst -> strafe -> 2-burst across ~80% of Vandal/Phantom fights) prescribe disciplined burst-strafing as the universal mechanical backbone through Platinum–Ascendant39. Dopai directly challenged that orthodoxy in his 2026 high-Radiant breakdowns (ion2x Proves that Burst Strafing is Dead, florescent proves that burst strafing is overrated), showing top duelists frequently bypassing rhythmic strafe loops—stopping decisively once, finishing cleanly via crisp micro-aim or Patch 11.08 protected sprays before a burst-strafer completes their first sidestep52. Practical Synthesis: Drill strict burst-strafing (2SS / Woohoojin hygiene) from Iron through Diamond to eradicate panic crouch-spraying; at Ascendant–Radiant, deploy burst-strafing primarily as a miss-recovery loop rather than a mandatory delay when bullet 1 is already locked on target52.

2. Movement-Aiming (Overaiming) vs. Direct Micro-Flick & Target Confirmation

Woohoojin's Overaim Drill trains players to strafe immediately on sight, intentionally place the crosshair past the target's head, and let lateral movement carry the crosshair onto the head before stopping31. Mechanical specialists like zasko III (alongside raw aim-training critics) champion shortest-path mouse efficiency—Peek -> Stop -> Fast Micro-Flick -> Confirm Target -> Shoot under 300 ms—warning against both excessive movement reliance and sluggish "calm aim" habits55. Similarly, w0rthyTV flags over-movement in You're Relying Too Much On Your Movement while codifying sequential M.A.S.S. (Move–Aim–Stop–Shoot)34. Practical Synthesis: Use Woohoojin's overaim drill to cure the low-elo habit of standing motionless while aiming in 50/50 duels47; transition toward zasko III's direct 300 ms micro-flick confirmation once movement-aim coordination is fluid55.

3. Counter-Strafing Necessity vs. Pure Release-to-Stop / Deadzoning

Community tick testing and Woohoojin downplay CS-style opposite-key tap counter-strafing because Valorant's fast deceleration narrows the edge to roughly 9–23 ms to accuracy, prioritizing deadzoning (continuous reversal) and simple key release instead36. Konpeki takes a targeted middle position (Is Counter Strafing IMPORTANT in VALORANT?), defending counter-strafing across four specific micro-cases (Jiggle Peeks, Slicing the Pie, Flicks + Strafes, and Scoped Weapons)41. Practical Synthesis: Do not invest weeks forcing CS counter-strafing from scratch if you play only Valorant—master deadzoning and release-to-stop first, reserving crisp opposite-key reversals for tight jiggles and scoped snipers36.

4. Static Peripheral Angle Holding vs. Dynamic Jiggle Holding

zasko III (How to ACTUALLY angle hold properly) advises holding properly selected off-angles completely still—focusing peripherally on your reticle without moving the mouse, click-timing the instant the enemy crosses, and immediately stepping behind cover without waiting for kill confirmation82. Community counter-advice frequently urges spamming tiny A-D micro-strafes while holding to blunt Peeker's Advantage82, while Charla7an focuses upstream on eliminating bad common-angle holds via positioning rather than salvaging them mechanically202. Practical Synthesis: Hold motionless and click-time on unexpected off-angles and Operators (zasko III); stay dynamic, jiggle-hold on timing, or tuck behind cover on common pre-aimed angles (Charla7an).

5. Mechanics-First vs. Gamesense/Advantage-First Climb Philosophy

OD26 (Game Sense Isn't YOUR Issue—advising sub-Immortal 3 players to prioritize mechanics, fight selection, and mindset over deep pro theory)124 and Woohoojin (One Month to Gold mechanical routine)40 emphasize clean mechanics first. Conversely, Slayerkey asserts "Aim is an overrated concept" compared to positioning, Danger Squares, man-advantage play, and never taking dry fights without utility or a teammate77, and Dopai demonstrates a 208 ACS player hitting Rank 18 Radiant through elite macro and fundamentals260. Practical Synthesis: Below Gold–Platinum, mechanical errors (movement spread, floor-aiming, panic spraying) cap every strategic play40; from Platinum to Radiant, fight selection, trade spacing, and macro fundamentals multiply mechanical output far faster than extra hours in aim trainers78.

6. Reactive Info-Gated Utility vs. Proactive Structured Playbooks

Slayerkey advises holding abilities unless you know where enemies are ("refrain from using abilities if you do not know where the enemy is"), preventing chronic solo-queue util waste77. Charla7an (The Ranked Playbook) and Woohoojin (Pro Defaults) advocate proactive, scripted round-start utility routines that create map control and gather information systematically267. Practical Synthesis: Run proactive scripted utility with rechargeable 50-second signatures and default smokes to capture contested lanes; apply Slayerkey's info-gating strictly to finite, non-rechargeable basic abilities (mollies, flashes, shock darts, pulls).

### Section 10 Quick-Reference: Comparative Matrix of the Eight VOD-Review Coaches

| Coach / Channel | Core Coaching Identity | Verified Signature Frameworks & Drills | Primary Mechanical / Tactical Philosophy | Sweet-Spot Target Audience |
| --- | --- | --- | --- | --- |
| Woohoojin | Structured fundamentals, gunfight hygiene & pro defaults | Gunfight Hygiene, Overaim Drill, Deadzone Benchmarks, One Month to Gold, Voltaic x WHJ32 | Drill clean movement-aim mechanics first; layer structured defaults & angle geometry above Gold40 | Iron – Ascendant (high-structure learners)136 |
| zasko III | Pure 1-on-1 mechanical precision & duel speed | End Your Gunfights In 300ms, Tayden's Micro Flick 250ms, Angle Tracing, Anti-"Calm Aim"51 | Eliminate wasted movement, panic clicks & stutter-steps; optimize raw target confirmation & peripheral hold click-timing51 | Gold – Radiant (mechanics bottlenecks)281 |
| CHARLATAN (@Charla7an / Live) | Solo-queue carry fundamentals & full-match VOD archives | O.F.A. (One For All) aim routine, The Ranked Playbook, Angle Holding & Crosshair Guides, 2026 weapon guides120 | Consistent solo-queue winrate built on repeatable positioning, head-height pre-aiming & meta weapon mastery120 | Bronze – Immortal (solo-queue grinders)281 |
| w0rthyTV | Structured rank-up systems, comms & self-VOD review | M.A.S.S. Protocol (Move-Aim-Stop-Shoot), Grey Area Protocol, Off-Angle Mastery, 3 Types of Comms, VOD Review System34 | Remove mid-duel indecision; pair clean stopping protocols with disciplined off-angles & structured self-review208 | Silver – Immortal (systematic climbers)286 |
| Dopai | High-elo macro, pro POV analysis & adaptive mechanics | The Dojo, Valorant Fundamentals 101, 2026 pro breakdowns (Cryocells, ion2x, florescent, 208 ACS Rank 18)52 | Challenge rigid mechanical dogma; prioritize decisive duels, tempo control & round-winning macro over ACS52 | Platinum – Radiant (high-elo & macro)269 |
| Slayerkey | Gamesense, solo-queue consistency & advantage play | 2SS (Two-Strafe Slayer), Danger Squares, 30-Day Rankup Routine, Advantage-Based Play54 | Aim is secondary to stacking advantages (teammate trades, man-advantage, info-gated util, wide crosshair placement)77 | Bronze – Immortal (gamesense & consistency)54 |
| OD26 | Anti-autopilot coaching & confidence/aggression calibration | Anti-Autopilot VODs, Minimap Reading, Learn How To SWING, Sheriff Only to Immortal, Pre-Round Intent Comms62 | Sub-Immortal 3 players need crisp fight selection, intentional swings & mental focus over abstract theory124 | Gold – Immortal 3 (hardstuck / autopilot fixes)62 |
| Konpeki | Comprehensive gun mechanics, movement tech & role clarity | Immortal Roadmap Program (IRP), ALL Gun Mechanics in 33m, 4 Counter-Strafe Uses, Silent Rope Drop, 13 Low-Elo Mistakes41 | Master exact weapon mechanics, counter RNG mathematically, specialize in one main role & eliminate low-elo traps147 | Iron – Diamond (foundational encyclopedia)111 |

Works cited

Patch Notes - VALORANT, https://playvalorant.com/en-us/news/tags/patch-notes/

VALORANT updates - metammo, https://metammo.com/valorant-guide/updates

VALORANT Patch 12.00 notes: new Bandit sidearm, limited-time, https://dotesports.com/valorant/news/valorant-patch-12-00-notes

VALORANT Patch Notes 9.10, https://playvalorant.com/en-gb/news/game-updates/valorant-patch-notes-9-10/

VALORANT Patch Notes 9.11, https://playvalorant.com/en-us/news/game-updates/valorant-patch-notes-9-11/

VALORANT Patch Notes 11.08, https://playvalorant.com/en-us/news/game-updates/valorant-patch-notes-11-08/

VALORANT Patch Notes 12.09, https://playvalorant.com/en-us/news/game-updates/valorant-patch-notes-12-09/

Valorant Warden Stats, Buffs, and When to Buy It - GameBoost, https://gameboost.com/blog/valorant-warden-guide

Valorant Patch Notes 13.00 Buffs Sentinels and Introduces New, https://beebom.com/valorant-patch-notes-13-00/

VALORANT Patch Notes 13.01: Adjustments to Agents and Guns, https://tracker.gg/valorant/articles/valorant-patch-notes-12-11-my-valorant-card-bug-fixes-and-more-2

Valorant Footstep Radius : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/vhmo2g/valorant_footstep_radius/

Valorant counter-strafing mechanics - Discord, https://discord.com/topics/679877028991860876/1556727731432071229

Valorant Movement & Tracking Guide — Stopping, Jiggle Peeks, Drills, https://aimfinder.pro/guides/valorant-movement-and-tracking

VALO U - MECH 130: Movement Speed - YouTube, https://www.youtube.com/watch?v=pq2EYH4MuI8

VALORANT's New Bandit Pistol: The Ultimate Guide to Stats, https://www.dtgre.com/2026/01/valorant-bandit-pistol-guide-patch-12-0.html

Shorty - Valorant Wiki - Fandom, https://valorant.fandom.com/es/wiki/Shorty

Ares - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Ares

VALORANT Weapons and Gear Portal: Rifles - Liquipedia, https://liquipedia.net/valorant/Portal:Weapons/Rifles

VALORANT Weapons and Gear Portal: Sidearms - Liquipedia, https://liquipedia.net/valorant/Portal:Weapons/Sidearm

Speed comparison while running 50m with Knife, Phantom, Sheriff, https://www.reddit.com/r/VALORANT/comments/g1436u/speed_comparison_while_running_50m_with_knife/

Bucky - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Bucky

Outlaw - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Outlaw

Marshal - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Marshal

Why the Warden could disrupt VALORANT's stale meta in 2026, https://kyusaimedia.com/esports/warden-in-valorant-meta

unknown_url

Patch Notes/3.0 - Valorant Wiki - Fandom, https://valorant.fandom.com/wiki/Patch_Notes/3.0

Operator - Valorant Wiki - Fandom, https://valorant.fandom.com/fr/wiki/Operator

VALORANT Patch Notes 0.50, https://playvalorant.com/en-us/news/game-updates/valorant-patch-notes-0-50/

How to run faster? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/15jtlpt/how_to_run_faster/

Why am I so bad? What am I doing wrong? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1r1xj0a/why_am_i_so_bad_what_am_i_doing_wrong/

Woohoojin overaim deadzone drill - am I doing it right? : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/15g23cv/woohoojin_overaim_deadzone_drill_am_i_doing_it/

Stop moving like a noob | Movement Mastery pt. 1 - YouTube, https://www.youtube.com/watch?v=nm_n2lvHbsM

New player wanting advice to improve at a steady rate : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/1yeor3y/new_player_wanting_advice_to_improve_at_a_steady/

I need help to get better. : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1ptzxpu/i_need_help_to_get_better/

How to Get INSANE MOVEMENT in Valorant - YouTube, https://www.youtube.com/watch?v=-xDly_9FAzs

what is the consensus on counterstrafing or should u just let go of, https://www.reddit.com/r/VALORANT/comments/1hkjkxm/what_is_the_consensus_on_counterstrafing_or/

"Counter-strafing in Valorant is EXTREMELY important! You should, https://www.reddit.com/r/VALORANT/comments/1vej3k7/counterstrafing_in_valorant_is_extremely/

What is the consensus on if counter-strafing is quantitatively faster, https://www.reddit.com/r/VALORANT/comments/1t67mmj/what_is_the_consensus_on_if_counterstrafing_is/

The fighting style I teach every student - YouTube, https://www.youtube.com/shorts/-DcRjrkWOWI

I guarantee this routine will get you to gold - YouTube, https://www.youtube.com/watch?v=JxP2y_q51IE

Is Counter Strafing IMPORTANT in VALORANT? - YouTube, https://www.youtube.com/watch?v=vsMH1Nz7ybg

Valorant Patch Notes 11.08 Brings Major Agent Balance, Map, https://beebom.com/valorant-patch-notes-11-08-agent-balance-map-changes-and-weapon-updates/

Valorant - Corey Brennan, https://corey-brennan.github.io/Project/weapons.html

Is 'mirror strafing' considered a bad habit? : r/FPSAimTrainer - Reddit, https://www.reddit.com/r/FPSAimTrainer/comments/1fvz26v/is_mirror_strafing_considered_a_bad_habit/

r/CompetitiveApex on Reddit: Why do pros mirror strafe and counter, https://www.reddit.com/r/CompetitiveApex/comments/1jw8roe/why_do_pros_mirror_strafe_and_counter_strafe_who/

Community – tagged "Tutorial" – Redragonshop, https://redragonshop.com/blogs/community/tagged/tutorial

Im trying the woohoojin overaim drill. Any tips on how to improve?, https://www.reddit.com/r/AgentAcademy/comments/1g2grgk/im_trying_the_woohoojin_overaim_drill_any_tips_on/

you only have 3 seconds - YouTube, https://www.youtube.com/watch?v=OYMBxXsPv0g

can a high immortal/radiant player please tell me that crouch, https://www.reddit.com/r/VALORANT/comments/138zdh9/can_a_high_immortalradiant_player_please_tell_me/

How to use Vandal in short range combats? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/138vhxs/how_to_use_vandal_in_short_range_combats/

How To ACTUALLY Move In Valorant. - YouTube, https://www.youtube.com/watch?v=OZ3oSiHA8ts

florescent proves that burst strafing is overrated - YouTube, https://www.youtube.com/watch?v=zjxVsaszQUg

ion2x Proves that Burst Strafing is Dead - YouTube, https://www.youtube.com/watch?v=ajpBlCMbUSk

Shoot slower, kill faster than an Immortal (NO BS) - YouTube, https://www.youtube.com/watch?v=ho2uPd3gf90

Should I be doing Woohoojin's overaim aim technique in my games, https://www.reddit.com/r/VALORANT/comments/1hqasib/should_i_be_doing_woohoojins_overaim_aim/

04: On Peeker's Advantage & Ranked - VALORANT, https://playvalorant.com/en-gb/news/game-updates/04-on-peeker-s-advantage-ranked/

How do you peak someone when you know they're holding the angle?, https://www.reddit.com/r/VALORANT/comments/1g7neq8/how_do_you_peak_someone_when_you_know_theyre/

Explain swinging in CS terns : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1cb2jlr/explain_swinging_in_cs_terns/

คู่มือการเคลื่อนไหวใน VALORANT สำหรับผู้เล่นมือใหม่| Codashop Blog TH, https://news.codashop.com/th/valorant-movement-guide/

How to Execute Sites in Valorant 2026: Basic Attack Setups - Boosteria, https://boosteria.org/guides/execute-sites-valorant-2026-basic-attack-setups

what do I need to work on? (bronze 3) : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/117y7fq/what_do_i_need_to_work_on_bronze_3/

OD26 - YouTube, https://www.youtube.com/@OD26/videos

Clip from magixx stream. How do you react to this in cs2? - Reddit, https://www.reddit.com/r/cs2/comments/1lzprzp/clip_from_magixx_stream_how_do_you_react_to_this/

Can someone explain how to figure out which angle has an ... - Reddit, https://www.reddit.com/r/VALORANT/comments/1ajn5i9/can_someone_explain_how_to_figure_out_which_angle/

End Your Gunfights In 300ms | Mechanical Coaching - YouTube, https://www.youtube.com/watch?v=7Dr_HfOzNQc

Does it make noise while u switch guns? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/140b47f/does_it_make_noise_while_u_switch_guns/

Get INSANE Movement (NO BS) | Valorant Movement Guide, https://www.youtube.com/watch?v=tDC2vISCHHA

VALORANT NASIL PEEKLENİR | BÜTÜN PEEK ÇEŞİTLERİ, https://www.youtube.com/watch?v=bUoYI2qtRQY

how do people silent drop from any height in valorant? - Reddit, https://www.reddit.com/r/VALORANT/comments/1rm8tj3/how_do_people_silent_drop_from_any_height_in/

How to silently jump and grab a rope at ANY speed : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/r7fcuq/how_to_silently_jump_and_grab_a_rope_at_any_speed/

Gun Hygiene - I won 85% of my close range fights : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/1fyogn0/gun_hygiene_i_won_85_of_my_close_range_fights/

What is the one crucial tip you would give for each rank? - Reddit, https://www.reddit.com/r/VALORANT/comments/ykxupn/what_is_the_one_crucial_tip_you_would_give_for/

The best way to utilize regen shields : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1gx58ai/the_best_way_to_utilize_regen_shields/

VALORANT Warden After Patch 13.11: When to Buy It Over the, https://www.kakao.gg/en/games/valorant/valorant-warden-after-patch-1311-when-to-buy-it-over-the-vandal-or-phantom

Valorant Warden Rifle Guide: Precision & Power | eSports Insights, https://bo3.gg/valorant/articles/the-ultimate-warden-guide-for-valorant

VALORANT Retake Guide: Teamplay That Wins Sites | BoostRoom, https://boostroom.com/blog/retake-guide-how-to-re-take-sites-with-teamplay-even-in-solo-queue

What have you tried to get better at Valorant? : r/AgentAcademy, https://www.reddit.com/r/AgentAcademy/comments/1g7hp5e/what_have_you_tried_to_get_better_at_valorant/

Level-Context Aim Training, Devlog #1: Valorant's Ascent A Site in, https://jo3ast.blog/2026/12/01/level-context-aim-training-devlog-1-ascent-a-site-kovaaks/

Why do I feel like pro players crouch spray all the time even ... - Reddit, https://www.reddit.com/r/VALORANT/comments/16luual/why_do_i_feel_like_pro_players_crouch_spray_all/

Bulldog - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Bulldog

Patch 9.10 - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Patch_9.10

Am I just not cut out for this game and will never be? : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/1kgma4g/am_i_just_not_cut_out_for_this_game_and_will/

w0rthyTV - YouTube, https://www.youtube.com/user/kris8144/videos

Valorant minimap guide: multiple ways to use the radar like a pro, https://www.oneesports.gg/valorant/valorant-minimap-guide-radar/

(TIP) If you place the circumference of your sound circle on the edge, https://www.reddit.com/r/VALORANT/comments/s894qc/tip_if_you_place_the_circumference_of_your_sound/

Summary of Valorant Spike Specifications｜ゆゆじゃん - note, https://note.com/yuyujan11_valo/n/n5021ca2dddd0?hl=en

Glossary - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Glossary

Valorant/Equipment - NamuWiki, https://en.namu.wiki/w/%EB%B0%9C%EB%A1%9C%EB%9E%80%ED%8A%B8/%EC%9E%A5%EB%B9%84

You get fall damage if you jump before using Yoru's ... - Reddit, https://www.reddit.com/r/VALORANT/comments/ky2mnf/you_get_fall_damage_if_you_jump_before_using/

why is there fall damage in valorant? - Reddit, https://www.reddit.com/r/VALORANT/comments/1hosdhf/why_is_there_fall_damage_in_valorant/

r/VALORANT on Reddit: A Trick to win FREE CLUTCHES and leave, https://www.reddit.com/r/VALORANT/comments/ts73zm/a_trick_to_win_free_clutches_and_leave_your/

MASTER Silent Drop in 30 Seconds - Valorant - YouTube, https://www.youtube.com/shorts/StTklQrdDI4

Drop a tip from your main that most people might not know - Reddit, https://www.reddit.com/r/VALORANT/comments/1eacwhh/drop_a_tip_from_your_main_that_most_people_might/

(OLD) How to Master Neon Movement in Valorant (The Best Guide), https://www.youtube.com/watch?v=fXI2bjuVtxc

Is Rope Accuracy here to stay? It seems a bit overpowered with the, https://www.reddit.com/r/VALORANT/comments/g2je06/is_rope_accuracy_here_to_stay_it_seems_a_bit/

Valorant movement tricks | ValorantTracker.org, https://valoranttracker.org/guides/2-valorant-movement-tricks

Stinger - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Stinger

Spectre - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Spectre

How to SILENT DROP on ROPES in VALORANT - YouTube, https://www.youtube.com/shorts/A22Dv8tCrXQ

Judge - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Judge

Patch Notes/8.11 - Valorant Wiki - Fandom, https://valorant.fandom.com/wiki/Patch_Notes/8.11

Frenzy - Valorant Wiki - Fandom, https://valorant.fandom.com/es/wiki/Frenzy

Valorant Warden Weapon Explained: Price, Damage, and More, https://beebom.com/valorant-warden/

Classic Information - Valorant Tracker Database, https://tracker.gg/valorant/db/weapons/classic

Guardian Stats & Guide - Valorant Rifle (2026) - MetaBot.GG, https://metabot.gg/en/valorant/weapon/Guardian/overview

Valorant Warden Guide: Stats, Tips & When to Buy - EGamersWorld, https://egamersworld.com/blog/warden-in-valorant-stats-key-features-and-when-to--WNrT3dHLY

Valorant Operator weapons - OP.GG, https://op.gg/valorant/weapons/Operator

Valorant Ghost weapons - OP.GG, https://op.gg/valorant/weapons/Ghost

Odin Information - Valorant Tracker Database, https://tracker.gg/valorant/db/weapons/odin

Anyone else think the tagging slow is overtuned. : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/fzppjk/anyone_else_think_the_tagging_slow_is_overtuned/

13 Most Common Low Elo Mistakes in Valorant - YouTube, https://www.youtube.com/watch?v=1ipFDyilXOc

there is a higher gap between the accuracy of the phantom ... - Reddit, https://www.reddit.com/r/VALORANT/comments/i6che2/there_is_a_higher_gap_between_the_accuracy_of_the/

I'm at a loss : r/FPSAimTrainer - Reddit, https://www.reddit.com/r/FPSAimTrainer/comments/1mbx6p4/im_at_a_loss/

r/VALORANT on Reddit: Can a gold players lobby beat an iron, https://www.reddit.com/r/VALORANT/comments/18gka10/can_a_gold_players_lobby_beat_an_iron_players/

ChefJay92onYT (u/ChefJay92onYT) - Reddit, https://www.reddit.com/user/ChefJay92onYT/

3 Reasons You Keep Whiffing in Valorant.. - YouTube, https://www.youtube.com/watch?v=28yvjExaR80

How to ACTUALLY angle hold properly.. (In-depth Breakdown), https://www.youtube.com/watch?v=eHFbWEQrbfY

Your Aim Could Be So Much Better.. (How To Aimtrain For TacFPS), https://www.youtube.com/watch?v=yvRvu6pZ3EM

32 yo Unc getting stressed! : r/FPSAimTrainer - Reddit, https://www.reddit.com/r/FPSAimTrainer/comments/1t5clew/32_yo_unc_getting_stressed/

How to Get PERFECT Crosshair Placement in Valorant - YouTube, https://www.youtube.com/watch?v=AcwskuUQiMY

Need some valorant aim tips plzzz help. : r/valorantindia - Reddit, https://www.reddit.com/r/valorantindia/comments/1x6svlh/need_some_valorant_aim_tips_plzzz_help/

In one call.. he learnt to fight like an IMMORTAL - YouTube, https://www.youtube.com/watch?v=-ufd8fmvZLA

He Was A Little Tilted... (Valorant Coaching) - YouTube, https://www.youtube.com/watch?v=cP479yq3hZ0

Game Sense Isn't YOUR Issue - YouTube, https://www.youtube.com/watch?v=57A2RnYPaTg

My aim is terrible. Is it over for me? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1rp6wf1/my_aim_is_terrible_is_it_over_for_me/

Hardstuck Plat 3, peaked D1, can I climb? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/11382ml/hardstuck_plat_3_peaked_d1_can_i_climb/

High School Esport Coaching Advice : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/16s2vqe/high_school_esport_coaching_advice/

Valorant ONE FOR ALL (O.F.A.) Training by Charla7an, https://steamcommunity.com/sharedfiles/filedetails/?id=3614125948&searchtext=

Woohoojin Voltaic Aim Training Routine | PDF - Scribd, https://www.scribd.com/document/718340931/Voltaic-x-WHJ-Routine

I've Coached 1,000+ Players Across All Ranks – AMA! : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/1hmwu8b/ive_coached_1000_players_across_all_ranks_ama/

How To PEEK & CLEAR Angles! Crosshair Placement Guide Part 2, https://www.youtube.com/watch?v=McObrCzx4Tc

How (And When) To ACTUALLY Trace Angles.. - YouTube, https://www.youtube.com/watch?v=w_ao9DAeZyc

Been following Woohoojin's path to gold routine for 3 weeks, still, https://www.reddit.com/r/VALORANT/comments/15pc4ze/been_following_woohoojins_path_to_gold_routine/

How To Fight Like An Immortal.. | Mechanical Coaching - YouTube, https://www.youtube.com/watch?v=cGPcedxCZA4

Best Agents & Maps for Phantom (2026) — Valorant Weapon Guide, https://www.dodge.gg/valorant/news/phantom-weapon-guide-2026

How to actually improve in valorant, from an ex pro level player, https://www.reddit.com/r/VALORANT/comments/13i85n9/how_to_actually_improve_in_valorant_from_an_ex/

Does unbinding my crouch key actually break the habit? - Reddit, https://www.reddit.com/r/VALORANT/comments/185j8qa/does_unbinding_my_crouch_key_actually_break_the/

Your Movement is the Real Problem | Gunfight Hygiene - YouTube, https://www.youtube.com/watch?v=fJ5ClU3EzWc

Gunfight Hygiene for Every Gun | Radiant Coaching - YouTube, https://www.youtube.com/watch?v=SI7yUp67KT8

Your Gunfight Hygiene Is The Real Problem. [2024 Version] - YouTube, https://www.youtube.com/watch?v=NGP2wA2vcN0

VALORANT // Patch Notes 13.00 - Reddit, https://www.reddit.com/r/VALORANT/comments/1udgrpq/valorant_patch_notes_1300/

It took 2 years for players to realise that the Outlaw is broken ... - Reddit, https://www.reddit.com/r/ValorantCompetitive/comments/1rb2xa3/it_took_2_years_for_players_to_realise_that_the/

Guardian - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Guardian

VALORANT Bandit Update History, https://update-tracker.org/en/topics/valorant/bandit/

Patch 13.09 - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Patch_13.09

Weapon run speed in valorant - Reddit, https://www.reddit.com/r/VALORANT/comments/t0ufoi/weapon_run_speed_in_valorant/

How to Beat Valorant's RNG - YouTube, https://www.youtube.com/watch?v=mp_o0nhHLlM

ALL Valorant Gun Mechanics in 33 Minutes (No BS) - YouTube, https://www.youtube.com/watch?v=1y2R4aTY4l8

All Valorant Guns (+Shop Details) - Mobalytics, https://mobalytics.gg/blog/valorant/valorant-guns-shop-details/

Which sounds can your enemies hear? - Valorant Tracker, https://tracker.gg/valorant/articles/which-sounds-can-your-enemies-hear

Phantom > Vandal debate settled : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/w8dzm0/phantom_vandal_debate_settled/

1 Tip for Every Gun in Valorant - YouTube, https://www.youtube.com/watch?v=JZTow66UGZE

The New Gun Warden Has a BIG Problem... - YouTube, https://www.youtube.com/watch?v=5_shk-Frm0E

Punished for going for headshots in low elo?? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1ibhicy/punished_for_going_for_headshots_in_low_elo/

https://www.instalock.net/wiki/weapons

Valorant Weapons Damage Stats - ValorantStrike, https://valorantstrike.com/armory/valorant-weapons-damage-stats/

Weapons - Valorant Guide - IGN, https://www.ign.com/wikis/valorant/Weapons

Patch 6.11 - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Patch_6.11

Valorant Patch Notes 9.10: Regen Shield, Agent Changes and More, https://tracker.gg/valorant/articles/valorant-patch-notes-9-10-regen-shield-agent-changes-and-more

Valorant Brings New Weapon in Patch Notes 12.00 - U7BUY, https://www.u7buy.com/blog/valorant-brings-new-weapon-in-patch-notes-12-00/

Patch Notes/12.00 - Valorant Wiki - Fandom, https://valorant.fandom.com/wiki/Patch_Notes/12.00

Whats the general rule of thumb for wallbanging : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/1enl86w/whats_the_general_rule_of_thumb_for_wallbanging/

CHARLATAN | Radiant Coach - YouTube, https://www.youtube.com/@Charla7an/videos

Complete VALORANT Guns Guide 2026: All Pistols, Rifles & More, https://www.strafe.com/articles/read/mastering-the-arsenal-a-comprehensive-guide-to-valorant-guns/

Bucky right click only shoots 1 pellet? EXPLAINED. - Reddit, https://www.reddit.com/r/VALORANT/comments/g264c1/bucky_right_click_only_shoots_1_pellet_explained/

About the Bucky's R-click : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1e4cs2d/about_the_buckys_rclick/

Valorant Patch Notes, Simplified | GOACHING, https://www.goaching.gg/valorant-guides/patch-notes

What's the purpose of the Bucky right click? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1ishmzx/whats_the_purpose_of_the_bucky_right_click/

Valorant All Weapons 2026 | PDF - Scribd, https://www.scribd.com/document/1073435234/Valorant-All-Weapons-2026

Guns Archives - Mobalytics, https://mobalytics.gg/blog/valorant/guns/feed/

Patch Notes 12.00 : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1q5juko/patch_notes_1200/

Why spend $2250 on a Guardian when you can get a sheriff for $850?, https://www.reddit.com/r/VALORANT/comments/sr4nk6/why_spend_2250_on_a_guardian_when_you_can_get_a/

Valorant Warden Buff: 2 Changes in Patch 13.11 - YouTube, https://www.youtube.com/shorts/xJTYBSKa1rU

What makes the Phantom better than the Vandal? : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/rp1jrg/what_makes_the_phantom_better_than_the_vandal/

VALORANT | What Changed in Patch 9.10｜saku - note, https://note.com/saku_o817/n/nb34ad474b54a?hl=en

Outlaw - Valorant Wiki - Fandom, https://valorant.fandom.com/fr/wiki/Outlaw

Marshal | VALORANT Wiki - Fandom, https://valorant.fandom.com/de/wiki/Marshal

Outlaw Shows Riot is DELUSIONAL and is the pre nerf R8 Revolver, https://www.reddit.com/r/VALORANT/comments/18qb7kd/outlaw_shows_riot_is_delusional_and_is_the_pre/

Valorant 13.01 Patch Buffs Yoru, Nerfs Outlaw, and Improves Rank, https://www.talkesport.com/news/valorant/valorant-13-01-patch-notes/

Hey so level 20 here : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1qq0dus/hey_so_level_20_here/

Understanding the Valorant Economy - How to maximize your money, https://www.youtube.com/watch?v=Oy0ck5J2nMg

Valorant Agents + Guns explained vs CS:GO - Reddit, https://www.reddit.com/r/VALORANT/comments/15wxl31/valorant_agents_guns_explained_vs_csgo/

This is How Radiants ABUSE the Operator | Valorant Visual Guide, https://www.youtube.com/watch?v=3MWMVwZpwc4

Odin - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Odin

Odin | VALORANT Thai Wiki | Fandom, https://valorant.fandom.com/th/wiki/Odin

Is spam-fire with Odin the meta in Valorant's lower elo? - Sportskeeda, https://www.sportskeeda.com/valorant/valorant-odin-spam-fire-meta

VALORANT Patch Notes 12.00, https://playvalorant.com/en-us/news/game-updates/valorant-patch-notes-12-00/

Valorant Wall Penetration Explained and Why it is JANKY - Reddit, https://www.reddit.com/r/VALORANT/comments/h9npsl/valorant_wall_penetration_explained_and_why_it_is/

Valorant Wall Penetration Explained and Why it is JANKY - YouTube, https://www.youtube.com/watch?v=BnJ3ilEQ_uQ

How does one tell which walls can have bullets shot through them?, https://www.reddit.com/r/VALORANT/comments/159qw0q/how_does_one_tell_which_walls_can_have_bullets/

How To Find Mistakes In Your OWN Gameplay - YouTube, https://www.youtube.com/watch?v=gK5YhTcJtKM

Can someone explain the math behind armor? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/fvxa8w/can_someone_explain_the_math_behind_armor/

Valorant Regen Shield: What Is the New Armor Type? - Beebom, https://beebom.com/valorant-regen-shield-explained/

[HUGE CHANGES] VALORANT Patch Notes 9.10 - Reddit, https://www.reddit.com/r/ValorantCompetitive/comments/1guxwqx/huge_changes_valorant_patch_notes_910/

What is the regen sheild : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1gw8gq0/what_is_the_regen_sheild/

With Regen Shield Being Out For A While Now, What's Your 2nd, https://www.reddit.com/r/VALORANT/comments/1hdmvvj/with_regen_shield_being_out_for_a_while_now_whats/

Skye Can't Heal Herself. Every Heal In Valorant, Ranked - YouTube, https://www.youtube.com/shorts/AuSuMVK_i_k

Massive VALORANT 9.10 patch brings Regen Shield, Phoenix buffs, https://www.reddit.com/r/VALORANT/comments/1guxrkq/massive_valorant_910_patch_brings_regen_shield/

Regen Shield recharged at the exact moment shock dart landed, https://www.reddit.com/r/VALORANT/comments/1hbuq0x/regen_shield_recharged_at_the_exact_moment_shock/

Is my peek Bad or is it my aim. : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1mfqoak/is_my_peek_bad_or_is_it_my_aim/

Why Angle Advantage Doesn't Matter... Let Me Explain. - YouTube, https://www.youtube.com/watch?v=60gf-Z67Mvg

You're Holding Angles WRONG in Valorant - YouTube, https://www.youtube.com/watch?v=6nLdwjK5r5Q

Your POSITIONING is BAD for Holding Angles in VALORANT! (PRO, https://www.youtube.com/watch?v=SFeke4vk_4s

How Is VALORANT Combating The Greatest Flaw In FPS Gaming?, https://www.youtube.com/watch?v=DgucgFvXsBw

What is the ONE most important thing that helped you improve?, https://www.reddit.com/r/VALORANT/comments/1xtu8ac/what_is_the_one_most_important_thing_that_helped/

How to ACTUALLY Hold Angles in Valorant | Radiant Positioning, https://www.youtube.com/watch?v=dLU0Gin7UZc

Why do people keep recommending whoohojin? : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/1b4zgmh/why_do_people_keep_recommending_whoohojin/

You've Been Playing Off Angles WRONG - YouTube, https://www.youtube.com/watch?v=6Bk1FWcdRJo

Mobility - Valorant Wiki - Fandom, https://valorant.fandom.com/wiki/Mobility

You need to play off angles like THIS!📏 - YouTube, https://www.youtube.com/shorts/sL-P1p1M9xc

Slayerkey - YouTube, https://www.youtube.com/c/Slayerkey/playlists

COMPLETE Abyss Entry & Defense Angle Guide [2026] - YouTube, https://www.youtube.com/watch?v=pC60Z9HAqlw

How Radiants UNLOCK Angles in Valorant - YouTube, https://www.youtube.com/watch?v=6_XO2U1iSic

Patch Notes/2.01 - Valorant Wiki - Fandom, https://valorant.fandom.com/wiki/Patch_Notes/2.01

Beginners Archives - Mobalytics, https://mobalytics.gg/blog/valorant/beginners/feed/

VALORANT Patch Notes 13.00, https://playvalorant.com/en-us/news/game-updates/valorant-patch-notes-13-00/

Abilities - Valorant Wiki - Fandom, https://valorant.fandom.com/wiki/Abilities

Abilities - Valorant Wiki - Fandom, https://valorant.fandom.com/id/wiki/Abilities

How do you “properly” smoke? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/173l8jg/how_do_you_properly_smoke/

Controllers in Valorant ⇒ Pro Setup and Smokes Guide - Pley.gg, https://pley.gg/valorant/controllers/

Valorant Agent Tier List (Patch 8.11) - Mobalytics, https://mobalytics.gg/blog/valorant/agents/feed/

Valorant Tips for Beginners: Complete Starter Guide (2026) - Nedese, https://www.nedese.com/en/valorant/valorant-tips-for-beginners-learn-how-to-play-valorant-in-2026

Dopai - YouTube, https://www.youtube.com/c/Dopai/playlists

Everything you need to master my overaim drill - YouTube, https://www.youtube.com/watch?v=q6qv17jgLY4

How to flash in VALORANT: each agent's flash ability explained, https://dotesports.com/valorant/news/how-to-flash-in-valorant-each-agents-flash-ability-explained

Skye - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Skye

All agent changes in VALORANT Patch 11.08 - Dot Esports, https://dotesports.com/valorant/news/valorant-patch-11-08-all-agent-changes

Patch 11.08 - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Patch_11.08

Why are my flashes always shorter than enemy's? : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/wgt7ds/why_are_my_flashes_always_shorter_than_enemys/

Why is she not flashed? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1iy0bpg/why_is_she_not_flashed/

The Ultimate Flash Guide for Valorant's Flash Agents - Dignitas.gg, https://dignitas.gg/articles/the-ultimate-flash-guide-for-valorant-s-flash-agents

flash types : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1x4vurd/flash_types/

Master Flashing in under 3 minutes | Valorant Flashing Guide, https://www.youtube.com/watch?v=Suj6rF2QHqg

Start Flashing Like this on Phoenix #dopai #valorant - YouTube, https://www.youtube.com/shorts/Fe6N90tTgQ8

Hardstuck diamond want to hit ascendant back : r/AgentAcademy, https://www.reddit.com/r/AgentAcademy/comments/1djtqgo/hardstuck_diamond_want_to_hit_ascendant_back/

Why are Phoenix flashes so strong? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1514ff9/why_are_phoenix_flashes_so_strong/

Reyna is broken. : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/gx5wfp/reyna_is_broken/

1v5 Breach ACE in Immortal3/RADIANT JoeDaBozo : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/v2rkom/1v5_breach_ace_in_immortal3radiant_joedabozo/

VALORANT Patch Notes 13.09, https://playvalorant.com/en-us/news/game-updates/valorant-patch-notes-1309/

VALORANT Sound Awareness Guide 2026: Footsteps & Audio Cues, https://boosteria.org/guides/valorant-sound-awareness-guide-2026-footsteps-audio-cues

Valorant Coaching - Od26 - YouTube, https://www.youtube.com/channel/UCjt-kTPIHN9Ts96OLykvQgQ/videos

Coaching request : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1rb1cjp/coaching_request/

Valorant Status Effect Explained: Full Guide for Players - Red Bull, https://www.redbull.com/ca-en/status-effects-valorant

Valorant's New Hindering Debuff Explained - Beebom, https://beebom.com/valorant-hindering-debuff-explained/

New Patch 1.07 : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/ikk1o9/new_patch_107/

Sage (Valorant) - NamuWiki, https://en.namu.wiki/w/%EC%84%B8%EC%9D%B4%EC%A7%80(%EB%B0%9C%EB%A1%9C%EB%9E%80%ED%8A%B8)

so you can cancel skye flash by half flashing yourself - Reddit, https://www.reddit.com/r/VALORANT/comments/x6zj0y/so_you_can_cancel_skye_flash_by_half_flashing/

Valorant Viper Guide: Site-Locking Setups & Lineups, https://boosting-ground.com/Valorant/guides/agent-guides/viper-overview

Sage - Liquipedia VALORANT Wiki, https://liquipedia.net/valorant/Sage

Ask VALORANT #6, https://playvalorant.com/en-us/news/game-updates/ask-valorant-6/

Best Audio Settings for Valorant: Hear Every Footstep (2026), https://eu.turtlebeach.com/blog/best-valorant-audio-settings

What's the Defuse Sound Radius? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/mhfbj6/whats_the_defuse_sound_radius/

Spike - Valorant Wiki - Fandom, https://valorant.fandom.com/wiki/Spike

What exactly can the enemy team hear your Agent do? - Reddit, https://www.reddit.com/r/VALORANT/comments/110hza9/what_exactly_can_the_enemy_team_hear_your_agent_do/

As a bronze/silver, whenever i see higher ranks plays where they, https://www.reddit.com/r/VALORANT/comments/1o16kaw/as_a_bronzesilver_whenever_i_see_higher_ranks/

Omen Shroud Step sounds? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1l1dlul/omen_shroud_step_sounds/

How do i get out of bronze : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1yc9q8h/how_do_i_get_out_of_bronze/

VALORANT Patch Notes 13.00 : r/ValorantCompetitive - Reddit, https://www.reddit.com/r/ValorantCompetitive/comments/1udh3pl/valorant_patch_notes_1300/

Valorant Patch 13.00 Notes and Changes - Pley.gg, https://pley.gg/valorant/patch-13-00-notes/

This Radiant has 208ACS but he's rank 18 - YouTube, https://www.youtube.com/watch?v=yVV89rVas3E

I cant improve no matter what, idk what to do at this point - Reddit, https://www.reddit.com/r/VALORANT/comments/15urlzr/i_cant_improve_no_matter_what_idk_what_to_do_at/

Valorant - Wikipedia, https://en.wikipedia.org/wiki/Valorant

How to Find Your Main Role & Agent in Valorant (In-Depth) - YouTube, https://www.youtube.com/watch?v=FUz3uqFYtXc

Valorant vod review | Fade on Haven | Diamond 1 (Fralve) - YouTube, https://www.youtube.com/watch?v=MCkH5j7DMDw

How to Think Like a Radiant | Valorant Visual Guide - YouTube, https://www.youtube.com/watch?v=W7IhSxkFSIs

Slayerkey - YouTube, https://www.youtube.com/c/Slayerkey/videos

What if a low rated team mastered a pro default? - YouTube, https://www.youtube.com/watch?v=dcUdmJpRac8

CSGO Bind Attack Strategies Guide | PDF - Scribd, https://www.scribd.com/document/903617272/The-Ranked-Playbook-Example

Dopai - YouTube, https://www.youtube.com/@Dopai/videos

Does headshot percentage really matter? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/w1eceg/does_headshot_percentage_really_matter/

This is a small guide for spike defuse timings : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/m7mogn/this_is_a_small_guide_for_spike_defuse_timings/

Two suggestions on how to make the Valorant Esport more viewer, https://www.reddit.com/r/ValorantCompetitive/comments/ytuv1l/two_suggestions_on_how_to_make_the_valorant/

Ultimate Movement and PEEKING Tutorial - YouTube, https://www.youtube.com/watch?v=SCrLfCs44VQ

Valorant Economy Guide 2026 — Eco, Force & Full Buys | GOACHING, https://www.goaching.gg/valorant-guides/economy-tracking

Credits - Valorant Wiki - Fandom, https://valorant.fandom.com/wiki/Credits

A Comprehensive Guide to Valorant's In-Game Economy, https://www.esportstalk.com/blog/a-comprehensive-guide-to-valorants-economy/

What's the point of intentionally killing yourself by spike? - Reddit, https://www.reddit.com/r/VALORANT/comments/1dlegnm/whats_the_point_of_intentionally_killing_yourself/

Valorant Weapons: Full List, Prices and Damage, https://www.ilovevalorant.com/en/valorant-weapons

VALORANT Patch Notes 1.03, https://playvalorant.com/en-us/news/game-updates/valorant-patch-notes-1-03/

how do YOU rank up/become better at the game? : r/VALORANT, https://www.reddit.com/r/VALORANT/comments/1ganox4/how_do_you_rank_upbecome_better_at_the_game/

What are some of the best valorant educational content channels on, https://www.reddit.com/r/VALORANT/comments/1u67gdx/what_are_some_of_the_best_valorant_educational/

Is there a Woohoojin Equivalent in 2025 : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1mbih8v/is_there_a_woohoojin_equivalent_in_2025/

How to Get PERFECT AIM in Valorant (BEST METHOD) - YouTube, https://www.youtube.com/watch?v=zVoAmdKQayM

This OFF ANGLE is OP #valorant #valorantclips #valoranttips, https://www.youtube.com/shorts/z297jWlaH0w

The 3 Types Of Comms That Separate Radiant From Silver - YouTube, https://www.youtube.com/watch?v=8gn4FLTEQYo

From Hardstuck To Radiant - My VOD Review System - YouTube, https://www.youtube.com/watch?v=UqZR8rkeTkQ

Starting this game today. Any guides that arent agent or map specific, https://www.reddit.com/r/VALORANT/comments/1ycs095/starting_this_game_today_any_guides_that_arent/

Where to find coaches for high ranks? : r/VALORANT - Reddit, https://www.reddit.com/r/VALORANT/comments/1wmk8l4/where_to_find_coaches_for_high_ranks/

Rank Up in One Month *GUARANTEED* with THIS Routine - YouTube, https://www.youtube.com/watch?v=ApOi8k0_Vwg

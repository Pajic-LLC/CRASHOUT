# CRASHOUT — Broad Product and Systems Scope

This document preserves the broader CRASHOUT product scope first written on
2026-10-27 in `CRASHOUT_AND_VICE_GAME_SCOPE.md`. That source covered the full game,
its relationship to VICE, and a complementary VICE milsim concept. The current
repository split did not initially carry all of that reference material forward.

This file exists so future contributors and agents do not mistake the narrower
narrative document or the current technical playable for the complete game vision.

## Document precedence

Use these documents together:

1. `docs/PHASE0.md` — immediate production target and currently proven capability.
2. `docs/GAME_SCOPE.md` — current story, protagonist, relationship, narrative and
   social-casting decisions. It supersedes older narrative specifics where they
   conflict with this file.
3. `docs/PRODUCT_SCOPE.md` — broad product/system target preserved here.

Examples of deliberate supersession from the older 2026-10-27 scope:

- Tyler is now specifically 18 and in the second semester of senior year.
- Tyler comes from a comfortable, stable home rather than a generic limited-money
  starting template.
- The family-provided Tesla Model Y is the current story concept; prototypes may
  use an unbranded compact.
- The Miami character and dynamic relationship design in `GAME_SCOPE.md` are the
  current narrative direction.
- The opening scene is not locked. Older vertical-slice scenarios are examples,
  not canon.
- Relationship depth now favors a smaller deeply simulated recurring cast plus
  lighter population tiers rather than treating an old NPC-count target as fixed.

Everything else below remains a product requirement or reference target unless a
later explicit decision changes it.

---

## 1. Product identity

CRASHOUT is a third-person open-world coming-of-age life sandbox set in a
fictionalized contemporary South Florida.

The fantasy is not "become a crime kingpin." It is:

> Go outside. Build a life. Let things happen.

The player should be able to leave home for something ordinary and have the day
become memorable because systems, people, time, weather, vehicles and choices
interact rather than because a mission script owns every beat.

Primary identity:

- open-world life sandbox;
- driving and vehicle culture;
- social simulation;
- coming-of-age character drama;
- authored plus emergent storytelling;
- persistent consequences;
- dense contemporary South Florida rather than nostalgic 1980s parody.

Tone should be funny, reckless, observant, warm, messy and occasionally serious.
The game can be mature without depending on extreme violence.

Single-player systemic integrity comes first. Online is optional later.

Premium game first. No pay-to-win design.

---

## 2. Core product pillars

### 2.1 The city exists without Tyler

NPCs can have places to be, relationships, routines, obligations and memory.
Businesses open and close. Parties end. Friends can be unavailable. NPC
relationships may change without Tyler. A sold vehicle may later reappear under a
new owner.

Not every ambient person needs full simulation. Continuity of meaningful identity
and state matters more than pretending every pedestrian is equally detailed.

### 2.2 Driving is life, not transit

Driving must be enjoyable without an objective. The map should support cruising,
night driving, suburban roads, dense urban navigation, highways, causeways,
parking, drive-throughs, gas stations, beaches, rain, traffic, car meets and
passenger conversations.

A drive between neighborhoods should be capable of becoming gameplay by itself.

### 2.3 Stories emerge from systems

Avoid turning every interesting activity into a formal quest.

Messages, relationships, weather, traffic, vehicle condition, reputation,
schedules, businesses, police attention and chance encounters can create events.
Formal missions remain useful as authored peaks inside a larger living world.

### 2.4 Consequences persist

The world should remember meaningful changes, including where useful:

- vehicle condition and repairs;
- tickets, debt and fines;
- relationship state and favors owed;
- blocked or damaged social connections;
- reputation;
- work and school status;
- injuries;
- property condition;
- business performance;
- law-enforcement attention;
- parked vehicles and stored objects;
- photographs and social history;
- discovered places;
- ownership history.

A mature save should visibly reflect the player's history.

### 2.5 Florida is more than neon

Avoid reducing the setting to flamingos, 1980s neon, cocaine jokes or endless
luxury.

Use the contrasts of contemporary South Florida:

- intense afternoon sun;
- sudden rain and wet roads;
- humidity and storms;
- causeways and canals;
- gated communities and suburban sprawl;
- strip malls and parking lots;
- aging apartments and old motels;
- new luxury towers;
- marinas and beach access roads;
- warehouses and construction;
- golf-course developments;
- flood-prone roads;
- hurricane preparation;
- tourist zones beside ordinary local neighborhoods.

The world should be beautiful and ugly at the same time.

---

## 3. Progression philosophy

Progress should not be represented only by levels.

Tyler can gradually gain or lose:

- money;
- vehicles;
- mechanical knowledge;
- clothing and style;
- homes;
- neighborhood/venue access;
- relationships;
- reputation and influence;
- work and business opportunities;
- enemies;
- social history;
- memories and stories.

Possessions should matter because of history, not rarity colors.

A vehicle becomes meaningful because people recognize it, it has damage and
modifications, friends rode in it, police may associate it with incidents, photos
feature it and the player remembers what happened in it.

---

## 4. World scope and density

The guiding rule is:

> density > raw square mileage

A smaller city with enterable businesses, useful interiors, persistent people,
functional homes, traffic, jobs, social spaces and vehicle services is preferable
to a huge decorative map.

The 2026-10-27 reference proposed approximately **8–14 km² of dense primary
urban/suburban playable space** for a mature 1.0 target, plus lower-density scenic
roads as production allows. Treat this as a planning reference, not a production
commitment.

District archetypes worth preserving:

1. dense downtown / financial core;
2. beach / barrier island;
3. working-class inland district;
4. suburban district;
5. industrial / airport-adjacent district;
6. outskirts / wetlands / highway transition area.

The city should include reasons to learn individual streets and places rather than
merely fast-travel between icons.

---

## 5. Time and daily rhythm

Time is a major gameplay system.

The world should feel materially different in the morning, during school/work
hours, after school, at sunset, late evening, around 02:00 and near dawn.

Time can affect:

- who is present;
- traffic patterns;
- business hours;
- school/work obligations;
- social events;
- nightlife;
- invitations;
- police activity;
- weather context;
- relationship availability.

The earlier planning baseline suggested roughly **60–90 real minutes per game
day**, with time able to slow or pause selectively around important interactions.
This remains tunable and should never force sleep purely to unlock content.

---

## 6. Smartphone as a world interface

The phone is a core bridge between simulation and player, not a glorified pause
menu.

Potential app surfaces include:

### Messages

- one-to-one chats;
- group chats;
- invitations and plans;
- arguments;
- favors;
- relationship changes;
- location sharing.

### Map

- navigation;
- saved places;
- businesses;
- traffic;
- event pins;
- friend locations when voluntarily shared.

### Camera and media

- photos;
- video;
- memories;
- social posts.

### Social feed

A fictional platform can surface local trends, friend activity, parties, cars,
businesses and reputation without becoming a separate minigame.

### Marketplace

- used vehicles;
- parts;
- clothing;
- furniture;
- electronics;
- local listings.

### Banking / money

- balances;
- transfers;
- bills;
- payments;
- work-related income.

### Jobs

- schedules;
- gig requests;
- delivery/side work.

### Weather

Especially important for storms, rain, flooding and hurricane-related events.

Phone content should reflect actual world state wherever practical.

---

## 7. Population and social simulation

`GAME_SCOPE.md` is authoritative for relationship design and the Miami character.
This section preserves the broader population architecture.

Use simulation tiers rather than one universal NPC cost:

### Authored core cast

A relatively small group receives the richest authored dialogue, voices, personal
arcs, schedules, memory, homes, vehicles and relationship logic.

### Persistent named locals

Classmates, coworkers, mechanics, neighbors, shop staff, promoters, car-scene
regulars and business owners can retain identity and useful state without the full
content budget of the core cast.

### Persistent lightweight population

Lower-cost identities can keep a home region, work category, vehicle, simple
social graph, schedule archetype and reputation toward Tyler.

### Ambient crowd

Crowd and traffic representation can be generated or heavily reduced when
long-term identity adds no gameplay value.

The fidelity boundary should not be obvious during ordinary play.

Relationship state should remain multi-dimensional rather than one friendship
number. `GAME_SCOPE.md` provides the current dimensions and memory rules.

Selective meaningful memory should affect dialogue, AI decisions, invitations,
reputation, opportunities and law-enforcement or social reactions.

---

## 8. Vehicles

Vehicles are central persistent objects, not disposable transportation props.

Useful persistent vehicle state can include:

- stable identity;
- owner and ownership history;
- mileage;
- condition;
- parts and modifications;
- fuel/charge;
- tire condition;
- alignment;
- cosmetic state;
- mechanical damage;
- registration/insurance where gameplay uses them;
- keys or access permissions;
- storage contents.

### Driving target

> Realistic enough to create vehicle personality, accessible enough for controller
> players.

Driving can model believable weight transfer, suspension, traction, wet roads,
braking, drivetrain differences, engine behavior and collision consequences while
allowing authored/arcade bias where fun requires it.

The game must not require a racing wheel.

### Damage

Damage may include:

- body and paint damage;
- lights and glass;
- wheels and alignment;
- punctures;
- cooling, engine or suspension damage.

The goal is persistent consequence and readable feedback, not a requirement for
full soft-body deformation.

### Modification

Potential categories:

- wheels and tires;
- suspension and brakes;
- intake/exhaust and tuning;
- forced induction where applicable;
- drivetrain/differential;
- bodywork;
- lighting and tint;
- audio and interior;
- paint/wrap and plates.

Modifications can affect handling, sound, reliability, legality, insurance,
attention and social perception.

### Ownership lifecycle

Vehicles may be borrowed, gifted, purchased, financed, leased, impounded,
repossessed, totaled, sold, traded or stolen where game rules allow it.

A sold vehicle does not need to vanish. Persistent identity can continue under a
new owner.

The old 1.0 planning reference proposed **35–50 high-quality vehicle platforms**
with trims/variants rather than hundreds of shallow cars. This remains a scope
reference, not a locked launch count.

---

## 9. Traffic

Traffic is both world simulation and gameplay.

It can react to:

- commuter periods;
- school traffic;
- nightlife;
- rain;
- accidents;
- roadworks;
- events;
- police stops;
- emergency vehicles;
- tourism.

Driver behavior can vary between cautious, distracted, aggressive, slow,
inexperienced and rushed profiles. Accidents should be able to emerge from
behavior rather than only from authored scripts.

---

## 10. Economy

Money should matter without turning CRASHOUT into a spreadsheet simulator.

Possible legal or gray-market income sources include part-time work, gig/delivery
work, detailing/mechanical work, photography, promotion, vehicle flipping, racing,
creative work, businesses and other side hustles.

Expenses can include food, fuel/charging, insurance, repairs, modifications, rent,
clothing, phone costs, tickets, fines, towing, subscriptions and business costs.

The player should feel the difference between having a few hundred dollars, a few
thousand, tens of thousands and genuinely significant money.

---

## 11. School and work

School is an early-life pressure system, not the whole game.

Attendance and performance can influence family relationships, schedule,
friendships, discipline, graduation and future opportunities.

The game can allow attending, skipping, arriving late, leaving early, performing
well, barely passing or otherwise struggling. It should simulate consequences
without moralizing one route.

Work follows the same philosophy. Tyler can keep a job reliably, call out, be fired,
change jobs, meet people through work, develop skills or eventually build toward
business ownership.

---

## 12. Housing, property and physical ownership

Housing is a major progression axis and should be functional rather than cosmetic
menu art.

Potential progression can move from family home or temporary/shared housing toward
rooms, apartments, condos, houses, luxury property or investment/business premises.

Useful home functions include:

- parking;
- storage;
- wardrobe;
- sleep/time management;
- guests and gatherings;
- keys;
- deliveries;
- decorating;
- music and personal objects.

Property can influence status but should not replace relationship, vehicle and life
progression.

---

## 13. Business ownership

Later progression may include real operating businesses such as a detailing/tuning
shop, restaurant, clothing business, nightlife/event business, dealership,
logistics operation or creative studio.

Businesses should preferably exist as world objects with employees, schedules,
inventory, reputation, costs and physical locations rather than as passive
"purchase once, collect money forever" upgrades.

---

## 14. Law enforcement

Police should create tension and consequence without becoming the entire game.

Possible enforcement triggers include dangerous driving, illegal modifications,
registration issues, reckless behavior, fights, property damage, trespassing and
serious crime if the player chooses it.

Traffic stops should have outcomes other than immediate pursuit:

- warning;
- citation;
- impound;
- arrest;
- escalation;
- fleeing.

Prior incidents and recognizable vehicles may matter where the game has credible
information for them to matter.

Avoid making every legal interaction a wanted-star chase loop.

---

## 15. Combat and violence

CRASHOUT is not designed around killing.

Conflict should prefer escalation through argument, physical confrontation and
situational consequences before weapon escalation. Firearms, if included, should
feel serious rather than turning normal disputes into a shooting gallery.

This distinction is important to keeping CRASHOUT from becoming a crime-first GTA
clone.

---

## 16. Weather and water

South Florida weather should materially affect gameplay.

Weather systems can include:

- cloud buildup;
- changing sunlight;
- heavy rain;
- wet surfaces;
- thunder/lightning;
- localized storms;
- visibility changes;
- road traction;
- puddles and drainage;
- flooding;
- strong wind;
- tropical-storm or hurricane scenarios when useful.

Weather can influence driving, pedestrians, traffic, events, business activity,
beaches, power, audio and social plans.

Water matters through canals, bays, beaches, pools, boats and flooding. A mature
game does not require a universally simulated fluid solver. Authored water,
wave/buoyancy systems, flood volumes and wetness can coexist at different fidelity.

---

## 17. Audio and music

Audio should be systemic where useful.

Important targets include vehicle engine/exhaust character, tire noise, rain on
different surfaces, interior/exterior filtering, music through walls, city traffic,
nightlife, beaches, wind, garages, tunnels and apartment acoustics.

A loud exhaust should not only sound different. It can become information that
nearby NPCs or police perceive and react to.

Music should feel current without depending on short-lived memes. It may exist via
radio/streaming-style stations, local or fictional artists, cars, clubs, parties,
headphones and businesses.

Music should spatially exist: a song from a parked car should sound different inside
the vehicle, nearby outside, across a parking lot or behind a wall.

---

## 18. Narrative and missions

`GAME_SCOPE.md` contains the current narrative architecture. The broad product rule
remains that authored story and emergent life must coexist.

Formal missions should be high-value authored moments, not the only source of
meaningful play.

The older scope described three compatible layers:

1. main character / coming-of-age arc;
2. relationship arcs;
3. emergent life from simulation, time, vehicles, social systems and decisions.

The current fixed-spine + dynamic-social-casting model in `GAME_SCOPE.md` refines
this rather than replacing the broader goal.

---

## 19. Online and multiplayer

Do not make online a launch requirement.

Possible later modes include small friend sessions, cruising, meets, activities,
businesses, apartments and social spaces.

Do not require a full MMO-like city for version 1.0.

---

## 20. Historical mature-1.0 planning references

These figures came from the 2026-10-27 planning document and are useful for scale
comparison, not promises:

- approximately 8–14 km² dense primary map;
- 5–6 major districts;
- 80–150 meaningful enterable interiors;
- hundreds of exterior businesses/buildings;
- dynamic time and weather;
- localized storm/flood events;
- roughly 35–50 high-quality vehicle platforms;
- a limited authored core cast plus persistent named locals and larger reduced-
  fidelity population;
- school, jobs, delivery/gig work, car meets, racing, detailing, mechanic/tuning,
  vehicle trading, nightlife, beach, gym, shopping, food, relationships,
  photography, property, police interaction and home customization.

None of these numbers should override feasibility studies or later explicit scope
changes.

---

## 21. Vertical-slice identity

A vertical slice must prove CRASHOUT's identity before attempting the full city.

The historical 2026-10-27 reference suggested a 0.5–1.0 km² slice with a home,
school subset, convenience/gas location, fast food, mechanic/tuner, neighborhood
streets, arterial/highway section, parking-lot meet and party location.

Its sample scenario — a normal weekday becoming increasingly chaotic — is a design
reference only and is **not the canonical opening or story**.

The important slice capabilities are:

- driving;
- persistent vehicle state;
- social messaging;
- schedules and state changes;
- relationship memory;
- traffic;
- police consequences;
- weather;
- interiors;
- world persistence;
- VICE region/fidelity behavior.

`PHASE0.md` intentionally implements a much smaller first playable before this
broader slice.

---

## 22. How CRASHOUT should use VICE

### One authoritative world truth

A vehicle, person, property or object should not have contradictory identities in
rendering, physics, gameplay, AI, audio and persistence.

Example: changing an exhaust can affect physical configuration, sound, acoustic
propagation, NPC perception, police interest, value, legality and appearance from
one coherent state change.

### Persistent entity identity

Ownership changes should not require replacing the underlying identity. A vehicle
can move from Tyler to another owner while retaining history.

### Fidelity scaling

Near the player, systems can run at high detail. Farther away, schedules, social
state, economy, weather and traffic can update at reduced fidelity. Distant or
irrelevant entities can retain only the persistent logical state they require.

### Multi-domain simulation

CRASHOUT can drive reusable VICE domains for rigid bodies, vehicles, weather,
water, traffic, acoustics, economy/gameplay and other project-defined simulation.

### Shared materials

A road surface can inform friction, wet friction, roughness, acoustics, drainage,
visual response and tire-noise behavior through shared material identity.

### Large-world coordinates

VICE's global truth plus local simulation model should support city expansion,
highways, distant districts, boats, aircraft and future map additions without
floating-point instability becoming game logic.

### Agents

CRASHOUT is a primary driver for civilian agent capabilities such as perception,
memory, beliefs, goals, decisions and action intent.

### Debuggability

Developers and agents need to inspect why an NPC acted, what an NPC believes,
relationship state, ownership, vehicle condition, region fidelity, traffic state
and causal history.

---

## 23. Engine-roadmap pressure from CRASHOUT

The broad game vision should continue to push reusable engine capability in roughly
these areas, while actual order follows current blockers:

### Foundation

- production asset pipeline;
- renderer/materials;
- camera/input;
- animation basics.

### World

- streaming and HLOD;
- persistent save state;
- large-world authoring.

### Character

- skeletal animation;
- IK;
- locomotion;
- interactions.

### Vehicles

- suspension;
- drivetrain;
- tires;
- damage;
- vehicle audio.

### Population

- navigation;
- traffic;
- pedestrian AI;
- schedules;
- agent memory.

### Environment

- day/night;
- weather;
- wet surfaces;
- water.

### Social

- generic relationship primitives;
- messaging support;
- schedules;
- causal history;
- reputation primitives.

### Production

- event/mission tooling;
- profiling;
- automated simulation tests;
- replay/debug capture.

All reusable machinery belongs in VICE; Florida behavior and CRASHOUT-specific
meaning remain in this game repository.

---

## 24. What CRASHOUT must not become

Avoid turning the game into:

- a GTA clone;
- a crime-first sandbox;
- a racing game with walking;
- a life simulator made mostly of menus;
- a survival game full of mandatory need bars;
- a gigantic empty map;
- an NPC technology demo with no authored personality;
- an AI-chatbot world with incoherent characters;
- a game where every system becomes a chore;
- a game dependent on temporary slang.

Dialogue can be aggressively contemporary. The gameplay foundation should remain
timeless.

---

## 25. Success test

A successful CRASHOUT session should make the player describe what *they* did,
rather than merely reciting mission objectives.

The old scope used an example like: leaving to get food, a friend calling, ending
up at a meet, rain arriving, a curb damaging the car, a police stop and a late
return home creating family consequences.

The specific sequence is not canon. The principle is:

> The player says "I did this," not "the mission made me do this."

---

## 26. VICE validation context preserved from the 2026-10-27 scope

The original broad reference also defined a separate grounded combined-arms milsim
as a complementary VICE proving ground. It was not intended to become part of
CRASHOUT. Its purpose was architectural validation.

CRASHOUT stresses:

- persistent open-world state;
- civilian AI and social simulation;
- vehicles;
- dense streaming;
- weather and city life;
- long-lived relationships and consequences.

The milsim concept stresses:

- networking and authority;
- deterministic/replayable interactions;
- ballistics;
- materials;
- acoustics;
- combat AI perception;
- large terrain;
- combined arms and logistics.

Shared reusable technology includes regions/streaming, rigid bodies, character
controllers, animation, agents, perception, acoustics, weather, vehicles,
materials, networking, causal history, world authoring, runtime inspection and
fidelity scaling.

The architectural point remains important:

> VICE models a world, and the game decides what that world means.

VICE must not become CRASHOUT-specific or milsim-specific merely because either
project drives a capability.

---

## 27. Scope-change rule for future agents

Do not silently discard a broad system because a newer discussion focused on one
story or mechanic.

When a new decision is made:

1. determine whether it changes narrative canon, product scope, immediate
   production priority, or engine architecture;
2. update the appropriate canonical document;
3. preserve older still-valid product requirements;
4. explicitly mark a superseded requirement rather than simply deleting it when
   the history is useful;
5. keep example scenarios separate from locked canon;
6. keep CRASHOUT meaning in this repo and reusable VICE machinery in VICE.

This document is intended to prevent narrow conversations from accidentally erasing
the rest of the game.
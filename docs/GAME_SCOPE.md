# CRASHOUT — Game Scope and Narrative Foundation

This document is the long-term product and narrative north star for CRASHOUT.
It is intentionally separate from `PHASE0.md`, which defines the current technical
first-playable milestone. When they differ, treat `PHASE0.md` as the immediate
production target and this document as the game we are building toward.

CRASHOUT-specific story, social, phone, school, crime and relationship concepts
belong in this repository. VICE must remain a generic engine and should only gain
reusable capabilities required by the game.

## Core concept

CRASHOUT is a single-protagonist, open-world coming-of-age game set in a
fictionalized contemporary South Florida.

The working protagonist is **Tyler Mercer**. The name is not final. Tyler is 18,
in the second semester of senior year, and comes from a comfortable, stable home.
He is not introduced through poverty, extreme trauma or a criminal background.
His parents have given him a genuinely good start in life; the story concept
currently includes a family-provided Tesla Model Y, while prototypes may use
unbranded vehicles.

Tyler's central conflict is not "my life is terrible." It is:

> This cannot be all there is.

He rejects the default school -> college -> 9-to-5 -> retirement trajectory and
wants freedom, money, experiences, influence and a life that feels like his own.
The player helps determine what "more" becomes: entrepreneurship, creativity,
discipline, status, risk, crime, obsession, or something more grounded.

The game should feel like entering **a life before entering a plot**. Ordinary
life matters because later consequences only work if the player first cares about
people, routines and places.

## Tyler is a defined character, not a blank avatar

Core traits should remain recognizable across playthroughs:

- ambitious and restless;
- resistant to being controlled;
- loyal once somebody becomes "his person";
- confident, sometimes excessively so;
- privately caring but uncomfortable with emotional vulnerability;
- likely to joke, deflect or leave when conversations become too intense;
- drawn toward independence and the belief that another way forward always exists.

The player does not replace those traits. The player determines what they become.
For example, ambition can become entrepreneurship or greed; loyalty can become
devotion or destructive cover; independence can become self-reliance or reckless
stubbornness.

## Narrative architecture

Use a **fixed story spine with dynamic relationships and dynamic social casting**.
There are three interacting layers:

1. **World story** — larger events that happen independently of Tyler's social
   choices: graduation approaching, neighborhood change, economic pressure, local
   incidents, parties, conflicts and people entering or leaving the area.
2. **Personal story** — Tyler's own milestones: senior year, family expectations,
   money, graduation, independence, consequences, work/business opportunities and
   the first phase of adult life.
3. **Social story** — who Tyler trusts, loves, dislikes, fears, calls, avoids,
   dates, protects, loses, alienates or pulls into his life.

The central narrative rule is:

> **What happens is written. Who matters when it happens is player-driven.**

Do not permanently assign one supporting character to every important story beat
when the beat can instead cast from Tyler's actual relationships.

A party can always happen while the person beside Tyler varies by save. A crisis
can always happen while the person willing to answer Tyler's call depends on how
he has treated people. The event remains authored; its emotional meaning changes.

## Relationship system

Do not reduce important relationships to one visible friendship bar.
Significant recurring characters should track multiple hidden dimensions, such as:

- trust;
- respect;
- attraction;
- familiarity;
- resentment;
- fear;
- admiration;
- dependency;
- loyalty;
- influence.

The exact data model can evolve. The player should normally infer relationship
state from behavior rather than read numeric values.

A character can love Tyler but not trust him, respect him while disliking him, be
attracted to him while resenting him, or fear him while remaining loyal. Systems
must permit contradictory states.

### Persistent memory

Important characters remember patterns, not just isolated flags. Examples include:

- Tyler repeatedly asking for favors;
- disappearing when they needed help;
- protecting or embarrassing them;
- lying or keeping a confidence;
- respecting or breaking boundaries;
- choosing somebody else over them;
- only calling when something has gone wrong.

Those memories should affect later availability, dialogue, trust, invitations,
conflict and willingness to help.

### The world continues without Tyler

The protagonist must not automatically receive every storyline.

If Tyler destroys a friendship, that person may stop calling and continue living.
Tyler may later learn through social media, mutual friends, texts, rumors, photos,
news or overheard dialogue that something important happened without him.

The world should feel independent of the player rather than staged around him.

## Supporting-cast scale

Not every pedestrian requires a deep simulation. A rough long-term target is
**30-50 significant recurring characters**, with a smaller inner circle receiving
the richest memory, personality, relationship and life-state simulation.

Ordinary NPCs can use lighter reputation and contextual systems.

## Social networks

Characters do not exist in isolated relationship slots. Their relationships overlap.

Dating somebody can affect their friends and enemies. Betrayals can travel through
social circles. Friendships can create introductions. Breakups can alter several
relationships at once. Being close to one person can expose Tyler to different
parts of the world: students, nightlife, creatives, wealthy circles, business,
athletes, criminals or older mentors.

A core gameplay feeling should eventually become:

> **Who do I call?**

The game should not always tell the player which NPC is correct. Knowing people is
a gameplay skill. The player should learn things like "he'll actually pull up,"
"she has connections," "he loves me but would never agree to this," or "I cannot
call him after what I did."

## The Miami character

One major supporting character is loosely inspired by the creator's personality and
experiences. His fictional name is not locked.

He lives in Miami while Tyler lives farther north in Broward or its fictional
equivalent. He is an important supporting character, **never a second protagonist**.

Hard guardrails:

- Tyler is the only playable protagonist;
- no perspective switching;
- no dual-lead Jason/Lucia structure;
- this character can become Tyler's most emotionally important person without
  becoming equally central to every plotline.

Tyler must still have major stories involving family, school, childhood friends,
money, business, crime, rivals, mentors and other relationships without this
character being present.

### Original connection

Their connection begins online because they are fundamentally similar before they
realize how geographically close they are. They share ambition, frustration with
conventional adulthood, desire for freedom and the belief that life should become
something bigger than the default path.

The proximity reveal comes later and casually: one realizes the other is in Miami
while Tyler is in Broward. They begin meeting in person and the distance gradually
stops feeling important.

The connection is based on shared worldview first. Geography merely makes it easier
to deepen.

### Relationship is not predetermined

Do not introduce this character as "Tyler's future boyfriend."

Depending on player behavior, the relationship can become casual friendship, close
friendship, best-friend dynamic, slow-burn romance, complicated almost-romance,
rivalry, unhealthy attachment, estrangement or something in between.

One player should be able to sincerely read "that's Tyler's best friend" while
another thinks "these two clearly have something deeper." Both must feel valid.

Official franchise continuity may eventually treat romance as canonical, but
**CRASHOUT itself must never present romance as the correct route**.

Avoid:

- mandatory romance;
- heart icons or a visible romance meter;
- an explicit FRIENDSHIP / ROMANCE fork;
- obvious writer manipulation;
- punishment for keeping the relationship platonic.

A useful design test is: if every explicitly romantic line were removed, would the
relationship still be one of the most compelling in the game? If not, strengthen
the relationship before strengthening the romance.

### How romance emerges

Early emotional intimacy and romantic intimacy share foundations: trust,
vulnerability, time together, long drives, late-night calls, inside jokes, knowing
routines, showing up, talking about the future and being unusually honest.

Those actions are not inherently romantic. Repeated behavior and reciprocal choices
allow romantic meaning to emerge gradually without one menu switch.

### Emotional home base, not automatic mission partner

On a deep romance route, the Miami character may become Tyler's emotional home base:
the person Tyler needs to tell, wants to see, calls after something goes wrong, or
is afraid of disappointing.

That does not mean he accompanies Tyler everywhere.

Dating him and involving him in Tyler's reckless or criminal life are separate
systems. At least three broad dynamics should be possible:

1. **Anchor partner** — loves Tyler but maintains strong boundaries and helps with
   emotional fallout rather than the act itself.
2. **Reluctant accomplice** — dislikes Tyler's behavior, but loyalty occasionally
   overrides his boundaries; involvement remains conditional and may create regret.
3. **Partner sometimes / partner in crime** — repeated shared risk and influence
   gradually make him an active participant, without turning him into a co-lead.

Progression must be earned and reversible. A plausible sequence is: waits in the
car -> provides an alibi -> helps solve a problem -> participates reluctantly ->
contributes ideas -> actively joins Tyler. Never implement this as a single
`PARTNER_IN_CRIME = true` choice.

Characters influence each other in both directions. The person initially trying to
keep Tyler out of trouble may slowly normalize Tyler's behavior; alternatively,
that same person may successfully pull Tyler away from increasingly destructive
choices.

## No binary morality system

CRASHOUT should model consequences, not label choices GOOD or BAD.

A single decision may simultaneously increase loyalty, reduce trust, increase
attraction and increase resentment. Characters react emotionally and contextually,
not through a universal morality score.

## Everyday life is core content

Crime and major drama cannot be the only meaningful play.

Important attachment-building moments include:

- late-night food runs;
- driving aimlessly;
- gym visits;
- parking-lot hangs;
- sitting by the water;
- scrolling social media together;
- school mornings;
- arguments in cars;
- random phone calls;
- visiting somebody's house;
- shopping;
- parties where nothing major happens.

These moments are not filler. They make later consequences matter.

## Story delivery

Strong lore must not depend on expensive cinematics.

Use systems such as text messages, group chats, calls, social media, posts, photos,
location changes, NPC conversations, overheard dialogue, routines, notifications
and player-driven encounters. Cinematic cutscenes can become major payoffs later
rather than carrying the entire story.

## Opening-scene status

**The opening is intentionally not locked yet.**

Do not treat previous brainstorming examples as canon. In particular, avoid locking
in a generic future-chaos flash-forward or mystery voice that assumes which
character remains important later. That would conflict with dynamic social casting.

Current opening requirements are:

- Tyler remains the sole protagonist;
- begin while his life is still relatively grounded;
- establish contemporary South Florida quickly;
- give the player control early;
- introduce everyday life, phone/social interaction and relationships naturally;
- demonstrate that apparently small actions can be remembered;
- do not predetermine Tyler's romance, closest friend, accomplice or later social
  configuration;
- be interesting because of what is happening in the present, not only because a
  flash-forward promises future chaos.

A dream opening has been discussed only as an uncommitted possibility. If ever used,
it should reveal something about Tyler's psychology or desires rather than dictate
future plot events.

The opening should be written after more of the story, systems and minute-to-minute
play are established. Do not prematurely canonize a scene just to fill this gap.

## Implementation boundary with VICE

CRASHOUT owns all game-specific concepts and authored meaning. VICE owns generic,
reusable capabilities.

Do not add concepts such as "boyfriend," "school," "police," "romance meter" or
specific social archetypes to the engine. Instead, CRASHOUT should express these
through generic engine facilities for world state, relations, facts/memory,
schedules, messaging, perception, dialogue, persistence and presentation.

When a CRASHOUT requirement exposes a missing reusable capability, the development
loop remains:

**CRASHOUT requirement -> generic VICE capability -> CRASHOUT integration -> engine
regression and consumer validation.**

## Agent guardrails

Future development agents should preserve these principles unless explicitly told
to change product direction:

1. Keep Tyler the sole protagonist.
2. Do not force the Miami relationship into romance or permanent friendship.
3. Do not make a romance route automatically become a partners-in-crime route.
4. Do not turn relationships into one visible scalar.
5. Let characters remember patterns and continue living without Tyler.
6. Prefer authored events with dynamic social casting over giant hand-authored route
   trees where practical.
7. Preserve ordinary life and quiet relationship moments as meaningful gameplay.
8. Keep game-specific semantics in CRASHOUT and reusable machinery in VICE.
9. Do not treat an opening scene as canon until it is explicitly locked.
10. Interpret `PHASE0.md` as the current production milestone, not the complete
    definition of the eventual game.

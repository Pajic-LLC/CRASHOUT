# Renderer integration checkpoint — 2026-10-31

Engine candidate: `6a87c7dc1131b8a897625fb979ec12dc3bfcc555`, draft VICE #435.
Game materials remain v3. The all-v4 experiment remains external and unaccepted.

The engine fixes CPU/shader matrix layout, portable compacted instance subviews,
Metal argument-table reuse and command lifetime, and early-depth rejection of
forward surface pixels. Shader cooking enables position invariance with cache
invalidation. Forward color rebuilds visibility after ray consumers; this repeats
depth work. See engine ADR 0038 for the batch protocol and result-span lifetime.

Validation: 177 local engine tests passed. This pinned game passed all 17 local
gameplay/checkpoint checks. The all-v4 native diagnostic reached frame 1252 with
1.3 GB physical footprint (2.0 GB peak), latest render time 91.5 ms. It previously
grew to 65.5 GB. Facade coverage gaps were absent after independent forward depth.
Hosted engine checks are pending at this checkpoint; private hosted checks were
previously unable to start because of account billing/spending restrictions.

This does not improve the actual character assets, groom BSDF, skin/eye fidelity,
locomotion, contact realism or prototype car/street detail. Those acceptance items
remain open. No failed visual iteration is offered as a new review build.

The follow-up keeps skinned surfaces off static bind-pose meshlet bounds. Their
whole-mesh bounds are refreshed from the current CPU-deformed vertices. Native
walking was checked; the all-v4 median render time remained about 0.10 s, without
a meaningful speedup. This does not establish animation quality acceptance.

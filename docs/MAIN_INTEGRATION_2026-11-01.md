# Main integration checkpoint

Date: 2026-11-01

VICE #431, #432, #433 and #435 are merged. The game pins engine main commit
`d238264712a999ecba573872b24ef45b62284865`.

The Windows depth regression failure was a missing viewport/scissor in the
fixture's depth-only pass. Explicit raster bounds make that test exercise depth
on D3D12 as it already did on Metal. The corrected revision passed hosted macOS
and Windows CI, including all 196 Windows tests. The final engine merge has the
same Git tree as that tested revision. All 177 configured local engine tests pass.

The game retains the current main showcase and Phase 0 gamepad requirements.
Integrating the code does not pass the First Believable Minute gate. Character
likeness, hair/skin/eyes, animation, physical contacts, car/interior quality,
frame cost, audio and analog controller experience remain acceptance work.

The pinned game is validated locally with its 17 gameplay/checkpoint checks.
Private hosted jobs still cannot start because of GitHub account payment/spending
restrictions. No branch-protection override or billing setting change was used. Windows consumer acceptance remains unverified.

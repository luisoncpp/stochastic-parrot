# Video spec: Stochastic music video

## Source of truth

- Shots, cameras, reads, motifs and colour arc: `STORYBOARD.md` (root), written for 3D. Change shots there first.
- Song and style: `docs/specs/song.md`.
- The storyboard replaced a 2D one (JS/canvas stack, dropped). The 2D project is `C:\Proyectos\StochasticVideo`; don't copy its staging.

## Format

- 1920x1080, 24 fps, 235.6 s, 5655 frames.
- Audio: `assets/stochastic.mp3`, mixed in by Remotion.

## Stack

- Blender (official MCP, `blender-official`): 3D scenes and shot renders. Requires Blender running with the MCP add-on, listening on `localhost:9876`.
- Remotion (`video/`): in-world UI as PNG sequences for Blender's screen materials (planned), then timeline, audio,
  titles and final composition from the rendered Blender clips.

## Rules

- Letters and digits are allowed on objects in the set (board, papers, screens), since 2026-11-30. No real logos, no text
  overlaid on the frame. The Q-E-D line is an open decision.
- Never make the humans evil or scared. They stay comfortable: no sweat, no cowering.
- Background should reference AI topics (capability breakthroughs, AI safety), as set dressing. Use the storyboard's "AI layer" table.

- UI is allowed only on physical objects in the set, per the storyboard's "Screens and the board". Never an overlay.

## Build order (from STORYBOARD)

Screen pipeline test: F1, independent of the order below.

Block everything in grey shapes first. Then: drone take G3–G4 (pipeline test) → A → C2 → C3–D1 → I5–I8 → L3–L4 → conquest trio D2/H2/K2 → the rest of the choruses.

## Open decisions

- Q-E-D: proof box ∎ (storyboard) or letters.
- D1: slam at 61.77 (dive on the drop) or at 60.05 (no dive).
- Projector on the slate: Cycles light, or faked in the slate's material in EEVEE.
- Paths used so far, easy to move: scripts in `blender/`, generated `.blend` in `blender/scenes/`, previews in `renders/blocking/`.

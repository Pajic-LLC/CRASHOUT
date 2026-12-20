# Brickell exterior • editable art handoff
**Open v34 first.** This is a private offline Blender art checkpoint for the Brickell exterior. It is neither the finished district nor an in-game build. The game, its engine pin, and the production branches are unchanged.

![EAST Hotel, before and after](previews/Brickell-EAST-hotel-glass-and-crown-v34.jpg)

## Open the source (no terminal)
1. Download a ZIP of **this branch**, not main, and extract it, or use a local checkout. This folder is `sources/brickell-exterior-review`.
2. Double-click **Open Brickell.html** in the extracted folder. Leave **v34** selected, choose all the files in **latest**, then save the verified ZIP. No files leave your computer.
3. Unzip it and open **Brickell-private-exterior-v34-EAST-glass-and-inclined-crown.blend** in Blender (checked with 4.3.2). Its textures are packed. The original four rendered views, proof receipts, and comparison sheet are beside the scene.

Alternative: run `python3 restore.py` in this folder. This verifies the saved ZIP parts, reassembles the exact original ZIP, then extracts the checked **.blend** under `restored/v34/`. `python3 restore.py --all` also restores the two prior checkpoints. It will not overwrite a different existing file.

## What is here
| Package | Use |
| --- | --- |
| **v34** · latest | EAST hotel's glass and inclined crown; inherits the v33 finish change and v31 scene. Two new trim meshes relative to v31, with no new room-mapped panes from this change. Contains the four original matched daylight frames and their review receipts. |
| **v31** · baseline | Separate pre-crown editable baseline and its original exterior review records. [Six-view review sheet](previews/Brickell-v31-private-street-gallery-wide-review.jpg). |
| **v32** · optional | Alternate v31-based blue-hour local-light study; **not** folded into v34 or enabled in any game. [Comparison sheet](previews/Brickell-v32-blue-hour-matched-original-practicals.jpg). |
| **[CPU validation ZIP](verification/VICE-private-reflection-validation-handoff.zip)** | Original controlled one-wall VICE test recipe, shader license, CPU fixture and receipts; not a native capture. |
| **[v31 reflection mask addendum](verification/VICE-private-v31-East-reflection-mask-addendum.zip)** | Version-specific test masks for the adjacent room/stock pane comparison. Not proof of a running GPU fixture. |

All three baseline files are full editable snapshots, not scene links or LFS pointers. Multipart ZIPs preserve the original archived bytes. **manifest.json** includes SHA-256 and sizes for each package, part and scene.

## Scope and checks
- The v34 scene reopens with 225 objects, 59 packed texture images, no linked Blender libraries and no embedded text blocks. The selected v31/v32 snapshots contain the same packed texture data. Six stock asphalt/plaster maps match the source manifest for the CC0 Poly Haven [asphalt](https://polyhaven.com/a/asphalt_02) and [plaster](https://polyhaven.com/a/white_plaster_02) sets. Other packed textures are authored material maps, swatches and virtual room art, not photographic reference plates.
- Retained from the prior scene: 137 opt-in mapped panes and 274 day/night bindings. This is **not** full window coverage, and Blender previews do not establish working VICE reflections.
- The street and galleries still have visible gaps; some surrounding facades are unfinished. No native VICE/Metal rendering, drive/walk sequence, real-world layout accuracy or performance improvement is claimed.
- Only the art, model renders and test receipts are included. Owner reference photos, real-world navigation material and local build caches are not part of this handoff.

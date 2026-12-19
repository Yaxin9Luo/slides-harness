---
name: slides-motion
description: Implement a continuous illustrated subject, explanatory movement and a working comparison in HTML slides.
---

**Illustrate the whole, then go inside it.** Build a reusable scene with poses. When the idea is a line, symbol or statistic, zoom out and draw the larger object or place it belongs to. Model its silhouette, fitted parts and material. For SVG, layer curved outer and inset faces, cast narrow contact shadows and generate fine repeated detail along the form. In a story about printing, a sheet might curl around engraved rollers and take ink exactly at contact. Find the equivalent event in your subject. Use the requested medium. Frame an edge-to-edge opening with the title in its quiet space. Return to a tightly cropped view with labels at the working parts.

**Carry the subject through several related pages.** Keep it opaque. On navigation show only the incoming section and animate its matching illustration from the previous pose into the new one. Store poses in stage units. Animate an outer wrapper between the two positions and scales with Element.animate(). Articulate parts inside it. Avoid whole-page opacity transitions. Cancel old actions on exit.

**Draw the evidence on entry.** Show the title and base immediately. Over about half a second lead with the moving part. As it arrives trace the real path, assemble the pieces or grow marks from their baseline. For a line, try SVG pathLength="1", stroke-dasharray="1" and animate dash offset from 1 to 0. Land a short annotation at the result. Finish in roughly a second. Vary the action with the claim. On dense pages let a single mark carry the change and keep the text still.

Give the audience a real comparison. A named control changes the scene, its readings and interpretation from one state. Make the default informative and the change reversible. Replay alone cannot show an alternative.

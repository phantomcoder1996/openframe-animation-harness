---
name: location-locking
description: Establish spatial permanence and architectural stability across scenes by generating empty Master Location Plates, 180-degree axis staging rules, cardinal spatial anchors, lighting vectors, and Google Flow @tag handles. Prevents background mutability, flipping camera axes, and disappearing doors or windows.
---

# Location Permanence & Environment Locking Skill

This skill enforces rigid environmental permanence, architectural grounding, and lighting vector consistency across scenes, ensuring background layouts do not warp or mutate between generative takes.


## 1. Principles of Environmental Grounding

Diffusion models routinely hallucinate non-existent doors, flip room orientations, or shift window placements between cuts. To prevent spatial drift:

1. **Clean Master Plates First**: Environments are generated and locked **without characters present** before character animation begins. Characters are conditioned *into* pre-rendered architectural plates.
2. **Cardinal Spatial Anchors**: Every virtual set is assigned fixed cardinal boundaries (North, South, East, West) and permanent landmarks.
3. **The 180-Degree Camera Zone**: All camera setups must remain strictly on one side of the line of action to prevent mirrored eye-lines and flipped background lighting.
4. **Permanent Lighting Vectors**: The primary key illumination angle (e.g. 30-degree high-angle West light) and secondary fill (e.g. warm East hearth) must remain invariant across all scene shots.
5. **One Continuous Location per Clip**: Each ≤10 s clip lives in one location. Light, weather, and time-of-day changes render well and make strong story beats. Jumping to a new place inside a clip does not.
6. **Timestamped Location Changes Become Hard Cuts**: *"At 7 s the alley opens onto the seafront"* produces a jump cut at 7 s. For seamless travel within one take, describe the destination from the first second, without a timestamp (*"the lane levels out into a small morning market"*), and plan a separate plate for the destination if it recurs.
7. **Restate the Location in Every Prompt**: Attach the plate **and** repeat the full location description. Generations share no memory.
8. **Environment Changes Instead of Subject Turns**: In tracking shots, keep the subject moving straight and let the environment change around them. Asking a tracked subject to turn makes them slide sideways in frame.
9. **Keep Plot-Critical Text Off the Set**: Legible in-world signage and screens render as garbled text. Keep plates unlettered and add any readable text in post. Only enable on-screen text when a sign is the point of the shot.

## 2. Google Flow `@tag` Convention for Locations

- Master establishing plate: `@LocationName_WideMaster` (e.g., `@Clocktower_WideMaster`).
- Reverse angle setup: `@LocationName_ReverseAngle` (e.g., `@Clocktower_ReverseAngle`).
- Interactive staging zone: `@LocationName_DeskZone` (e.g., `@Clocktower_WorkbenchZone`).
- **Flow Tag Hygiene**: Always maintain spaces surrounding the tag within prompt prose:
  `"...in the observatory @Clocktower_WideMaster near the arched window..."`
- **Location Reference Lock**:
  ```
  Reference lock — @Clocktower_WideMaster defines the immutable architectural geometry: preserve the exact furniture placement, timber ceiling rafters, brick textures, and window framing.
  ```

## 3. Master Location Plate Prompt Templates

### A. Wide Establishing Master Plate Prompt:
```
A master cinematic environment reference plate for an animation production, widescreen 16:9 format.
EMPTY SET WITH ZERO CHARACTERS PRESENT.

SET NAME: [e.g. The Clocktower Laboratory]
ARCHITECTURAL STYLE: [e.g. Victorian Steampunk integrated with stylized 3D animation aesthetics. Exposed dark timber ceiling rafters, curved terracotta brick masonry, bolted iron support girders, polished dark oak plank flooring.]

SPATIAL LAYOUT & LANDMARKS:
- North Boundary: [e.g. Floor-to-ceiling mahogany bookshelves with a rolling brass ladder.]
- West Boundary: [e.g. Massive 14-foot tall stained-glass rose window overlooking twilight sea cliffs.]
- East Boundary: [e.g. Large inglenook fireplace with an ornate glowing cast-iron stove.]
- Center Staging: [e.g. Heavy oak workbench cluttered with brass astrolabes, parchment maps, and glass vials.]

LIGHTING VECTORS & PALETTE:
- Primary Key Light: Cool late-afternoon twilight streaming through the West stained-glass window at a 30-degree downward angle.
- Secondary Fill: Warm flickering amber glow from the East fireplace hearth.
- Practical Lights: Miniature glowing filaments inside vacuum tube displays resting on desk surfaces.
- Palette Benchmarks: Aged terracotta brick (#8B4513), oiled mahogany wood (#4A2E18), burnished brass (#C5A059), twilight indigo sky (#1E22AA).

RENDER:
Pristine stylized 3D environment render, volumetric light shafts with floating dust motes, rich atmospheric depth, deep focus, sharp architectural edges, a completely empty and unoccupied set, a clean unlabeled plate.
```

### B. Multi-Angle Concept Sheet Prompt (Google Flow / AI Concepting):
```
An official animation production environment concept sheet, widescreen format. Multiple views of [LOCATION NAME], including a wide establishing shot, reverse entrance angle, and detailed workbench close-ups. Day and twilight lighting color script callouts. Stylized 3D CGI aesthetic, bold structural linework, rich painterly textures, architectural annotations, clean production art layout on a neutral grey background.
```

### C. Rotated / Close-Up Angle Plates (Spatial, Anchor-Prop & Depth-Map Precautions)
When generating a rotated or tighter angle plate from an existing wide Master Location Plate (so close-up/OTS shots do not hallucinate doors, windows, or furniture):
1. **Preserve 3D Furniture-to-Wall Orientation & Spatial Gaps:** Explicitly describe the exact geometric relationship between foreground/midground furniture and background walls (e.g., whether a counter, desk, or table runs perpendicular, diagonal, or parallel to a wall, and the open floor/aisle gap separating them) so the model does not flatten perpendicular furniture flush against a wall.
2. **Preserve Shared Surface & Floor Anchor Props (Exact Geometry):** Inventory every hero apparatus, fixture, and prop resting on shared surfaces (tables, counters, shelves, floors) that falls inside or borders the new camera frustum, and explicitly lock its **exact silhouette, part count, and left-to-right arrangement** so components never merge, deform, or disappear between cuts.
3. **Depth-Map Occlusion & Lower-Body Continuity:** When staging a character in a midground (`MG`) zone behind a foreground (`FG`) surface (table, desk, counter) using a depth map, either crop cleanly above the waist at the `FG` edge or—when open `MG` floor is visible beside or beneath the `FG` surface—explicitly describe the character's visible lower body (trousers/skirt/legs) standing on the `MG` floor so the `FG` mask never clips or erases their legs.
4. **No Background Prop Duplication in Macro / Tight Close-Ups:** When framing a tight close-up or macro insert of a foreground anchor prop/apparatus using the wide Master Location Plate as a reference, explicitly instruct that the foreground prop/apparatus appears **only once in the foreground** and is **not** duplicated on any midground/background counter or wall in soft bokeh.

---

## 5. Google Flow MCP Integration (`flow_*`, 0 Credits)

When the `flow` MCP server is available:
1. **Check Existing Plates**: Run `flow_assets` to verify whether the location plate is already registered in the open Flow project (`asset:<title>`).
2. **Render Empty Master Plate**: Call `flow_generate` (image mode, 0 credits) or `flow_agent_images` (for batching multiple location/angle plates at 0 credits) and poll with `flow_wait`.
3. **Link to Continuity RAG**: Register the downloaded plate path from `~/flow-mcp-out/<project>/` in `movie_memory.db` (`cli.py db-link-media`) so downstream `Frame 0` / Omni shots reference the exact `asset:<title>`.

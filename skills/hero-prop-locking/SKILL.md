---
name: hero-prop-locking
description: Classify production props (Set Dressing, Hero Props, Narrative MacGuffins, Kinetic VFX) and generate 4-view isolated turnaround reference sheet prompts on neutral grey (#808080). Enforces anti-fusion interaction rules and Google Flow @tag handles to prevent objects from morphing or melting into character anatomy.
---

# Hero Prop Classification & Locking Skill

This skill enforces object permanence, material integrity, and artifact-free character-object interaction dynamics across generative video models.


## 1. Prop Taxonomy & Strategy

| Prop Classification | Operational Definition | Pipeline Implementation Strategy |
| :--- | :--- | :--- |
| **Set Dressing** | Static background items not handled by characters (rugs, wall art, static books) | Embedded entirely in Master Location prompts; never tagged as dynamic assets. |
| **Functional Hero Props** | Interactive items manipulated or carried by characters (keys, wands, tools) | Modeled via isolated 4-panel turnaround reference sheets; conditioned via `@tag`. Exchanges between characters are staged across a cut (see Rule 4). |
| **Narrative MacGuffins** | Plot-critical objects requiring extreme scrutiny and recurring scrutiny across scenes | Defined with microscopic material specifications and permanent asset registry keys. |
| **Kinetic VFX Props** | Dynamic non-rigid elements (magical energy, smoke, fire, fluid spills) | Prompted as secondary particle physics constraints, never static geometry. |

## 2. Solving Hand-Object Interaction Physics (Anti-Fusion Rules)

Diffusion models struggle with contact mechanics. Demanding a continuous shot of fingers wrapping around an object frequently produces fused anatomy, extra fingers, or melting materials.

### Directorial Guardrails:
1. **Eliminate Simultaneous Grasping Sequences**: Avoid prompting the exact instant of fingers curling around an object. Deploy **Cut-on-Action**:
   - *Shot A (Medium)*: Character reaches toward the desk.
   - *Shot B (Close-Up Insert)*: Hand is **already firmly closed** around the handle, lifting it into frame.
2. **Physical Boundary Tokens**: When prompting Gemini Omni Flash or Veo, issue explicit structural boundary constraints:
   `"Barnaby's fingers are closed firmly around the cylindrical wooden grip of the magnifying glass. The brass frame and glass lens remain completely separate, rigid geometry. Maintain strict separation of skin and metallic surfaces."`
3. **Decompose State Changes Across Cuts**: If a puzzle box springs open or a mechanical blade extends, break the transformation across cuts rather than demanding an unbroken morph within one continuous clip.
4. **No Hand-Offs, Throws, or Catches in One Clip**: Objects passing between hands, thrown, falling, or caught break reliably. End Shot A on the release; open Shot B with the object already settled in the receiving hand (or on the surface).
5. **Fixed Orientation for Rigid Props**: Bottles, cans, phones, tubes, books, blades, and wands must never flip end-over-end. The cap/lid/tip jumps to the wrong end mid-turn. State the orientation positively in both the keyframe and the video prompt: *"the cap stays at the top in every frame."*
6. **Transparent Containers & Liquids**: Liquid never rises in a clear straw, and see-through vessels morph when drunk from. Specify **opaque** straws/cups (matte paper or a solid colour) in *both* the still and the video prompt, or have the character drink from the rim.
7. **Hold Still to Talk, Demo Separately**: A character who talks while handling a prop should hold it still (near the camera if it must be read). Show any demonstration as a separate hands-free insert shot placed in assembly.
8. **Kinetic VFX Restraint**: Many small particles (sparks, confetti, splashes, debris, shattering glass) break easily. Prefer one large, slow element (a single plume of smoke, a steady glow, a light flash on faces) and let sound carry the rest.
9. **Never Name an Absent Prop**: Writing *"she isn't holding the phone"* puts a phone in the shot. If a prop must be absent, describe the hands and setup positively (*"both hands resting on the table"*).

## 3. Google Flow `@tag` Convention for Props

- Hero prop handle: `@Prop_Name` (e.g., `@Prop_ChronometerHero`, `@Prop_AlchemicalVial`).
- **Tag Hygiene**: `"...adjusts the dial on @Prop_ChronometerHero with his thumb..."`
- **Reference Lock**:
  ```
  Reference lock — @Prop_ChronometerHero is the exact physical prop reference: preserve the antiqued brass casing, blued steel hands, and exposed balance wheel without distortion or mutation.
  ```

## 4. 4-Panel Hero Prop Turnaround Prompt Template

```
A professional prop design reference sheet for an animation production on a neutral grey studio backdrop (#808080).
Arranged into four distinct panels:
- Panel 1: Isometric 3D view showing full object perspective and volume.
- Panel 2: Top-down orthographic view showing surface layout and dials.
- Panel 3: Side profile view showing depth, mounting rivets, and thickness.
- Panel 4: Macro close-up view focusing on fine craftsmanship and material textures.

PROP NAME: [e.g. Stylized Steampunk Chronometer]
SPECIFICATIONS & MATERIALS:
- Casing: Antiqued brushed brass (#C5A059) with flush-mounted oxidized copper rivets.
- Dial Face: Off-white enamel dial with fine Roman numerals and delicate blued steel clock hands.
- Mechanics: Exposed miniature balance wheel with visible interlocking copper teeth escapement.
- Scale & Tactile Finish: Handheld palm-sized pocket mechanism, sharp edges, polished specular highlights, subtle micro-scratches.

RENDER:
Pristine stylized 3D render, studio product lighting, razor-sharp focus across all panels, the prop presented alone on the plain backdrop, a clean unlabeled reference sheet.
```

---

## 5. Google Flow MCP Integration (`flow_*`, 0 Credits)

When the `flow` MCP server is available:
1. **Check Existing Props**: Run `flow_assets` to see if the prop sheet already exists (`asset:<title>`).
2. **Render 4-View Prop Sheet**: Call `flow_generate` (image mode, 0 credits) or `flow_agent_images` (batching inert/active state sheets at 0 credits) and wait with `flow_wait`.
3. **Attach as Reference**: Pass the prop's `asset:<title>` in `references` / `scene_references` (`flow_agent_images`) or `reference_images` (`flow_generate`) during keyframe and video generation.

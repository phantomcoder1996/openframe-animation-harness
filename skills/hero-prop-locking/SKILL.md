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
| **Functional Hero Props** | Interactive items manipulated, carried, or passed between characters (keys, wands, tools) | Modeled via isolated 4-panel turnaround reference sheets; conditioned via `@tag`. |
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
Pristine stylized 3D render, studio product lighting, razor-sharp focus across all panels, zero hands or characters, zero text labels, zero watermarks.
```

---

## 5. Google Flow MCP Integration (`flow_*`, 0 Credits)

When the `flow` MCP server is available:
1. **Check Existing Props**: Run `flow_assets` to see if the prop sheet already exists (`asset:<title>`).
2. **Render 4-View Prop Sheet**: Call `flow_generate` (image mode, 0 credits) or `flow_agent_images` (batching inert/active state sheets at 0 credits) and wait with `flow_wait`.
3. **Attach as Reference**: Pass the prop's `asset:<title>` in `references` / `scene_references` (`flow_agent_images`) or `reference_images` (`flow_generate`) during keyframe and video generation.

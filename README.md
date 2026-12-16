# Stilt — Minimal One-Prompt 3D Experiments

**An ongoing experiment with Astra (GPT-6.3) and Blender.**

The goal of Stilt is to find out how far an AI model can go in 3D production when the human gives it as little instruction as possible. Rather than describing every modeling step, providing a detailed technical specification or manually directing the workflow, I am testing what Astra can infer, build, inspect and render from a short request.

The focus is on **editable, native Blender scenes**, not just generated images or videos.

## What I am testing

- **One prompt:** a short, natural-language request for a result, while leaving implementation decisions to Astra.
- **Minimal follow-up prompts:** where an initial result needs animation, framing, lighting or a new scene, request that change in a separate short prompt.
- **Autonomy:** can the model independently choose a modeling strategy, organize a scene, rig or animate an asset, produce a render and identify issues?
- **Practical usability:** can the resulting `.blend` be opened, inspected, edited and used again instead of serving only as a visual demo?

The word *one-prompt* refers to individual experiments. The complete sequence of revisions is **not** presented as the output of one single prompt. That distinction matters when comparing results.

## Experiments so far

| Stage | What is being tested | Output in the local project |
| --- | --- | --- |
| Stilt — model study | Creating a rendered 3D model of the mechanical stilt walker, including a closer inspection and multiple views | `Etude/`: Blender scene and still renders |
| Camera travelling | Taking a 3D asset and producing a short camera movement that reveals it as a whole | `Stilt-Travelling.blend`, `Stilt-Travelling.mp4` |
| Littoral — V1 | Staging the walker in a coastal environment, with locomotion, weather, camera work and sound | `Littoral/`: editable scene, 480p/24 fps preview and production scripts |
| Littoral — V2 | Iterating on the cinematic sequence and its presentation | `Littoral/V2/`: revised scene and 480p/24 fps preview |
| Littoral — 4K | Moving from preview to a 4K UHD, 30 fps rendered animation | `Littoral/V2/4K30/`: final-resolution Blender scene, preview still and MP4 |

The available local production material also includes Python scripts for scene construction, animation, rendering and audio, as well as a separate `Harnais/Agents/` folder for exploring a more structured, multi-agent workflow. This latter approach is separate from the minimal-prompt baseline and should not be confused with it.

## Experimental method

1. Start from the intended input: the prompt and any explicitly supplied reference or asset.
2. Keep the written request as brief as possible; do not prescribe how to construct the result.
3. Preserve the first output before requesting corrections.
4. Record follow-up prompts individually, when needed, and keep the resulting revisions separate.
5. Judge the output in Blender and through its renders.

One example of the minimal requests used here is the travelling-camera test: *“je t'ai mis stilt.glb dans le dossier, est ce que tu pourrais me faire un petit rendu avec du travelling camera qui montre un peu le 3D dans son ensemble”* — in other words, create a small camera-travelling render that shows the supplied 3D asset as a whole.

This experiment starts with an existing GLB; it tests what Astra can do with an asset, not the creation of that asset from scratch. Exact prompts for other stages, model settings, number of interactions and measured costs are not yet fully documented.

## What makes a result useful?

- **Model fidelity:** silhouette, proportions, details and consistency across views.
- **Technical quality:** sensible geometry, editable objects, materials, rigging and absence of obvious intersections.
- **Motion quality:** believable movement, foot contacts and camera framing.
- **Final presentation:** lighting, atmosphere, rendering and sound.
- **Human effort:** how many interventions were needed, how much guidance they required, and how long it took to reach a usable result.

The working hypothesis is not that every result from a minimal prompt will be production-ready. It is that the baseline reveals both the model's real autonomous capabilities and the places where human review is still necessary.

## Repository status

**Work in progress.** This public repository documents the experiments; the local Blender scenes and render files have not yet been uploaded. Intermediate frame sequences and machine-specific production logs are intentionally excluded from the planned versioned material. The larger final render is better suited to a downloadable release asset.

Future updates will add the curated project files and, where available, exact prompts and evaluation notes so the experiments can be compared more rigorously.

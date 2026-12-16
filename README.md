# Stilt · One-prompt 3D experiments with Astra

How much can I leave to Astra if I give it a reference and keep the brief as short as possible? With Stilt, I started with a mechanical walker. I wanted to see whether it would hold up from different angles, whether the joints would work, and how much more direction it would take to get it walking on a beach.

![Stilt model study from three angles](Etude/Stilt-Echassier-Trois-Vues.png)

[Full-length render](Etude/Stilt-Echassier.png) · [Detail view](Etude/Stilt-Echassier-Detail.png) · [Download the rigged study](https://github.com/KleberMaker/Stilt/raw/refs/heads/main/Etude/Stilt-Echassier.blend)

## What counts as one prompt?

I count the requests I send. Astra can write code, run Blender, inspect a render and try again within a single request. The **first modelling pass** is the one-prompt experiment. I gave further direction on animation, camera work and lighting to make the film below.

The original modelling brief and a complete interaction log aren't included here. The files let you inspect the result and compare the revisions. They don't establish how many internal tool calls or tokens a run took.

## La grève · From a model to a short film

[![Stilt on the shore, from the 4K master](Littoral/V2/4K30/Stilt-Littoral-4K-Apercu.png)](Littoral/V2/Stilt-Littoral-V2-480p24.mp4)

**[Download the 4K film · 25 s · 30 fps](https://github.com/KleberMaker/Stilt/releases/download/stilt-v1/Stilt-Littoral-4K30.mp4)** · [Quick preview · 480p](Littoral/V2/Stilt-Littoral-V2-480p24.mp4)

For a quick test of the animation, watch the front foot at about eight seconds in the second cut. The camera stays still and low to the sand, so it's easy to spot a sliding foot or a sound that lands too early. The next shot follows the walker sideways and shows how the four legs share the load.

| Experiment | Editable Blender scene | Render |
| --- | --- | --- |
| Model study · 49-bone rig | [Stilt-Echassier.blend](Etude/Stilt-Echassier.blend) | [Three views](Etude/Stilt-Echassier-Trois-Vues.png) |
| First coastal cut · 16 s | [Stilt-Littoral.blend](Littoral/Stilt-Littoral.blend) | [480p · 24 fps](Littoral/Stilt-Littoral-480p24.mp4) |
| Revised coastal cut · 25 s | [Stilt-Littoral-V2.blend](Littoral/V2/Stilt-Littoral-V2.blend) | [480p · 24 fps](Littoral/V2/Stilt-Littoral-V2-480p24.mp4) |
| Final coastal cut · 25 s | [Stilt-Littoral-4K30.blend](Littoral/V2/4K30/Stilt-Littoral-4K30.blend) | [4K UHD · 30 fps](https://github.com/KleberMaker/Stilt/releases/download/stilt-v1/Stilt-Littoral-4K30.mp4) |
| Separate studio camera test · 11 s | [Stilt-Travelling.blend](Stilt-Travelling.blend) | [4K UHD · 24 fps](Stilt-Travelling.mp4) |

## A second experiment with an existing GLB

For the studio shot, I supplied a different rigged asset as `stilt.glb`. This was the prompt for the camera move.

> je t'ai mis stilt.glb dans le dossier, est ce que tu pourrais me faire un petit rendu avec du travelling camera qui montre un peu le 3D dans son ensemble

In English, “I put stilt.glb in the folder. Could you make a short travelling shot that shows the whole model?”

The resulting studio scene includes the imported asset and its 104-bone rig. You can open it without the original GLB.

## Inspect the project in Blender

Open a scene in **Blender 5.3**. Press **Numpad 0** for the active camera and scrub the timeline. In the coastal scenes, markers switch between five cameras. The rig, materials and three sound tracks are included in each of those files. In the 480p second cut, jump to frame **189** to examine the foot contact.

This command clones only the finished project.

```sh
git clone --single-branch --branch main https://github.com/KleberMaker/Stilt.git
cd Stilt
```

To build the second cut in memory without overwriting the saved scene or rendering the film, run this from the repository root with Blender on your PATH.

```sh
blender --background --factory-startup --python-exit-code 1 --python Littoral/V2/Atelier/film.py --
```

The public scripts load the walker directly from the study scene. I checked both scene builds and the camera tests in Blender 5.3 on Windows. The separate 4K batch launcher targets Windows and the render scripts include OptiX settings. Check the device settings before running a full render on other hardware.

| What to inspect | Source |
| --- | --- |
| Four footfalls over 80 frames at 24 fps | [Leg motion](Littoral/V2/Atelier/marche.py) |
| Ground-level close-up and tracking shots | [Camera moves](Littoral/V2/Atelier/cadre.py) |
| Weather, beach and wreckage | [Rain](Littoral/V2/Atelier/pluie.py) · [Shore](Littoral/V2/Atelier/greve.py) · [Wrecks](Littoral/V2/Atelier/epaves.py) |
| Footsteps, servos and surf | [Motion sampling](Littoral/V2/Atelier/mouvement.py) · [Sound synthesis](Littoral/V2/Atelier/son.py) · [Mix](Littoral/V2/Atelier/mixage.py) |
| Retiming the same 25 seconds from 600 to 750 frames | [4K scene preparation](Littoral/V2/4K30/Atelier/cinema.py) |

The six [French role briefs](Harnais/Agents/) belong to a separate experiment in coordinating specialist agents. They provide a point of comparison with the minimal prompts.

Generated frame sequences, diagnostic renders, machine-specific logs and caches are omitted. The final film is available from the [release page](https://github.com/KleberMaker/Stilt/releases/tag/stilt-v1).

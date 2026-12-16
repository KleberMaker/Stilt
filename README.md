# Stilt · How far can one short prompt take a Blender model?

![Stilt — three views of the mechanical walker](Etude/Stilt-Echassier-Trois-Vues.png)

[Full model](Etude/Stilt-Echassier.png) · [Close-up](Etude/Stilt-Echassier-Detail.png) · [Watch the 16 s cut](Littoral/Stilt-Littoral-480p24.mp4) · [Watch the 25 s cut](Littoral/V2/Stilt-Littoral-V2-480p24.mp4)

I'm testing how much of a 3D production I can leave to Astra. I give it a short brief and a reference, then inspect what it builds in Blender. My first question is whether the shape holds up from several angles. The second is whether I can actually pose the rig, move the camera and render another shot.

**One prompt refers to the first model study.** The coastal film came later, with follow-up direction on motion, framing and lighting. I keep the early renders alongside the later cuts so you can judge each step separately.

## La grève

[![Stilt on the shore — open the second cut](Littoral/V2/4K30/Stilt-Littoral-4K-Apercu.png)](Littoral/V2/Stilt-Littoral-V2-480p24.mp4)

Start with [the first cut](Littoral/Stilt-Littoral-480p24.mp4), then [the second](Littoral/V2/Stilt-Littoral-V2-480p24.mp4). Both previews are 854 × 480 at 24 fps. In the second cut, look at the foot at about 8 seconds. Does it stay planted as the body moves forward? Can you hear the impact at contact?

| What to inspect | Where to look |
| --- | --- |
| Four footfalls over an 80-frame cycle | [Leg motion](Littoral/V2/Atelier/marche.py) |
| The low shot at ground level and the travelling shots | [Camera moves](Littoral/V2/Atelier/cadre.py) |
| Rain, spray and the shoreline | [Rain](Littoral/V2/Atelier/pluie.py) · [Beach](Littoral/V2/Atelier/greve.py) |
| Footsteps, servos and surf | [Motion sampling](Littoral/V2/Atelier/mouvement.py) · [Sound synthesis](Littoral/V2/Atelier/son.py) |
| Retiming the same 25 seconds from 600 to 750 frames | [4K scene preparation](Littoral/V2/4K30/Atelier/cinema.py) |

## A separate test with an existing model

For the studio camera move I supplied a GLB. This isolates camera work from the task of reconstructing the walker. Here is the original request in French.

> je t'ai mis stilt.glb dans le dossier, est ce que tu pourrais me faire un petit rendu avec du travelling camera qui montre un peu le 3D dans son ensemble

In English, “I put stilt.glb in the folder. Could you make a short travelling shot that shows the whole model?”

## How I compare the results

I keep the first output, record any extra direction and check the geometry, motion and lighting from other angles. A short brief can still involve many internal steps. I count the messages I send separately from the work the model does. The original modelling prompt and a complete interaction log are unavailable here, so this is a visual case study.

The six French [agent briefs](Harnais/Agents/) document a separate experiment in coordinating specialist roles. They are included for comparison.

The Blender scripts target version 5.3. Generated frame sequences, render logs and local caches are excluded.

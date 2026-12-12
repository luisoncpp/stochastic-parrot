# A broken, flickering "shadow" can be z-fighting

B6's note: "that shadow is broken and flickers". It was no shadow. The hall's step nosing (`room/Private/seating.py`) was built
from the riser's own radius, so for 4 cm its front face shared the riser's plane and vertices, in a darker wood. Coplanar faces
z-fight: a dark, blocky, jagged band that changes every frame as the camera moves. It looks exactly like an aliased shadow.

## Find out before touching shadow settings

- Draft (960, 8) and final (1920, 16) showed it the same: resolution and samples are not the cause of a pattern that changes per frame.
- Hide every lamp but one, in turn (`hide_render`). A shadow appears under one lamp only; z-fighting appears under all of them.
- Ray-cast from the pixel's surface toward the lamp (`scene.ray_cast`). If the lamp cannot reach the surface, or nothing could
  shade it, any light/dark edge there is not a shadow. Offset the ray origin back along the view ray, not along the normal:
  `Build.arc` faces point inward, so a normal offset lands inside the solid and hits the same face.
- Shadow map resolution, jittered soft shadows, shadow rays and steps, the shadow pool, fast GI and ray tracing all changed nothing.
  The ray-cast and the one-lamp test would have saved those experiments.

## Rules

- Parts of different materials never share a plane. A trim stands proud of what it trims (`seating.PROUD`, 1.5 cm), or is inset.
  Faces that touch back to back inside a solid are fine; only faces you can see matter.
- In the hall, the sun (`room.hall`'s `SUN`) lights nothing indoors: the sky box behind the board wall's windows (`windows_outside`)
  casts its shadow over the whole room. Turning that box's shadow off lets sun patches in through the windows (a different look).
  Changing the sun's strength changes nothing you can see in a hall shot.

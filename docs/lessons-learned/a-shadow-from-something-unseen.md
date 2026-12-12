# A shadow cast by something the camera never sees

The thumbnail's idea (a harmless bird whose shadow is a crowned king) needed a shadow that is not his. What worked, in EEVEE on Blender 5.2:

- **Hide a second figure from everything but shadows**: `visible_camera`, `visible_diffuse`, `visible_glossy`, `visible_transmission`,
  `visible_volume_scatter` off. It still blocks light.
- **EEVEE honours light and shadow linking** (`lamp.light_linking.receiver_collection` / `blocker_collection`). A collection holding only
  EXCLUDE entries means "everything but these". One lamp blocks only the hidden figure; every other lamp, the hall's included, gets a blocker
  collection that excludes it, or its shadow shows up from the room's lights too.
- `light_linking` is on the lamp **object**, not on `lamp.data` (a `SunLight` has none).
- Read the silhouette, not the model: a crest standing up hides a crown's points (press it, `crest` -1), and a head seen front-on is a blob.
  Turn the hidden head into profile for the lamp and the hooked beak reads even at 320 px.
- A shadow grows with how near the lamp is to the figure against how far the wall is behind it: the first try, lamp 0.8 m away and wall 0.4 m
  behind, threw one wing across the whole frame. Move the lamp back before scaling the figure.

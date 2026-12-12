# A model with a built-in floor

The bird keeps every feather above its feet (`feather_mesh` clamp) and bends its tail to land at feet level. Lifted off the ground (I4), its tail lay flat on a floor that wasn't there (note at 2:50), and no `tail_lift` could fix it: the clamp undid any angle.

- Before posing a character or prop off the ground, look for clamps to z = 0 in the model's own space.
- A fix in a shared model is an opt-in field whose default leaves the old arithmetic untouched (`Pose.floor`), checked against the original code over many poses. Then no other shot changes and no other shot needs a re-render.

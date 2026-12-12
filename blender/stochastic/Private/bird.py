"""The bird in a Blender scene. Built once, then moved from pose to pose."""

from . import anatomy, feather_material, feather_mesh, meshes, solid_materials, solids


class Bird:
    def __init__(self, pose):
        """Adds the bird to the current scene, facing -Y, feet on z = 0."""
        groups, parts = anatomy.assemble(pose)
        self._wear = pose.wear
        self._plumage = feather_material.make()
        finish = {kind: solid_materials.make(kind) for kind in sorted({part.material for part in parts})}
        self._materials = [self._plumage, *finish.values()]
        self._groups = {name: meshes.add_feathers(name, feathers, self._plumage) for name, feathers in groups.items()}
        self._solids = [meshes.add_solid(part, finish[part.material]) for part in parts]
        self._darken(pose.dark)

    def _darken(self, dark):
        for material in self._materials:
            amount = material.node_tree.nodes.get(feather_material.DARK)
            if amount:
                amount.outputs[0].default_value = dark

    def pose(self, pose):
        """Moves the whole bird. What he wears can't change within a shot."""
        assert pose.wear == self._wear, "a Bird keeps what it was built with"
        groups, parts = anatomy.assemble(pose)
        for name, feathers in groups.items():
            meshes.move(self._groups[name], feather_mesh.build(feathers)[0])
        for thing, part in zip(self._solids, parts):
            meshes.move(thing, solids.arrays(part)[0])
        self._darken(pose.dark)

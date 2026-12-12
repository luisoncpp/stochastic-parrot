"""How every frame of the film is rendered."""


def configure(scene, width, samples):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = width, width * 9 // 16
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_raytracing = True
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92

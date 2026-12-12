# The live Blender, and sharing the GPU

- A Blender with the MCP add-on (only `mcp__blender-official__*` answers) is the fast way to fit contacts: build the shot once, sweep every frame, change module
  constants and sweep again. Two hands that share a board were fitted in four calls. A headless test file costs one to four minutes per try.
- `Stage` starts with `read_factory_settings`, which would disable the add-on. In a live session swap `stage.bpy` for a namespace whose
  `ops.wm.read_factory_settings` only removes objects and data. Drop `film` and `world` from `sys.modules` first, or you test old code.
- A call that runs over about a minute times out and its result is lost. Names don't survive between calls: import again.
- Unreal Editor held 36 GB when Windows ran out of virtual memory: the graphics driver reset and one of two renders died between frames with nothing in its log. `wait`
  still returned 0. Count the frames after every render. One process was as fast as two (1.0 s a frame, not 3.3).
- A tolerance chosen so that a test passes isn't a test. "Within 3.4 cm of the glass" hid a paperclip that floated 3 cm off it.
- A match cut needs no matching if both sides are the same thing: G2B is G2's board times a number, meshes and camera path included.
- A blackout is cheaper than a fade and hides nothing: turn off city, sky and lamps on the same frame.

# Windows Python prints CRLF: bash keeps the carriage return

On Windows, Python's text-mode stdout turns every `\n` into `\r\n`. In Git Bash, `$(python script.py)` and `read` keep the `\r`,
so `END=$((END - FIRST))` fails with `invalid arithmetic operator`, and `"$K"` compares unequal to its own value.

- Python helpers called from `.sh` scripts write their values with `sys.stdout.buffer.write(text + "\n")`
  (see `blender/clips.py`, `emit`). Plain `print` is for human-readable output only.
- `| tr -d '\r'` also works, but it is one more thing to get right in every caller. Prefer the LF output.
- Editing a script with an escape like `'\r'` through a shell here-string or `sed` put a raw CR byte into the file, which read back
  as an empty-looking `tr -d ''`. Check the bytes (`od -c`) after such an edit, or rewrite the whole file.

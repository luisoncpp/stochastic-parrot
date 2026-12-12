# Re-timing a section, and splitting it across agents

- Key every event to the song's clock (a named word or a beat), never to a frame number. When the measured tempo replaced the provisional one, one file changed and the events moved; hard-coded frames in pictures and tests did not.
- A shot that starts on the first sung word starts before its downbeat, so it also ends before the old end: anything in the last beat is cut off. Re-read every late event when the cuts move.
- A coverage test that reads `@shot` times with a regular expression goes blind when times become expressions. `tests/test_film.py` evaluates them and checks that it saw every `@shot`.
- `still.sh`-style scripts that write into shared folders overwrite each other's same-numbered stills. Give every agent its own output folder.
- `SHOTS` is filled at import, so a half-edited shot file breaks every other session. Keep it importable after each edit.
- A match cut between two shots is an interface: agree the numbers (centre, radius) and test them on the built meshes in both.

# Story plan scripts

Python scripts Claude used to write the `plan.json` of each finished video. Each one fills
`bounce/clips/<name>/plan.json` after `make_video.py new` and `make_video.py voice`.

- `kb_common.py`: shared helpers. `sh(at, on, size, az, ...)` builds a shot, `f(who, face, at)` sets a face.
- `kb_plan1.py`, `kb_plan2.py`: keyboard_town_1 / 2
- `mom_plan.py`: mom_was_the_pro
- `timer_plan.py`, `timer2_plan.py`: timer_town / timer_town_2
- `compose_art.py`, `leo_thumbs.py`: YouTube profile picture, banner and thumbnails

Usage: `python tools/story_plans/timer_plan.py bounce/clips/timer_town`
(kb_common.py must sit next to the script, as it does here.)

Each finished clip also keeps its `plan.json`, `script.txt`, `voice.json` and `timings.json` in git,
so it can be re-rendered with `make_video.py final <name>` after the voice step.

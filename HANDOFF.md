You are continuing work on my "Town Story Engine" project: vertical Roblox-style story Shorts (1080x1920, Blender renders,
Python pipeline). Read CLAUDE.md and bounce/STORY_PIPELINE.md first. I'm a beginner: do the work for me, explain simply.

## Get the project (GitHub)
- It lives in my private repo https://github.com/daniclaude-maker/town-story-engine (GitHub CLI is installed and signed in).
- In a new session, clone it to a SHORT path, e.g. `gh repo clone daniclaude-maker/town-story-engine C:\tse`, then work there.
- After cloning: copy keys.example.env to keys.env and settings.example.json to settings.json (they are not in git), and run
  `git config core.longpaths true`. Rendered frames/videos are not in git; each clip's plan.json, script.txt and voice.json are,
  so re-run `make_video.py voice <name>` then `final <name>` to rebuild a video.
- The plan-writing scripts for every finished video are in tools/story_plans/ (kb_common.py has the sh()/f() helpers).
- When you finish work, commit and push it so the next session has it.

## Machine setup (already done, Windows 11)
- Python 3.12, pip packages, FFmpeg and Blender 5.3 are installed (winget). Run setup_check.py only if something fails.
- FFmpeg may not be on PATH in a fresh shell. Start every PowerShell command with:
  $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
- If the project path is very long (>~150 chars), Blender fails to load textures (MAX_PATH). Fix: make a short junction
  (New-Item -ItemType Junction -Path C:\tse -Target "<project folder>") and run every make_video command through it.

## Pipeline (per video)
1. Write the script to scripts/<name>.txt. Numbers as words, no emojis. ~150-180 words.
2. python make_video.py new <name> --script scripts/<name>.txt   (one beat per sentence in bounce/clips/<name>/plan.json)
3. Voice: put bounce/clips/<name>/voice.json in the clip (see "Voice" below), then make the narration.
4. Stage plan.json: cast, and per beat: set, place, do (verbs), shots, props, signs, sfx, life, not_shown.
5. python make_video.py check <name>   -> fix until "0 problem(s)". Waivers (not_shown) are shown to me.
6. python make_video.py preview <name>  -> LOOK at bounce/clips/<name>/sheet_NN.jpg (one per 3 s), fix what reads badly.
7. python make_video.py final <name>    (background, ~10-20 min) -> bounce/clips/<name>/out.mp4
8. Verify with ffprobe (1080x1920, audio, length) and grab a few frames to check.
9. Send it: files over 30 MB can't reach my phone, so make a copy:
   ffmpeg -i out.mp4 -c:v libx264 -crf 25 -preset slow -c:a copy <name>_small.mp4, then send that.
10. You can't hear audio: always ask me to listen.

## Voice I approved ("perfect"): teen boy narrator
- voice.json: {"provider": "edge", "voice": "en-US-BrianNeural", "speed": 0.85, "pitch": "+20Hz"}
  (audio_tools/make_voice.py was modified by us to read voice.json per clip, including "pitch").
- Make it: python make_video.py voice <name> --target 999 --redo  (Edge TTS is flaky: on failure delete any vo_raw.* under
  1000 bytes and retry).
- Then redo the timing with longer comedy pauses and 1.15x speed:
  python bounce/tools/vo_prep.py bounce/clips/<name> bounce/clips/<name>/script.txt 999 0.55   -> note "tidy" seconds T
  python bounce/tools/vo_prep.py bounce/clips/<name> bounce/clips/<name>/script.txt <T/1.15> 0.55
  (3rd arg = target seconds, it only speeds up; 4th = max pause, default 0.22.) 173 words ended at 52 s.
- Girl kid voice used before: en-US-AnaNeural, speed 1.1, pitch +10Hz.

## Things we added to the engine
- Sets (bounce/render/setlib/*.py + .json):
  - keyboard: tiny town inside a keyboard. Key x: Z -86, CTRL -71, W -54, F -40, J -26, SPACE 0, BACKSPACE 31,
    DELETE 56 (red). Key tops z 5.5, giant monitor behind. Don't use camera az ~180 (camera ends up inside keys).
  - obby_tower: colourful Roblox obby tower. Striped platform top z 0 (x -35..35, y -8..10), spinner bar, jump pads,
    back wall at y -24.
- Props (proplib.py BUILDERS list + size in core/propinfo.py): finger (giant finger, 78 tall, animate with "path"
  [[t, x, y, yaw, z], ...] to press keys), laptop (screen faces +y at yaw 0).
- Existing useful sets: dining_room (= kitchen; the ham at x 0 blocks chair3, so seat people on chair4 at x 4),
  bedroom (bed seat, desk), school_*, driveway, park, playground, baseplate, doctor_office, north_pole, maze_*.

## Staging rules learned (check enforces most)
- Shot dict: {"at": "wN" or seconds, "on": "who" | ["a","b"] | "prop:name" | {"x":..,"y":..}, "size": wide|medium|close,
  "height": chest|high|ground, "az": deg, "follow": true, "kick"/"punch": time}. Max 3 s per shot.
- az is relative to the subject's facing. For signs (they always face +y), aim the shot at a point {"x","y"} with az 0.
- Signs: {"text", "over": who | "pos": [x,y,z], "show", "hide", "color", "size", "z"}. Good for chat messages,
  name tags ("CookieQueen74"), scoreboards ("WINS: 99"), "LOSS #11". Keep text short (<14 chars) or it gets cut off.
- People running toward the lens fill the frame: use follow:true on runners.
- BACK: try az ±40 or turn the actor (yaw 0 faces the camera). BLOCK by a prop: move the prop aside or show it on a cut.
- PROP "never clearly in frame" uses the prop's centre: for huge props (finger) give the prop a name the line doesn't say.
- There is no "lie" verb in plans: use "fall" (impact at "at") or "sleep".
- "look": "night" can make sets very dark; check previews.
- The hook needs a big move in the first second (run, fall, jump, finger slam).

## Videos made so far (bounce/clips/)
shorter_every_lie (1+2), keyboard_town_1 + _2 (girl voice, cliffhanger "Subscribe for part two"),
mom_was_the_pro (teen boy voice, 52 s). Channel art in channel_art/ (Leo on red: profile 800 px, banner 2560x1440).
Cast picture: assets/cast_lineup.jpg (Leo = avatar "red", our channel face).

Next: <tell Claude what video to make>

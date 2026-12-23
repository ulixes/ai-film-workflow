---
name: making-ai-films
description: Use when someone wants to turn a story or idea into a short AI film, ad or explainer with Claude, Blender and a video model such as Seedance or Kling, or asks for the next step in one. Also use when a generated clip moves like a robot, shots of one scene do not match, one shot of a clip came out wrong, reference pictures get mixed or ignored, the acting is too big, or an explanation feels rushed.
---

# Making AI films

Leave the video model nothing to guess. The blockout gives it the camera, the cuts, the positions and the timing. The pictures give it the faces, the clothes and the places. The words give it the acting, the light and the sound. Everything is decided in the free steps, and then each scene is paid for as one clip.

`<skill>` below is the folder this file is in. The scripts need Python 3, ffmpeg and Blender 5.1 or newer.

## The steps

| Step | What you make | Cost | What the user says yes to |
|---|---|---|---|
| 1. Shot list | `shotlist/shotlist.html`, and the same list as a table in chat | free | the shots and their seconds |
| 2. Blockout | `shots/sceneN.toml`, then `output/sceneN/reference.mp4` | free | the movement, after playing it |
| 3. Pictures | `refs/characters/`, `refs/places/`, `refs/props/` | per picture | the price, then the pictures |
| 4. Prompt | `prompts/sceneN_v1.txt` | free | nothing, show it when asked |
| 5. Draft | `drafts/sceneN_v1.mp4` | per second | the price, then the draft |
| 6. Film | `film_v1.mp4` | free | the film |

Do steps 1 and 2 for the whole film first and join the blockouts, so the user can watch it in grey from start to end. Then take one scene at a time through steps 3 to 5. If the user asks for one scene only, do the steps for that scene. When the user asks what comes next, it is the first step in the table whose file is missing.

**Credits.** `higgsfield account status` shows what is left, and `higgsfield generate cost <model> …` gives a price without spending. Before each paid step say what you will make, what it costs and how many credits are left, then wait for a yes. One yes covers exactly what you named: several pictures can be one question, a second try is a new one. "Make it" and "do it fast" are not a yes to a price.

## Working with the other two skills

`shotlist-director-thomas` makes the shot list and the prompts, `thomas-blender-blockout` makes the blockout. Load each one when you reach its step and keep to its format. Each was written to be used alone, so in this process:

- **Blender stays closed.** Use `blockout.py` (step 2) where that skill talks about the Blender MCP. Build and look until the sheets are right, then render the video, because the user plays `reference.mp4`. Only if the user has Blender open with the MCP and wants to work there, follow that skill as written.
- **Ask its questions once**, with the shot list, for the whole film. Every question has a default.
- **The shot list starts without prompts.** In step 1 each scene in the HTML has a table of its shots in the place of the prompt: number, seconds, what we see, camera. Save it in `shotlist/` in the project. The prompts are added in step 4.
- **One scene is one prompt**, written for the draft model in step 5, and it is as long as its scene, never filled up to 15 seconds. The order is always: blockout line, colour key, rules, timing, then style, characters, scene, cuts.
- **The style block is a template.** Change its light line to the light of your scene: as it stands it forbids every lamp and every glow. Take out "Characters never standing" when someone stands and waits.
- **The pace in step 1 below** replaces the numbers in both skills.

## 1. Shot list

- Up to four shots in nine seconds and up to five in fifteen, with one camera movement in each. More than that makes the movement stiff and hurried.
- If someone speaks, settle the exact words now, at 2.5 to 3 words a second. The words decide how long the shots are.
- An explanation (how a product works, what happens in a body) gets one idea per shot: 8 to 10 seconds of movement and then 2 seconds of rest. Count those seconds before you promise a length.

## 2. Blockout

- One striped capsule per person, one plain colour per object, grey boxes for the place. The capsules stay rigid and plain, without eyes, heads, arms or legs, even though the blockout skill offers them: the video model copies every body movement it sees, so a stand-in with moving arms becomes a person who moves like a robot. The acting comes from the words.
- `examples/bakery.toml` is a finished vertical scene to start from, with three shots, a room and something that is carried.
- Handing something over: leave half a second between the two `carry` windows, for example `t = [0.0, 3.0]` for her and `t = [3.5, 6.0]` for him. In between, the object moves from hand to hand on its own. If the windows touch, it jumps.
- Picking something up: give the object a `path` key where it lies, half a second before its `carry` window starts. Putting it down: the same, half a second after the window ends. Without that key it hangs in the air.
- A turn starts at a `face` key and slows down at the end. At the normal speed of 220 degrees a second a half turn takes 1.2 seconds and looks right, but a quarter turn looks like a jerk. For a calm quarter turn put `turn_rate = 100` on the person.
- A `face` holds until the next `path` key. After that the person faces the way they walk. To keep them looking the same way, repeat `face` on each of their `path` keys.
- Look at every sheet and at `plan.png` yourself before the user sees anything, and at `strip` once the video is there. It shows what happens between the stills of the sheets.
- An explanation built from stills has no blockout. A plain grey clip of the same length holds its place in the grey film.

```bash
<blender> -b --factory-startup --python <skill>/scripts/blockout.py -- check shots/scene1.toml
<blender> -b --factory-startup --python <skill>/scripts/blockout.py -- build shots/scene1.toml
<blender> -b --factory-startup --python <skill>/scripts/blockout.py -- video shots/scene1.toml
python3 <skill>/scripts/film.py strip output/scene1/reference.mp4
<blender> -b --factory-startup --python <skill>/scripts/blockout.py -- plate shots/scene1.toml 2.5
```

`<blender>` is the program itself: `blender` on Linux, `/Applications/Blender.app/Contents/MacOS/Blender` on a Mac, `blender.exe` in its Program Files folder on Windows. `check` takes a second and lists the named spots of the set, for placing people. `build` makes the sheets, the plan and `prompt.txt`. `video` makes `reference.mp4` and stills from it. `plate` makes a grey picture of the empty set at that second, for a place without a photo.

## 3. Pictures

Read `references/reference-pictures.md` before the first one. It has the order, what each picture is made from, the command, and a prompt for each kind.

- A person: the face, then one sheet with four views of that person, then every outfit as an edit of the sheet with the face picture attached.
- A place: an edit of a real photo when there is one, with nobody in it.
- The pictures that go into one clip agree with each other: the same clothes, the same room, the same state of things.

## 4. Prompt

The top half comes word for word from `output/sceneN/prompt.txt`: the blockout line, the colour key, the rules and the timing. `examples/bakery_prompt.txt` is a finished one.

- Once the pictures exist, give each person, each object and the place a `ref` key with the path of its picture in the shot file, and run `build` again. The colour key then names the @Image numbers, `references.txt` lists the order in which to attach them, and the video stays as it is. What has no picture is described in words, in `role`.
- A plain capsule has no front. Say in every cut which way each person faces: left, right, toward us or away.
- Write acting as what the eyes, hands and breath do, at the size a real person would do it. For a quiet moment say what she does not do as well ("she does not speak and does not smile in this clip").
- When two capsules are one person (a mirror, an over-the-shoulder), say so in the colour key.
- When an object's block colour is not its real colour, say so: "The top is coral, never green."

## 5. Draft

One scene is one clip with all its shots in it. Attach `reference.mp4` as the video and the pictures in their order, in the cheapest model that takes both. Ask for the price, and after the yes run the same line with `create` in place of `cost` and `--wait` at the end. It prints a link; save the clip from it into `drafts/`.

```bash
higgsfield generate cost seedance_2_0_mini --prompt "$(cat prompts/scene1_v1.txt)" \
  --video output/scene1/reference.mp4 --image refs/characters/anna_red_coat.png --image refs/places/kitchen.png \
  --aspect_ratio 9:16 --duration 9 --resolution 720p
curl -fL --create-dirs -o drafts/scene1_v1.mp4 "<the link>"
python3 <skill>/scripts/film.py compare output/scene1/reference.mp4 drafts/scene1_v1.mp4
```

A prompt that begins with `@` is read as a file name, so begin it with the line `Blockout reference`. `compare` puts the draft beside the blockout. Look at every shot on its sheet: the right person, both hands, clothes, place, left and right, the moment of the cut. Tell the user what is wrong before they find it.

**One shot is wrong.** Find the cause in the shot file, the pictures or the words, fix it there, and make the whole scene again as one clip. A shot made alone comes back with another room, another light and a slightly different face, and the scene no longer connects. If only a short moment is bad, take it out for free: `film.py cut drafts/scene1_v1.mp4 5.2 6.1 -o drafts/scene1_v1_cut.mp4`.

**The scene is longer than one clip can be** (15 seconds in Seedance 2.0 Mini, 30 in 2.5). Start the second clip on the exact last frame of the first, as its start picture. That mode takes no blockout and no other pictures, so split where one picture says enough.

**A better model** is a question for when every draft is right. Give the price for the whole film first. The better model makes every scene new from the same blockout, pictures and prompt, so small things will differ from the draft.

## When the picture must be exactly right

A body, a product, a machine or a map is not something the video model may invent. Pictures of two states (closed and open, before and after) given as loose references come back mixed. Build this part from stills:

1. Make every state as its own picture, each one an edit of the one before, so they line up. Have the expert or the client check them.
2. Make the movement yourself from those stills. A line of light that uncovers the second picture is one command, a slow push in or one part coming forward is a short ffmpeg or Python script. It is free and you can change it as often as needed.
3. One idea per shot. Start slowly, end slowly, then hold still for two seconds.
4. Where a real turn or flow is needed, make one short clip with an exact start picture and an exact end picture.

```bash
python3 <skill>/scripts/film.py reveal refs/closed.png refs/open.png -o drafts/scene5_a.mp4 --seconds 9 --hold 2
```

Begin on the last picture of the scene before, so the film goes into the explanation without a jump. This part is silent: ask the user what should be heard there.

## 6. Film

```bash
python3 <skill>/scripts/film.py join drafts/scene1_v1.mp4 drafts/scene2_v1.mp4 -o film_v1.mp4
```

It brings all clips to one size and prints when each scene starts. You cannot hear the film: say so, and ask the user to listen.

## When something is wrong

| You see | Usual cause | What to change |
|---|---|---|
| She moves like a robot | the stand-in moves its body, or too many shots | rigid capsules, up to four shots in nine seconds, movement in words |
| The place looks like grey 3D | the picture of the place is missing or weak | attach the place, keep the rule "Discard the grey look completely" |
| Shots of one scene do not match | the scene was made in several clips | one scene, one clip |
| Things blink or change halfway | pictures in one clip disagree | one state per clip, or build it from stills |
| Two women at the mirror | two capsules, nobody said they are one person | say it in the colour key |
| A face far too shocked | big words in the prompt | small, exact acting, and what she does not do |
| The explanation feels rushed | several ideas in one shot | one idea per shot, with its own seconds |

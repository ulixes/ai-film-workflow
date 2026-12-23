# AI film workflow

Three Claude Code skills that take a story to a short film in six steps: shot list, grey blockout in Blender, reference pictures, prompt, draft, film. Claude does the technical work and you decide. Claude asks you before anything that costs credits.

## Install

Copy this and paste it into Claude Code:

```text
Install these skills for me: https://github.com/ulixes/ai-film-workflow

1. Run: claude plugin marketplace add ulixes/ai-film-workflow
2. Run: claude plugin install ai-film@ai-film-workflow
3. Check that I have Blender 5.1 or newer, Python 3 and ffmpeg. If one is missing, tell me how to install it.
4. Check that the Higgsfield command line tool is installed and signed in. If not, show me the instructions from https://github.com/higgsfield-ai/cli. I sign in myself.
5. Tell me when to restart Claude Code.
```

<details>
<summary>Prefer the terminal?</summary>

```bash
claude plugin marketplace add ulixes/ai-film-workflow
claude plugin install ai-film@ai-film-workflow
```

Then start a new Claude Code session.

</details>

## Start a film

```text
Use the making-ai-films skill. I want to make a short vertical film.

The story: [who, where, what happens, how it ends]
Length: about [30] seconds
My photos: [folder with photos of the place, if you have them]

Start with the shot list. Ask me before anything that costs credits.
```

## The six steps

| Step | Say to Claude | Cost in Higgsfield |
|---|---|---|
| 1. Shot list | Here is the story of my film: [your story]. Make the shot list. | free |
| 2. Blockout | Build the blockout for scene 1 and render the reference video. | free |
| 3. Pictures | Make the reference pictures for scene 1. Tell me the price first. | 1.5 credits a picture |
| 4. Prompt | Write the prompt for scene 1 with the shotlist skill. | free |
| 5. Draft | Make a draft of scene 1 with Seedance 2.0 Mini. Tell me the price first. | 1 credit a second |
| 6. Film | Join all the scenes into one film. | free |

Do steps 1 and 2 for the whole film first, and watch it in grey from start to end before you pay for anything. The prices are from 23 December 2026.

## Rules that save credits

- One scene is one clip. A shot that is made again on its own comes back with another room and another light.
- The stand-in for a person is a plain capsule. The video model copies every movement of a figure with arms and legs, and the person moves like a robot.
- Nine seconds hold up to four shots, with one camera movement in each.
- Every outfit is an edit of one picture sheet, so the person stays the same person.
- When a picture must be exactly right, such as a body, a product or a map, it is built from still pictures and moved on the computer.

## Requirements

- Claude Code
- Blender 5.1 or newer. It stays closed, Claude runs it in the background.
- Python 3 and ffmpeg
- A Higgsfield account with credits and the [Higgsfield command line tool](https://github.com/higgsfield-ai/cli), for the pictures and the clips

## Files

- `skills/making-ai-films`: the process, a guide for the pictures, an example scene, and two scripts. `blockout.py` builds the blockout, `film.py` compares, cuts and joins the clips.
- `skills/thomas-blender-blockout`: the blockout skill
- `skills/shotlist-director-thomas`: the shot list and prompt skill

## Thanks

The blockout skill and the shot list skill are by Thomas Lundström, shared under the MIT licence. They are unchanged copies from [loama/skills](https://github.com/loama/skills), with the licence in each folder. Thomas explains this way of working in [his video](https://www.youtube.com/watch?v=jc0Qh09Qrlo) and in [his community](https://www.skool.com/thomas-skool-community-6132/about).

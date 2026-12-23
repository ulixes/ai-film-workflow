# Reference pictures

Every picture is made for one job: a face, a body in one outfit, a place, an object. The video model takes what it needs from each, so a picture that does two jobs confuses it.

Replace what stands in [brackets]. Keep the rest: these sentences are there because a picture went wrong without them.

## The order

| Picture | Made from | Shape |
|---|---|---|
| 1. Face | words only | 3:4 |
| 2. Character sheet, four views | the face | 16:9 |
| 3. Each outfit | the sheet and the face | 16:9 |
| 4. A mark, an injury, a detail | the outfit sheet and the face | 16:9 |
| 5. Place | a real photo, or the grey `plate` of the blockout | the film's shape |
| 6. The same place from another side | the place | the film's shape |
| 7. Objects and clothes on their own | words, or the outfit sheets | 16:9 |
| 8. Someone whose face stays hidden | words only | 16:9 |

Ask three times, each time with the price: first for three or four faces of each person, so the user can choose, then for the sheets of the chosen faces, then for all other pictures of the scene together. Everything is an edit of the face and the sheet, so the person stays the same person, and a mistake in them comes back in every picture.

Look at every picture at full size before you show it: fingers, both arms and legs, logos, writing, the same face.

A real person may only be used with their permission. Photos with strangers in them are for the room, not for the people: remove the people first.

## The command

```bash
higgsfield generate cost seedream_5_5 --prompt "$(cat prompts/pictures/anna_sheet.txt)" \
  --image refs/characters/anna_face.png --aspect_ratio 16:9 --resolution 2k
```

Without `--image` it makes a picture from words only. The price is the same with and without, so leave `--image` out to ask the price of a picture whose reference does not exist yet. Several `--image` flags are read in their order: the first image, the second image. After the yes run it with `create` in place of `cost` and `--wait` at the end, and save the picture from the link it prints with `curl -fL --create-dirs -o refs/characters/anna_sheet.png "<the link>"`.

## 1. Face

> Photorealistic casting portrait of an entirely fictional [man from Lisbon, 50 years old, a baker]. Head and shoulders, facing the camera straight on, eyes to the lens, calm face with a hint of a smile. Real skin texture with visible pores and tiny imperfections, no beauty filter, no plastic smoothness. He wears a plain white crew-neck T-shirt. Plain warm light beige background, soft morning window light from the left, 85mm lens, sharp focus on the eyes, natural colours. One person only, no text, no logos, no jewellery. His distinct look: [hair, beard, face shape, brows, eyes, nose, mouth, skin].

## 2. Character sheet

Attach the face.

> Character reference sheet: one wide photorealistic studio image showing the exact same man from the reference photo four times, side by side, evenly spaced, not overlapping. Keep his identity exactly as in the reference: [the distinct look again, word for word].
> From left to right: (1) full body, front view; (2) full body, exact side profile; (3) full body, back view; (4) a large close-up of his face and shoulders, front view, clearly bigger than the other three.
> The three full-body figures are the same height, stand on the same floor line and are fully visible from the top of the head to the shoes, nothing cropped. Relaxed upright posture, arms hanging naturally slightly away from the body, open natural hands, calm neutral expression.
> Same outfit in every view: [clothes and shoes, plain, with colours]. No logos, no stripes.
> Plain seamless light warm grey studio background, soft even light from the front left, soft contact shadows on the floor, natural colours. No text, no labels, no numbers, no lines, no frames, no props.

## 3. Outfit

Attach the sheet first and the face second. Change one thing at a time, and name everything that stays.

> Edit this character reference sheet. Keep everything identical to the first image: the same man with the same face, the same body size and shape, the same four views in the same positions and sizes, the same poses and hands, the same background and light. The second image shows his face; keep his identity exactly. Make only one change, consistently in all four views: [the new clothes, with cut, colour and fabric]. All fabric is completely plain: no logos, no small marks, no stripes, no text. Photorealistic, real skin texture, natural colours. No labels, no numbers, no frames, no props.

## 4. A mark or a detail

Same as an outfit, with a second change that makes the detail large enough to see. A detail that is tiny on the sheet will be missing in the film.

> Change 1: [the mark, where it is on the left side and on the right side, its size compared with a coin, its colour, its edges]. Change 2: replace the large face close-up on the right with a large close-up of [the hands and forearms], so that the mark is clearly visible.

If a photo shows only how the mark looks, say so: "The third image shows only how it looks; do not copy its body, clothes or room."

## 5. Place

Attach the photo.

> Edit this photograph of [a small bakery]. Keep the same room, the same camera position and perspective, and the same layout: [walk through the picture and name what stands where].
> Changes: 1. Remove every person completely, also from mirrors and windows. The room is empty. 2. Remove every sign and all writing. 3. [Anything that has to be cleaner, newer or missing.]
> Light: [time of day, where the sun comes from, how it falls]. A real place in daily use, photorealistic photograph, natural colours, sharp details. No people, no text, no logos.

**Without a photo**, attach the grey picture that `blockout.py … plate` makes:

> Turn this grey blockout into a photorealistic photograph. Keep the layout exactly: the same camera angle and lens, every wall, door, window and large object where the blockout has it. [The place, its materials and colours, the time of day, where the light comes from.] No people, no readable signs or lettering, no logos.

## 6. The other side of the same place

Needed when the camera looks across a street or back into a room. Attach picture 5.

> Photograph of the same street as in the reference image, at the same moment, taken from a different camera position. The photographer now stands [where] and looks [where]. From near to far: [what the camera sees now]. Keep the same stone, the same colours and the same kinds of plants, so that both pictures clearly show one place.

In one clip use only one picture of each place, the one that matches the camera.

## 7. Objects

> Photorealistic product reference sheet of one [wind-up alarm clock], shown in two views side by side with wide empty space between them. Left view: straight from the front. Right view: the same clock turned about 40 degrees, seen slightly from above. [Size in centimetres, shape, material, colours, small signs of use.] Plain light warm grey background, soft even daylight. No people, no hands, no text, no numbers, no brand name.

## 8. A face that stays hidden

For a doctor, a teacher or a customer whose face must not appear. A picture that contains no face cannot give the film one.

> Photorealistic character reference sheet of one [doctor], shown without his face. Three views side by side: full body straight from behind; from the waist up from behind, over the shoulder, his head turned away; a large close-up of his two hands and forearms only. [Clothes, identical in all three views.] The face is never visible in any view. No name badge, no text, no logos.

If the film still shows his face, crop the picture to the arm and hand and attach only that.

## Stills for an explanation

Make the first state from words. Make every following state as an edit of the one before, with the sentence "Keep the composition, the figures, their poses, their size, the background and the light exactly as they are. Change only these things:". Then the stills line up and can be moved without a jump.

Say what both sides have in common before you say what is different. When two things are compared, say for each side how it looks, and say that left and right limbs are the same: "both legs equally, both arms equally".

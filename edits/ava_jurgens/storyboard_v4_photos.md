# Ava Jurgens: photo storyboard (v4, not built yet)

**Goal:** add real photos where the script talks about something concrete, so the graphics feel less abstract.

**Source:** free stock photos from **Unsplash**. The Unsplash licence allows free commercial use with no attribution required.
They'll be saved in `remotion/public/photos/` with a credits list.

**Rules:**
- Nothing over the face.
- Photos only go inside the full-screen graphic scenes, or beside the face on talk shots.
- Every photo is recoloured slightly toward the green palette so it matches the edit.

## Photo look (one style for all)
- **Frame:** rounded corners (24 px), a thin mint→lime gradient border and a soft drop shadow.
- **Grade:** an olive soft-light tint at 25 % plus a lift in the blacks, so photos sit in the black-and-green world.
- **Entry: "glow reveal".** The photo appears as a white glowing tile and "develops" into the image over 8 frames, scale 0.6 → 1.06 → 1.
  This recipe comes from the user's motion-graphics references.
- **Idle:** a slow 2 % push-in (Ken Burns) and a ±3 px float.

## Photo slots

| # | Time (s) | Scene | Spoken words | Photo to download | Placement / animation |
|---|---|---|---|---|---|
| **P1** | 6.26 | Talented card (F3) | "talented" | Close-up of an editor's screen with a video timeline (hands on keyboard) | Replaces the ✦ icon in the light top half of the **Talented** glow-ring card. It reveals when the card pops. |
| **P2** | 6.98 | Hardworking card (F3) | "hardworking" | Person working late at a desk, lit by the laptop glow | Replaces the ⚡ icon in the **Hardworking** card |
| **P3** | 7.86 | Committed card (F3) | "committed" | Planner or calendar with ticked tasks, a hand writing | Replaces the ◎ icon in the **Committed** card |
| **P4** | 9.24 | Content Flow, node 1 | "edit" | Phone on a tripod filming vertical video (raw footage) | The **Raw clip** node becomes a small photo tile (rounded square, 120 px) that pops in on the line |
| **P5** | 10.12 | Content Flow, node 2 | "short-form" | Editing software timeline on a monitor | The **Edit** node becomes a photo tile |
| **P6** | 10.44 | Content Flow, node 3 | "content" | Hand holding a phone scrolling a short-video feed | The **Publish** node becomes a photo tile, with the comet landing on it |
| **P7** | 16.94 | Position info (F6) | "remote job" | Laptop on a cosy home desk with a coffee and window light ("work from anywhere") | A photo card (560×340) under the "Remote job" pill, tilted −3°, glow reveal on "remote" |
| **P8–P10** | 20.58–21.4 | Content orbit (F8) | "a lot of content" | 3 photos of short-form creation: a ring light setup, a creator filming with a phone, a phone on a gimbal | Mixed into the orbit with the PBL posts (8 tiles: 5 PBL + 3 photos), collapsing as before |

**Total:** 10 photos.

**Unchanged:**
- The PBL page.
- The gauge.
- The list cards (F10, F11b, F12).
- The Consistency key.
- The CTA.
- The black spotlight background, captions, top words, music and SFX timing.

## Not recommended: photos of Hormozi, Ali Abdaal and Codie Sanchez (F10)
They are real people. Using their photos in a hiring ad needs their permission, because it could look like they endorse Personal Brand
Launch, and their photos are usually copyrighted. The list card keeps their **names as text**. If you have licensed images of them, or
want stills from your own previous edits in their style, send those and they can go into the card.

## Sound
Each photo reveal uses the existing comet / glow-reveal SFX at a low level. No new risers.

## Build steps after approval
1. Find and download the 10 Unsplash photos, and send you a contact sheet to approve before they go in.
2. Grade and frame them, then add them to the Remotion scenes above.
3. Run preview stills, then a full render, then re-add the Timeless hook music.

## Picture storyboard (photos placed, stills from Remotion): `picture_storyboard.jpg`
The photos come from **Pexels**, not Unsplash: unsplash.com is behind a bot check this session can't pass. Credits are in `remotion/public/photos/CREDITS.md`.
- **P1–P3:** photos replace the icon panel at the top of each glow-ring card. Each develops from white as its card pops on the spoken word.
- **P4–P6:** the Content Flow nodes are 124 px photo tiles with gradient frames, popping on "edit", "short-form" and "content".
- **P7:** a 580×340 photo card, tilted −3°, under the "Remote job" pill, with a glow reveal at 17.0 s.
- **P8–P10:** three creator photos mixed into the orbit with five PBL images, collapsing as before.

The code is in `remotion/src/Explainers.tsx` (`Photo`, `PhotoCard`). **Not rendered yet**; waiting for approval.
- **Update (user: "P8–P10 also"):** the three creator photos in the orbit now get the same photo treatment as P1–P7: a mint→lime gradient
  frame, the green grade, and the white-glow "develop" reveal. They are staggered on "a lot of content" (20.67 s, 20.83 s, 21.0 s) and slightly
  larger (172×218) than the PBL tiles. The PBL posts keep their white sticker border.
- **Update (user: "No same picture"):** the orbit showed the PBL "jumping" post twice. The duplicate is replaced by a new Pexels photo,
  **P11** (a creator in a neon studio with a ring light), with the same framed glow reveal. All 8 orbit tiles are now different:
  4 creator photos (P8–P11) and 4 PBL images. The reveals are staggered at 20.67, 20.80, 20.93 and 21.03 s.

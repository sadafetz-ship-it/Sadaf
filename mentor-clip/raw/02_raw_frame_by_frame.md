# Raw cut: frame-by-frame breakdown

**1450 frames · 48.33 s · 30 fps · 1080×1920.** No captions, effects or grading: this is the edit to design on top of.

The second question ("What is the biggest takeaway you got from that?") is removed. The answer now follows straight on: "…because I really needed it. There are good people out there…".

## How the tracking works

- **Detector:** YuNet face detector (OpenCV) on every source frame used, about 1,530 detections. It returns the nose-tip landmark.
- **Who is tracked:** the person speaking. On the wide camera that is the left face for the host or the right face for the guest. The one exception is shot 16: the source only has the host camera while the guest says "There are good", so the host is shown listening.
- **Smoothing:** each shot has a 7-frame median filter (removes one-off detection errors), then a zero-lag Gaussian (σ = 10 frames, or 5 on very short shots). It resets at every cut, so the virtual camera glides and never jumps.
- **Placement:** the nose is centered horizontally (50%), and the crop is placed so the nose sits at 26–36% of the frame height. The whole face stays in the upper half.
- **Bounds:** the crop is clamped to the real picture area (x 194–1726, y 0–864 of the rotated source), so it can never show the black bars or run off the frame. On this clip the clamp never had to engage: the nose is at exactly 50% on every frame.

## Shot list

| Shot | Frames | Time | Len | Camera | Framing | Speaker | Nose (x, y) of frame | Script |
|---|---|---|---|---|---|---|---|---|
| 1 | 0–92 | 0:00.00–0:03.10 | 3.10s | Cam B · host close-up | Host CU | Host | 50%, 29–30% | Did you have a mentor along the way that started |
| 2 | 93–129 | 0:03.10–0:04.33 | 1.23s | Cam C · wide two-shot | Wide → host | Host | 50%, 30–31% | guiding you through the process? |
| 3 | 130–248 | 0:04.33–0:08.30 | 3.97s | Cam C · wide two-shot | Wide → guest | Guest | 50%, 31–34% | Yes, I definitely had a mentor. I had a few, but the one |
| 4 | 249–325 | 0:08.30–0:10.87 | 2.57s | Cam A · guest close-up | Guest CU medium | Guest | 50%, 29–31% | that sticks out the most is Dr. Harrison. |
| 5 | 326–396 | 0:10.87–0:13.23 | 2.37s | Cam A · guest close-up | Guest CU tight | Guest | 50%, 36–36% | He blessed me in tremendous ways. |
| 6 | 397–492 | 0:13.23–0:16.43 | 3.20s | Cam A · guest close-up | Guest CU medium | Guest | 50%, 31–33% | It kind of seemed like a Disney movie at one point. I can do |
| 7 | 493–524 | 0:16.43–0:17.50 | 1.07s | Cam C · wide two-shot | Wide → guest | Guest | 50%, 32–33% | nothing but cry because |
| 8 | 525–628 | 0:17.50–0:20.97 | 3.47s | Cam C · wide two-shot | Wide → guest tight | Guest | 50%, 36–36% | I've never seen nothing. Nothing ever happened to me like that before. The stuff that |
| 9 | 629–735 | 0:20.97–0:24.53 | 3.57s | Cam A · guest close-up | Guest CU medium | Guest | 50%, 28–32% | man has done for me, like you would think it would only come from family. |
| 10 | 736–792 | 0:24.53–0:26.43 | 1.90s | Cam A · guest close-up | Guest CU tight | Guest | 50%, 35–36% | This man barely even knew me and |
| 11 | 793–890 | 0:26.43–0:29.70 | 3.27s | Cam A · guest close-up | Guest CU medium | Guest | 50%, 28–30% | blessed me with not only just scholarships, |
| 12 | 891–1009 | 0:29.70–0:33.67 | 3.97s | Cam A · guest close-up | Guest CU tight | Guest | 50%, 36–36% | things I needed, place to stay. His wife was awesome. |
| 13 | 1010–1091 | 0:33.67–0:36.40 | 2.73s | Cam A · guest close-up | Guest CU medium | Guest | 50%, 28–29% | They treated me like I was a second child, |
| 14 | 1092–1159 | 0:36.40–0:38.67 | 2.27s | Cam A · guest close-up | Guest CU tight | Guest | 50%, 36–36% | and I feel like that was awesome because I |
| 15 | 1160–1192 | 0:38.67–0:39.77 | 1.10s | Cam A · guest close-up | Guest CU medium | Guest | 50%, 30–35% | really needed it. |
| 16 | 1193–1209 | 0:39.77–0:40.33 | 0.57s | Cam B · host close-up | Host CU (listening) | Guest (host shown listening) | 50%, 26–27% | There are good |
| 17 | 1210–1241 | 0:40.33–0:41.40 | 1.07s | Cam A · guest close-up | Guest CU medium | Guest | 50%, 33–34% | people out there that |
| 18 | 1242–1295 | 0:41.40–0:43.20 | 1.80s | Cam A · guest close-up | Guest CU tight | Guest | 50%, 36–36% | actually care about your well -being and |
| 19 | 1296–1363 | 0:43.20–0:45.47 | 2.27s | Cam A · guest close-up | Guest CU medium | Guest | 50%, 34–35% | you have to know, you have to realize when you're being helped and |
| 20 | 1364–1449 | 0:45.47–0:48.33 | 2.87s | Cam A · guest close-up | Guest CU tight | Guest | 50%, 36–36% | have to take that and pay it forward. |

## Rhythm

- 20 shots. Median 2.57 s, shortest 0.57 s, longest 3.97 s.
- Cameras: guest close-up 14 shots, wide 4, host close-up 2.
- Every jump cut (a removed pause) sits on a change of camera or zoom, so none of them reads as a jump.

Every frame (time, shot, word being spoken, nose position, crop box) is in `frame_by_frame.csv`.

# Frame-by-frame breakdown: nose-centred vertical cut

1214 frames at 30 fps = 40.47 s. Every frame is in `frame_breakdown.csv` (camera, who is speaking, script line, tracking source, nose position in the output, crop window).

Framing target: nose horizontally centred (50 %), nose 36 % down the frame (upper half). Close shots use the full source height (no zoom); the wide two-shot gets a 1.2x push-in.

| # | Clip time | Camera angle (on screen) | Speaking | Lines | Jump cuts inside | Nose x (median / worst) | Nose y range |
|---|---|---|---|---|---|---|---|
| 1 | 0.00–0.57 s | guest medium (reaction) | Host | l1 | 0 | 49.9 % / 49.9 % | 34–36 % |
| 2 | 0.57–5.87 s | host close-up | Host | l1, l2 | 0 | 50.1 % / 47.7 % | 34–38 % |
| 3 | 5.87–22.53 s | guest medium | Host → Guest (from 6.96 s) | l2, l3, l4, l5, l6 | 8 | 49.4 % / 44.3 % | 31–39 % |
| 4 | 22.53–32.63 s | wide two-shot (guest speaking) | Guest | l7, l8, l9 | 2 | 49.4 % / 46.9 % | 35–39 % |
| 5 | 32.63–33.67 s | host close-up (reaction) | Guest | l9, l10 | 1 | 50.2 % / 50.8 % | 35–37 % |
| 6 | 33.67–37.53 s | guest medium | Guest | l10, l11 | 1 | 50.6 % / 61.5 % | 33–40 % |
| 7 | 37.53–39.03 s | host close-up (reaction) | Guest | l11 | 0 | 50.3 % / 49.5 % | 33–35 % |
| 8 | 39.03–40.47 s | guest medium | Guest | l11, l12 | 0 | 49.5 % / 48.9 % | 35–37 % |

**Whole clip:** nose within 4.5 % of centre on 95 % of frames (median 1.2 %, worst 11.5 %); nose height 31–40 % (always upper half). Crop never leaves the source frame.
**Tracking source per frame:** MediaPipe nose tip 1024, face-box fallback 58, interpolated 132 (profile turns in the wide shot).
**Smoothing:** per camera shot *and* per edit piece (no pan ever crosses a cut). Shots under 2 s are locked off on the middle of the speaker's movement; longer shots use the smoothest Gaussian pan (1.2 s → 0.4 s) that keeps the nose within 8 % of centre. Max pan speed 80 px/s on the 1080 output.

On reaction shots the person on screen is tracked (they are the face in frame); the speaker is still heard.

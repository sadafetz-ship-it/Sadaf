# Remotion build of the sound-design reel

`src/YellowLight.tsx` is the animated yellow light on S01 (0.00–0.26 s) and S08 (10.72–11.84 s):
- colour wash floods in with a bright flash, then pulses gently;
- the glow light switches on like a lamp (flicker), breathes and drifts across the frame;
- a soft diagonal light sweep crosses the shot;
- on S08 the light fades out over the last 7 frames before the cut to S09.

`src/Main.tsx` plays the rest of the edit from `public/base.mp4`, and for S01/S08 stacks
footage + speaker → `YellowLight` → glow blocks, cursor and caption.

## Assets (not committed, `public/` is git-ignored)
```
NOWASH=1 node ../tools/render_layers.js $W 1,8           # S01/S08 layers without the light
python3 ../tools/remotion_assets.py $W public            # public/S1, public/S8 plates
ffmpeg -framerate 30 -i $W/build/out/%04d.jpg -c:v libx264 -crf 14 -pix_fmt yuv420p public/base.mp4
cp $W/build/mix7.wav public/audio.wav
```
## Render
```
npm install
npx remotion studio src/index.ts                        # preview
npx remotion render src/index.ts Main out/sound_design.mp4 --crf=16 \
  --browser-executable=/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell
```

# Audio clean-up (adhd_raw_cut_nose_centred_40s_clean_audio.mp4)

| | Before | After |
|---|---|---|
| Loudness | -27.8 LUFS | **-12.9 LUFS** (social target -14 ±1) |
| True peak | -8.1 dBFS | -1.5 dBFS (no clipping) |
| Voice above background floor, 100–500 Hz | 46 dB | 49 dB |
| Voice above background floor, 500–2000 Hz | 50 dB | 57 dB |
| Voice above background floor, 2–6 kHz (hiss) | 48 dB | 59 dB |
| Voice above background floor, 6–12 kHz | 46 dB | 58 dB |
| Rumble below 75 Hz | -34 dB share | -40 dB share |

Source diagnosis: dual-mono (L/R correlation 0.9999), no 50/60 Hz hum, light rumble, YouTube-AAC top end (nothing above 16 kHz), faint hiss floor.

Chain (ffmpeg, in order):
1. fold to mono: `pan=mono|c0=0.5*c0+0.5*c1`
2. rumble cut: `highpass=f=75:poles=2`
3. noise reduction: `afftdn=nr=16:nf=-62:tn=1` (adaptive noise tracking)
4. gentle downward expander, max 14 dB, so gaps between words sit lower: `agate=threshold=0.0035:ratio=2:range=0.2`
5. de-mud: `equalizer=f=280:g=-2.5`, presence: `equalizer=f=3500:g=+1.5`
6. de-esser: `deesser=i=0.7:m=0.6:f=0.45`
7. light compression: `acompressor=threshold=-24dB:ratio=2.2:attack=12:release=200`
8. gain to -14 LUFS (+19.1 dB), then a true-peak limiter at -1.5 dB, back to stereo (dual mono), AAC 320 kb/s.

Video stream copied untouched from the nose-centred cut.

## Voice v2 (render/voice_v2.wav, used in the final mix)

Why: the source recording has a slap-back echo. Every word repeats about 54 ms later, with a fainter repeat at about 108 ms,
probably a reflection in the recording room. The v1 chain raised the voice +19 dB and compressed it, which made that echo more audible.
UVR de-echo/de-reverb models (VR De-Echo, Mel-Band RoFormer dereverb) left it untouched.

Fix (`render/clean_voice.py`, `render/deecho.py`):
1. Echo cancel: estimate the echo kernel from the whitened (LPC-residual) autocorrelation between 40 and 125 ms.
   Keep only taps 10σ above the floor, then divide it out at 55 % strength.
   The echo peak drops about 18 dB (100× → 13× the noise floor). The pause depth stays at 18.5 dB, so nothing is smeared into the gaps.
2. A gentle chain that keeps the speaker's own tone: highpass 70 Hz, afftdn nr=10, soft de-esser, compressor 1.8:1.
   Then loudnorm, +5 dB and a -1.5 dB limiter → -15.3 LUFS. No tone EQ and no gate.

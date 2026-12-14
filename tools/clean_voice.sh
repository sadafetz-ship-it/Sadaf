#!/usr/bin/env bash
# clean_voice.sh — remove echo/reverb + noise from a voice recording (audio or video) using the
# open-source UVR AI models (audio-separator), then EQ and level it to -14 LUFS.
#
#   tools/clean_voice.sh INPUT [OUTPUT] [MODEL]
#
#   INPUT   .mp4/.mov/.wav/.mp3 ...   (for video, the cleaned audio is put back into the video, video untouched)
#   OUTPUT  default: INPUT name + _clean
#   MODEL   strong   = MelBand Roformer De-Reverb by anvuew           (most echo removed, can blur some words)
#           gentle   = MelBand Roformer De-Reverb Less Aggressive (default: words stay intact)
#           bs       = BS-Roformer De-Reverb
#           echo     = UVR-De-Echo-Aggressive (fast, for slapback echo)
#           deecho   = UVR-DeEcho-DeReverb    (fast, echo + reverb)
#           max      = strong, then echo      (two passes; NOT recommended for speech, damages words)
#
# One-time install (already done in this session):
#   pip install "audio-separator[cpu]" audioread
# Models download automatically into $MODELS on first use.
set -euo pipefail
IN="$1"; MODEL="${3:-gentle}"
MODELS="${MODELS:-$HOME/.cache/audio-separator-models}"
base="${IN%.*}"; ext="${IN##*.}"
OUT="${2:-${base}_clean.${ext}}"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
mkdir -p "$MODELS"

declare -A M=(
  [strong]=dereverb_mel_band_roformer_anvuew_sdr_19.1729.ckpt
  [gentle]=dereverb_mel_band_roformer_less_aggressive_anvuew_sdr_18.8050.ckpt
  [bs]=deverb_bs_roformer_8_384dim_10depth.ckpt
  [echo]=UVR-De-Echo-Aggressive.pth
  [deecho]=UVR-DeEcho-DeReverb.pth
)
passes=("${M[$MODEL]:-}")
[[ "$MODEL" == "max" ]] && passes=("${M[strong]}" "${M[echo]}")
[[ -z "${passes[0]}" ]] && { echo "unknown model: $MODEL"; exit 1; }

# 1) extract audio, bring a quiet recording up to a sensible level for the models
ffmpeg -v error -y -i "$IN" -vn -ac 2 -ar 44100 -af "loudnorm=I=-20:TP=-2:linear=true" "$work/a0.wav"
cur="$work/a0.wav"
# 2) AI de-reverb / de-echo pass(es): keep the dry-voice stem
for i in "${!passes[@]}"; do
  m="${passes[$i]}"
  audio-separator "$cur" -m "$m" --model_file_dir "$MODELS" --output_dir "$work/p$i" --output_format WAV \
      --log_level warning >/dev/null
  cur="$(ls "$work/p$i"/* | grep -viE '_\((reverb|echo)\)_' | head -1)"
  [[ -f "$cur" ]] || { echo "pass $m produced no dry stem"; ls "$work/p$i"; exit 1; }
done
# 3) voice polish: rumble/hiss filter, warmth, de-harsh, de-ess, light compression, -14 LUFS
ffmpeg -v error -y -i "$cur" -af "highpass=f=75:p=2,lowpass=f=12000:p=2,\
equalizer=f=170:t=q:w=0.9:g=3,equalizer=f=330:t=q:w=1:g=3,equalizer=f=3000:t=q:w=1.1:g=-3,\
deesser=i=0.4,acompressor=threshold=-20dB:ratio=2:attack=10:release=150:makeup=1,\
loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 "$work/final.wav"
# 4) write output (video: copy picture, replace audio)
if ffprobe -v error -select_streams v -show_entries stream=codec_type -of csv=p=0 "$IN" | grep -q video; then
  ffmpeg -v error -y -i "$IN" -i "$work/final.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
else
  cp "$work/final.wav" "${OUT%.*}.wav"; OUT="${OUT%.*}.wav"
fi
echo "done: $OUT  (model: $MODEL)"

set -e
C=/home/user/Sadaf/clip
python3 rdanim.py 1 3 10 16 18
python3 inserts.py
python3 kinetic.py
MAPSTYLE=C python3 usmap.py
python3 v3.py full v3_base.mp4
E="-c:v libx264 -b:v 16M -maxrate 20M -bufsize 32M -tune grain -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -map 0:v:0 -map 1:a:0 -shortest -movflags +faststart"
ffmpeg -y -v error -i v3_base.mp4 -i mix_paper.wav $E $C/clip_40s_v3.mp4
ffmpeg -y -v error -i v3_base.mp4 -i mix_paper.wav -vf "ass=captions_v3.ass:fontsdir=/tmp/claude-0/s/379116401015/scratchpad/fonts/sat" $E $C/clip_40s_v3_captions.mp4
echo ALL_OK

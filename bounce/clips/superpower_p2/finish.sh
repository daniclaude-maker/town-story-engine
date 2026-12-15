#!/bin/bash
# Finishing touch for this video: enlarge to 1080x1920 and add the black "PART 3?" ending card.
#   bash bounce/clips/superpower_p2/finish.sh      (after: python make_video.py final superpower_p2)
set -e
cd "$(dirname "$0")"
ROOT=../../..
FONT=$ROOT/assets/fonts/Montserrat-900.ttf
HIT=$ROOT/assets/sfx/metal_heavy_0.wav
[ -f "$HIT" ] || HIT=$(ls $ROOT/assets/sfx/punch_*.wav | head -1)
[ -f out_raw.mp4 ] || mv out.mp4 out_raw.mp4
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 out_raw.mp4)
SR=$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of csv=p=0 out_raw.mp4)
CARD=2.4
ffmpeg -v error -y -i out_raw.mp4 \
  -f lavfi -i "color=c=black:s=1080x1920:r=${FPS}:d=${CARD}" \
  -f lavfi -t ${CARD} -i "anullsrc=r=${SR}:cl=stereo" -i "$HIT" \
  -filter_complex "\
[0:v]scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p[main];\
[1:v]drawtext=fontfile=${FONT}:text='PART 3?':fontsize=150:fontcolor=white:shadowx=0:shadowy=8:shadowcolor=0xef4444:\
x=(w-text_w)/2:y=(h-text_h)/2:enable='gte(t,0.25)',format=yuv420p[card];\
[main][card]concat=n=2:v=1:a=0[v];\
[3:a]adelay=250|250,volume=0.6,aformat=sample_rates=${SR}:channel_layouts=stereo[hit];\
[2:a][hit]amix=inputs=2:duration=first:normalize=0[cardaudio];\
[0:a]aformat=sample_rates=${SR}:channel_layouts=stereo[a0];\
[a0][cardaudio]concat=n=2:v=0:a=1[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart out.mp4
echo "done -> $(pwd)/out.mp4"

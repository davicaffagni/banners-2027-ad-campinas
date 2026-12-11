#!/bin/bash
# Prévia de demonstração para o portal: abertura (0–6 s) + todo o final (4:45–5:30), 960x540, com selo "PRÉVIA"
set -e
cd "$(dirname "$0")/.."
S=countdown/final/Countdown-Ano-Novo-2027-AD-Campinas.mp4
FONTE=${FONTE:-comemorativas/assets/Poppins-Bold.ttf}
SELO="drawbox=x=iw-150:y=18:w=132:h=34:color=0x5a2a06@0.75:t=fill,drawtext=fontfile='$FONTE':text='PRÉVIA':x=w-142:y=25:fontsize=20:fontcolor=white"
ffmpeg -v error -y -i $S -filter_complex \
 "[0:v]trim=0:6,setpts=PTS-STARTPTS[a];[0:v]trim=285:330,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1,scale=960:540,$SELO[v]" \
 -map "[v]" -c:v libx264 -preset slow -crf 27 -pix_fmt yuv420p -movflags +faststart -an videos/previa-culto-da-virada.mp4
ffmpeg -v error -y -ss 302.5 -i $S -frames:v 1 -vf scale=960:540 -q:v 4 videos/previa-culto-da-virada.jpg
ls -la videos/previa-culto-da-virada.*

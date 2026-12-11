#!/bin/bash
# Prévia de 30 s: início (0–8 s) + últimos 12 s da contagem, "Feliz ...!" e começo do banner (288–310 s)
set -e
cd "$(dirname "$0")"
for t in natal anonovo; do
  (cd $t && npx --yes hyperframes@0.10.25 render --start 0 --end 8 -q draft -o ../previa/_${t}-a.mp4 --quiet \
        && npx --yes hyperframes@0.10.25 render --start 288 --end 310 -q draft -o ../previa/_${t}-b.mp4 --quiet)
  printf "file '_%s-a.mp4'\nfile '_%s-b.mp4'\n" $t $t > previa/_l.txt
  ffmpeg -y -loglevel error -f concat -safe 0 -i previa/_l.txt -c copy previa/PREVIA-countdown-$t.mp4
  rm previa/_${t}-a.mp4 previa/_${t}-b.mp4 previa/_l.txt
  echo "ok $t"
done

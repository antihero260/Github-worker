#!/usr/bin/env bash
# Deux versions finales à partir du rendu (voix + bruitages) : sans musique, et avec la musique calme mixée bas
# « Hazy After Hours » (Mixkit, Free License) choisie le 5 déc. 2026 à la place de la musique composée ; (environ 11 dB sous la voix, demande « une mélodie simple, peu de volume »). Mastering −14 LUFS (deux passes).
set -euo pipefail
cd "$(dirname "$0")/.."
BRUT=renders/brut-sans-musique.mp4
master() { # $1 entrée audio (filtre déjà appliqué dans $2), $3 sortie
  local IN="$1" FILTRE="$2" OUT="$3"
  local M; M=$(ffmpeg -hide_banner -i "$BRUT" ${IN} -filter_complex "${FILTRE},loudnorm=I=-14:TP=-1:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
  v() { echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
  ffmpeg -v error -y -i "$BRUT" ${IN} -filter_complex "${FILTRE},loudnorm=I=-14:TP=-1:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -movflags +faststart "$OUT"
}
master "" "[0:a]anull" "renders/IA-hypothese-de-Riemann-sans-musique.mp4"
master "-i assets/music/hazy-after-hours.mp3" "[1:a]atrim=0:122.6,afade=t=out:st=119.4:d=3.2,volume=-18.6dB[m];[0:a][m]amix=inputs=2:duration=first:normalize=0" "renders/IA-hypothese-de-Riemann-musique-calme.mp4"
for f in renders/IA-hypothese-de-Riemann-*.mp4; do printf "%s " "$f"; ffmpeg -hide_banner -nostats -i "$f" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1; done

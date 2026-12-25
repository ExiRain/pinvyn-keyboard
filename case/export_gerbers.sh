#!/bin/sh
# Turns both KiCad plates into the zip files a PCB factory asks for. Needs KiCad 7 or newer and zip.
set -e
cd "$(dirname "$0")/fr4"
for half in left right; do
  board="pinvyn-v0.1-plate-$half"
  tmp="$(mktemp -d)"
  kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts -o "$tmp/" "$board.kicad_pcb"
  kicad-cli pcb export drill --format excellon --excellon-separate-th -u mm -o "$tmp/" "$board.kicad_pcb"
  rm -f "$board-gerbers.zip"
  (cd "$tmp" && zip -q -X "$OLDPWD/$board-gerbers.zip" ./*)
  rm -rf "$tmp"
  echo "wrote fr4/$board-gerbers.zip"
done

#!/bin/sh
# Rigenera la scheda: ./build.sh <percorso di freerouting-cli.exe>
set -e
cd "$(dirname "$0")"
K="$LOCALAPPDATA/Programs/KiCad/10.0/bin"
"$K/python.exe" gen.py
"$1" -de shield.dsn -do shield.ses -mp 100 -l en >/dev/null 2>&1
"$K/python.exe" finish.py
"$K/python.exe" check.py
"$K/kicad-cli.exe" pcb drc --severity-all -o drc.txt shield.kicad_pcb
rm -rf gerber && mkdir gerber
"$K/kicad-cli.exe" pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts -o gerber/ shield.kicad_pcb
"$K/kicad-cli.exe" pcb export drill --excellon-separate-th -o gerber/ shield.kicad_pcb
powershell -NoProfile -Command "Compress-Archive -Force gerber/* shield-v3-gerber.zip"
"$K/kicad-cli.exe" pcb render --side top -o shield-v3.png shield.kicad_pcb
rm -r gerber
rm shield.dsn shield.ses

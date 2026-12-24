#!/bin/sh
# Rigenera la scheda: ./build.sh <percorso di freerouting-cli.exe>
set -e
cd "$(dirname "$0")"
K="$LOCALAPPDATA/Programs/KiCad/10.0/bin"
"$K/python.exe" gen.py
"$1" -de shield.dsn -do shield.ses -mp 30 -l en --router.optimizer.enabled=false --router.automatic_neckdown=false >/dev/null 2>&1
"$K/python.exe" finish.py
"$K/python.exe" check.py
"$K/kicad-cli.exe" pcb drc --severity-all -o drc.txt shield.kicad_pcb
rm -rf gerber && mkdir gerber
"$K/kicad-cli.exe" pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts -o gerber/ shield.kicad_pcb
"$K/kicad-cli.exe" pcb export drill --excellon-separate-th -o gerber/ shield.kicad_pcb
powershell -NoProfile -Command "Compress-Archive -Force gerber/* shield-v3-gerber.zip"
"$K/kicad-cli.exe" pcb render --side top -o shield-v3.png shield.kicad_pcb
rm -r gerber
"$K/kicad-cli.exe" pcb export step --force --subst-models -o shield-v3.step shield.kicad_pcb
rm shield.dsn shield.ses
"$K/python.exe" sch.py
"$K/kicad-cli.exe" sch export netlist -o sch.net shield.kicad_sch
"$K/python.exe" sch.py verifica sch.net
"$K/kicad-cli.exe" sch export pdf -o schema-v3.pdf shield.kicad_sch
"$K/python.exe" misure.py
rm sch.net

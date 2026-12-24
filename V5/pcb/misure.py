"""Scrive MISURE.md dalla scheda, per adattare la scocca. Eseguire con il Python di KiCad."""
import pathlib
import re
import sys

import pcbnew

HERE = pathlib.Path(__file__).parent
MODELS = pathlib.Path(sys.executable).parents[1] / "share" / "kicad" / "3dmodels"
board = pcbnew.LoadBoard(str(HERE / "shield.kicad_pcb"))
box = board.GetBoardEdgesBoundingBox()
W, H = round(pcbnew.ToMM(box.GetWidth()) - 0.1, 1), round(pcbnew.ToMM(box.GetHeight()) - 0.1, 1)


def xy(pos):
    return round(pcbnew.ToMM(pos.x), 1), round(H - pcbnew.ToMM(pos.y), 1)


def height(fp):
    """Quota massima del modello 3D di KiCad sopra la scheda, o None se manca."""
    top = None
    for model in fp.Models():
        path = MODELS / model.m_Filename.split("}/")[-1]
        if path.exists():
            z = re.findall(r"CARTESIAN_POINT\('[^']*',\([^,()]+,[^,()]+,([^,()]+)\)", path.read_text(errors="ignore"))
            top = max(map(float, z)) + model.m_Offset.z
    return top


parts = {fp.GetReference(): fp for fp in board.GetFootprints()}
# Mega 2560 (101,6 x 53,3): angolo in basso a sinistra ricavato dal pin A0, a (50.8, 2.54) sul Mega
a0 = xy(parts["M2"].FindPadByNumber("1").GetPosition())
mega_x, mega_y = a0[0] - 50.8, a0[1] - 2.54
out = ["# Misure della shield V3", "",
       "Generato da `misure.py`: non modificare a mano. Unità mm.",
       "Origine: angolo in basso a sinistra della shield, vista dall'alto. x verso destra, y verso l'alto.",
       "Il lato sinistro è quello dell'USB del Mega. Modello 3D completo: `shield-v3.step`.", "",
       "## Scheda", "",
       f"- Ingombro: **{W} x {H}**, spessore 1.6, angoli raggio 2.4.",
       "- Scanalature sul lato sinistro: y 15.0-24.2 (profonda 1.8) e y 42.7-56.0 (profonda 1.2).",
       "- La V2 misurava 96.6 x 71.9: la V3 cresce di "
       f"{W - 96.6:.1f} a destra e di {H - 71.9:.1f} in alto. Sinistra e basso invariati.", "",
       "## Rispetto al Mega (101.6 x 53.3, dal disegno Arduino: da confermare col calibro)", "",
       f"- Il Mega occupa x {mega_x:.1f} .. {mega_x + 101.6:.1f}, y {mega_y:.1f} .. {mega_y + 53.3:.1f}.",
       f"- La shield sporge: destra {W - mega_x - 101.6:.1f}, alto {H - mega_y - 53.3:.1f}, basso {mega_y:.1f}.",
       f"- A sinistra è il Mega a sporgere di {-mega_x:.1f}.", "",
       "## Fori (diametro 3.2)", ""]
holes = [xy(parts[f"H{i}"].GetPosition()) for i in range(1, 5)]
out += [f"- {x}, {y}" for x, y in holes]
out += [f"- Interasse {holes[1][0] - holes[0][0]:.1f} x {holes[2][1] - holes[0][1]:.1f}: "
        "sembra quello del modulo L298N, montato sopra la shield."]
out += ["", "## Connettori LED (JST-XH 90°, S5B-XH-A), sporgono dalla scheda", "",
        "J1-J6 sul bordo alto (pin 1 a destra), J7-J8 sul bordo destro (pin 1 in basso). "
        "Pin 5 = negativo. Larghezza del connettore 14.9.", "",
        "| Rif. | Uscita | bordo | centro lungo il bordo | sporgenza |", "|---|---|---|---|---|"]
for i in range(1, 9):
    fp = parts[f"J{i}"]
    pads = [xy(p.GetPosition()) for p in fp.Pads()]
    x, y = (sum(v) / len(v) for v in zip(*pads))
    # il corpo arriva a 9.25 dai piedini (impronta KiCad)
    top = i < 7
    out.append(f"| J{i} | {fp.GetValue()} | {'alto' if top else 'destro'} | {'x' if top else 'y'} "
               f"{x if top else y:.1f} | {(y + 9.25 - H) if top else (x + 9.25 - W):.1f} |")
out += ["", "## Altezze sopra la scheda (dai modelli 3D di KiCad, indicative)", "",
        "Non comprendono spine e cavi innestati, moduli (HC-05, L298N) né lo stacco dal Mega: vanno misurati. U1-U3 è il solo zoccolo: con l'integrato sono circa 8.5 e stanno sotto il modulo L298N, che va montato più in alto.", "",
        "| Rif. | Componente | x, y (origine del pezzo) | Altezza |", "|---|---|---|---|"]
rows = []
for ref, fp in parts.items():
    if not re.fullmatch(r"H\d|R\d+|M\d", ref):
        z = height(fp)
        x, y = xy(fp.GetPosition())
        rows.append((-(z or 99), ref, f"| {ref} | {fp.GetValue()} | {x}, {y} | {f'{z:.1f}' if z else 'misurare'} |"))
out += [row for *_, row in sorted(rows)]
(HERE / "MISURE.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("MISURE.md scritto")

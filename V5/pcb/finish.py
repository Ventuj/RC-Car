"""Importa lo sbroglio (shield.ses) in shield.kicad_pcb e riempie il piano di massa."""
import pathlib
import pcbnew

HERE = pathlib.Path(__file__).parent
path = str(HERE / "shield.kicad_pcb")
board = pcbnew.LoadBoard(path)
assert pcbnew.ImportSpecctraSES(board, str(HERE / "shield.ses"))
for t in board.GetTracks():  # freerouting a volte strozza le piste sotto il minimo
    if t.GetClass() == "PCB_TRACK" and t.GetWidth() < pcbnew.FromMM(0.2):
        t.SetWidth(pcbnew.FromMM(0.2))
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    zone = pcbnew.ZONE(board)
    zone.SetLayer(layer)
    zone.SetNet(board.FindNet("GND"))
    zone.SetPadConnection(pcbnew.ZONE_CONNECTION_NONE)  # i pad GND sono gia' collegati da piste
    zone.SetLocalClearance(pcbnew.FromMM(0.3))
    zone.SetMinThickness(pcbnew.FromMM(0.25))
    zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    outline = zone.Outline()
    outline.NewOutline()
    box = board.GetBoardEdgesBoundingBox()
    for x, y in [(box.GetLeft(), box.GetTop()), (box.GetRight(), box.GetTop()),
                 (box.GetRight(), box.GetBottom()), (box.GetLeft(), box.GetBottom())]:
        outline.Append(x, y)
    board.Add(zone)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
for t in list(board.GetTracks()):
    if t.GetClass() == "PCB_TRACK" and t.GetLength() == 0:  # le via hanno lunghezza 0
        board.Remove(t)
pcbnew.SaveBoard(path, board)
print("ok")
rows = {}
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if not ref.startswith("H"):
        rows.setdefault((fp.GetValue(), str(fp.GetFPID().GetLibItemName())), []).append(ref)
with open(HERE / "bom.csv", "w", encoding="utf-8") as f:
    f.write("quantita;valore;footprint;riferimenti\n")
    for (value, name), refs in sorted(rows.items(), key=lambda kv: kv[1][0]):
        if not value.startswith("Mega"):
            f.write(f"{len(refs)};{value};{name};{' '.join(sorted(refs))}\n")
        else:
            f.write(f"1;strip maschio verso il Mega;{name};{refs[0]}\n")

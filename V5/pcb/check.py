"""Confronta shield.kicad_pcb con le tabelle del documento di progetto (scritte a parte da gen.py)."""
import pathlib
import pcbnew

board = pcbnew.LoadBoard(str(pathlib.Path(__file__).parent / "shield.kicad_pcb"))
HEIGHT = 74.0
pads = {}
for fp in board.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname():
            pads[(fp.GetReference(), p.GetNumber())] = p.GetNetname()


def net(ref, pin):
    return pads[(ref, str(pin))]


def on(name):
    return {k for k, v in pads.items() if v == name}


def through_resistor(a, b, value):
    """Esiste una sola resistenza da `value` fra le reti a e b."""
    found = [r for (r, n), v in pads.items() if r[0] == "R" and v == a and net(r, 3 - int(n)) == b]
    assert len(found) == 1, (a, b, found)
    assert board.FindFootprintByReference(found[0]).GetValue() == value, (found[0], value)


Q = [15, 1, 2, 3, 4, 5, 6, 7]
for connector, chip, first, value in [
    ("J1", "U1", 0, "470"), ("J2", "U1", 4, "470"), ("J3", "U2", 0, "470"), ("J4", "U2", 4, "470"),
    ("J5", "U3", 0, "1k"), ("J6", "U3", 0, "1k"), ("J7", "U3", 4, "1k"), ("J8", "U3", 4, "1k"),
]:
    for k in range(4):
        through_resistor(net(chip, Q[first + k]), net(connector, k + 1), value)
    assert net(connector, 5) == "GND"

# Mega: M5 pin 1-3 = D14, D15, D16; M4 = D7..D0
assert net("U1", 14) == net("M5", 3)
assert net("U2", 14) == net("U1", 9) and net("U3", 14) == net("U2", 9)
for chip in ("U1", "U2", "U3"):
    assert net(chip, 11) == net("M5", 1) and net(chip, 12) == net("M5", 2)
    assert net(chip, 16) == net(chip, 10) == "+5V"
    assert net(chip, 8) == net(chip, 13) == "GND"
assert [net("J9", i) for i in (1, 2, 3)] == [net("M5", i) for i in (4, 5, 6)]
assert [net("J10", i) for i in range(1, 7)] == [net("M4", i) for i in (1, 2, 3, 4, 5, 6)]
for i in range(4):
    assert net(f"S{i + 1}", 2) == net("M7", 3 + 2 * i) and net(f"S{i + 1}", 3) == net("M7", 4 + 2 * i)
    assert net(f"S{i + 1}", 1) == "+5V" and net(f"S{i + 1}", 4) == "GND"

# Alimentazione: 5 V dell'L298N al pin 5V attraverso JP1, VIN scollegato
assert ("M1", "6") not in pads and net("M1", 3) == "+5V"
assert on(net("J15", 1)) == {("J15", "1"), ("JP1", "1")} and net("JP1", 2) == "+5V"
assert on(net("J14", 2)) == {("J14", "2"), ("F1", "1")}
assert on(net("J15", 3)) == {("J15", "3"), ("F1", "2")}
assert net("J14", 1) == net("J15", 2) == "GND"

# HC-05: D0 diretto, D1 attraverso partitore 1k / 2k
assert net("J12", 2) == "+5V" and net("J12", 3) == "GND"
assert net("JP2", 2) == net("J12", 4) and net("JP2", 1) == net("M4", 8)
assert net("JP3", 1) == net("M4", 7)
through_resistor(net("JP3", 2), net("J12", 5), "1k")
through_resistor(net("J12", 5), "GND", "2k")
# Ogni pin di segnale del Mega e' raggiungibile anche con la shield montata
used = {"RST", "ENA", "IN1", "IN2", "IN3", "IN4", "ENB"} | {f"{n}{i}" for n in ("TRIG", "ECHO") for i in range(1, 5)}
for (ref, pin), name in pads.items():
    if ref[0] == "M" and name not in used:
        assert any(r[0] != "M" for r, _ in on(name)), ("pin senza uscita", ref, pin, name)

# Cavi gia' fatti per l'L298N: fori nelle stesse posizioni della V2
for ref, x0 in [("J10", 35.435), ("J15", 51.818)]:
    for p in board.FindFootprintByReference(ref).Pads():
        x, y = pcbnew.ToMM(p.GetPosition().x), HEIGHT - pcbnew.ToMM(p.GetPosition().y)
        assert abs(x - x0 - 2.54 * (int(p.GetNumber()) - 1)) < 0.01 and abs(y - 67.036) < 0.01, (ref, x, y)
# HC-05 orizzontale: da sinistra RX, TX, GND, 5V, con RX fermo dove stava
for pin, x in [(5, 5.59), (4, 8.13), (3, 10.67), (2, 13.21)]:
    p = board.FindFootprintByReference("J12").FindPadByNumber(str(pin)).GetPosition()
    assert abs(pcbnew.ToMM(p.x) - x) < 0.01 and abs(HEIGHT - pcbnew.ToMM(p.y) - 29.82) < 0.01, ("J12", pin)
# J7 e J8 verticali: il corpo (3.4 dal lato lungo dei piedini) resta dentro il bordo basso
for ref in ("J7", "J8"):
    fp = board.FindFootprintByReference(ref)
    assert "B5B-XH-A" in str(fp.GetFPID().GetLibItemName()), ref
    assert min(HEIGHT - pcbnew.ToMM(p.GetPosition().y) for p in fp.Pads()) >= 2.35, (ref, "sporge in basso")
edges = board.GetBoardEdgesBoundingBox()
assert pcbnew.ToMM(edges.GetWidth()) <= 100.11 and pcbnew.ToMM(edges.GetHeight()) <= 100.11, "scheda oltre 100 x 100"
print("collegamenti ok")

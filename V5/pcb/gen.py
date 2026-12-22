"""Shield V3 per Arduino Mega. Eseguire con il Python di KiCad:  python gen.py
Crea shield.kicad_pcb non ancora instradata. Coordinate in mm, y verso l'alto."""
import pathlib
import pcbnew

HERE = pathlib.Path(__file__).parent
LIBS = pathlib.Path(pcbnew.__file__).parents[3] / "share" / "kicad" / "footprints"
if not LIBS.exists():
    LIBS = pathlib.Path(__import__("sys").executable).parents[1] / "share" / "kicad" / "footprints"
WIDTH, HEIGHT = 126.0, 92.0

board = pcbnew.BOARD()
nets = {}


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(HEIGHT - y))


def net(name):
    if name not in nets:
        nets[name] = pcbnew.NETINFO_ITEM(board, name)
        board.Add(nets[name])
    return nets[name]


def part(ref, value, lib, name, x, y, pins, rot=0):
    """pins: {numero pad: nome rete}; i pad non citati restano scollegati."""
    fp = pcbnew.FootprintLoad(str(LIBS / f"{lib}.pretty"), name)
    assert fp, f"footprint mancante: {lib}/{name}"
    fp.SetReference(ref)
    fp.SetValue(value)
    board.Add(fp)
    fp.SetPosition(pt(x, y))
    fp.SetOrientationDegrees(rot)
    wanted = {str(k): v for k, v in pins.items()}
    for pad in fp.Pads():
        if pad.GetNumber() in wanted:
            pad.SetNet(net(wanted[pad.GetNumber()]))
    missing = set(wanted) - {p.GetNumber() for p in fp.Pads()}
    assert not missing, f"{ref}: pad inesistenti {missing}"
    fp.Value().SetVisible(False)
    fp.Reference().SetVisible(False)  # le scritte utili sono messe a mano con text()
    return fp


def text(s, x, y, size=1.0, rot=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(pt(x, y))
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(0.15))
    t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
    board.Add(t)


def header(ref, value, x, y, names, rot=0):
    n = len(names)
    return part(ref, value, "Connector_PinHeader_2.54mm", f"PinHeader_1x{n:02d}_P2.54mm_Vertical",
                x, y, {i + 1: name for i, name in enumerate(names) if name}, rot)


def resistor(ref, value, x, y, a, b, rot=0):
    part(ref, value, "Resistor_THT", "R_Axial_DIN0204_L3.6mm_D1.6mm_P7.62mm_Horizontal",
         x, y, {1: a, 2: b}, rot)


# --- Connettori verso il Mega (posizioni dai fori dei Gerber V2) ---
header("M1", "Mega power", 22.733, 13.442, ["RST", "3V3", "+5V", "GND", "GND", None], 90)
header("M2", "Mega A0-A7", 40.513, 13.442, ["BTN", "LDR"] + [None] * 6, 90)
header("M3", "Mega A8-A15", 63.373, 13.442, [None] * 8, 90)
header("M4", "Mega D7-D0", 35.434, 61.702, ["ENB", "IN4", "IN3", "IN2", "IN1", "ENA", "D1", "D0"], 90)
header("M5", "Mega D14-D21", 58.294, 61.702,
       ["CLK", "LATCH", "DATA", "BAR_DATA", "BAR_LATCH", "BAR_CLK", "D20", "D21"], 90)
header("M6", "Mega D8-AREF", 13.845, 61.702, [None, "GND", "D13", "D12", "D11", "BUZ", "LED_R", "LED_G"], 90)
double = {1: "+5V", 2: "+5V", 35: "GND", 36: "GND"}
for i, pin in enumerate(range(22, 30)):
    double[3 + i] = ["TRIG1", "ECHO1", "TRIG2", "ECHO2", "TRIG3", "ECHO3", "TRIG4", "ECHO4"][i]
part("M7", "Mega D22-D53", "Connector_PinHeader_2.54mm", "PinHeader_2x18_P2.54mm_Vertical",
     83.694, 61.702, double)
for i, (x, y) in enumerate([(31.049, 19.171), (68.091, 19.171), (31.049, 56.213), (68.091, 56.213)]):
    part(f"H{i + 1}", "M3", "MountingHole", "MountingHole_3.2mm_M3", x, y, {})

# --- 74HC595: U1 fari, U2 freni, U3 frecce ---
Q = [15, 1, 2, 3, 4, 5, 6, 7]  # pin di QA..QH
chips = [("U1", 9.0, "DATA", "CHAIN1", "F"), ("U2", 39.0, "CHAIN1", "CHAIN2", "S"),
         ("U3", 82.0, "CHAIN2", None, "A")]
for i, (ref, x, ser, out, prefix) in enumerate(chips):
    pins = {14: ser, 11: "CLK", 12: "LATCH", 16: "+5V", 10: "+5V", 8: "GND", 13: "GND"}
    if out:
        pins[9] = out
    for bit, pin in enumerate(Q):
        pins[pin] = f"{prefix}{bit}"
    part(ref, "74HC595", "Package_DIP", "DIP-16_W7.62mm_Socket", x, 65.0, pins, 90)
    part(f"C{i + 1}", "100nF", "Capacitor_THT", "C_Disc_D5.0mm_W2.5mm_P5.00mm",
         x + 21.0, 66.5, {1: "+5V", 2: "GND"}, 90)

# Il pin 13 di U1/U2 resta su pista: il raccordo al piano finirebbe su un'isola
for ref in ("U1", "U2"):
    for p in board.FindFootprintByReference(ref).Pads():
        if p.GetNumber() == "13":
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)

# --- 8 uscite LED da 5 poli, una resistenza per LED ---
outputs = [  # ref, etichetta, chip, primo bit, valore
    ("J1", "FARI SX", "F", 0, "470"), ("J2", "FARI DX", "F", 4, "470"),
    ("J3", "FRENI SX", "S", 0, "470"), ("J4", "FRENI DX", "S", 4, "470"),
    ("J5", "FR SX AV", "A", 0, "1k"), ("J6", "FR SX DIE", "A", 0, "1k"),
    ("J7", "FR DX AV", "A", 4, "1k"), ("J8", "FR DX DIE", "A", 4, "1k"),
]
r = 0
for i, (ref, label, prefix, first, value) in enumerate(outputs):
    x = 4.0 + i * 15.2
    header(ref, label, x, 87.0, [f"{ref}_{k + 1}" for k in range(4)] + ["GND"], 90)
    text(label, x + 5.08, 90.3)
    for k in range(4):
        r += 1
        resistor(f"R{r}", value, x + k * 2.54, 76.0, f"{prefix}{first + k}", f"{ref}_{k + 1}", 90)

for x, value in [(11.6, "470"), (42.0, "470"), (72.4, "1k"), (102.8, "1k")]:
    text(f"{value} ohm", x + 4.0, 74.6, 0.8)
for s_, x, y in [("U1 FARI", 18, 69), ("U2 FRENI", 48, 69), ("U3 FRECCE", 91, 69),
                 ("1k", 22.8, 46.8), ("2k", 22.8, 39), ("1k", 53.8, 44), ("1k", 53.8, 36),
                 ("1k", 61, 40.5), ("1k", 72.5, 40.5), ("10k", 12.8, 36.8), ("10k", 51.8, 32),
                 ("START", 10, 14.8), ("RESET", 20, 14.8), ("RGB", 42, 44.5), ("BUZZER", 28.5, 36),
                 ("FUSIBILE 5A", 100, 25)]:
    text(s_, x, y, 0.9)

# --- Barra LED, L298N, espansione ---
header("J9", "BARRA", 52.6, 52.0, ["BAR_DATA", "BAR_LATCH", "BAR_CLK", "+5V", "GND"], 90)
text("BARRA D L C + -", 59.0, 49.3, 0.9)
header("J10", "L298N", 36.3, 52.0, ["ENA", "IN1", "IN2", "IN3", "IN4", "ENB"], 90)
text("EA I1 I2 I3 I4 EB", 42.8, 49.3, 0.9)
header("J11", "EXTRA", 42.0, 21.0, ["D11", "D12", "D20", "D21", "3V3", "+5V", "GND"], 90)
text("11 12 20 21 3V 5V G", 49.6, 24.0, 0.9)

# --- HC-05 (STATE, VCC, GND, TXD, RXD, EN) con partitore sul suo RX ---
header("J12", "HC-05", 4.0, 40.0,  # sotto y=41: sopra c'e' l'USB del Mega
        [None, "+5V", "GND", "HC_TXD", "HC_RXD", None])
text("HC-05  + - TX RX", 7.2, 32.0, 1.0, 90)
header("JP2", "D0 RX", 11.0, 48.0, ["HC_TXD", "D0"], 90)
header("JP3", "D1 TX", 11.0, 43.0, ["D1", "TX_DIV"], 90)
text("togliere per USB", 15.0, 53.5, 0.9)
resistor("R33", "1k", 19.0, 45.0, "TX_DIV", "HC_RXD")
resistor("R34", "2k", 19.0, 41.0, "HC_RXD", "GND")

# --- Sensori HC-SR04 (VCC, TRIG, ECHO, GND) ---
for i in range(4):
    y = 60.0 - i * 13.0
    header(f"S{i + 1}", f"SENS{i + 1}", 120.0, y, ["+5V", f"TRIG{i + 1}", f"ECHO{i + 1}", "GND"])
    text(f"S{i + 1} + T E -", 123.6, y - 3.8, 1.0, 90)

# --- Buzzer, LED, pulsanti, fotoresistenza ---
part("BZ1", "piezo", "Buzzer_Beeper", "Buzzer_12x9.5RM7.6", 18.0, 31.0, {1: "BUZ", 2: "GND"})
part("D1", "RGB", "LED_THT", "LED_D5.0mm-4_RGB_Wide_Pins", 40.0, 40.0, {2: "RGB_G", 3: "GND", 4: "RGB_R"})
resistor("R35", "1k", 50.0, 42.0, "LED_G", "RGB_G")
resistor("R36", "1k", 50.0, 38.0, "LED_R", "RGB_R")
for ref, rref, x, source in [("D2", "R37", 61.0, "+5V"), ("D3", "R38", 72.5, "D13")]:
    part(ref, "LED 3mm", "LED_THT", "LED_D3.0mm", x, 31.0, {1: "GND", 2: f"{ref}_A"})
    resistor(rref, "1k", x, 37.0, source, f"{ref}_A")
text("5V", 62.3, 27.8)
text("D13", 74.0, 27.8)
part("SW1", "START", "Button_Switch_THT", "SW_PUSH_6mm", 7.0, 22.0, {1: "BTN", 2: "+5V"})
part("SW2", "RESET", "Button_Switch_THT", "SW_PUSH_6mm", 17.0, 22.0, {1: "RST", 2: "GND"})
resistor("R39", "10k", 9.0, 39.0, "BTN", "GND")
header("J13", "LDR", 40.0, 30.0, ["LDR", "+5V"], 90)
text("LDR", 41.3, 33.0)
resistor("R40", "10k", 48.0, 30.0, "LDR", "GND")

# --- Alimentazione ---
part("J14", "BATTERIA", "TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
     91.0, 7.0, {1: "VBAT", 2: "GND"})
part("J15", "L298N PWR", "TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
     105.0, 7.0, {1: "+12V", 2: "GND", 3: "5V_IN"})
part("F1", "5A 5x20", "Fuse", "Fuseholder_Clip-5x20mm_Littelfuse_111_Inline_P20.00x5.00mm_D1.05mm_Horizontal",
     90.0, 20.0, {1: "VBAT", 2: "+12V"})
header("JP1", "5V", 112.0, 29.0, ["5V_IN", "+5V"])
text("JP 5V", 108.0, 27.7)
part("C4", "100uF 16V", "Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", 101.0, 29.0, {1: "+5V", 2: "GND"})
text("BAT + -", 93.5, 13.8)
text("+12 GND 5V", 110.0, 13.8)
text("RC Car Shield V3", 62.0, 3.0, 1.8)


# --- Piste di potenza (la corrente dei motori passa di qui) ---
def pad(ref, number, index=0):
    found = [p for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber() == str(number)]
    return found[index].GetPosition()


def track(points, name, layer, width=3.0):
    for a, b in zip(points, points[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(a)
        t.SetEnd(b)
        t.SetWidth(mm(width))
        t.SetLayer(layer)
        t.SetNet(net(name))
        t.SetLocked(True)
        board.Add(t)


def path(start, end, via_y):
    return [start, pcbnew.VECTOR2I(start.x, mm(HEIGHT - via_y)), pcbnew.VECTOR2I(end.x, mm(HEIGHT - via_y)), end]


track(path(pad("J14", 1), pad("F1", 1), 14.0), "VBAT", pcbnew.F_Cu)
track(path(pad("F1", 2), pad("J15", 1), 14.0), "+12V", pcbnew.F_Cu)
track(path(pad("J14", 2), pad("J15", 2), 13.0), "GND", pcbnew.B_Cu)

# --- Contorno ---
corners = [(0, 0), (WIDTH, 0), (WIDTH, HEIGHT), (0, HEIGHT), (0, 0)]
for a, b in zip(corners, corners[1:]):
    edge = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
    edge.SetStart(pt(*a))
    edge.SetEnd(pt(*b))
    edge.SetLayer(pcbnew.Edge_Cuts)
    edge.SetWidth(mm(0.1))
    board.Add(edge)

settings = board.GetDesignSettings()
pcbnew.SaveBoard(str(HERE / "shield.kicad_pcb"), board)
assert pcbnew.ExportSpecctraDSN(board, str(HERE / "shield.dsn"))
print("ok", len(board.GetFootprints()), "componenti")

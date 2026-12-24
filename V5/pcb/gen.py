"""Shield V3 per Arduino Mega. Eseguire con il Python di KiCad:  python gen.py
Crea shield.kicad_pcb non ancora instradata. Coordinate in mm, y verso l'alto."""
import json
import pathlib
import pcbnew

HERE = pathlib.Path(__file__).parent
LIBS = pathlib.Path(pcbnew.__file__).parents[3] / "share" / "kicad" / "footprints"
if not LIBS.exists():
    LIBS = pathlib.Path(__import__("sys").executable).parents[1] / "share" / "kicad" / "footprints"
WIDTH, HEIGHT = 94.5, 74.0  # sotto 100 x 100: tariffa JLCPCB ridotta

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
    size = max(size, 0.8)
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


# Tutto cio' che c'era sulla V2 sta nelle stesse posizioni (ricavate dai suoi Gerber).
# I 74HC595 e le resistenze stanno al centro; sopra la V2 (y = 71.86) la scheda cresce di soli 2 mm.

# Nome di rete di ogni pin del Mega
PIN = {f"D{i}": f"D{i}" for i in range(54)}
PIN.update({f"A{i}": f"A{i}" for i in range(16)})
PIN.update(D0="D0", D1="D1", D2="ENA", D3="IN1", D4="IN2", D5="IN3", D6="IN4", D7="ENB",
           D8="LED_G", D9="LED_R", D10="BUZ", D14="CLK", D15="LATCH", D16="DATA",
           D17="BAR_DATA", D18="BAR_LATCH", D19="BAR_CLK", A0="BTN", A1="LDR")
for i in range(4):
    PIN[f"D{22 + 2 * i}"], PIN[f"D{23 + 2 * i}"] = f"TRIG{i + 1}", f"ECHO{i + 1}"


def pins(*numbers):
    return [PIN[f"D{n}"] for n in numbers]


def double(ref, value, x, y, names, rot=0):
    n = len(names) // 2
    return part(ref, value, "Connector_PinHeader_2.54mm", f"PinHeader_2x{n:02d}_P2.54mm_Vertical",
                x, y, {i + 1: name for i, name in enumerate(names) if name}, rot)


D_LOW = ["AREF", "GND"] + pins(13, 12, 11, 10, 9, 8)
ANALOG_LOW = [PIN[f"A{i}"] for i in range(8)]
ANALOG_HIGH = [PIN[f"A{i}"] for i in range(8, 16)]

# --- Connettori verso il Mega ---
header("M1", "Mega power", 22.733, 13.442, ["RST", "3V3", "+5V", "GND", "GND", None], 90)
header("M2", "Mega A0-A7", 40.513, 13.442, ANALOG_LOW, 90)
header("M3", "Mega A8-A15", 63.373, 13.442, ANALOG_HIGH, 90)
header("M4", "Mega D7-D0", 35.434, 61.702, pins(7, 6, 5, 4, 3, 2, 1, 0), 90)
header("M5", "Mega D14-D21", 58.294, 61.702, pins(*range(14, 22)), 90)
header("M6", "Mega D8-AREF", 13.845, 61.702, D_LOW, 90)
double("M7", "Mega D22-D53", 83.694, 61.702, ["+5V", "+5V"] + pins(*range(22, 54)) + ["GND", "GND"])
for i, (x, y) in enumerate([(31.049, 19.171), (68.091, 19.171), (31.049, 56.213), (68.091, 56.213)]):
    part(f"H{i + 1}", "M3", "MountingHole", "MountingHole_3.2mm_M3", x, y, {})

# --- Pin di scorta, come sulla V2 ---
header("P1", "D8-AREF", 13.845, 67.036, D_LOW, 90)
header("P2", "D14-D21", 60.581, 67.036, pins(*range(14, 22)), 90)
header("P3", "14 12 11", 81.663, 67.036, pins(16, 15, 14), 90)
header("P4", "A0-A7", 40.515, 9.124, ANALOG_LOW, 90)
header("P5", "A8-A15", 63.375, 9.124, ANALOG_HIGH, 90)
header("P6", "LUCI", 85.219, 9.124, [PIN["D11"], "GND", "GND", PIN["D12"]], 90)
double("P7", "D30-D53", 77.687, 51.555, ["+5V", "+5V"] + pins(*range(30, 54)) + ["GND", "GND"])
double("P8", "3V3 GND", 4.066, 9.886, ["GND", "3V3"] * 5, 90)
double("P9", "GND 5V", 4.066, 3.79, ["+5V", "GND"] * 5, 90)

for i, name in enumerate(["RF", "G", "13", "12", "11", "10", "9", "8"]):
    text(name, 13.845 + i * 2.54, 64.4, 0.8)
for i in range(8):
    text(str(14 + i), 60.581 + i * 2.54, 64.4, 0.8)
    text(str(i), 40.515 + i * 2.54, 11.3)
    text(str(8 + i), 63.375 + i * 2.54, 11.3)
for i, name in enumerate(["16", "15", "14"]):
    text(name, 81.663 + i * 2.54, 64.4, 0.8)
for row in range(12):
    text(f"{30 + 2 * row}-{31 + 2 * row}", 74.0, 49.015 - row * 2.54, 0.8)
text("5V", 75.2, 51.555, 0.8)
text("GND", 75.0, 18.535, 0.7)
for label, y in [("3V3", 12.43), ("GND", 8.1), ("5V", 3.79)]:
    text(label, 17.6, y, 0.8)
text("11 G G 12", 89.0, 6.6, 0.7)

# --- Cavi verso l'L298N gia' fatti: stessi fori, stesso ordine della V2. Non spostare. ---
header("J10", "L298N", 35.435, 67.036, pins(7, 6, 5, 4, 3, 2), 90)
text("EB I4 I3 I2 I1 EA", 41.8, 64.4, 0.8)
header("J15", "L298N PWR", 51.818, 67.036, ["5V_IN", "GND", "+12V"], 90)
text("5V - +", 54.4, 64.4, 0.8)

# --- 74HC595 al centro, sotto il modulo L298N: U1 fari, U2 freni, U3 frecce ---
Q = [15, 1, 2, 3, 4, 5, 6, 7]  # pin di QA..QH
chips = [("U1", 32.5, "DATA", "CHAIN1", "F", "FARI 470"), ("U2", 43.5, "CHAIN1", "CHAIN2", "S", "FRENI 470"),
         ("U3", 55.8, "CHAIN2", None, "Z", "FRECCE 1k")]
for ref, x, ser, out, prefix, label in chips:
    wiring = {14: ser, 11: "CLK", 12: "LATCH", 16: "+5V", 10: "+5V", 8: "GND", 13: "GND"}
    if out:
        wiring[9] = out
    for bit, pin in enumerate(Q):
        wiring[pin] = f"{prefix}{bit}"
    part(ref, "74HC595", "Package_DIP", "DIP-16_W7.62mm_Socket", x, 50.0, wiring)
    text(f"{ref} {label}", x + 3.81, 41.1, 0.8, 90)

# --- 8 uscite LED da 5 poli: sei sul bordo alto (a 90°, sporgono), le frecce destre verticali
# sul bordo basso, dentro il contorno. Resistenze: sopra e sotto il proprio integrato; J7 e J8 in colonna.
outputs = [  # ref, etichetta, chip, primo bit, valore
    ("J1", "FARI SX", "F", 0, "470"), ("J2", "FARI DX", "F", 4, "470"),
    ("J3", "FRENI SX", "S", 0, "470"), ("J4", "FRENI DX", "S", 4, "470"),
    ("J5", "FR SX AV", "Z", 0, "1k"), ("J6", "FR SX DIE", "Z", 0, "1k"),
    ("J7", "FR DX AV", "Z", 4, "1k"), ("J8", "FR DX DIE", "Z", 4, "1k"),
]
TOP, BOTTOM = 53.5, 24.2  # y del primo piedino delle resistenze verticali
slots = {"J1": (34.8, TOP), "J2": (34.8, BOTTOM), "J3": (44.4, TOP), "J4": (44.4, BOTTOM),
         "J5": (57.2, TOP), "J6": (57.2, BOTTOM)}
r = 6
for i, (ref, label, prefix, first, value) in enumerate(outputs):
    pads = {**{k + 1: f"{ref}_{k + 1}" for k in range(4)}, 5: "GND"}
    top = i < 6
    if top:
        x, y = 13.0 + i * 15.0, HEIGHT - 2.0  # pin 1; il pin 5 (negativo) e' 10 mm a sinistra
    else:
        x, y = 69.45 + (i - 6) * 16.0, 2.4  # pin 1 a destra; corpo da y 0.05 a 5.8
    model = "S5B-XH-A_1x05_P2.50mm_Horizontal" if top else "B5B-XH-A_1x05_P2.50mm_Vertical"
    part(ref, label, "Connector_JST", f"JST_XH_{model}", x, y, pads, 180)
    if top:
        text(f"-  {label}  1", x - 5.0, 69.0, 0.8)
    else:
        text(f"- {label.removeprefix('FR ')} 1", x - 5.0, 6.8, 0.8)
    for k in range(4):
        r += 1
        a, b = f"{prefix}{first + k}", f"{ref}_{k + 1}"
        if top:
            resistor_at = (slots[ref][0] + k * 2.3, slots[ref][1], 90)
        else:
            resistor_at = (66.2, 24.0 + ((i - 6) * 4 + k) * 2.2, 0)
        part(f"R{r}", value, "Resistor_THT", "R_Axial_DIN0204_L3.6mm_D1.6mm_P5.08mm_Horizontal",
             resistor_at[0], resistor_at[1], {1: a, 2: b}, resistor_at[2])


# --- Componenti della V2, stesse posizioni ---
def r10(ref, value, x, y, a, b, rot=0):
    part(ref, value, "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
         x, y, {1: a, 2: b}, rot)


r10("R1", "1k", 19.9, 43.16, "RGB_R", "LED_R")
r10("R2", "1k", 19.9, 46.34, "RGB_G", "LED_G")
r10("R3", "10k", 29.09, 35.79, "BTN", "GND", -90)
r10("R4", "10k", 80.27, 64.37, "LDR", "GND", -90)
r10("R5", "1k", 4.07, 15.98, "+5V", "D2_A")
r10("R6", "1k", 4.07, 18.78, "D13", "D3_A")
part("D1", "RGB", "LED_THT", "LED_D5.0mm-4_RGB_Wide_Pins", 21.46, 57.0,
     {2: "RGB_G", 3: "GND", 4: "RGB_R"}, -90)
part("D2", "LED 3mm", "LED_THT", "LED_D3.0mm", 44.07, 3.03, {1: "GND", 2: "D2_A"}, 180)
part("D3", "LED 3mm", "LED_THT", "LED_D3.0mm", 49.53, 3.03, {1: "GND", 2: "D3_A"}, 180)
part("BZ1", "piezo", "Buzzer_Beeper", "Buzzer_12x9.5RM7.6", 13.21, 40.38, {1: "BUZ", 2: "GND"}, 90)
part("SW1", "START", "Button_Switch_THT", "SW_PUSH_6mm", 18.98, 36.77, {1: "BTN", 2: "+5V"})
part("SW2", "RESET", "Button_Switch_THT", "SW_PUSH_6mm", 18.98, 29.15, {1: "RST", 2: "GND"})
text("S", 17.0, 34.5)
text("RE", 17.0, 26.9)
header("J13", "LDR", 90.045, 67.036, ["LDR", "+5V"], 90)
text("FR", 91.3, 64.4, 0.8)
for i, y in enumerate([62.375, 49.675, 36.975, 24.148]):
    header(f"S{i + 1}", f"SENS{i + 1}", 92.8, y, ["+5V", f"TRIG{i + 1}", f"ECHO{i + 1}", "GND"])
    text(f"S{i + 1} + T E -", 90.2, y - 3.8, 1.0, 90)

# --- HC-05 (STATE, VCC, GND, TXD, RXD, EN) con partitore sul suo RX ---
# orizzontale: la riga della V2 ruotata in senso orario attorno a RX (5.59, 29.82); antenna verso il basso
header("J12", "HC-05", 15.75, 29.82, [None, "+5V", "GND", "HC_TXD", "HC_RXD", None], -90)
for i, name in enumerate(["RX", "TX", "-", "5V"]):
    text(name, 5.59 + i * 2.54, 32.4, 0.8, 90)
text("HC-05", 3.4, 36.0, 0.8)
header("JP2", "D0 RX", 10.67, 55.48, ["D0", "HC_TXD"])
header("JP3", "D1 TX", 13.21, 55.48, ["D1", "TX_DIV"])
text("togli per USB", 9.0, 58.2, 0.8)
resistor("R39", "1k", 4.07, 25.0, "TX_DIV", "HC_RXD")
resistor("R40", "2k", 4.07, 22.0, "HC_RXD", "GND")
text("1k", 13.3, 25.0, 0.8)
text("2k", 13.3, 22.0, 0.8)

# --- Barra LED, ponticello 5 V, condensatore ---
header("J9", "BARRA", 20.0, 20.0, ["BAR_DATA", "BAR_LATCH", "BAR_CLK", "+5V", "GND"])
text("BARRA", 20.0, 22.4, 0.8)
header("JP1", "5V", 4.0, 64.5, ["5V_IN", "+5V"], 90)
text("JP 5V", 9.8, 64.5, 0.8)
part("C4", "100uF 16V", "Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", 66.6, 47.0, {1: "+5V", 2: "GND"})

# --- Batteria: un morsetto dove c'erano XT60 e interruttore; fusibile ---
part("J14", "BATTERIA", "TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
     27.0, 6.0, {1: "GND", 2: "VBAT"})
text("BAT - +", 19.5, 6.6, 0.8)
part("F1", "5A 5x20", "Fuse", "Fuseholder_Clip-5x20mm_Littelfuse_111_Inline_P20.00x5.00mm_D1.05mm_Horizontal",
     40.0, 18.0, {1: "VBAT", 2: "+12V"})
text("FUSIBILE 5A", 50.0, 18.0, 0.8)
text("RC Car Shield V3", 9.0, 27.4, 0.8)


# --- Piste di potenza (la corrente dei motori passa di qui) ---
def pad(ref, number, pick=min):
    found = [p.GetPosition() for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber() == str(number)]
    return pick(found, key=lambda v: v.x)


def route(start, middle, end, name, layer):
    points = [start] + [pt(x, y) for x, y in middle] + [end]
    for a, b in zip(points, points[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(a)
        t.SetEnd(b)
        t.SetWidth(mm(2.5))
        t.SetLayer(layer)
        t.SetNet(net(name))
        t.SetLocked(True)
        board.Add(t)


# +12V e GND salgono fra U2 e U3 (x = 53.5), uno sopra e uno sotto
route(pad("J14", 2), [(37.97, 12.0), (37.97, 16.0)], pad("F1", 1), "VBAT", pcbnew.F_Cu)
route(pad("F1", 2, max), [(56.0, 21.5), (53.5, 24.0), (53.5, 58.0), (55.6, 60.1), (55.6, 64.0)], pad("J15", 3), "+12V", pcbnew.F_Cu)
route(pad("J14", 1), [(29.5, 2.0), (35.0, 2.0), (37.97, 5.0), (37.97, 15.0), (36.5, 16.5), (36.5, 20.5), (37.8, 21.8), (52.0, 21.8), (53.5, 23.3),
                      (53.5, 58.0), (55.6, 60.1), (55.6, 63.0), (54.358, 64.5)], pad("J15", 2), "GND", pcbnew.B_Cu)

# --- Contorno: angoli tondi e le due scanalature della V2 sul lato USB ---
R = 2.4
c = R * (1 - 0.70710678)
points = [(0, R), (0, 14.97), (1.78, 14.97), (1.78, 24.17), (0, 24.17), (0, 42.65), (1.15, 42.65),
          (1.15, 55.99), (0, 55.99), (0, HEIGHT - R)]
lines = list(zip(points, points[1:]))
lines += [((R, HEIGHT), (WIDTH - R, HEIGHT)), ((WIDTH, HEIGHT - R), (WIDTH, R)), ((WIDTH - R, 0), (R, 0))]
arcs = [((0, HEIGHT - R), (c, HEIGHT - c), (R, HEIGHT)), ((WIDTH - R, HEIGHT), (WIDTH - c, HEIGHT - c), (WIDTH, HEIGHT - R)),
        ((WIDTH, R), (WIDTH - c, c), (WIDTH - R, 0)), ((R, 0), (c, c), (0, R))]
for shape, points_ in [(pcbnew.SHAPE_T_SEGMENT, p) for p in lines] + [(pcbnew.SHAPE_T_ARC, p) for p in arcs]:
    edge = pcbnew.PCB_SHAPE(board, shape)
    if shape == pcbnew.SHAPE_T_ARC:
        edge.SetArcGeometry(*[pt(*p) for p in points_])
    else:
        edge.SetStart(pt(*points_[0]))
        edge.SetEnd(pt(*points_[1]))
    edge.SetLayer(pcbnew.Edge_Cuts)
    edge.SetWidth(mm(0.1))
    board.Add(edge)

pcbnew.SaveBoard(str(HERE / "shield.kicad_pcb"), board)
# Le strisce di pin della V2 si toccano (passo 2,54): l'ingombro sovrapposto e' voluto
project = HERE / "shield.kicad_pro"
data = json.loads(project.read_text(encoding="utf-8"))
data["board"]["design_settings"]["rule_severities"]["courtyards_overlap"] = "ignore"
data["board"]["design_settings"]["rules"]["min_copper_edge_clearance"] = 0.3  # minimo JLCPCB
project.write_text(json.dumps(data, indent=2), encoding="utf-8")
assert pcbnew.ExportSpecctraDSN(board, str(HERE / "shield.dsn"))
print("ok", len(board.GetFootprints()), "componenti")

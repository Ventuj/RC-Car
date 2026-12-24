"""Disegna shield.kicad_sch dai collegamenti della scheda (shield.kicad_pcb).
I collegamenti fra blocchi sono etichette con il nome della rete. Eseguire con il Python di KiCad.
  python sch.py          scrive lo schema
  python sch.py verifica <netlist.net>   confronta la netlist dello schema con la scheda"""
import pathlib
import re
import sys
import uuid

import pcbnew

HERE = pathlib.Path(__file__).parent
SYMBOLS = pathlib.Path(sys.executable).parents[1] / "share" / "kicad" / "symbols"


def board_parts():
    board = pcbnew.LoadBoard(str(HERE / "shield.kicad_pcb"))
    parts = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if not re.fullmatch(r"H\d", ref):
            parts[ref] = (fp.GetValue(), {p.GetNumber(): p.GetNetname() for p in fp.Pads() if p.GetNumber()})
    return parts


def symbol_id(ref, pins):
    n = len(pins)
    if ref in ("M7", "P7", "P8", "P9"):
        return "Connector_Generic", f"Conn_02x{n // 2:02d}_Odd_Even"
    if ref == "J14":
        return "Connector", "Screw_Terminal_01x02"
    if ref in ("D2", "D3"):
        return "Device", "LED"
    fixed = {"D1": ("Device", "LED_BGKR"), "F1": ("Device", "Fuse"), "BZ1": ("Device", "Buzzer"),
             "C4": ("Device", "C_Polarized"), "SW1": ("Switch", "SW_Push"), "SW2": ("Switch", "SW_Push")}
    if ref in fixed:
        return fixed[ref]
    if ref[0] == "U":
        return "74xx", "74HC595"
    if ref[0] == "R":
        return "Device", "R"
    if ref[0] == "C":
        return "Device", "C"
    return "Connector_Generic", f"Conn_01x{n:02d}"


def block(text, start):
    """L'espressione fra parentesi che inizia in `start`."""
    depth, quoted, i = 0, False, start
    while True:
        c = text[i]
        if quoted:
            if c == "\\":
                i += 1
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if not depth:
                return text[start:i + 1]
        i += 1


def load_symbol(lib, name):
    """Definizione del simbolo (seguendo `extends`) rinominata lib:name."""
    text = (SYMBOLS / f"{lib}.kicad_sym").read_text(encoding="utf-8")

    def find(n):
        return block(text, text.index(f'(symbol "{n}"'))

    body, base = find(name), name
    parent = re.search(r'\(extends "([^"]+)"\)', body)
    if parent:
        base = parent.group(1)
        body = find(base)
    body = body.replace(f'(symbol "{base}_', f'(symbol "{name}_')
    return body.replace(f'(symbol "{base}"', f'(symbol "{lib}:{name}"', 1)


def pin_positions(symbol):
    found = {}
    for m in re.finditer(r"\(pin \w+ \w+", symbol):
        pin = block(symbol, m.start())
        x, y, angle = map(float, re.search(r"\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)", pin).groups())
        found[re.search(r'\(number "([^"]+)"', pin).group(1)] = (x, y, int(angle))
    return found


# Blocchi del foglio: titolo, angolo in alto a sinistra, colonne di riferimenti, passo fra colonne
LAYOUT = [
    ("ALIMENTAZIONE", 15, 25, [["J14", "F1", "J15", "JP1"], ["C4", "R5", "D2", "R6", "D3"]], 42),
    ("MEGA (sotto la scheda)", 105, 25, [["M1", "M2", "M3"], ["M4", "M5", "M6"], ["M7"]], 36),
    ("PIN DI SCORTA", 222, 25, [["P1", "P2", "P3"], ["P4", "P5", "P6"], ["P7"], ["P8", "P9"]], 36),
    ("COMANDI, HC-05, SENSORI", 385, 25,
     [["J12", "JP2", "JP3", "R39", "R40"], ["J10", "J9", "BZ1", "D1", "R1", "R2"],
      ["SW1", "R3", "SW2", "J13", "R4"], ["S1", "S2", "S3", "S4"]], 46),
]
for n, (title, chip, refs) in enumerate([
    ("FARI", "U1", ["J1", "J2"]), ("FRENI", "U2", ["J3", "J4"]),
    ("FRECCE (stessa uscita davanti e dietro)", "U3", ["J5", "J6", "J7", "J8"]),
]):
    first = {"U1": 7, "U2": 15, "U3": 23}[chip]
    count = 4 * len(refs)
    resistors = [f"R{i}" for i in range(first, first + count)]
    columns = [[chip], resistors[:8], refs]
    if count > 8:
        columns = [[chip], resistors[:8], resistors[8:], refs]
    LAYOUT.append((title, [15, 185, 355][n], 225, columns, 42))


def uid():
    return f'(uuid "{uuid.uuid4()}")'


def draw():
    parts = board_parts()
    library, items, placed = {}, [], set()
    root = str(uuid.uuid4())
    effects = "(effects (font (size 1.27 1.27)))"
    for title, left, top, columns, step in LAYOUT:
        items.append(f'(text "{title}" (at {left} {top - 8} 0) (effects (font (size 3 3) bold) (justify left)) {uid()})')
        for c, column in enumerate(columns):
            x, y = left + 20 + c * step, float(top)
            for ref in column:
                value, nets = parts[ref]
                lib, name = symbol_id(ref, nets)
                lib_id = f"{lib}:{name}"
                library.setdefault(lib_id, load_symbol(lib, name))
                pins = pin_positions(library[lib_id])
                turned = ref[0] in "RCF"  # in orizzontale: le etichette non si accavallano
                if turned:
                    pins = {k: (-py_, px_, (a + 90) % 360) for k, (px_, py_, a) in pins.items()}
                high = max(p[1] for p in pins.values())
                low = min(p[1] for p in pins.values())
                px = round(x / 1.27) * 1.27
                py = round((y + high + 5) / 1.27) * 1.27
                placed.add(ref)
                footprint = ""
                items.append(
                    f'(symbol (lib_id "{lib_id}") (at {px:.2f} {py:.2f} {90 if turned else 0}) (unit 1) (in_bom yes) (on_board yes) {uid()}\n'
                    f' (property "Reference" "{ref}" (at {px:.2f} {py - high - 3:.2f} {90 if turned else 0}) {effects})\n'
                    f' (property "Value" "{value}" (at {px:.2f} {py - low + 3:.2f} {90 if turned else 0}) {effects})\n'
                    f' (property "Footprint" "{footprint}" (at {px:.2f} {py:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
                    f' (instances (project "shield" (path "/{root}" (reference "{ref}") (unit 1)))))')
                for number, (dx, dy, angle) in pins.items():
                    ax, ay = px + dx, py - dy
                    net = nets.get(number, "")
                    if not net:
                        items.append(f"(no_connect (at {ax:.2f} {ay:.2f}) {uid()})")
                        continue
                    turn, side = {0: (180, "right"), 180: (0, "left"), 90: (270, "right"), 270: (90, "left")}[angle]
                    items.append(f'(global_label "{net}" (shape passive) (at {ax:.2f} {ay:.2f} {turn}) '
                                 f'(effects (font (size 1.27 1.27)) (justify {side})) {uid()})')
                y = py - low + 7
    missing = set(parts) - placed
    assert not missing, f"componenti non disegnati: {sorted(missing)}"
    (HERE / "shield.kicad_sch").write_text(
        f'(kicad_sch (version 20250114) (generator "sch.py") (uuid "{root}") (paper "A2")\n'
        '(title_block (title "RC Car Shield V3") (rev "3"))\n'
        f'(lib_symbols {" ".join(library.values())})\n' + "\n".join(items) +
        '\n(sheet_instances (path "/" (page "1"))))\n', encoding="utf-8")
    print("schema scritto,", len(placed), "componenti")


def verify(path):
    """Stessi gruppi di pin collegati nello schema e nella scheda."""
    text = pathlib.Path(path).read_text(encoding="utf-8")
    schematic = set()
    for m in re.finditer(r'\(net\s+\(code', text):
        net = block(text, m.start())
        nodes = frozenset(re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', net))
        if len(nodes) > 1:
            schematic.add(nodes)
    by_name = {}
    for ref, (_, nets) in board_parts().items():
        for number, net in nets.items():
            if net:
                by_name.setdefault(net, set()).add((ref, number))
    board = {frozenset(v) for v in by_name.values() if len(v) > 1}
    assert schematic == board, ("solo scheda", board - schematic, "solo schema", schematic - board)
    print("schema e scheda coincidono:", len(board), "reti")


if len(sys.argv) > 1:
    verify(sys.argv[2])
else:
    draw()

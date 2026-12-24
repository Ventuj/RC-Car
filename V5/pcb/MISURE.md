# Misure della shield V3

Generato da `misure.py`: non modificare a mano. Unità mm.
Origine: angolo in basso a sinistra della shield, vista dall'alto. x verso destra, y verso l'alto.
Il lato sinistro è quello dell'USB del Mega. Modello 3D completo: `shield-v3.step`.

## Scheda

- Ingombro: **94.5 x 74.0**, spessore 1.6, angoli raggio 2.4.
- Scanalature sul lato sinistro: y 15.0-24.2 (profonda 1.8) e y 42.7-56.0 (profonda 1.2).
- La V2 misurava 96.6 x 71.9: differenza -2.1 in larghezza (lato destro) e +2.1 in altezza (lato alto).

## Rispetto al Mega (101.6 x 53.3, dal disegno Arduino: da confermare col calibro)

- Il Mega occupa x -10.3 .. 91.3, y 10.9 .. 64.2.
- La shield sporge: destra 3.2, alto 9.8, basso 10.9.
- A sinistra è il Mega a sporgere di 10.3.

## Fori (diametro 3.2)

- 31.0, 19.2
- 68.1, 19.2
- 31.0, 56.2
- 68.1, 56.2
- Interasse 37.1 x 37.0: sembra quello del modulo L298N, montato sopra la shield.

## Connettori LED (JST-XH)

J1-J6 a 90° (S5B-XH-A) sul bordo alto, sporgono (pin 1 a destra). J7-J8 verticali (B5B-XH-A) sul bordo basso, dentro il contorno (pin 1 a destra). Pin 5 = negativo. Larghezza del connettore 14.9.

| Rif. | Uscita | bordo | centro lungo il bordo | sporgenza |
|---|---|---|---|---|
| J1 | FARI SX | alto | x 8.0 | 7.2 |
| J2 | FARI DX | alto | x 23.0 | 7.2 |
| J3 | FRENI SX | alto | x 38.0 | 7.2 |
| J4 | FRENI DX | alto | x 53.0 | 7.2 |
| J5 | FR SX AV | alto | x 68.0 | 7.2 |
| J6 | FR SX DIE | alto | x 83.0 | 7.2 |
| J7 | FR DX AV | basso | x 64.5 | nessuna |
| J8 | FR DX DIE | basso | x 80.5 | nessuna |

## Altezze sopra la scheda (dai modelli 3D di KiCad, indicative)

Non comprendono spine e cavi innestati, moduli (HC-05, L298N) né lo stacco dal Mega: vanno misurati. U1-U3 è il solo zoccolo: con l'integrato sono circa 8.5 e stanno sotto il modulo L298N, che va montato più in alto.

| Rif. | Componente | x, y (origine del pezzo) | Altezza |
|---|---|---|---|
| F1 | 5A 5x20 | 40.0, 18.0 | misurare |
| J14 | BATTERIA | 27.0, 6.0 | 13.8 |
| D1 | RGB | 21.5, 57.0 | 10.8 |
| BZ1 | piezo | 13.2, 40.4 | 9.5 |
| J10 | L298N | 35.4, 67.0 | 8.6 |
| J12 | HC-05 | 15.8, 29.8 | 8.6 |
| J13 | LDR | 90.0, 67.0 | 8.6 |
| J15 | L298N PWR | 51.8, 67.0 | 8.6 |
| J9 | BARRA | 20.0, 20.0 | 8.6 |
| JP1 | 5V | 4.0, 64.5 | 8.6 |
| JP2 | D0 RX | 10.7, 55.5 | 8.6 |
| JP3 | D1 TX | 13.2, 55.5 | 8.6 |
| P1 | D8-AREF | 13.8, 67.0 | 8.6 |
| P2 | D14-D21 | 60.6, 67.0 | 8.6 |
| P3 | 14 12 11 | 81.7, 67.0 | 8.6 |
| P4 | A0-A7 | 40.5, 9.1 | 8.6 |
| P5 | A8-A15 | 63.4, 9.1 | 8.6 |
| P6 | LUCI | 85.2, 9.1 | 8.6 |
| P7 | D30-D53 | 77.7, 51.6 | 8.6 |
| P8 | 3V3 GND | 4.1, 9.9 | 8.6 |
| P9 | GND 5V | 4.1, 3.8 | 8.6 |
| S1 | SENS1 | 92.8, 62.4 | 8.6 |
| S2 | SENS2 | 92.8, 49.7 | 8.6 |
| S3 | SENS3 | 92.8, 37.0 | 8.6 |
| S4 | SENS4 | 92.8, 24.1 | 8.6 |
| D2 | LED 3mm | 44.1, 3.0 | 8.3 |
| D3 | LED 3mm | 49.5, 3.0 | 8.3 |
| J7 | FR DX AV | 69.5, 2.4 | 7.0 |
| J8 | FR DX DIE | 85.5, 2.4 | 7.0 |
| C4 | 100uF 16V | 66.6, 47.0 | 6.3 |
| J1 | FARI SX | 13.0, 72.0 | 6.1 |
| J2 | FARI DX | 28.0, 72.0 | 6.1 |
| J3 | FRENI SX | 43.0, 72.0 | 6.1 |
| J4 | FRENI DX | 58.0, 72.0 | 6.1 |
| J5 | FR SX AV | 73.0, 72.0 | 6.1 |
| J6 | FR SX DIE | 88.0, 72.0 | 6.1 |
| SW1 | START | 19.0, 36.8 | 4.3 |
| SW2 | RESET | 19.0, 29.1 | 4.3 |
| U1 | 74HC595 | 32.5, 50.0 | 4.0 |
| U2 | 74HC595 | 43.5, 50.0 | 4.0 |
| U3 | 74HC595 | 55.8, 50.0 | 4.0 |

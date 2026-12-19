# RC Car V4: documento di progetto

## Scopo

L'auto V2 si guida male: sterzo a scatti di 200 ms, velocità regolata da un potenziometro
sull'auto, programma che si blocca. La V4 la rende guidabile da un telefono Android, con
un'app propria, e riprogrammabile senza rifare l'elettronica.

## Obiettivi

- Guida fluida: gas e sterzo analogici, curve anche in movimento, rotazione sul posto.
- Limite di velocità scelto dall'app, mostrato sulla barra LED.
- Fari, stop in frenata, frecce sinistra/destra, quattro frecce, clacson.
- Stop davanti a un ostacolo (disattivabile), con distanze visibili nell'app.
- Motori fermi se per 500 ms non arriva un comando valido.

## Fuori ambito

Wi-Fi, fotoresistenza, guida autonoma, telecomando IR, nuovo PCB, nuovo driver motori.

## Hardware (invariato)

| Funzione | Pin Mega |
|---|---|
| HC-05 (`Serial`, 9600 baud) | 0, 1 |
| L298N `ENA`, `IN1`, `IN2`, `IN3`, `IN4`, `ENB` | 2, 3, 4, 5, 6, 7 |
| LED stato verde, rosso | 8, 9 |
| Buzzer | 10 |
| 74HC595 luci: clock, latch, data | 14, 15, 16 |
| 74HC595 barra: data, latch, clock | 17, 18, 19 |
| HC-SR04 1: trig, echo | 22, 23 |
| HC-SR04 2: trig, echo | 24, 25 |

Da verificare sull'auto, con uno sketch di prova, prima di fidarsi:

- quale uscita `IN` muove quale lato e in quale verso;
- quale bit dei 74HC595 accende quale LED;
- quale dei due sensori frontali è a sinistra e quale a destra;
- presenza di un partitore a 3,3 V sul pin RX dell'HC-05;
- tensione massima dei motori.

## Architettura

Telefono (app Kotlin) ⇄ Bluetooth Classic SPP ⇄ HC-05 ⇄ Arduino Mega.

### Protocollo

Righe ASCII terminate da `\n`.

Telefono → auto, ogni 100 ms, stato completo (nessun comando "a interruttore"):

`C,<gas>,<sterzo>,<limite>,<flag>`

- `gas`, `sterzo`: da -100 a 100 (positivo = avanti, destra)
- `limite`: da 0 a 100
- `flag`: 1 fari, 2 freccia sinistra, 4 freccia destra, 8 clacson, 16 stop ostacoli

Auto → telefono, ogni 200 ms:

`S,<sinistro_cm>,<destro_cm>,<bloccata>`

Distanza 0 = nessun eco. `bloccata` = 1 se il gas in avanti è annullato da un ostacolo. I due sensori sono entrambi frontali: retromarcia e rotazione sul posto non vengono mai bloccate.

### Mescolamento sterzo

`sinistra = gas + sterzo`, `destra = gas - sterzo`. Se un valore supera 100 si riducono
entrambi in proporzione. Poi si applica il limite. Un valore diverso da zero viene mappato
tra il PWM minimo (sotto il quale i motori non partono) e 255.

### Firmware

Un solo `loop` senza `delay`. Unica attesa: `pulseIn` con timeout di 6 ms (circa 1 m),
un sensore ogni 60 ms. La logica pura (lettura righe, mescolamento) sta in `logic.h`,
separata dai pin, così si prova sul PC o sulla scheda.

### App

Schermata unica in orizzontale: scelta del dispositivo accoppiato, gas a sinistra, sterzo
a destra, slider del limite, pulsanti luci, clacson, stop ostacoli, distanze. In secondo
piano l'app smette di trasmettere, quindi l'auto si ferma.

## Approcci considerati

| App | Pro | Contro |
|---|---|---|
| App pronta | nessun codice | funzioni e grafica limitate |
| MIT App Inventor | a blocchi | joystick e multitocco deboli |
| **Kotlin nativa (scelta)** | controllo completo | richiede Android Studio |

Si procede in due passi: firmware provato con un'app pronta o un terminale, poi l'app.

## Scelte lasciate a chi implementa

Grafica dell'app, valore del PWM minimo (tarato sull'auto), soglia ostacolo (parte da 20 cm).

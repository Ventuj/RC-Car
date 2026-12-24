# Shield V3 per Arduino Mega: documento di progetto

## Scopo

La scheda attuale (V2) ha due soli 74HC595, nessuna resistenza sui LED (aggiunte a mano sui
cavi) e porta i 5 V dell'L298N su VIN. La V3 integra le 24 uscite LED con le resistenze e
corregge i difetti, per eliminare i fili volanti.

## Fuori ambito

ESP8266 e Wi-Fi, nuovo driver motori, modifiche all'app Android, nuove schedine LED,
ordine della scheda.

## Uscite LED (deciso dall'utente)

Otto connettori JST-XH a 90° da 5 poli (sei a 90° sul bordo alto, sporgenti; le frecce destre verticali, B5B-XH-A, dentro il
contorno sul bordo basso): pin 1-4 = LED 1-4, pin 5 =
negativo comune. Pin 1 a destra. Schema in `V5/pcb/schema-v3.pdf`, misure in `V5/pcb/MISURE.md`.

| 74HC595 | Connettore | Uscite | Resistenze |
|---|---|---|---|
| U1 | J1 fari sinistro | Q0-Q3 | 4 x 470 Ω |
| U1 | J2 fari destro | Q4-Q7 | 4 x 470 Ω |
| U2 | J3 freni sinistro | Q0-Q3 | 4 x 470 Ω |
| U2 | J4 freni destro | Q4-Q7 | 4 x 470 Ω |
| U3 | J5 frecce sinistra davanti, J6 frecce sinistra dietro | Q0-Q3 | 8 x 1 kΩ |
| U3 | J7 frecce destra davanti, J8 frecce destra dietro | Q4-Q7 | 8 x 1 kΩ |

Ogni LED ha la sua resistenza, anche quando due LED condividono l'uscita. U1, U2, U3 in
cascata sui pin 14 (clock), 15 (latch), 16 (data). Niente condensatori ceramici (scelta
dell'utente); resta C4 da 100 uF sul 5 V.

L'ordine dei pin segue la schedina LED esistente (comune sull'ultimo pin). Le resistenze
da 330 Ω saldate sui cavi vanno tolte o ponticellate, altrimenti si sommano.

## Barra LED (deciso dall'utente)

Resta quella attuale, fuori scheda. Connettore J9 a 5 poli: data (17), latch (18),
clock (19), 5 V, GND.

## Alimentazione

- Morsetto a 2 poli: batteria (12 V, GND). Deciso dall'utente: niente XT60.
- Verso l'L298N i cavi esistenti, gia' provati (richiesta dell'utente): connettore a 3 poli
  `5V - +` e connettore a 6 poli `ENB IN4 IN3 IN2 IN1 ENA`, stessi fori e stesso ordine della V2.
- Niente interruttore sulla scheda (deciso dall'utente): va sul filo della batteria.
- Fusibile da 5 A in portafusibile sul 12 V, prima del connettore `5V - +`.
- I 5 V dell'L298N passano da un ponticello a 2 pin e vanno al pin **5V** del Mega, a
  sensori, HC-05 e 74HC595. Il ponticello si toglie quando si collega l'USB.
- VIN non collegato.
- Un elettrolitico da 100 µF sui 5 V.

## Il resto (richiesta dell'utente: come la V2)

- Tutto ciò che era sulla V2 sta nelle stesse posizioni: pin di scorta del Mega, blocco
  3V3/GND/5V, sensori, HC-05, buzzer, LED RGB e di stato (in vista, non sotto l'L298N),
  pulsanti, fotoresistenza, "Luci", connettori dell'L298N.
- Contorno con angoli tondi e le due scanalature della V2 sul lato USB.
- Tolti: ESP8266, selettore Wi-Fi/Blue (al suo posto i ponticelli D0 e D1), XT60 e
  interruttore (al loro posto il morsetto a 2 poli).
- HC-05: partitore sul suo RX, 1 kΩ in serie e 2 kΩ verso GND.

## Scheda

Solo componenti a foro passante, 2 strati, adatta a JLCPCB. 94,5 x 74 mm (richiesta dell'utente:
sotto 10 x 10 cm e il più stretta possibile): 74HC595 e resistenze al centro, sotto il modulo
L298N, che va montato con uno stacco di almeno 10 mm. JST a 90° sporgenti solo in alto.

## Approcci considerati

| Approccio | Pro | Contro |
|---|---|---|
| Disegno dell'utente in EasyEDA su tabella | niente da installare | lavoro manuale, errori di trascrizione |
| **KiCad generato da script + Freerouting (scelto)** | controllo errori automatico, ripetibile | da installare; aspetto diverso dalla V2 |
| Gerber generati da script proprio | niente da installare | nessun controllo affidabile |

## Consegna

- `V5/pcb/`: script generatore, progetto KiCad, Gerber zippati, elenco componenti.
- Controllo regole (DRC) senza errori e confronto automatico dei collegamenti della
  scheda con le tabelle di questo documento.
- Firmware adattato (`V4/RCCar`, `V4/HwTest`): tre registri, frecce sul terzo, fari sul
  primo, freni sul secondo. Si attiva con `#define SHIELD_V3` (spento di default, così l'auto con la
  scheda V2 continua a funzionare).

## Da confermare prima dell'ordine

- Ordine dei pin del modulo barra LED.
- Spazio nella scocca stampata: la piastra superiore sta sopra il Mega; una scheda più
  grande, con morsetti e fusibile, va verificata su ingombri e altezze.
- Buzzer piezoelettrico (se magnetico serve un transistor).
- Passo e piedinatura di buzzer, pulsanti e portafusibile rispetto ai pezzi che si comprano.

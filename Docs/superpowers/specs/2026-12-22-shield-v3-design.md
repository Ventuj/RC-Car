# Shield V3 per Arduino Mega: documento di progetto

## Scopo

La scheda attuale (V2) ha due soli 74HC595, nessuna resistenza sui LED (aggiunte a mano sui
cavi) e porta i 5 V dell'L298N su VIN. La V3 integra le 24 uscite LED con le resistenze e
corregge i difetti, per eliminare i fili volanti.

## Fuori ambito

ESP8266 e Wi-Fi, nuovo driver motori, modifiche all'app Android, nuove schedine LED,
ordine della scheda.

## Uscite LED (deciso dall'utente)

Otto connettori da 5 poli: pin 1-4 = LED 1-4, pin 5 = negativo comune.

| 74HC595 | Connettore | Uscite | Resistenze |
|---|---|---|---|
| U1 | J1 fari sinistro | Q0-Q3 | 4 x 470 Ω |
| U1 | J2 fari destro | Q4-Q7 | 4 x 470 Ω |
| U2 | J3 freni sinistro | Q0-Q3 | 4 x 470 Ω |
| U2 | J4 freni destro | Q4-Q7 | 4 x 470 Ω |
| U3 | J5 frecce sinistra davanti, J6 frecce sinistra dietro | Q0-Q3 | 8 x 1 kΩ |
| U3 | J7 frecce destra davanti, J8 frecce destra dietro | Q4-Q7 | 8 x 1 kΩ |

Ogni LED ha la sua resistenza, anche quando due LED condividono l'uscita. U1, U2, U3 in
cascata sui pin 14 (clock), 15 (latch), 16 (data). Un 100 nF per chip.

L'ordine dei pin segue la schedina LED esistente (comune sull'ultimo pin). Le resistenze
da 330 Ω saldate sui cavi vanno tolte o ponticellate, altrimenti si sommano.

## Barra LED (deciso dall'utente)

Resta quella attuale, fuori scheda. Connettore J9 a 5 poli: data (17), latch (18),
clock (19), 5 V, GND.

## Alimentazione

- Morsetto a 2 poli: batteria (12 V, GND). Deciso dall'utente: niente XT60.
- Morsetto a 3 poli verso l'L298N: 12 V (uscita), GND, 5 V (ingresso).
- Niente interruttore sulla scheda (deciso dall'utente): va sul filo della batteria.
- Fusibile da 5 A in portafusibile sul 12 V, prima del morsetto L298N.
- I 5 V dell'L298N passano da un ponticello a 2 pin e vanno al pin **5V** del Mega, a
  sensori, HC-05 e 74HC595. Il ponticello si toglie quando si collega l'USB.
- VIN non collegato.
- Un elettrolitico da 100 µF sui 5 V.

## Il resto

| Cosa | Scelta | Di chi |
|---|---|---|
| HC-05 | partitore sul suo RX: 1 kΩ in serie, 2 kΩ verso GND | approvato |
| Programmazione | due ponticelli su D0 e D1 al posto del selettore Wi-Fi/Blue | proposta |
| ESP8266 | rimosso | approvato |
| 4 connettori HC-SR04 (22-29) | come V2 | proposta |
| Buzzer (D10), LED RGB (D8, D9), LED di stato (5 V, D13) | come V2 | proposta |
| Fotoresistenza (A1), pulsante (A0), reset | come V2 | proposta |
| Uscite L298N (D2-D7) | connettore a 6 poli | proposta |
| File di basette di ripetizione (D30-D53, 3V/GND/5V) e connettore "Luci" (D11, D12) | rimossi per fare spazio; restano D11, D12, D20, D21, 3V3, 5V, GND su un piccolo connettore | proposta |

## Scheda

Solo componenti a foro passante, 2 strati, adatta a JLCPCB. Posizione dei pin del Mega
ricavata dai fori dei Gerber V2. Dimensione: la minore che contiene tutto; può superare la
V2. Nomi di connettori e pin scritti in serigrafia.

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

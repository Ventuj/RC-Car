# Scocca stampata in 3D (PLA)

Modello sorgente: artefatto "RC Car - supporto batteria" (3D Builds). Gli STL qui sono già orientati per la stampa.

| File | Quantità | Note |
|---|---|---|
| `piastra-inferiore-rear.stl` | 1 | metà posteriore, 157 x 149,5 mm; fori per la culla |
| `piastra-inferiore-front.stl` | 1 | metà davanti, con 6 colonnine per Arduino Mega |
| `piastra-superiore-rear.stl` | 1 | metà posteriore, con finestra per la batteria |
| `piastra-superiore-front.stl` | 1 | metà davanti, con foro 46 x 46 mm per l'L298N |
| `frontale-con-sensori-e-led.stl` | 2 | anteriore e posteriore, uguali; stampato sul lato lungo; 3 viti M3 sopra e 3 sotto (2 laterali, 1 centrale) |
| `telaio-giunzione.stl` | 1 | unisce le piastre; fascia superiore sul piano, con supporti sotto alette e piedi; riempimento 40-50%, 4-5 pareti; 4 viti M3 per lato sotto |
| `culla-batteria-lipo-3s.stl` | 1 | LiPo 3S 108 x 35,6 x 28,2 mm |
| `sportello-batteria.stl` | 1 | coperchio della finestra batteria |
| `staffa-motore.stl` | 8 | supporto motore (modello `Component/Riparazione.stl` con gambo allungato di 1,3 mm); stampata sdraiata sul fianco |

Viti e bussole a caldo in ottone:

- M3 (foro bussola Ø4 mm): frontali, telaio di giunzione, blocchi sotto la piastra superiore (sportello).
- M2,5 (foro bussola Ø3,4 mm): orecchie della culla e colonnine Arduino.

Stampa con brim 6-8 mm e primo strato lento. Il PLA si ammorbidisce a circa 55-60 °C: tenere lontano da motori e controller.

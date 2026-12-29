# BatterWatch

Wokwi simulation: https://wokwi.com/projects/484623718620176385
An ESP32 that watches dosa/idli batter ferment overnight. It measures how far the batter has risen and the surrounding temperature and humidity, alerts when ready, and publishes over MQTT. If the network drops, readings are queued and sent later with their original measurement time.

## Task requirements
| Requirement | How it is met |
|---|---|
| Data over Wi-Fi/MQTT | JSON published to `.../data` |
| Reconnect logic | Non-blocking retries with backoff, up to 30 s |
| Offline buffering | 720-reading ring buffer; removed only after the receiver acknowledges |

## Wiring (ESP32)
| Part | Pin |
|---|---|
| DHT22 data | GPIO15 (VCC 3V3) |
| HC-SR04 TRIG / ECHO | GPIO5 / GPIO18 (VCC 5V) |
| LED + 220 ohm | GPIO2 |
| Buzzer | GPIO4 |
| Outage button | GPIO19 to GND |

On real hardware, put a voltage divider on ECHO (1k in series, 2k to GND), because it outputs 5 V.

## Steps (free, in the Wokwi simulator)
1. Go to wokwi.com and create a new ESP32 project.
2. Replace `sketch.ino` and `diagram.json` with these files. Add a `libraries.txt` tab with the two library names.
3. Change `change-me-7391` to something unique in both `sketch.ino` and `receiver.py`.
4. On your computer: `pip install paho-mqtt`, then `python receiver.py`.
5. Start the simulation. The distance is preset to 12 cm; check this by clicking the HC-SR04.
6. Confirm the serial monitor shows `MQTT connected` and `Ack`, and the receiver prints rows.

## Tests to record
1. **Outage:** press the red button, wait 40 s, and watch `queued` grow. Press it again. It reconnects and sends the backlog; the rows show a large `age`.
2. **Receiver down:** stop `receiver.py` for 30 s, then restart it. The queued readings arrive.
3. **Ready alert:** change the distance to 7 cm. Rise reaches about 63%, the LED lights and the buzzer sounds.

## Evidence
Add to an `evidence/` folder: screenshots of the serial monitor and receiver during test 1, `readings.csv`, a 1-2 minute screen recording, and your Wokwi project link.

## Submit
1. Create a public GitHub repo named `batterwatch`.
2. Upload all files and the `evidence/` folder.
3. Paste the repo link into "Link to your work".

## Limitations
- The queue is in RAM, so a reset or power cut loses unsent readings.
- The public broker is open to anyone and unencrypted; send no private data.
- The outage button simulates a network drop.
- Steam and condensation can disturb a real ultrasonic sensor. Mount it well above the batter and keep it dry.
- `READY_RISE` (60%) is a starting guess; tune it to your batter.

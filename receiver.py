import csv, json, os
from datetime import datetime, timedelta
import paho.mqtt.client as mqtt

BASE = "batterwatch/Axjjxu-4826"   # same as in sketch.ino
FILE = "readings.csv"
seen = set()

if os.path.exists(FILE):
    with open(FILE) as f:
        seen = {(int(r["boot"]), int(r["seq"])) for r in csv.DictReader(f)}
else:
    with open(FILE, "w", newline="") as f:
        csv.writer(f).writerow(["measured_at", "received_at", "boot", "seq", "temp", "hum", "rise"])

def on_connect(client, userdata, flags, reason, props):
    client.subscribe(BASE + "/data")
    print("Listening...")

def on_message(client, userdata, msg):
    try:
        d = json.loads(msg.payload)
        key = (int(d["boot"]), int(d["seq"]))
        now = datetime.now()
        if key not in seen:
            measured = now - timedelta(seconds=d["age"])
            with open(FILE, "a", newline="") as f:
                csv.writer(f).writerow([measured.isoformat(timespec="seconds"),
                    now.isoformat(timespec="seconds"), *key, d["temp"], d["hum"], d["rise"]])
            seen.add(key)
            print(f"seq {key[1]} age {d['age']}s temp {d['temp']} rise {d['rise']}%")
        client.publish(BASE + "/ack", f"{key[0]}:{key[1]}")
    except (ValueError, KeyError, TypeError) as e:
        print("Ignored bad message:", e)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.hivemq.com", 1883)
client.loop_forever()

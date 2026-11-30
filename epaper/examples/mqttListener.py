import paho.mqtt.client as mqtt

HOST = "192.168.100.13"
PORT = 20183
TOPIC = "team2/building/conference_room_1/air"


def process_temperature(topic: str, payload: str) -> None:
    """Custom method executed whenever a new message arrives."""
    print(f"Running handler for {topic} -> Value: {payload}")


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker")
        # Subscribe inside on_connect so subscriptions renew automatically on reconnect
        client.subscribe(TOPIC)
    else:
        print(f"Connection failed: {reason_code}")


def on_message(client, userdata, msg):
    payload = msg.payload.decode("utf-8")
    process_temperature(msg.topic, payload)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect(HOST, PORT, keepalive=60)

# Blocks the main thread and continuously listens for messages
client.loop_forever()
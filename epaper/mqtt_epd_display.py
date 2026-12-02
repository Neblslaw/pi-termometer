#!/usr/bin/python
# -*- coding:utf-8 -*-
import sys
import os
import paho.mqtt.client as mqtt

picdir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'pic')
libdir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'lib')
if os.path.exists(libdir):
    sys.path.append(libdir)

from waveshare_epd import epd3in0g
from PIL import Image, ImageDraw, ImageFont

import logging
logging.basicConfig(level=logging.DEBUG)

READS_PER_DISPLAY = 60

HOST = "192.168.100.13"
PORT = 20183
TOPIC = "team2/building/conference_room_1/air"


class Screen:
    def __init__(self):
        self.epd = epd3in0g.EPD()
        self.epd.init()
        self.epd.Clear()
        self.font = ImageFont.truetype(os.path.join(picdir, 'Font.ttc'), 24)
        self.data_buffer = []

    def clear(self):
        self.epd.init()
        self.epd.Clear()

    def exit(self):
        self.epd.init()
        self.epd.Clear()
        self.epd.sleep()

    # wyświetla wartości odczytane na ekranie w formie tabeli
    def draw(self, data):
        self.epd.init()
        width, height = self.epd.height, self.epd.width

        Himage = Image.new('RGB', (width, height), self.epd.WHITE)
        draw = ImageDraw.Draw(Himage)

        rows = [
            ("eCO2", f"{data['eCO2']} ppm"),
            ("TVOC", f"{data['TVOC']} ppb"),
            ("Temp", f"{data['temp']:.1f} °C"),
            ("Humidity", f"{data['humidity']:.1f} %"),
        ]

        margin = 6
        row_height = (height - 2 * margin) // len(rows)
        table_top = margin
        table_bottom = table_top + row_height * len(rows)
        table_left = margin
        table_right = width - margin
        col_split = int(width * 0.45)

        draw.rectangle([(table_left, table_top), (table_right, table_bottom)], outline=self.epd.BLACK, width=2)
        draw.line([(col_split, table_top), (col_split, table_bottom)], fill=self.epd.BLACK, width=2)

        for idx, (label, value) in enumerate(rows):
            y_top = table_top + idx * row_height
            if idx > 0:
                draw.line([(table_left, y_top), (table_right, y_top)], fill=self.epd.BLACK, width=1)

            bbox = draw.textbbox((0, 0), label, font=self.font)
            text_height = bbox[3] - bbox[1]
            text_y = y_top + (row_height - text_height) // 2 - bbox[1]

            draw.text((table_left + 10, text_y), label, font=self.font, fill=self.epd.BLACK)
            draw.text((col_split + 10, text_y), value, font=self.font, fill=self.epd.BLACK)

        Himage = Himage.rotate(90, expand=True)

        self.epd.display(self.epd.getbuffer(Himage))
        self.epd.sleep()


# zapisuje każdy odczyt, w przypadku gdy jest co READS_PER_DISPLAY (60) odczyt wyświetla go na ekranie
def process_temperature(topic: str, payload: str) -> None:
    import json
    try:
        value = json.loads(payload)
        screen.data_buffer.append(value)
        if len(screen.data_buffer) >= READS_PER_DISPLAY:
            latest = screen.data_buffer[-1]
            screen.draw(latest)
            screen.data_buffer = []
    except json.JSONDecodeError:
        pass


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker")
        client.subscribe(TOPIC)
    else:
        print(f"Connection failed: {reason_code}")


# funkcja wywoływana dla każdej wiadomości odebranej z serwera mqtt
def on_message(client, userdata, msg):
    payload = msg.payload.decode("utf-8")
    process_temperature(msg.topic, payload)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

screen = Screen()

client.connect(HOST, PORT, keepalive=60)

try:
    client.loop_forever()
except KeyboardInterrupt:
    screen.exit()
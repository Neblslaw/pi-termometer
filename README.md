
```bash
cd ~/Desktop
git clone https://github.com/Neblslaw/pi-termometer.git
cd pi-termometer
python3 -m venv --system-site-packages venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

```bash
cd ~/Desktop/pi-termometer/epaper
source venv/bin/activate
python mqtt_edp_display.py
```
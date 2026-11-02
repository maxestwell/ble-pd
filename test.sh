python - <<'PY'
import time
from pythonosc.udp_client import SimpleUDPClient

osc = SimpleUDPClient("127.0.0.1", 8000)

# Triangle-wave RSSI values
values = [-90, -80, -70, -60, -50, -40, -30, -20,
          -30, -40, -50, -60, -70, -80]

# Different starting positions for each node
offsets = [0, 3, 7, 10]

step = 0

try:
    while True:
        for node in range(1, 5):
            index = (step + offsets[node - 1]) % len(values)
            rssi = values[index]

            osc.send_message(f"/node/{node}", rssi)

            print(f"NODE {node} | RSSI: {rssi} dBm")

        print("------------------------")

        step += 1
        time.sleep(1)

except KeyboardInterrupt:
    print("\nSimulation stopped")
PY
import asyncio
from collections import defaultdict, deque

from bleak import BleakScanner
from pythonosc.udp_client import SimpleUDPClient

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

NODE_PREFIX = "/node/"

OSC_HOST = "127.0.0.1"
OSC_PORT = 8000

MEDIAN_WINDOW = 3
EMA_ALPHA = 0.15
MAX_STEP = 1


# --------------------------------------------------
# OSC
# --------------------------------------------------

osc = SimpleUDPClient(OSC_HOST, OSC_PORT)


# --------------------------------------------------
# RSSI FILTERING
# --------------------------------------------------

rssi_history = defaultdict(lambda: deque(maxlen=MEDIAN_WINDOW))

filtered_rssi_values = {}


def filter_rssi(node_name, rssi):
    history = rssi_history[node_name]
    history.append(rssi)

    median = sorted(history)[len(history) // 2]

    if node_name not in filtered_rssi_values:
        filtered_rssi_values[node_name] = float(median)
        return filtered_rssi_values[node_name]

    previous = filtered_rssi_values[node_name]

    ema = previous + EMA_ALPHA * (median - previous)

    delta = ema - previous

    if delta > MAX_STEP:
        ema = previous + MAX_STEP
    elif delta < -MAX_STEP:
        ema = previous - MAX_STEP

    filtered_rssi_values[node_name] = ema

    return ema


# --------------------------------------------------
# BLE CALLBACK
# --------------------------------------------------


def ble_callback(device, advertisement_data):
    name = advertisement_data.local_name or device.name

    if not name or not name.startswith(NODE_PREFIX):
        return

    rssi = advertisement_data.rssi
    filtered = round(filter_rssi(name, rssi), 1)

    # Use the BLE name directly as the OSC address.
    osc.send_message(name, filtered)

    print(f"{name} | " f"Raw: {rssi:>4} dBm | " f"Filtered: {filtered:>5.1f} dBm")


# --------------------------------------------------
# MAIN
# --------------------------------------------------


async def main():
    print("Starting BLE scanner")
    print(f"Sending OSC to {OSC_HOST}:{OSC_PORT}")
    print(f"Scanning for devices beginning with {NODE_PREFIX}")

    async with BleakScanner(ble_callback):
        print("BLE scanner running")

        await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nScanner stopped")

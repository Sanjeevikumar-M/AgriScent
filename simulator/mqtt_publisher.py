import time
import json
import argparse
import urllib.request
import urllib.error
import paho.mqtt.client as mqtt
from simulator.sensor_simulator import SensorSimulator

def run_publisher():
    parser = argparse.ArgumentParser(description="AgriScent IoT Hardware Telemetry Simulator")
    parser.add_argument("--broker", type=str, default="localhost", help="MQTT Broker hostname")
    parser.add_argument("--port", type=int, default=1883, help="MQTT Broker port")
    parser.add_argument("--scenario", type=str, default="healthy", choices=["healthy", "early_stress", "disease", "pest", "drought", "recovery"])
    parser.add_argument("--interval", type=float, default=5.0, help="Publish interval in seconds")
    parser.add_argument("--device-id", type=str, default="AGRI-ESP32-001", help="Device identifier")
    parser.add_argument("--data-source", type=str, default="SIMULATED", help="Data source tag")

    args = parser.parse_args()

    sim = SensorSimulator(device_id=args.device_id)
    topic = f"agriscent/device/{args.device_id}/telemetry"
    http_url = "http://localhost:8000/api/v1/sensors/telemetry"

    mqtt_connected = False
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"simulator_{args.device_id}")
    except Exception:
        client = mqtt.Client(client_id=f"simulator_{args.device_id}")

    print(f"[INFO] Connecting AgriScent Simulator to MQTT Broker at {args.broker}:{args.port}...", flush=True)
    try:
        client.connect(args.broker, args.port, keepalive=60)
        client.loop_start()
        mqtt_connected = True
        print(f"[OK] Connected to MQTT Broker! Publishing telemetry for Device '{args.device_id}' [Scenario: {args.scenario.upper()}] every {args.interval}s...", flush=True)
    except Exception:
        print(f"[INFO] MQTT Broker at {args.broker}:{args.port} not reachable. Falling back to HTTP REST stream ({http_url})...", flush=True)
        print(f"[OK] Active! Publishing telemetry for Device '{args.device_id}' [Scenario: {args.scenario.upper()}] via HTTP REST every {args.interval}s...", flush=True)

    try:
        while True:
            packet = sim.generate_reading(scenario_name=args.scenario, data_source=args.data_source)
            payload_str = json.dumps(packet)

            if mqtt_connected:
                client.publish(topic, payload_str)
                print(f"[MQTT] Published to {topic} -> MQ3: {packet['sensors']['mq3']} | Temp: {packet['environment']['temperature']}C", flush=True)
            else:
                try:
                    req = urllib.request.Request(
                        http_url,
                        data=payload_str.encode('utf-8'),
                        headers={'Content-Type': 'application/json'}
                    )
                    with urllib.request.urlopen(req) as response:
                        if response.status == 200:
                            print(f"[HTTP] Telemetry sent -> MQ3: {packet['sensors']['mq3']} | Temp: {packet['environment']['temperature']}C | Scenario: {args.scenario.upper()}", flush=True)
                except Exception as http_err:
                    print(f"[WARN] Could not post telemetry to Backend ({http_url}): {http_err}. Is backend running on port 8000?", flush=True)

            time.sleep(args.interval)

    except KeyboardInterrupt:
        print("\nStopping simulator...")
        if mqtt_connected:
            client.loop_stop()
            client.disconnect()

if __name__ == "__main__":
    run_publisher()

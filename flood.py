import serial
import time
import ollama
from datetime import datetime

# -----------------------------
# ESP32 CONNECTION
# -----------------------------

esp32 = serial.Serial("COM7", 115200, timeout=1)

time.sleep(2)

print("Smart Flood Monitoring System")
print("Waiting for sensor data...\n")

# Store exactly 10 readings
readings = []

# Count total readings
reading_count = 0

while True:

    try:

        # -----------------------------
        # COLLECT 10 READINGS
        # -----------------------------

        while len(readings) < 10:

            data = esp32.readline().decode().strip()

            if not data:
                continue

            # Ignore startup messages
            if "," not in data:
                print(data)
                continue

            # -----------------------------
            # GET DISTANCE AND STATUS
            # -----------------------------

            distance_text, status = data.split(",", 1)

            distance = float(distance_text)

            # -----------------------------
            # TIMESTAMP
            # -----------------------------

            timestamp = datetime.now().strftime("%H:%M:%S")

            # -----------------------------
            # STORE READING
            # -----------------------------

            reading = {
                "time": timestamp,
                "distance": distance,
                "status": status
            }

            readings.append(reading)

            reading_count += 1

            # -----------------------------
            # DISPLAY CURRENT READING
            # -----------------------------

            print("--------------------------------")
            print("Reading:", len(readings), "/ 10")
            print("Time:", timestamp)
            print("Distance:", distance, "cm")
            print("Status:", status)

        # =================================================
        # 10 READINGS ARE NOW COMPLETE
        # THESE READINGS ARE FIXED / STATIC
        # =================================================

        print("\n================================")
        print("10 READINGS COLLECTED")
        print("These readings are now FIXED.")
        print("================================")

        print("\nFixed Sensor Readings:")

        for r in readings:
            print(
                r["time"],
                "|",
                r["distance"],
                "cm |",
                r["status"]
            )

        # -----------------------------
        # CREATE STATIC DATA FOR AI
        # -----------------------------

        fixed_readings = readings.copy()

        reading_history = ""

        for r in fixed_readings:
            reading_history += (
                f"Time: {r['time']} | "
                f"Distance: {r['distance']} cm | "
                f"Status: {r['status']}\n"
            )

        # Get status from the LAST reading
        current_status = fixed_readings[-1]["status"]

        # =================================================
        # GENAI
        # =================================================

        prompt = f"""
You are a simple flood monitoring assistant.

The ESP32 has already decided the condition.
Do not change or recalculate the condition.

ESP32 conditions:

NORMAL = distance greater than 8 cm
WARNING = distance between 4 cm and 8 cm
FLOOD RISK = distance 4 cm or less

The following are exactly 10 fixed sensor readings collected
from the system:

{reading_history}

The current ESP32 status from the latest reading is:

{current_status}

Analyze ONLY these 10 fixed readings.

Generate a short, friendly message in 2 or 3 sentences.

Use very simple English that a common person can easily understand.

Explain:
- whether the water level is stable or rising
- the current condition
- whether monitoring or immediate attention is needed

If the current status is NORMAL:
Say that the water level is safe and normal monitoring can continue.

If the current status is WARNING:
Say that the water level is rising and careful monitoring is needed.

If the current status is FLOOD RISK:
Say that the water level is very high and immediate attention is needed.

IMPORTANT:
- Do not change the ESP32 status.
- Do not invent any values.
- Do not use technical words.
- Do not mention Python, Ollama, Llama, or programming.
- Use only the 10 readings provided above.
"""

        print("\nSending the 10 fixed readings to Llama 3.2...")

        start_time = time.time()

        response = ollama.chat(
            model="llama3.2",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        end_time = time.time()

        # -----------------------------
        # DISPLAY GENAI MESSAGE
        # -----------------------------

        print("\n================================")
        print("       GENAI ALERT")
        print("================================")

        print(response["message"]["content"])

        print("================================")

        print(
            f"AI response time: "
            f"{end_time - start_time:.2f} seconds"
        )

        # =================================================
        # REMOVE OLD BATCH
        # =================================================

        readings = []

        print("\nOld 10 readings completed.")
        print("Starting a NEW set of 10 readings...\n")

        # Clear readings that arrived while AI was responding
        esp32.reset_input_buffer()

    except ValueError:
        print("Invalid sensor reading received.")

    except KeyboardInterrupt:
        print("\nMonitoring stopped.")
        esp32.close()
        break

    except Exception as e:
        print("Error:", e)
import json
import random
import time
from uagents import Agent, Context, Model

# 1. Define the Data Models for IoT Telemetry
class ForensicTelemetry(Model):
    device_id: str
    timestamp: int
    cold_chain_temp: float
    voc_levels: float  # Volatile Organic Compounds for Arson
    last_rfid_ping: str
    system_integrity: str

# 2. Initialize the IoT Evidence Agent
# The seed ensures the agent has a consistent address on the Fetch.ai/ASI network
iot_forensic_agent = Agent(
    name="iot_forensic_witness", 
    seed="audit_ally_iot_witness_2026",
    port=8001,
    endpoint=["http://127.0.0.1:8001/submit"]
)

print(f"📡 IoT Forensic Agent initialized with address: {iot_forensic_agent.address}")

# 3. Simulation Logic (Hardcoded with slight random variance for "live" feel)
def generate_simulated_telemetry():
    """
    Simulates high-precision forensic sensors.
    Cold Chain: Target < 4.0C for DNA preservation.
    VOC: Target < 50ppm for arson baseline.
    """
    return {
        "device_id": "ASI-IOT-NBI-001",
        "timestamp": int(time.time()),
        "cold_chain_temp": round(random.uniform(3.6, 3.9), 2),
        "voc_levels": round(random.uniform(10.5, 12.2), 1),
        "last_rfid_ping": "Lab_Intake_Zone_B",
        "system_integrity": "SECURE",
        "network": "ASI DevNet (uAgents)"
    }

# 4. Periodic Task: Broadcast and Log Telemetry
@iot_forensic_agent.on_interval(period=5.0)
async def monitor_environment(ctx: Context):
    # Generate the simulated data
    telemetry_data = generate_simulated_telemetry()
    
    # Log to the terminal so the judges see "activity" during the demo
    ctx.logger.info(f"✨ Telemetry Broadcast: Temp {telemetry_data['cold_chain_temp']}°C | RFID: {telemetry_data['last_rfid_ping']}")

    # Write to a JSON file that the Flask app (app.py) will read
    # This acts as a "Local Digital Twin" for the React UI
    try:
        with open("iot_state.json", "w") as f:
            json.dump(telemetry_data, f)
    except Exception as e:
        ctx.logger.error(f"Failed to write IoT state: {e}")

# 5. Handle Startup
@iot_forensic_agent.on_event("startup")
async def introduce(ctx: Context):
    ctx.logger.info("🚀 IoT Forensic Witness Agent is now online and monitoring evidence...")

if __name__ == "__main__":
    iot_forensic_agent.run()
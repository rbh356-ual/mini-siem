import json
import time
import random
from datetime import datetime
from kafka import KafkaProducer
from kafka.errors import NoBrokersAvailable

# ============================
# CONEXIÓN A KAFKA
# ============================
def connect_kafka():
    while True:
        try:
            print("Trying to connect to Kafka...")
            producer = KafkaProducer(
                bootstrap_servers="kafka:9093",
                value_serializer=lambda v: json.dumps(v).encode("utf-8")
            )
            print("Connected to Kafka!")
            return producer
        except NoBrokersAvailable:
            print("Kafka not ready, retrying in 3 seconds...")
            time.sleep(3)

producer = connect_kafka()

# ============================
# IPs REALISTAS
# ============================

# Tráfico normal
NORMAL_IPS = [
    "192.168.1.10", "192.168.1.15", "10.0.0.5",
    "172.16.0.22", "8.8.8.8", "1.1.1.1",
    "81.2.69.142", "51.38.48.32"
]

# IPs sospechosas (TOR, VPN, países de riesgo)
SUSPICIOUS_IPS = [
    "185.220.101.1",   # TOR exit node
    "185.220.102.4",
    "103.27.124.1",    # Asia
    "175.45.176.1",    # Corea del Norte
    "5.160.14.1"       # Irán
]

# IP para ataques de fuerza bruta
BRUTE_FORCE_IP = "201.174.12.33"

# IP rotativa (ataques distribuidos)
ROTATING_IPS = [
    "45.33.32.156", "45.33.32.157", "45.33.32.158",
    "45.33.32.159", "45.33.32.160"
]

# ============================
# EVENTOS REALISTAS DE UN SIEM
# ============================

NORMAL_EVENTS = [
    "LOGIN_SUCCESS", "FILE_ACCESS", "HTTP_REQUEST",
    "VPN_CONNECTION", "CONFIG_CHANGE"
]

ATTACK_EVENTS = [
    "LOGIN_FAILED", "PORT_SCAN", "SQL_INJECTION",
    "DDOS", "MALWARE", "FIREWALL_BLOCK"
]

SEVERITIES = ["LOW", "MEDIUM", "HIGH"]

PROTOCOLS = ["TCP", "UDP", "ICMP"]
BROWSERS = ["Chrome", "Firefox", "Edge", "Safari"]
COUNTRIES = ["ES", "MX", "US", "FR", "DE", "BR", "CN", "RU"]

# ============================
# GENERADOR PROFESIONAL
# ============================

def generate_log():
    roll = random.random()

    # ============================
    # 1. Ataque de fuerza bruta
    # ============================
    if roll < 0.15:
        ip = BRUTE_FORCE_IP
        event = "LOGIN_FAILED"

    # ============================
    # 2. Ataques desde IPs sospechosas
    # ============================
    elif roll < 0.35:
        ip = random.choice(SUSPICIOUS_IPS)
        event = random.choice(ATTACK_EVENTS)

    # ============================
    # 3. Ataques distribuidos (IP rotativa)
    # ============================
    elif roll < 0.55:
        ip = random.choice(ROTATING_IPS)
        event = random.choice(ATTACK_EVENTS)

    # ============================
    # 4. Tráfico normal
    # ============================
    else:
        ip = random.choice(NORMAL_IPS)
        event = random.choice(NORMAL_EVENTS)

    # ============================
    # LOG COMPLETO
    # ============================

    log = {
        "src_ip": ip,
        "event_type": event,
        "severity": random.choice(SEVERITIES),
        "timestamp": datetime.utcnow().isoformat(),

        # Campos útiles para ML
        "network_packet_size": random.randint(50, 1500),
        "login_attempts": random.randint(0, 5),
        "session_duration": random.randint(10, 600),
        "ip_reputation_score": round(random.uniform(0, 1), 2),
        "failed_logins": random.randint(0, 3),
        "unusual_time_access": 1 if datetime.utcnow().hour < 6 else 0,
        "hour_of_day": datetime.utcnow().hour,
        "is_high_risk_ip": 1 if ip in SUSPICIOUS_IPS else 0,
        "is_night": 1 if datetime.utcnow().hour < 6 else 0,
        "is_privileged_port": random.randint(0, 1),
        "protocol_type": random.choice(PROTOCOLS),
        "browser_type": random.choice(BROWSERS),
        "packet_size_category": random.choice(["SMALL", "MEDIUM", "LARGE"]),
        "country": random.choice(COUNTRIES),

        # Campo que tu modelo usa
        "is_attack_event": 1 if event in ATTACK_EVENTS else 0
    }

    return log

# ============================
# LOOP PRINCIPAL
# ============================

while True:
    log = generate_log()
    producer.send("logs", log)
    print("Sent:", log)

    # ============================
    # Ráfaga DDoS realista
    # ============================
    if log["event_type"] == "DDOS":
        for _ in range(random.randint(50, 120)):
            ddos_log = log.copy()
            ddos_log["event_type"] = "HTTP_REQUEST"
            ddos_log["timestamp"] = datetime.utcnow().isoformat()
            producer.send("logs", ddos_log)
            print("Sent:", ddos_log)

    time.sleep(0.4)
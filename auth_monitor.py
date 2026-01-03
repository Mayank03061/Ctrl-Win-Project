import time
import numpy as np
import tensorflow as tf
from collections import defaultdict
import matplotlib.pyplot as plt
import os
import joblib

# Load trained autoencoder model
model = tf.keras.models.load_model("secureauth_model.keras")

# Load the SAME scaler used during training
scaler = joblib.load("scaler.save")

# Store timestamps per IP (only for feature extraction, NOT rules)
login_attempts = defaultdict(list)

# Anomaly threshold (ML-driven, tunable)
ANOMALY_THRESHOLD = 0.08


def analyze_login(ip):
    """
    Called on every FAILED login attempt
    ML decides anomaly — no attempt or time rules
    """

    now = time.time()
    login_attempts[ip].append(now)

    # Need at least 2 points to compute behavior
    if len(login_attempts[ip]) <4:
        return {"is_attack": False}

    # Behavioral features (NOT rules)
    times = np.diff(login_attempts[ip])

    avg_gap = np.mean(times)
    std_gap = np.std(times)
    failures = len(login_attempts[ip])
    same_ip = 1

    features = np.array([[avg_gap, std_gap, failures, same_ip]])
    features_scaled = scaler.transform(features)

    # AUTOENCODER anomaly detection
    reconstructed = model.predict(features_scaled, verbose=0)
    reconstruction_error = np.mean(
        np.square(features_scaled - reconstructed)
    )

    is_attack = reconstruction_error > ANOMALY_THRESHOLD

    # Server-side artifact
    if is_attack:
        generate_attack_graph(ip, login_attempts[ip])
        print(f"🚨 Anomaly detected | IP={ip} | Error={reconstruction_error:.4f}")

    return {
        "is_attack": is_attack
    }


def generate_attack_graph(ip, timestamps):
    """
    SERVER-ONLY visualization (never sent to user)
    """

    if not os.path.exists("static"):
        os.mkdir("static")

    times = np.diff(timestamps)

    plt.figure()
    plt.plot(times, marker="o")
    plt.xlabel("Attempt Number")
    plt.ylabel("Time Gap (seconds)")
    plt.title("Detected Brute Force Attack Pattern")
    plt.grid(True)

    path = f"static/attack_{hash(ip)}.png"
    plt.savefig(path)
    plt.close()

    return path

def reset_ip(ip):
    if ip in login_attempts:
        del login_attempts[ip]

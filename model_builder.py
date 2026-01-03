import tensorflow as tf
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import joblib
import matplotlib.pyplot as plt

# Load authentication log data
logs = pd.read_csv("auth_logs.csv")

# IMPORTANT:
# Train ONLY on NORMAL behavior (label = 0)
normal_logs = logs[logs["label"] == 0].drop("label", axis=1)

# Normalize features
scaler = MinMaxScaler()
X_normal = scaler.fit_transform(normal_logs)

# Save scaler (CRITICAL)
joblib.dump(scaler, "scaler.save")

input_dim = X_normal.shape[1]

# Build AUTOENCODER
model = tf.keras.Sequential([
    tf.keras.layers.Dense(8, activation="relu", input_shape=(input_dim,)),
    tf.keras.layers.Dense(4, activation="relu"),
    tf.keras.layers.Dense(8, activation="relu"),
    tf.keras.layers.Dense(input_dim)
])

model.compile(
    optimizer="adam",
    loss="mse",
    metrics=["accuracy"]
)

print("🔄 Training Autoencoder on NORMAL login behavior...")

history= model.fit(
    X_normal,
    X_normal,
    epochs=40,
    batch_size=4,
    verbose=1
)

# Save model
model.save("secureauth_model.keras")
print("✅ Anomaly Detection Model Saved")


# Accuracy graph
plt.figure()
plt.plot(history.history["accuracy"])
plt.xlabel("Epoch")
plt.ylabel("Training Accuracy")
plt.title("SecureAuth Training Accuracy Progress")
plt.show()
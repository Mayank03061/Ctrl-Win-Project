from sklearn.preprocessing import MinMaxScaler
import joblib
import numpy as np

# Example training data (replace with your real training data)
# Each row = one sample, each column = one feature
data = np.array([
    [10, 200, 1, 50],
    [15, 300, 2, 60],
    [20, 400, 3, 70],
    [25, 500, 4, 80]
])

# Create and fit the scaler
scaler = MinMaxScaler()
scaler.fit(data)

# Save the scaler to a file
joblib.dump(scaler, "scaler.save")

print("scaler.save file created successfully!")

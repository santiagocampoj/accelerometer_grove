import time
import board
import busio
import adafruit_adxl34x
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Collection parameters
SAMPLING_RATE = 1000  # Hz (software sample rate)
DURATION = 5  # seconds
NUM_SAMPLES = SAMPLING_RATE * DURATION
FILENAME = "vibration/data"

def calibrate_baseline(accelerometer, cal_samples=50, delay=0.01):
    print("Calibrating baseline... Please keep the sensor at rest.")
    baseline = [0, 0, 0]
    for _ in range(cal_samples):
        x, y, z = accelerometer.acceleration
        baseline[0] += x
        baseline[1] += y
        baseline[2] += z
        time.sleep(delay)
    # Compute average baseline for each axis
    baseline = [v / cal_samples for v in baseline]
    print("Baseline calibration complete. Offsets:", baseline)
    return baseline

def collect_data(accelerometer, baseline):
    print(f"Collecting {NUM_SAMPLES} samples...")
    data = []
    start_time = time.time()

    for _ in range(NUM_SAMPLES):
        x, y, z = accelerometer.acceleration
        # Subtract baseline offsets to make readings start from 0
        x_adj = x - baseline[0]
        y_adj = y - baseline[1]
        z_adj = z - baseline[2]
        timestamp = time.time() - start_time
        data.append([timestamp, x_adj, y_adj, z_adj])
        time.sleep(1 / SAMPLING_RATE)
    
    return pd.DataFrame(data, columns=["timestamp", "x", "y", "z"])

def save_and_plot(df):
    # Save to CSV
    csv_path = f"{FILENAME}.csv"
    df.to_csv(csv_path, index=False)
    print(f"Data saved to {csv_path}")
    
    # Plot the data
    plt.figure(figsize=(10, 6))
    plt.plot(df["timestamp"], df["x"], label="X-axis")
    plt.plot(df["timestamp"], df["y"], label="Y-axis")
    plt.plot(df["timestamp"], df["z"], label="Z-axis")
    plt.title("Vibration Data")
    plt.xlabel("Time (s)")
    plt.ylabel("Acceleration (m/s²)")
    plt.legend()
    plt.grid(True)
    
    plot_path = f"{FILENAME}.png"
    plt.savefig(plot_path)
    plt.close()
    print(f"Plot saved to {plot_path}")

def main():
    try:
        print("Initializing the accelerometer...")
        i2c = busio.I2C(board.SCL, board.SDA)
        accelerometer = adafruit_adxl34x.ADXL345(i2c)
        
        # Set measurement range
        accelerometer.range = adafruit_adxl34x.Range.RANGE_16_G
        
        # Set sensor data rate (closest available rate above 1000 Hz)
        accelerometer.data_rate = adafruit_adxl34x.DataRate.RATE_1600_HZ
        
    except KeyboardInterrupt:
        print("\nInitialization interrupted")
        return

    try:
        df = collect_data(accelerometer, baseline)
        save_and_plot(df)
        print("\nFirst 5 samples:")
        print(df.head())
    except KeyboardInterrupt:
        print("\nData collection stopped")

if __name__ == "__main__":
    main()

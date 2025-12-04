import time
import board
import busio
import adafruit_adxl34x
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt




# Collection parameters
SAMPLING_RATE = 1600  # Hz
DURATION = 5  # seconds
NUM_SAMPLES = SAMPLING_RATE * DURATION
FILENAME = "800hz_8g_calib"


def collect_data(accelerometer):
    print(f"Collecting {NUM_SAMPLES} samples...")
    data = []
    
    start_time = time.time()


    for fun in range(NUM_SAMPLES):
        x, y, z = accelerometer.acceleration
        z = z - 10
        timestamp = time.time() - start_time

        data.append([timestamp, x, y, z])
        time.sleep(1/SAMPLING_RATE)
    
    return pd.DataFrame(data, columns=["timestamp", "x", "y", "z"])



def save_and_plot(df):
    #csv
    csv_path = f"{FILENAME}.csv"
    df.to_csv(csv_path, index=False)
    print(f"Data saved to {csv_path}")
    

    #plot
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
        print("Initializing the accelerometer")
        #initialize sensor
        i2c = busio.I2C(board.SCL, board.SDA)
        accelerometer = adafruit_adxl34x.ADXL345(i2c)

        accelerometer.range = adafruit_adxl34x.Range.RANGE_8_G
        accelerometer.data_rate = adafruit_adxl34x.DataRate.RATE_1600_HZ

    except KeyboardInterrupt:
        print("\nData collection stopped")
        


    try:
        df = collect_data(accelerometer)
        save_and_plot(df)
        print("\nFirst 5 samples:")
        print(df.head())
    except KeyboardInterrupt:
        print("\nData collection stopped")


if __name__ == "__main__":
    main()
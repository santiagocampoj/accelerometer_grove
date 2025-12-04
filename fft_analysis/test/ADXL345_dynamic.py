import time
import board
import busio
import adafruit_adxl34x
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt



# Collection parameters
SAMPLING_RATE = 800  # Hz
DURATION = 5          # seconds
NUM_SAMPLES = SAMPLING_RATE * DURATION
FILENAME = "vibration_data"




def collect_data(accelerometer):
    """
    Collects acceleration data for the defined duration.
    For dynamic analysis, we keep the raw acceleration.
    The static component (gravity) will be removed later.
    """
    print(f"Collecting {NUM_SAMPLES} samples...")
    data = []
    start_time = time.time()

    for _ in range(NUM_SAMPLES):
        x, y, z = accelerometer.acceleration
        # For tilt sensing you might subtract a constant (e.g., z - 10) to remove gravity.
        # For dynamic acceleration (vibration/shock), we'll remove the static component later.
        timestamp = time.time() - start_time
        data.append([timestamp, x, y, z])
        time.sleep(1/SAMPLING_RATE)
    
    return pd.DataFrame(data, columns=["timestamp", "x", "y", "z"])



def save_and_plot(df):
    """
    Saves the collected data to CSV and plots the time-domain signal.
    """
    # Save CSV file
    csv_path = f"{FILENAME}.csv"
    df.to_csv(csv_path, index=False)
    print(f"Data saved to {csv_path}")

    # Plot the time-domain signals for all axes
    plt.figure(figsize=(10, 6))
    plt.plot(df["timestamp"], df["x"], label="X-axis")
    plt.plot(df["timestamp"], df["y"], label="Y-axis")
    plt.plot(df["timestamp"], df["z"], label="Z-axis")
    plt.title("Vibration Data (Time Domain)")
    plt.xlabel("Time (s)")
    plt.ylabel("Acceleration (m/s²)")
    plt.legend()
    plt.grid(True)
    
    plot_path = f"{FILENAME}.png"
    plt.savefig(plot_path)
    plt.close()
    print(f"Plot saved to {plot_path}")



def compute_fft(df, axis='x', sampling_rate=SAMPLING_RATE):
    """
    Computes and plots the FFT of the specified axis.
    Dynamic acceleration is isolated by subtracting the mean (removing the static component).
    
    Parameters:
        df (pd.DataFrame): DataFrame containing the collected acceleration data.
        axis (str): The column to analyze (default is 'z').
        sampling_rate (int): The sampling rate in Hz.
    """
    # Extract the signal and remove the static component (mean value)
    signal = df[axis].values
    dynamic_signal = signal - np.mean(signal)
    
    N = len(dynamic_signal)
    # Compute FFT of the dynamic signal
    fft_vals = np.fft.fft(dynamic_signal)
    # Compute the corresponding frequency bins
    freqs = np.fft.fftfreq(N, d=1/sampling_rate)
    
    # Keep only the positive frequencies for analysis
    pos_mask = freqs >= 0
    freqs = freqs[pos_mask]
    fft_magnitude = np.abs(fft_vals)[pos_mask]
    
    # Plot the FFT results
    plt.figure(figsize=(10, 6))
    plt.plot(freqs, fft_magnitude)
    plt.title(f"FFT of {axis.upper()}-axis (Dynamic Acceleration)")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Magnitude")
    plt.grid(True)
    
    fft_plot_path = f"{FILENAME}_fft.png"
    plt.savefig(fft_plot_path)
    plt.close()
    print(f"FFT plot saved to {fft_plot_path}")



def main():
    try:
        print("Initializing the accelerometer...")
        # Initialize sensor
        i2c = busio.I2C(board.SCL, board.SDA)
        accelerometer = adafruit_adxl34x.ADXL345(i2c)
        accelerometer.range = adafruit_adxl34x.Range.RANGE_8_G
        accelerometer.data_rate = adafruit_adxl34x.DataRate.RATE_800_HZ

    except Exception as e:
        print("Error initializing sensor:", e)
        return



    try:
        df = collect_data(accelerometer)
        save_and_plot(df)
        compute_fft(df, axis='x', sampling_rate=SAMPLING_RATE)

    except KeyboardInterrupt:
        print("\nData collection stopped.")


if __name__ == "__main__":
    main()

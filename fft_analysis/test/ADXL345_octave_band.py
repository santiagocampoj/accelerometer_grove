import time
import board
import busio
import adafruit_adxl34x
import numpy as np
from scipy.signal import welch
from scipy.fft import fft


SAMPLING_RATE = 1000  # Match ADXL345 data rate
N = 1024  #samples for FFT
OCTAVE_RATIO = 2**(1/3)  # 1/3-octave band ratio


CENTER_FREQS = np.array([1, 1.25, 1.6, 2, 2.5, 3.15, 4, 5, 6.3, 8, 10, 12.5, 
                        16, 20, 25, 31.5, 40, 50, 63, 80, 100, 12.5, 16, 20, 
                        25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250,
                        315, 400, 500])




def calculate_octave_bands():
    bands = []
    for fc in CENTER_FREQS:
        lower = fc / OCTAVE_RATIO
        upper = fc * OCTAVE_RATIO
        bands.append((lower, fc, upper))
    return bands


def third_octave_analysis(data, fs):
    # FFT
    fft_vals = fft(data)
    fft_freqs = np.fft.fftfreq(N, 1/fs)
    
    # power spectral density
    psd = np.abs(fft_vals)**2 / (fs * N)
    
    # results
    octave_results = np.zeros(len(CENTER_FREQS))
    
    # calculate energy in each band
    bands = calculate_octave_bands()
    for i, (lower, _, upper) in enumerate(bands):
        mask = (fft_freqs >= lower) & (fft_freqs <= upper)
        octave_results[i] = np.sum(psd[mask])
    
    return octave_results





def main():
    # initialize
    i2c = busio.I2C(board.SCL, board.SDA)
    accelerometer = adafruit_adxl34x.ADXL345(i2c)
    accelerometer.range = adafruit_adxl34x.Range.RANGE_16_G
    accelerometer.data_rate = adafruit_adxl34x.DataRate.RATE_100_HZ

    buffer = []
    print("Starting data acquisition...")
    
    while True:
        #collect data
        x, y, z = accelerometer.acceleration
        buffer.append(np.sqrt(x**2 + y**2 + z**2))  # Use vector magnitude
        
        
        if len(buffer) >= N:
            data = np.array(buffer[:N])
            buffer = buffer[N//2:]  # 50% overlap
            
            #1/3-octave analysis
            octave_levels = third_octave_analysis(data, SAMPLING_RATE)
            
            #results
            print("\n1/3-Octave Band Analysis (m/s² RMS):")
            for freq, level in zip(CENTER_FREQS, octave_levels):
                if freq <= SAMPLING_RATE/2:  # Only display up to Nyquist
                    print(f"{freq:.1f} Hz: {np.sqrt(level):.4f}")
            
        time.sleep(0.01)

if __name__ == "__main__":
    main()
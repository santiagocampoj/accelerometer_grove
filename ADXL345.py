import time
import board
import busio
import adafruit_adxl34x




def main():
    # I2C bus
    i2c = busio.I2C(board.SCL, board.SDA)
    # i2c = board.I2C()  # Let Blinka auto-detect the I2C bus

    # ADXL345 object
    accelerometer = adafruit_adxl34x.ADXL345(i2c)
    accelerometer.range = adafruit_adxl34x.Range.RANGE_16_G
    accelerometer.data_rate = adafruit_adxl34x.DataRate.RATE_1600_HZ
    

    while True:
        x, y, z = accelerometer.acceleration
        print("X: {:.2f} m/s^2, Y: {:.2f} m/s^2, Z: {:.2f} m/s^2".format(x, y, z))
        time.sleep(0.5)


if __name__ == "__main__":
    main()
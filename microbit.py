from microbit import *
import random

while True:
    if button_a.is_pressed():
        print("START_RECORDING")
        sleep(500)

    if button_b.is_pressed():
        print("END_OF_RECORDING")
        sleep(500)

    x = accelerometer.get_x()
    y = accelerometer.get_y()
    z = accelerometer.get_z()
    
    print("{},{},{}".format(x, y, z))
    sleep(20)

import time
import serial
import cv2

from picamera2 import Picamera2
from gpiozero import AngularServo, DigitalInputDevice

# UART CONFIGURATION
arduino = serial.Serial('/dev/serial0', 9600, timeout=1)

time.sleep(2)

#CAMERA CONFIGURATION
camera = Picamera2()

config = camera.create_preview_configuration(
    main={"size": (640, 480), "format": "RGB888"}
)

camera.configure(config)
camera.start()

#SERVO CONFIGURATION
# RED servo
red_servo = AngularServo(
    17,
    min_angle=0,
    max_angle=180,
    initial_angle=0
)

# GREEN servo
green_servo = AngularServo(
    27,
    min_angle=0,
    max_angle=180,
    initial_angle=0
)

# BLUE servo
blue_servo = AngularServo(
    22,
    min_angle=0,
    max_angle=180,
    initial_angle=0
)

#METAL SENSOR
# Assumes HIGH means metal detected
metal_sensor = DigitalInputDevice(
    23,
    pull_up=False
)

#COLOUR DETECTION
def detect_colour(frame):

    hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)

    height, width = hsv.shape[:2]

    roi = hsv[
        height // 3: 2 * height // 3,
        width // 3: 2 * width // 3
    ]

    # RED mask
    red1 = cv2.inRange(
        roi,
        (0, 100, 50),
        (10, 255, 255)
    )

    red2 = cv2.inRange(
        roi,
        (160, 100, 50),
        (179, 255, 255)
    )

    red_mask = cv2.bitwise_or(red1, red2)

    # GREEN mask
    green_mask = cv2.inRange(
        roi,
        (35, 100, 50),
        (85, 255, 255)
    )

    # BLUE mask
    blue_mask = cv2.inRange(
        roi,
        (90, 100, 50),
        (135, 255, 255)
    )

    red_pixels = cv2.countNonZero(red_mask)
    green_pixels = cv2.countNonZero(green_mask)
    blue_pixels = cv2.countNonZero(blue_mask)

    colour_values = {
        "RED": red_pixels,
        "GREEN": green_pixels,
        "BLUE": blue_pixels
    }

    detected = max(
        colour_values,
        key=colour_values.get
    )

    if colour_values[detected] > 500:
        return detected

    return None

#SERVO CONTROL
def activate_servo(servo):

    print("Servo rotating to 180 degrees")

    # Rotate anticlockwise
    servo.angle = 180

    time.sleep(0.7)

    # Return to initial position
    servo.angle = 0

    time.sleep(0.5)

# WAIT FOR ARDUINO
def wait_for_arrival():

    print("Waiting for object to reach sorting position")

    while True:

        response = arduino.readline().decode(
            'utf-8',
            errors='ignore'
        ).strip()

        if response == "ARRIVED":

            print("Object arrived")

            return

#MAIN PROGRAM
try:

    while True:

        frame = camera.capture_array()

        # Metal detection
        if metal_sensor.value:

            object_type = "METAL"

            print("Metal object detected")

        else:

            object_type = detect_colour(frame)

        if object_type is None:

            time.sleep(0.1)

            continue

        print("Detected:", object_type)

        # Send object category to Arduino
        arduino.write(
            (object_type + "\n").encode()
        )

        # Wait for conveyor to stop at target position
        wait_for_arrival()

        # Activate the corresponding servo
        if object_type == "RED":

            activate_servo(red_servo)

        elif object_type == "GREEN":

            activate_servo(green_servo)

        elif object_type == "BLUE":

            activate_servo(blue_servo)

        elif object_type == "METAL":

            # Metal object does not require servo
            print("Metal object continues to metal bin")

            time.sleep(1)

        # Restart conveyor
        arduino.write(b"RESUME\n")

        time.sleep(1)

except KeyboardInterrupt:

    print("Sorting system stopped")

finally:

    camera.stop()

    red_servo.detach()
    green_servo.detach()
    blue_servo.detach()

    arduino.close()

# Automatic Sorting System Using Raspberry Pi and Arduino

# Project Overview

The Automatic Sorting System is an embedded systems and mechatronics project designed to automatically classify and sort objects based on their colour and metal properties.

The system uses a Raspberry Pi with a Pi Camera for colour detection and a metal sensor for metal detection. Based on the detected object, the Raspberry Pi communicates with an Arduino Uno through UART communication. The Arduino controls the conveyor belt using an L298N motor driver, while the Raspberry Pi controls three servo motors to divert red, green and blue objects into their respective collection bins.

Metal objects are transported to a separate collection bin without activating any servo motor.

# Objectives

- Automate object sorting based on colour and metal detection.
- Implement camera-based RGB colour classification.
- Control conveyor movement using Arduino Uno and an L298N motor driver.
- Interface three servo motors for object diversion.
- Establish UART communication between Raspberry Pi and Arduino.
- Reduce manual intervention in the sorting process.

# Software and Technologies

- Python
- Embedded C 
- OpenCV
- Picamera2
- GPIO 
- UART Serial Communication
- PWM Motor Control

# System Architecture

The system is divided into two main controllers.

## 1. Raspberry Pi

The Raspberry Pi performs object classification and servo control.

- Captures object images using the Pi Camera.
- Uses OpenCV and HSV colour thresholding to identify red, green and blue objects.
- Reads the metal sensor's digital output.
- Classifies the detected object.
- Sends the object category to Arduino through UART.
- Activates the corresponding servo motor for RGB objects.
- Rotates the selected servo to 180° and returns it to its initial position.
- Does not activate a servo for metal objects.

## 2. Arduino Uno

The Arduino Uno controls the conveyor belt.

- Receives object classification commands from Raspberry Pi through UART.
- Controls the DC motor using an L298N motor driver.
- Uses PWM to control conveyor motor speed.
- Calculates the conveyor travel time based on the predefined distance and belt speed.
- Stops the conveyor when the object reaches its target sorting position.
- Sends an `ARRIVED` message to Raspberry Pi.
- Restarts the conveyor after receiving the `RESUME` command.

The Automatic Sorting System demonstrates the integration of embedded systems, computer vision, motor control and serial communication. By combining Raspberry Pi-based object classification with Arduino-based conveyor control, the system performs automated sorting of RGB and metal objects with reduced manual intervention.

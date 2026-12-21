#include <SoftwareSerial.h>

// UART communication with Raspberry Pi
// Arduino RX = 10, TX = 11
SoftwareSerial piSerial(10, 11);

// L298N motor driver pins
#define ENA 5
#define IN1 7
#define IN2 8

// Conveyor configuration
#define MOTOR_SPEED 150

// Distance from camera detection point to sorting positions
#define RED_DISTANCE   20.0
#define GREEN_DISTANCE 40.0
#define BLUE_DISTANCE  60.0
#define METAL_DISTANCE 80.0

// Calibrated conveyor speed (cm/second)
#define BELT_SPEED 5.0

String receivedCommand = "";
String objectType = "";

unsigned long startTime = 0;
unsigned long travelTime = 0;

bool sortingInProgress = false;
bool objectArrived = false;


// MOTOR CONTROL
void startConveyor()
{
    digitalWrite(IN1, HIGH);
    digitalWrite(IN2, LOW);

    analogWrite(ENA, MOTOR_SPEED);

    Serial.println("Conveyor Started");
}

void stopConveyor()
{
    analogWrite(ENA, 0);

    Serial.println("Conveyor Stopped");
}


// DISTANCE CALCULATION 
float getDistance(String type)
{
    if (type == "RED")
        return RED_DISTANCE;

    else if (type == "GREEN")
        return GREEN_DISTANCE;

    else if (type == "BLUE")
        return BLUE_DISTANCE;

    else if (type == "METAL")
        return METAL_DISTANCE;

    return 0;
}

//UART COMMAND PROCESSING
void processCommand(String command)
{
    command.trim();

    if (command == "RESUME")
    {
        if (objectArrived)
        {
            objectArrived = false;
            sortingInProgress = false;

            startConveyor();
        }

        return;
    }

    if (command == "RED" ||
        command == "GREEN" ||
        command == "BLUE" ||
        command == "METAL")
    {
        if (!sortingInProgress)
        {
            objectType = command;

            float distance = getDistance(objectType);

            travelTime = (distance / BELT_SPEED) * 1000.0;

            startTime = millis();

            sortingInProgress = true;

            startConveyor();

            Serial.print("Sorting object: ");
            Serial.println(objectType);
        }
    }
}

void setup()
{
    Serial.begin(9600);
    piSerial.begin(9600);

    pinMode(ENA, OUTPUT);
    pinMode(IN1, OUTPUT);
    pinMode(IN2, OUTPUT);

    stopConveyor();

    Serial.println("Arduino Conveyor System Ready");
}


// ---------------- MAIN LOOP ----------------
void loop()
{
    // Receive commands from Raspberry Pi
    while (piSerial.available())
    {
        char receivedChar = piSerial.read();

        if (receivedChar == '\n')
        {
            processCommand(receivedCommand);
            receivedCommand = "";
        }
        else
        {
            receivedCommand += receivedChar;
        }
    }

    // Check conveyor travel time
    if (sortingInProgress && !objectArrived)
    {
        if (millis() - startTime >= travelTime)
        {
            stopConveyor();

            objectArrived = true;

            piSerial.println("ARRIVED");

            Serial.println("Object reached sorting position");
        }
    }
}

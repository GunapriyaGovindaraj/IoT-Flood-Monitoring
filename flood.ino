// Smart Flood Monitoring System
// ESP32 + HC-SR04 + 3 LEDs

#define TRIG_PIN 5
#define ECHO_PIN 18

#define GREEN_LED 25
#define YELLOW_LED 26
#define RED_LED 27

long duration;
float distance;

void setup() {

  Serial.begin(115200);

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);

  pinMode(GREEN_LED, OUTPUT);
  pinMode(YELLOW_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);

  // Initially turn off all LEDs
  digitalWrite(GREEN_LED, LOW);
  digitalWrite(YELLOW_LED, LOW);
  digitalWrite(RED_LED, LOW);

  Serial.println("Flood Monitoring System Started");
}

void loop() {

  // Send ultrasonic pulse
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);

  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);

  digitalWrite(TRIG_PIN, LOW);

  // Receive reflected pulse
  duration = pulseIn(ECHO_PIN, HIGH, 30000);

  // Calculate distance in cm
  distance = duration * 0.0343 / 2;

  // Ignore invalid reading
  if (duration == 0) {
    Serial.println("ERROR");
    delay(1000);
    return;
  }

  // Determine water condition
  String status;

  // Greater distance = lower water level
  if (distance > 8) {

    status = "NORMAL";

    digitalWrite(GREEN_LED, HIGH);
    digitalWrite(YELLOW_LED, LOW);
    digitalWrite(RED_LED, LOW);

  }
  else if (distance > 4) {

    status = "WARNING";

    digitalWrite(GREEN_LED, LOW);
    digitalWrite(YELLOW_LED, HIGH);
    digitalWrite(RED_LED, LOW);

  }
  else {

    status = "FLOOD RISK";

    digitalWrite(GREEN_LED, LOW);
    digitalWrite(YELLOW_LED, LOW);
    digitalWrite(RED_LED, HIGH);
  }

  // Send data to Python
  Serial.print(distance);
  Serial.print(",");
  Serial.println(status);

  delay(1000);
}

const int touchPin = 3;
const int ledPin = 13;

void setup() {
  pinMode(touchPin, INPUT);
  pinMode(ledPin, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int touch = digitalRead(touchPin);

  if (touch == HIGH) {
    digitalWrite(ledPin, HIGH);
    Serial.println("Touched!");
  } else {
    digitalWrite(ledPin, LOW);
  }

  delay(100);
}

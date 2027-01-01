#define LED_PIN 2
#define RELAY_PIN 34
#define BUTTON_PIN 2

void setup() {
  pinMode(LED_PIN, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(6, OUTPUT);
  pinMode(35, INPUT_PULLUP);
  pinMode(BUTTON_PIN, INPUT);
  pinMode(16, OUTPUT);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
}

#include <Arduino.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <DHT.h>

const int pinDHT = 4;
LiquidCrystal_I2C lcd(0x27, 16, 2);

#define DHTTYPE DHT11
DHT dht(pinDHT, DHTTYPE);

// put function declarations here:
int myFunction(int, int);

void setup() {
  Serial.begin(9600);

  lcd.init();
  lcd.backlight();

  lcd.setCursor(0,0);
  lcd.print("LCD SIAP!!!");

  // put your setup code here, to run once:
  int result = myFunction(2, 3);
}

void loop() {
  // put your main code here, to run repeatedly:
  float hum = dht.readHumidity();
  float cel = dht.readTemperature();

  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print("Hum: ");
  lcd.print(hum);

  lcd.setCursor(0,3);
  lcd.print("Cel: ");
  lcd.print(cel);

  delay(1000);
}

// put function definitions here:
int myFunction(int x, int y) {
  return x + y;
}
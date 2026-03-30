/*
 * Siya Project - ESP32 Wearable Monitor
 * Full Code: WiFi Dashboard + MAX30102 + Original MPU6050 Math + DS18B20 + Sweat
 */

#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <MPU6050_light.h>
#include "Madgwick.h"
#include <WiFi.h>
#include <WebServer.h>
#include "esp_task_wdt.h"

// ===== MAX30102 (Protocentral) =====
#include "MAX30105.h"
#include "heartRate.h"    // Protocentral beat detection
#include "spo2_algorithm.h"

MAX30105 particleSensor;

#define MAX30102_SDA  21
#define MAX30102_SCL  22

// Beat detection
const byte  RATE_SIZE = 8;           // Average over 8 readings for stability
byte        rates[RATE_SIZE];
byte        rateSpot  = 0;
long        lastBeat  = 0;
float       beatsPerMinute = 0;
int         beatAvg   = 0;

// SpO2
#define SPO2_BUFFER_LENGTH 50        // Shorter buffer = faster response
uint32_t irBuffer[SPO2_BUFFER_LENGTH];
uint32_t redBuffer[SPO2_BUFFER_LENGTH];
int32_t  spo2           = -1;
int8_t   validSPO2      =  0;
int32_t  heartRate      = -1;
int8_t   validHeartRate =  0;

byte     spo2FillIndex  = 0;

// Finger detection threshold
#define IR_THRESHOLD 20000

// ===== WIFI =====
const char* ssid     = "Siya_ESP32";
const char* password = "12345678";
WebServer server(80);

// ===== GLOBAL SENSOR VALUES =====
float temperature  = 0;
float sweatPercent = 0;
float roll         = 0;
float pitch        = 0;
float tremor       = 0;

// ===== HTML UI =====
String webpage = R"rawliteral(
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body { font-family: Arial; background:#0f172a; color:white; text-align:center; }
.card { background:#1e293b; margin:10px; padding:15px; border-radius:12px; }
.value { font-size:26px; font-weight:bold; }
.good { color:#4ade80; }
.warn { color:#facc15; }
</style>
</head>
<body>

<h2>Siya Live Monitor</h2>

<div class="card">🌡️ Temp: <span id="t">--</span> °C</div>
<div class="card">💧 Sweat: <span id="s">--</span> %</div>
<div class="card">🔄 Roll: <span id="r">--</span> °</div>
<div class="card">📐 Pitch: <span id="p">--</span> °</div>
<div class="card">📳 Tremor: <span id="tr">--</span></div>
<div class="card">❤️ Heart Rate: <span id="hr">--</span> bpm</div>
<div class="card">🩸 SpO2: <span id="sp">--</span> %</div>
<div class="card" style="font-size:12px;color:#64748b;">IR Raw: <span id="ir">--</span></div>

<script>
async function update(){
  try {
    let res = await fetch('/data');
    let d = await res.json();
    document.getElementById('t').innerText   = d.temp.toFixed(2);
    document.getElementById('s').innerText   = d.sweat.toFixed(1);
    document.getElementById('r').innerText   = d.roll.toFixed(1);
    document.getElementById('p').innerText   = d.pitch.toFixed(1);
    document.getElementById('tr').innerText  = d.tremor.toFixed(3);
    document.getElementById('hr').innerText  = d.hr_valid  ? d.hr   : '--';
    document.getElementById('sp').innerText  = d.spo2_valid ? d.spo2 : '--';
    document.getElementById('ir').innerText  = d.ir_raw;
  } catch(e) {}
}
setInterval(update, 1000);
update();
</script>

</body>
</html>
)rawliteral";

// ===== LIVE IR RAW FOR DEBUGGING =====
uint32_t latestIR = 0;

// ===== ROUTES =====
void handleRoot() {
  server.send(200, "text/html", webpage);
}

void handleData() {
  String json = "{";
  json += "\"temp\":"       + String(temperature)  + ",";
  json += "\"sweat\":"      + String(sweatPercent)  + ",";
  json += "\"roll\":"       + String(roll)          + ",";
  json += "\"pitch\":"      + String(pitch)         + ",";
  json += "\"tremor\":"     + String(tremor)        + ",";
  json += "\"hr\":"         + String(beatAvg)       + ",";
  json += "\"hr_valid\":"   + String(beatAvg > 0 ? "true" : "false") + ",";
  json += "\"spo2\":"       + String(spo2)          + ",";
  json += "\"spo2_valid\":" + String(validSPO2      ? "true" : "false") + ",";
  json += "\"ir_raw\":"     + String(latestIR);
  json += "}";
  server.send(200, "application/json", json);
}

// ===== ORIGINAL DEFINES =====
#ifndef LED_BUILTIN
  #define LED_BUILTIN 2
#endif

#define ONE_WIRE_BUS     4
#define MOISTURE_PIN     34
#define MOISTURE_POWER   14
#define I2C_SDA_2        17
#define I2C_SCL_2        16

OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature sensors(&oneWire);
MPU6050 mpu(Wire1);
Madgwick filter;

unsigned long lastCSVOutput = 0;

// ===== SETUP =====
void setup() {
  Serial.begin(115200);

  // ===== WIFI =====
  WiFi.softAP(ssid, password);
  Serial.print("IP: ");
  Serial.println(WiFi.softAPIP());
  server.on("/", handleRoot);
  server.on("/data", handleData);
  server.begin();

  // ===== MAX30102 INIT =====
  Wire.begin(MAX30102_SDA, MAX30102_SCL);

  if (!particleSensor.begin(Wire, I2C_SPEED_STANDARD)) {
    Serial.println("WARNING: MAX30102 not found!");
  } else {
    particleSensor.setup(
      0xFF,  // ledBrightness — max brightness
      8,     // sampleAverage 
      2,     // ledMode: Red + IR
      400,   // sampleRate 
      411,   // pulseWidth 
      16384  // adcRange 
    );

    particleSensor.setPulseAmplitudeRed(0xFF);
    particleSensor.setPulseAmplitudeIR(0xFF);
    particleSensor.setPulseAmplitudeGreen(0);

    Serial.println("MAX30102 OK");
    Serial.println("Place finger firmly on sensor...");
  }

  // ===== ORIGINAL SETUP =====
  pinMode(ONE_WIRE_BUS, INPUT_PULLUP);
  sensors.begin();
  sensors.setResolution(12);
  sensors.requestTemperatures();

  pinMode(MOISTURE_POWER, OUTPUT);
  digitalWrite(MOISTURE_POWER, LOW);
  pinMode(MOISTURE_PIN, INPUT);

  Wire1.begin(I2C_SDA_2, I2C_SCL_2);
  delay(200);

  byte status = mpu.begin();
  if (status != 0) {
    Serial.println("ERROR: MPU6050 not found!");
    while(1);
  }

  Serial.println("Keep device still for calibration...");
  delay(1000);
  mpu.calcOffsets();

  Serial.println("timestamp_ms,sweat,temp,roll,pitch,tremor,hr,spo2,ir_raw");
  lastCSVOutput = millis();
}

// ===== LOOP =====
void loop() {

  // ===== WEB SERVER =====
  server.handleClient();

  // ===== MAX30102 — Beat Detection & SpO2 (Non-Blocking) =====
  particleSensor.check();

  while (particleSensor.available()) {
    latestIR = particleSensor.getFIFOIR();
    uint32_t redVal = particleSensor.getFIFORed();

    if (latestIR > IR_THRESHOLD) {
      // ---- HEART RATE via checkForBeat ----
      if (checkForBeat(latestIR)) {
        long delta = millis() - lastBeat;
        lastBeat = millis();
        beatsPerMinute = 60.0 / (delta / 1000.0);

        if (beatsPerMinute > 20 && beatsPerMinute < 255) {
          rates[rateSpot++] = (byte)beatsPerMinute;
          rateSpot %= RATE_SIZE;

          beatAvg = 0;
          for (byte x = 0; x < RATE_SIZE; x++) beatAvg += rates[x];
          beatAvg /= RATE_SIZE;
        }
      }

      // ---- SpO2 via ROLLING buffer (FIFO Shift) ----
      for (byte i = 0; i < SPO2_BUFFER_LENGTH - 1; i++) {
        redBuffer[i] = redBuffer[i + 1];
        irBuffer[i] = irBuffer[i + 1];
      }
      redBuffer[SPO2_BUFFER_LENGTH - 1] = redVal;
      irBuffer[SPO2_BUFFER_LENGTH - 1]  = latestIR;

      spo2FillIndex++;

      if (spo2FillIndex >= 25) {
        maxim_heart_rate_and_oxygen_saturation(
          irBuffer, SPO2_BUFFER_LENGTH, redBuffer,
          &spo2, &validSPO2, &heartRate, &validHeartRate
        );
        spo2FillIndex = 0; 
      }

    } else {
      beatAvg = 0;
      spo2 = -1;
      validSPO2 = 0;
    }
    
    particleSensor.nextSample(); 
  }

  esp_task_wdt_reset();

  // ===== ORIGINAL MPU6050 & Madgwick Logic =====
  mpu.update();

  float gyroX = mpu.getGyroX();
  float gyroY = mpu.getGyroY();
  float gyroZ = mpu.getGyroZ();
  float accelX = mpu.getAccX();
  float accelY = mpu.getAccY();
  float accelZ = mpu.getAccZ();

  filter.updateIMU(gyroX, gyroY, gyroZ, accelX, accelY, accelZ);

  unsigned long now = millis();

  // ===== Non-Blocking Sweat Sensor Power =====
  static bool isMoisturePowerOn = false;
  if (now - lastCSVOutput >= 980 && !isMoisturePowerOn) {
    digitalWrite(MOISTURE_POWER, HIGH);
    isMoisturePowerOn = true;
  }

  // ===== 1Hz OUTPUT Ticker =====
  if (now - lastCSVOutput >= 1000) {

    // TEMP
    temperature = sensors.getTempCByIndex(0);
    if (temperature == DEVICE_DISCONNECTED_C) temperature = NAN;

    // SWEAT
    if (isMoisturePowerOn) {
      int rawMoisture = analogRead(MOISTURE_PIN);
      digitalWrite(MOISTURE_POWER, LOW);
      isMoisturePowerOn = false;
      
      sweatPercent = (4095.0 - rawMoisture) / 40.95; 
      if (sweatPercent < 0) sweatPercent = 0.0;
    }

    // ORIGINAL ORIENTATION
    roll  = filter.getRoll();
    pitch = filter.getPitch();

    // ORIGINAL TREMOR
    float accelMag = sqrt(
      accelX * accelX +
      accelY * accelY +
      accelZ * accelZ
    ) * 9.81;
    tremor = fabs(accelMag - 9.81);

    // SERIAL OUTPUT
    Serial.print(now);             Serial.print(",");
    Serial.print(sweatPercent, 1); Serial.print(",");
    Serial.print(temperature, 2);  Serial.print(",");
    Serial.print(roll, 1);         Serial.print(",");
    Serial.print(pitch, 1);        Serial.print(",");
    Serial.print(tremor, 3);       Serial.print(",");
    Serial.print(beatAvg);         Serial.print(",");
    Serial.print(validSPO2 ? spo2 : -1); Serial.print(",");
    Serial.println(latestIR);

    sensors.requestTemperatures();
    lastCSVOutput = now;
  }
}
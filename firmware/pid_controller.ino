/*
 * Phase 6 - bench fermenter analogue, temperature controller
 * Ethanol biorefinery resume project
 *
 * Holds a 1 L stirred water tank at 32.00 degC against a heat profile taken
 * from the phase 2 fermentation kinetics, by throttling cooling water through
 * a copper coil with a servo-driven needle valve.
 *
 * The rig is sized so that dead time over time constant matches the plant
 * fermenter: theta/tau = 0.0244. tau = 154.1 s, so theta must be 3.762 s.
 * The hardware supplies 2.513 s of that; TRIM_MS below supplies 1.250 s, five
 * whole samples. The water charge is 975 mL, not a round litre, precisely so
 * that the trim comes out a whole number of samples.
 *
 * Controller: PI, lambda (IMC) tuned, direct acting.
 *     Kc = tau / (Kp * (lambda + theta)),  tauI = tau
 * Direct acting because the valve cools: PV above setpoint opens it.
 * Integration is suspended whenever the output is clamped (anti-windup), the
 * same rule the phase 5 simulation used.
 *
 * HC-203 is the constraint controller from the phase 5 functional spec. When
 * the valve has been wide open for HC_DELAY_MS it cuts the disturbance heater.
 * THAT IS A STAND-IN, NOT THE PLANT'S LEVER. On the plant HC-203 does not
 * throttle anything during a batch - the heat comes from the yeast and there is
 * nothing to throttle. It reads the 24 h tower forecast and sets the NEXT
 * vessel's charge before inoculation: 100 % up to 26 degC supply, 98 % at 27,
 * 85 % at 28, 71 % at 29, 58 % at 30. Cutting the bench heater is the only lever a heated
 * bath has, and it reproduces the SIGN and the MECHANISM of the temperature benefit
 * (3.367 -> 0.465 degC) but NOT its size and not its cost. On the plant the same
 * strategy cuts the peak only from 3.78 to 2.93 degC, because the charge of the next
 * vessel is a far weaker lever than the heat input of the one running, and the cost
 * there is forgone output, 0.269 % of a year.
 *
 * Hardware
 *   D2   DS18B20 on a 4.7 kohm pull-up, 10 bit (0.125 degC, 188 ms)
 *   D3   servo, needle valve on the cooling water line
 *   D5   solid state relay, 250 W disturbance heater, 4 Hz software PWM
 *        (one 250 ms window per controller sample; an earlier header said 1 Hz)
 *   D6   solid state relay, stirrer (on for the whole run)
 *   Serial 115200: CSV log, one line per sample
 *
 * SAFETY. The heater must never run dry. HIGH_TEMP_TRIP cuts it at 40 degC and
 * a missing or failed probe cuts it too. Do not defeat either. Mains-powered
 * heaters belong on a GFCI outlet; keep every connection above the water line.
 */

#include <OneWire.h>
#include <DallasTemperature.h>
#include <Servo.h>

// ----------------------------------------------------------------- pins
const uint8_t PIN_PROBE   = 2;
const uint8_t PIN_VALVE   = 3;
const uint8_t PIN_HEATER  = 5;
const uint8_t PIN_STIRRER = 6;

// ----------------------------------------------------- rig constants
const float SETPOINT   = 32.00;   // degC
const float TAU_S      = 154.1;   // s   open-loop time constant, MCp / (eps*C)
const float THETA_S    = 3.762;   // s   dead time the rig must show
// Factor B of the design: which bath this run uses.  SET THIS BEFORE EVERY RUN.
//   0 = low, 22.55 degC    1 = centre, 25.39 degC    2 = high, 28.22 degC
const uint8_t BATH_LEVEL = 1;

// Process gain, degC per % valve, measured on each of the three baths.  It is
// NOT one number: the cooling duty a fully open valve can remove falls as the
// bath warms, so the same controller gain detunes the rig by a factor of 2.5
// across factor B.  An earlier version of this firmware hard-coded the centre
// value alone, which would have run the 22.55 and 28.22 degC corners at the
// wrong Kc and loaded factor B with a tuning difference that the design says
// is factor A.  Found by an outside review.  An older version still carried
// 0.1598, the gain at the superseded 15 degC level.
const float KP_BY_BATH[3] = { 0.0889, 0.0622, 0.0355 };
const float BATH_C[3]     = { 22.55,  25.39,  28.22  };
const uint32_t SAMPLE_MS = 250;   // controller sample time
const uint16_t TRIM_MS   = 1250;  // software dead time: 3.762 s total - 2.513 s hardware
                                  // 5 samples exactly, which is why the water charge is 975 mL

// factor A of the design: lambda as a multiple of theta.
// Corners run 1.0 and 5.0; the centre point runs 3.0.
const float LAMBDA_MULT = 3.0;

// ------------------------------------------------- startup
// The valve position that BALANCES THE FIRST HEATER LOAD at the setpoint, one
// per bath.  The run opens at 26.7 % of the 250 W peak, 66.8 W, and the coil
// duty at the setpoint is (1 - exp(-UA/C))*C*(32 - T_bath) with C = 0.0418*v/100
// kW/K, so the balance point moves with the bath: 13.1 % on 22.55 degC water,
// 18.8 % on 25.39 and 34.7 % on 28.22.  An earlier version of this sketch
// started every run at 50 % with a zero integral, so the tank was 31 to 37
// points away from balance at t = 0 and the first half minute of every trace
// was a startup transient that the IAE counted as part of the disturbance
// response - and counted differently at each level of factor B, which is the
// factor the design is measuring.
const float VALVE_START[3] = { 13.11, 18.83, 34.70 };

// How close to the setpoint the tank must sit, and for how long, before the
// disturbance profile is allowed to start.  0.02 degC is a sixth of the
// probe's 0.125 degC step, so in practice it means several consecutive
// readings on the same step.
const float    SETTLE_BAND = 0.02;    // degC
const uint32_t SETTLE_MS   = 60000UL; // 60 s inside the band

// ------------------------------------------------- disturbance profile
// Phase 2 fermentation heat, 0.5 to 7.0 hr of a 55 hr batch, as a fraction of
// the peak, at 47.8 x real time (6.5 hr of profile in 489 s). 21 points,
// linearly interpolated. An earlier revision said 46.6 x.
// THE WINDOW ENDED AT 5.5 hr UNTIL 2026-12-23. The volumetric heat release
// peaks at 6.60 hr, so that run stopped at 98.8 % of the peak and never saw
// the turn, while the lab article said the peak was inside it. 7.0 hr puts
// the peak and the turn in every run: the profile below reaches 1.0000 at
// point 20 and comes back down. Found by an outside review.
const uint32_t RUN_MS   = 489122UL;  // 8.15 min, must be 32 bit
const uint16_t HEATER_W = 250;     // peak electrical watts
const uint8_t  NPROF    = 21;
const float PROFILE[NPROF] PROGMEM = {
  0.2672f, 0.3437f, 0.4152f, 0.4850f, 0.5535f, 0.6200f, 0.6833f,
  0.7421f, 0.7952f, 0.8419f, 0.8815f, 0.9141f, 0.9400f, 0.9599f,
  0.9747f, 0.9853f, 0.9925f, 0.9970f, 0.9994f, 1.0000f, 0.9988f
};

// ------------------------------------------------- HC-203 constraint control
const bool     HC_ENABLED  = false;  // the on/off comparison runs this both ways
const float    HC_TRIGGER  = 99.0;   // % valve position that counts as wide open
const uint32_t HC_DELAY_MS = 0;      // none, so the rig matches the model exactly;
                                     // add one only if the valve chatters on noise
const float    HC_CUT      = 0.55;   // fraction of heat left when it acts

// ------------------------------------------------------------- safety
const float HIGH_TEMP_TRIP = 40.0;   // degC, hard heater cut-off
const float PROBE_FAIL     = -100.0; // DS18B20 returns -127 when absent

OneWire wire(PIN_PROBE);
DallasTemperature probe(&wire);
Servo valve;

float integral = 0.0;          // set in setup() to hold VALVE_START at zero error
float valvePct = 50.0;
bool  settled = false;         // false until the 60 s hold is met
uint32_t inBandSince = 0;
float Kc = 0.0;
uint32_t runStart = 0, lastSample = 0, satSince = 0, heaterOffAt = 0;
bool hcActive = false;

// delay buffer: TRIM_MS of past measurements, one slot per sample
const uint8_t NBUF = (TRIM_MS / SAMPLE_MS) + 1;   // 6 slots -> 5 samples of delay
float buf[8];
uint8_t head = 0;

void setup() {
  Serial.begin(115200);
  probe.begin();
  probe.setResolution(10);           // 0.125 degC, 188 ms conversion
  probe.setWaitForConversion(false); // do not block the sample loop
  valve.attach(PIN_VALVE);
  pinMode(PIN_HEATER, OUTPUT);
  pinMode(PIN_STIRRER, OUTPUT);
  digitalWrite(PIN_STIRRER, HIGH);   // stirrer on for the whole run

  Kc = TAU_S / (KP_BY_BATH[BATH_LEVEL] * (LAMBDA_MULT * THETA_S + THETA_S));
  // Start the integral where the controller's output IS the balancing valve
  // position at zero error: out = 50 + Kc*(e + I), so I = (v0 - 50)/Kc.
  valvePct = VALVE_START[BATH_LEVEL];
  integral = (valvePct - 50.0) / Kc;
  valve.write((int)(valvePct * 1.8));
  for (uint8_t i = 0; i < 8; i++) buf[i] = SETPOINT;

  Serial.println(F("# phase 6 bench fermenter analogue"));
  Serial.print(F("# bath ")); Serial.print(BATH_C[BATH_LEVEL], 2);
  Serial.print(F(" degC  Kp ")); Serial.print(KP_BY_BATH[BATH_LEVEL], 4);
  Serial.print(F(" degC/%\n# lambda/theta ")); Serial.print(LAMBDA_MULT, 1);
  Serial.print(F("  Kc ")); Serial.print(Kc, 2);
  Serial.print(F(" %/degC  tauI ")); Serial.print(TAU_S, 1);
  Serial.print(F(" s  HC-203 ")); Serial.println(HC_ENABLED ? F("on") : F("off"));
  Serial.println(F("t_s,temp_C,valve_pct,heater_W,hc_active"));

  Serial.print(F("# settling: valve held at ")); Serial.print(valvePct, 2);
  Serial.print(F(" %, heater at its first profile load, until the tank is within "));
  Serial.print(SETTLE_BAND, 2); Serial.print(F(" degC of setpoint for "));
  Serial.print(SETTLE_MS / 1000UL); Serial.println(F(" s"));

  probe.requestTemperatures();
  runStart = lastSample = millis();
}

// linear interpolation into the phase 2 heat profile
float heatFraction(uint32_t elapsed) {
  if (elapsed >= RUN_MS) return pgm_read_float(&PROFILE[NPROF - 1]);
  float x = (float)elapsed / RUN_MS * (NPROF - 1);
  uint8_t i = (uint8_t)x;
  float f = x - i;
  float a = pgm_read_float(&PROFILE[i]);
  float b = pgm_read_float(&PROFILE[min(i + 1, NPROF - 1)]);
  return a + f * (b - a);
}

void loop() {
  uint32_t now = millis();

  // fast path, every pass: end the heater's on-time and watch the trip
  if (heaterOffAt && (int32_t)(now - heaterOffAt) >= 0) {
    digitalWrite(PIN_HEATER, LOW);
    heaterOffAt = 0;
  }
  if (now - lastSample < SAMPLE_MS) {
    return;
  }
  lastSample += SAMPLE_MS;
  uint32_t elapsed = now - runStart;

  float temp = probe.getTempCByIndex(0);
  probe.requestTemperatures();          // start the next conversion now

  // --------- safety first, before any control decision
  if (temp < PROBE_FAIL || temp > HIGH_TEMP_TRIP) {
    digitalWrite(PIN_HEATER, LOW);
    valve.write(180);                   // valve full open
    Serial.println(F("# TRIP: probe failed or over temperature, heater off"));
    while (true) { }
  }

  // --------- software dead time: act on a measurement TRIM_MS old
  buf[head] = temp;
  head = (head + 1) % NBUF;
  float measured = buf[head];

  // --------- PI, direct acting, with anti-windup
  float error = measured - SETPOINT;
  float raw = 50.0 + Kc * (error + integral);
  float clamped = constrain(raw, 0.0, 100.0);
  if (raw == clamped) {                 // integrate only when not clamped
    integral += error * (SAMPLE_MS / 1000.0) / TAU_S;
  }
  valvePct = clamped;
  valve.write((int)(valvePct * 1.8));   // 0-100 % onto 0-180 degrees

  // --------- HC-203: throttle the heat when the valve has run out
  if (valvePct >= HC_TRIGGER) {
    if (satSince == 0) satSince = now;
  } else {
    satSince = 0;
  }
  hcActive = HC_ENABLED && satSince != 0 && (now - satSince) >= HC_DELAY_MS;

  // --------- the run does not start until the tank has settled
  if (!settled) {
    if (fabs(measured - SETPOINT) <= SETTLE_BAND) {
      if (inBandSince == 0) inBandSince = now;
      if (now - inBandSince >= SETTLE_MS) {
        settled = true;
        runStart = now;                 // t = 0 is the end of the hold
        integral = (valvePct - 50.0) / Kc;   // whatever balance it found
        Serial.println(F("# settled: disturbance profile starts now"));
      }
    } else {
      inBandSince = 0;
    }
    // The heater runs at its FIRST PROFILE LOAD while the tank settles, not
    // off.  With the heater off the loop settles to the valve position that
    // balances zero load, a long way below VALVE_START, and the line above
    // then writes THAT position into the integral - which is exactly the
    // unbalanced start VALVE_START exists to remove.  Holding the first load
    // (26.7 % of 250 W, 66.8 W) means the position the loop finds IS the
    // balance point, and t = 0 is a true steady state.
    float w0 = HEATER_W * heatFraction(0);
    heaterOffAt = now + (uint32_t)(SAMPLE_MS * w0 / HEATER_W);
    if (heaterOffAt > now) digitalWrite(PIN_HEATER, HIGH);
    return;
  }

  // --------- disturbance heater: 250 ms software PWM window, one per sample
  // (4 Hz), switched off in the fast path above so the loop never blocks
  float watts = HEATER_W * heatFraction(elapsed);
  if (hcActive) watts *= HC_CUT;
  heaterOffAt = now + (uint32_t)(SAMPLE_MS * watts / HEATER_W);
  if (heaterOffAt > now) digitalWrite(PIN_HEATER, HIGH);

  // --------- log
  Serial.print(elapsed / 1000.0, 2); Serial.print(',');
  Serial.print(temp, 3);             Serial.print(',');
  Serial.print(valvePct, 1);         Serial.print(',');
  Serial.print(watts, 1);            Serial.print(',');
  Serial.println(hcActive ? 1 : 0);

  if (elapsed >= RUN_MS) {
    digitalWrite(PIN_HEATER, LOW);
    digitalWrite(PIN_STIRRER, LOW);
    valve.write(0);
    Serial.println(F("# run complete"));
    while (true) { }
  }
}

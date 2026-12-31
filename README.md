# Gesture-Controlled Robotic Arm

A wearable glove measures how the fingers and wrist bend. An ESP32 reads six flex sensors and a nine-axis IMU. The goal is to send those readings wirelessly to a second ESP32 that drives a robotic arm.

**Revision B covers the glove electronics.** The KiCad schematic and LTspice test circuits are available here. The receiver sheet is empty, the board is unrouted, and firmware, wireless control and physical actuation are still to come.

[Read the schematic](docs/Glove_Schematic.pdf) · [View the design review](docs/Glove_Review.pdf) · [Browse the BOM](verification/checks/BOM.csv) · [Explore the measurements](verification/data/LTspice_Measurements.csv)

## How the glove works

Each passive flex sensor forms a voltage divider with a 12 kΩ resistor. A 100 nF capacitor filters the voltage at each ESP32 ADC1 input. At 3.3 V, the modeled signal falls from **2.084 V at 7 kΩ** to **0.244 V at 150 kΩ**. An open sensor reads close to ground and a short reads close to 3.3 V. Firmware will need to reject these faults before sending motion commands.

![Simulated flex input from 7 to 150 kilohms, with open and short faults shown separately](docs/flex-response.svg)

| Circuit | Hardware | Role |
| --- | --- | --- |
| Controller | ESP32-WROOM-32E-N4 | Samples the six ADC1 channels and reads the IMU |
| Motion sensing | ICM-20948 and three DMG1012T MOSFETs | Translates SDA, SCL and the interrupt between 1.8 V and 3.3 V |
| Power | TPS22917, LT1963A and LT1962 | Controls startup and supplies the two voltage rails |
| Reset and programming | MCP120, CH340C and USB-C | Supervises ESP32 enable and provides manual serial flashing |

## How fast does the thumb channel settle?

![Flex channel RC prediction with three LTspice samples](docs/thumb-transient.svg)

In trial 1 of [Sensors.cir](verification/ltspice/Sensors.cir), the thumb resistance rises from 7 kΩ to 150 kΩ at 11 ms. The curve uses the 1.111 ms time constant of 150 kΩ in parallel with 12 kΩ driving 100 nF. The three dots come from the saved [LTspice measurements](verification/data/LTspice_Measurements.csv).

| Time | Measurement | ADC input |
| --- | --- | ---: |
| 10 ms | flat1 | 2.084211 V |
| 19 ms | settled1 | 0.245819 V |
| 28 ms | bent1 | 0.244445 V |

Eight milliseconds after the change, the remaining difference from the 28 ms reading is **1.37 mV**. To reproduce the trace, run the netlist in LTspice, select trial 1 and plot V(FLEX1). This checks the electrical filter response. Mechanical motion and wireless latency are outside this test.

## Open the design

1. Clone or download this repository. Keep the seven schematic sheets together in [hardware](hardware/).
2. Open `hardware/Robotic Arm.kicad_pro` in KiCad 10 and enter **Glove_Schematic** from the root sheet.
3. Follow the [connector and pin map](verification/checks/PinMap.csv) or see the [review](docs/Glove_Review.pdf) for the ADC assignments, programming sequence and bench checklist.

## What the simulations show

Five LTspice circuits produced **524 measurements across 28 test cases**. All 28 passed the documented electrical checks. KiCad reported [zero errors and zero warnings](verification/checks/Verified.rpt) with the saved rule settings. A separate check matched 249 component pins across 68 parts to their footprint pad numbers.

| Test | Cases | Key result |
| --- | ---: | --- |
| [Supply](verification/ltspice/CheckSupply.cir) | 5 | The 3.3 V rail stayed between 3.281 and 3.340 V after 14 ms. Peak source current reached 826 mA. |
| [Reset](verification/ltspice/CheckReset.cir) | 5 | The supervisor held EN near 41 mV during dips. Recovery took 162–715 ms. |
| [I²C and interrupt](verification/ltspice/BusFinal.cir) | 6 | Changing the bus pull-ups from 3.3 kΩ to 2.2 kΩ reduced the longest simulated rise from 360 to 242 ns at 100 kHz. |
| [Flex sensors and controls](verification/ltspice/Sensors.cir) | 8 | Normal input voltages spanned 0.228–2.282 V across the modeled tolerances. Two additional fault conditions were included in the eight trials. |
| [Serial interfaces](verification/ltspice/Serial.cir) | 4 | The longest simulated ESP32 TX delay was 117 ns at 1 Mbaud. USB testing covered capacitive loading only. |

[Reproduce the checks and inspect the waveforms](verification/README.md)

## Before building a prototype

- Confirm the resistance of each actual sensor, calibrate it on the glove and verify the IMU supply and pin orientation.
- Use a protected 5 V USB-C source advertising at least 1.5 A. The glove has no automatic current-advertisement detector. Keep the motor supply separate.
- Check regulator temperature during repeated radio bursts. The supply model estimated up to 1.02 W of dissipation in U6 during a 4 ms load pulse.
- Verify USB enumeration, wireless behavior, travel limits and loss-of-link handling on hardware. The simulation models cover electrical behavior only.

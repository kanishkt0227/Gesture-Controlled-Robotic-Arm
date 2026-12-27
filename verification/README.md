# Glove verification · Revision B

[Project overview](../README.md) · [Schematic](../docs/Glove_Schematic.pdf) · [Design review and plots](../docs/Glove_Review.pdf) · [All measurements](data/LTspice_Measurements.csv)

The saved results cover five electrical test circuits. The input values come from the KiCad netlist. Functional models represent the ESP32 load, reset supervisor, switch ramp, bus drivers and translated signals. The LTspice supply test uses the standard `LT1963.lib` and `LT1962-1.8.sub` libraries. Radio communication, firmware, actual motion sensing, USB enumeration and board temperature require separate tests.

## Find a result

| Circuit | Trials | Time points | Signals to inspect |
| --- | ---: | ---: | --- |
| [Supply](ltspice/CheckSupply.log) | 5 | 391,311 | Plot V(v33), V(v18) and −I(VUSB) around the 760–764 ms current pulse. |
| [Reset](ltspice/CheckReset.log) | 5 | 200,591 | Compare V(en) and V(passive) during the dip starting at 5 ms. |
| [Sensor bus](ltspice/BusFinal.log) | 6 | 195,793 | Compare SDA and SCL on the IMU side (`_l`) and ESP32 side (`_h`). |
| [Flex and controls](ltspice/Sensors.log) | 8 | 140,611 | Inspect V(flex1) at 11 ms. Trials 1–6 switch from 7 to 150 kΩ. Trial 7 opens the sensor and trial 8 shorts it. |
| [Serial](ltspice/Serial.log) | 4 | 35,815 | Compare V(tx1) and V(crx) during the first TX edge. |
| **Total** | **28** | **964,121** | **524 measured values** |

The six flex channels share the same stimulus. Their identical traces describe the divider response. The physical bend angles require calibration on the glove.

The [engineering-unit CSV](data/LTspice_Measurements.csv) includes test conditions, units, signal meanings and original SI values. The [SI table](ltspice/Measurements.csv) is generated from the measurement logs. Each circuit starts numbering trials at 1. Filter by both circuit and trial.

## Inspect or rerun LTspice

For the power-supply test, extract [CheckSupply.raw.zip](ltspice/CheckSupply.raw.zip) into `verification/ltspice/` before opening the waveform in LTspice. The CSV exporter reads the ZIP directly. The archive contains a single unmodified waveform with 391,311 time points.

Open a `.raw` file in [ltspice](ltspice/) with the corresponding `.plt` file beside it. To rerun the test, copy the folder to a separate working directory and run each `.cir` file in LTspice. The archived runs used LTspice 26.2.1 at 27 °C. Local file paths in the exported netlist, logs and waveform titles have been shortened for portability. The recorded measurement tables and binary sample blocks are unchanged.

The [initial bus trial](comparison/BusInitial.cir) used 3.3 kΩ pull-ups. Its longest 30–70% rise was 360 ns. The [final trial](ltspice/BusFinal.cir) used 2.2 kΩ and reached 242 ns. Both operated at 100 kHz. The 300 ns design target provides timing margin at this frequency. The earlier comparison trials are excluded from the totals above.

## Reproduce the checks

Use Python 3.10 or later and run the commands below from the **repository root**. All scripts use the standard library. The first command reconstructs five LTspice inputs from [Verified.xml](checks/Verified.xml) in a temporary directory and compares them with the stored test circuits. The second validates the logged measurements and rewrites the SI table.

~~~sh
python verification/checks/check_inputs.py
python verification/checks/validate_runs.py verification/ltspice
~~~

To export the full waveform data, choose a new output directory. The exporter writes one CSV per circuit and preserves the variable time steps. Use an XY plot with time in seconds on the horizontal axis. LTspice reports source current into the positive terminal, so negate I(VUSB) for current drawn from the source.

~~~sh
python verification/checks/export_waveforms.py build/waveforms
~~~

### Check a fresh schematic export

Install KiCad 10 with its footprint libraries. Replace the example footprint path with the directory containing the `.pretty` folders. If `KICAD10_FOOTPRINT_DIR` is set in your shell, omit the final path argument in the fourth command.

~~~sh
mkdir build-audit
kicad-cli sch erc --exit-code-violations -o build-audit/erc.rpt "hardware/Robotic Arm.kicad_sch"
kicad-cli sch export netlist --format kicadxml -o build-audit/design.xml "hardware/Robotic Arm.kicad_sch"
python verification/checks/verify_connections.py build-audit/design.xml "/path/to/kicad/footprints"
python verification/checks/check_inputs.py build-audit/design.xml
~~~

The pin audit writes a BOM and pin map next to the XML file. It checks the intended Revision B topology, component values and assigned pad numbers. For deliberate circuit changes, review those expectations and rerun the affected tests.

| Evidence | Scope |
| --- | --- |
| [Initial ERC](checks/before.rpt) and [final ERC](checks/Verified.rpt) | The original 14 errors and 17 warnings were resolved. Both reports list the four checks disabled in the project settings. |
| [BOM](checks/BOM.csv) and [pin map](checks/PinMap.csv) | 68 parts, 249 pins, 33 connected nets and 46 unused pins |
| [Acceptance checks](checks/validate_runs.py) | Rail limits, reset timing, bus levels, sink currents, sensor settling, fault response and serial timing |

Before hardware testing, confirm that the actual flex sensors fall within the modeled range. The review includes the programming sequence and a checklist for power, temperature, sensor calibration and the future receiver.

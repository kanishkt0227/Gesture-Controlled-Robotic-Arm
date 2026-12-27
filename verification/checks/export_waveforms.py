"""Convert the five archived Rev B transient .raw files to CSV, using Python 3.10+.

This reader handles the real, uncompressed, stepped LTspice layout used here.
A 64-bit time value precedes the 32-bit values for each signal. The program
rejects other formats instead of guessing the sample layout.
"""
import argparse
from pathlib import Path
import re
from struct import Struct
from zipfile import ZipFile

SOURCE = Path(__file__).resolve().parents[1] / "ltspice"
TRIALS = {"CheckSupply": 5, "CheckReset": 5, "BusFinal": 6, "Sensors": 8, "Serial": 4}


def waveform(path):
    if path.is_file():
        data = path.read_bytes()
    else:
        with ZipFile(path.with_suffix(".raw.zip")) as archive:
            data = archive.read(path.name)
    header, separator, body = data.partition("Binary:\n".encode("utf-16le"))
    if not separator:
        raise ValueError(f"{path.name} has no supported binary header")
    header = header.decode("utf-16le")
    flags = set(re.search(r"(?m)^Flags:\s*(.*)", header)[1].split())
    if flags != {"real", "forward", "nocompression", "stepped"}:
        raise ValueError(f"Unsupported flags in {path.name} {flags}")
    variables = [
        line.split()[1]
        for line in header.split("Variables:\n")[-1].splitlines()
        if line.strip()
    ]
    layout = Struct("<d" + "f" * (len(variables) - 1))
    count = int(re.search(r"No\. Points:\s+(\d+)", header)[1])
    if variables[0] != "time" or count * layout.size != len(body):
        raise ValueError(f"Unexpected data layout in {path.name}")
    return variables, layout.iter_unpack(body)


def stepped_samples(rows):
    trial, last = 1, 0.0
    for row in rows:
        if row[0] < last:
            trial += 1
        last = row[0]
        yield trial, row


def export(name, dest):
    variables, rows = waveform(SOURCE / (name + ".raw"))
    columns = ["Trial", "Time (s)"] + [
        label + (" (A)" if label.startswith("I(") else " (V)") for label in variables[1:]
    ]
    count = 0
    trial = 0
    with (dest / (name + ".csv")).open("x", encoding="ascii", newline="") as out:
        out.write(",".join(columns) + "\n")
        for trial, row in stepped_samples(rows):
            out.write(f"{trial},{row[0]:.17g}," + ",".join(f"{v:.9g}" for v in row[1:]) + "\n")
            count += 1
    if trial != TRIALS[name]:
        raise ValueError(f"Unexpected number of trials in {name}")
    print(f"{name}   {trial} trials   {count:,} samples")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="A folder for new CSV files")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if any((args.output / (name + ".csv")).exists() for name in TRIALS):
        parser.error("Output CSV already exists. Choose a new output directory.")
    count = sum(export(name, args.output) for name in TRIALS)
    print(f"Exported {count:,} time points")


if __name__ == "__main__":
    main()

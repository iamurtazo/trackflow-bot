#!/usr/bin/env python3
import picar_4wd as fc
import time

def test_ultrasonic():
    print("=== Ultrasonic Sensor Test ===")
    print("Sweeping servo from -90 to 90 degrees...")
    for angle in range(-90, 100, 10):
        dist = fc.get_distance_at(angle)
        status = "CLR" if dist > 35 else "MED" if dist > 10 else "BLK" if dist >= 0 else "ERR"
        print(f"  angle={angle:3d}°  distance={str(dist):>5}cm  [{status}]")
        time.sleep(0.05)
    print()

def test_scan_step():
    print("=== Scan Step Test (threshold=10cm) ===")
    print("Running 3 full scan cycles...")
    for cycle in range(3):
        print(f"  Cycle {cycle + 1}: ", end="", flush=True)
        scan = None
        while scan is None or scan is False:
            scan = fc.scan_step(10)
        print(f"[{', '.join(str(s) for s in scan)}]  "
              f"(0=blocked, 1=medium, 2=clear)")
        time.sleep(0.1)
    print()

def test_grayscale():
    print("=== Grayscale Sensor Test ===")
    print("Place the car on different surfaces (white line, black tape, table edge).")
    print("Press Ctrl+C to stop.\n")
    try:
        while True:
            gs = fc.get_grayscale_list()
            line_status = fc.get_line_status(400, gs)
            on_edge = fc.is_on_edge(110, gs)
            line_label = {0: "CENTER", -1: "LEFT", 1: "RIGHT", None: "NONE"}
            print(f"  L={gs[0]:>5}  C={gs[1]:>5}  R={gs[2]:>5}  "
                  f"| line={line_label[line_status]:>6}  edge={'YES' if on_edge else 'NO '}")
            time.sleep(0.1)
    except KeyboardInterrupt:
        print()

def main():
    print("PiCar-4WD Diagnostic Tool")
    print("=" * 40)
    print("1 - Ultrasonic sweep test")
    print("2 - Scan step test")
    print("3 - Grayscale sensor test")
    print("4 - All tests")
    print()

    try:
        choice = input("Select test (1/2/3/4): ").strip()
    except (KeyboardInterrupt, EOFError):
        print()
        return

    if choice in ("1", "4"):
        test_ultrasonic()
    if choice in ("2", "4"):
        test_scan_step()
    if choice in ("3", "4"):
        test_grayscale()

    print("Done.")

if __name__ == "__main__":
    try:
        main()
    finally:
        fc.stop()

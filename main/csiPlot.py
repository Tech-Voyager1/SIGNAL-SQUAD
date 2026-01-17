import serial
import numpy as np
import time

ser = serial.Serial('COM10', 115200, timeout=1)

print("Time(s)\tAmplitude")
start_time = time.time()

while True:
    line = ser.readline().decode(errors='ignore').strip()

    if "CSI:" not in line:
        continue

    try:
        csi_str = line.split("CSI:")[1]
        raw = list(map(int, csi_str.split(",")[:-1]))

        # 🔴 IMPORTANT SAFETY CHECK
        if len(raw) < 4:   # need at least 2 (I,Q) pairs
            continue

        I = np.array(raw[::2])
        Q = np.array(raw[1::2])

        amplitude = np.sqrt(I**2 + Q**2)

        # another safety check
        if amplitude.size == 0:
            continue

        mean_amp = np.mean(amplitude)

        t = time.time() - start_time
        print(f"{t:.2f}\t{mean_amp:.2f}")

    except:
        continue

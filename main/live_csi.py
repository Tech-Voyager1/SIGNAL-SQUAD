# import serial
# import sys

# # idf.py
# PORT = 'COM10'
# BAUD = 00  # If your ESP32 is sending data very fast, try 921600
# BUFFER_SIZE = 1024 * 10 # 10KB buffer

# def fast_serial_reader():
#     try:
#         # Open serial with a larger internal buffer
#         ser = serial.Serial(PORT, BAUD, timeout=0.1)
#         ser.set_buffer_size(rx_size=65536) 
        
#         print(f"Connected to {PORT}. Listening for CSI data...\n")
        
#         # Clear the buffer of any 'xxxxx' noise before starting
#         ser.reset_input_buffer()
        
#         remainder = b""

#         while True:
#             # Read a chunk of data
#             if ser.in_waiting > 0:
#                 chunk = ser.read(ser.in_waiting)
#                 lines = (remainder + chunk).split(b'\n')
                
#                 # The last element might be incomplete, save it for the next loop
#                 remainder = lines.pop()
                
#                 for line in lines:
#                     try:
#                         decoded_line = line.decode('utf-8').strip()
#                         if "CSI" in decoded_line:
#                             # Using sys.stdout.write is slightly faster than print()
#                             sys.stdout.write(decoded_line + '\n')
#                             sys.stdout.flush()
#                     except UnicodeDecodeError:
#                         # Skip corrupted fragments
#                         continue

#     except serial.SerialException as e:
#         print(f"Error: {e}")
#     except KeyboardInterrupt:
#         print("\nStopped by user.")
#     finally:
#         if 'ser' in locals():
#             ser.close()

# if __name__ == "__main__":
#     fast_serial_reader()

# import serial
# from datetime import datetime




# PORT = "COM10"
# BAUD = 921600

# ser = serial.Serial(PORT, BAUD, timeout=1)

# import math



# def process_csi_line(line, amp_threshold=5):
#     """
#     Extracts good CSI subcarriers from one CSI line
#     Returns list of (I, Q, amplitude)
#     """

#     # Ensure CSI exists
#     if "CSI:" not in line:
#         print("Invalid CSI data")
#         return 0
#     # else:
#     #     print(line)
#     # Extract numbers after CSI:
#     try:
#         csi_part = line.split("CSI:")[1]
#         # print(csi_part)
#         values = [int(x) for x in csi_part.split(",") if x.strip() != ""]
        
#         # print(values)
#     except:
#         print("AN error occured while extract csi")
#         return

#     good_subcarriers = []

#     # Process as I/Q pairs
#     for i in range(0, len(values) - 1, 2):
#         I = values[i]
#         Q = values[i + 1]

#         # Ignore null subcarriers
#         if I == 0 and Q == 0:
#             continue

#         amplitude = math.sqrt(I*I + Q*Q)

#         # Good subcarrier condition
#         if amplitude >= amp_threshold:
#             good_subcarriers.append((I, Q, round(amplitude, 2)))

    
#     return good_subcarriers

# def calculate_average_amplitude(data_list):
#     """
#     Takes a list of tuples (i, q, amplitude) and returns the average 
#     of all amplitude values.
#     """
#     if not data_list:
#         return 0.0
    
#     # Extract the third element (index 2) from each tuple
#     amplitudes = [item[2] for item in data_list]
    
#     # Calculate the average
#     average = sum(amplitudes) / len(amplitudes)
    
#     return average


# print(f"Listening on {PORT} at {BAUD}")

# while True:
#     try:
#         line = ser.readline()

#         if line:
#             # Decode safely (THIS IS IMPORTANT)
#             arrival_time = datetime.now().strftime("%H:%M:%S.%f")[:-3]
#             text = line.decode(errors="ignore").strip()
#             print("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
#             print("\n----------------------------------- RAW DTA ---------------------------------------------------\n")
#             print(text)
            
#             good_subcarriers = process_csi_line(text)
#             if(good_subcarriers == 0): continue
#             print("\n----------------------------------- GOOD SUBCARRIERS ---------------------------------------------------\n")
#             print("Total good subcarriers =",len(good_subcarriers))
#             print("\n",good_subcarriers)
#             print("\n----------------------------------- AVERAGE AMPLITUDE ---------------------------------------------------\n")
#             print(f"\n[ Line processed at: {arrival_time} ]")
#             print("Average amplitude =",calculate_average_amplitude(good_subcarriers))


#     except KeyboardInterrupt:
#         print("Stopped")
#         break




import serial
from datetime import datetime
import math
import sys
import numpy as np
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore, QtWidgets

# --- CONFIGURATION ---
PORT = "COM10"
BAUD = 921600
WINDOW_SIZE = 200  # Number of points shown on the graph at once

# --- CSI PROCESSING FUNCTIONS ---
def process_csi_line(line, amp_threshold=5):
    if "CSI:" not in line:
        return 0
    try:
        csi_part = line.split("CSI:")[1]
        values = [int(x) for x in csi_part.split(",") if x.strip() != ""]
    except:
        return 0

    good_subcarriers = []
    for i in range(0, len(values) - 1, 2):
        I, Q = values[i], values[i + 1]
        if I == 0 and Q == 0:
            continue
        amplitude = math.sqrt(I*I + Q*Q)
        if amplitude >= amp_threshold:
            good_subcarriers.append((I, Q, round(amplitude, 2)))
    return good_subcarriers

def calculate_average_amplitude(data_list):
    if not data_list or data_list == 0:
        return 0.0
    amplitudes = [item[2] for item in data_list]
    return sum(amplitudes) / len(amplitudes)

# --- PLOTTING CLASS ---
class CareWaveVisualizer:
    def __init__(self):
        self.app = QtWidgets.QApplication(sys.argv)
        self.win = pg.GraphicsLayoutWidget(show=True, title="CareWave CSI Monitor")
        self.win.resize(1000, 500)
        self.plot = self.win.addPlot(title="Real-time CSI Average Amplitude")
        self.plot.setLabel('left', 'Amplitude')
        self.plot.setLabel('bottom', 'Time (Samples)')
        self.plot.showGrid(x=True, y=True)
        
        # Cyan line for visibility
        self.curve = self.plot.plot(pen=pg.mkPen(color='#00FFFF', width=2))
        self.data_buffer = np.zeros(WINDOW_SIZE)

    def update(self, val):
        self.data_buffer = np.roll(self.data_buffer, -1)
        self.data_buffer[-1] = val
        self.curve.setData(self.data_buffer)
        self.app.processEvents() # Keeps the window responsive

# --- MAIN EXECUTION ---
try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    ser.set_buffer_size(rx_size=65536) # Prevent overflow
    print(f"Listening on {PORT} at {BAUD}...")
except Exception as e:
    print(f"Could not open serial port: {e}")
    sys.exit()

viz = CareWaveVisualizer()

while True:
    try:
        line = ser.readline()
        if line:
            arrival_time = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            text = line.decode(errors="ignore").strip()
            
            good_subcarriers = process_csi_line(text)
            
            if good_subcarriers != 0 and len(good_subcarriers) > 0:
                avg_amp = calculate_average_amplitude(good_subcarriers)
                
                # --- UPDATE GRAPH ---
                viz.update(avg_amp)
                
                # --- PRINT DATA ---
                print(f"[{arrival_time}] Amp: {avg_amp:.2f} | Subcarriers: {len(good_subcarriers)}")

    except KeyboardInterrupt:
        print("\nStopping...")
        break
    except Exception as e:
        print(f"Error: {e}")

ser.close()
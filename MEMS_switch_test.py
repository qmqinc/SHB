# import pyvisa
# import time

# def setup_mems_switch(com_port):
#     rm = pyvisa.ResourceManager()
    
#     try:
#         # Open connection with exact manual specifications
#         switch = rm.open_resource(com_port)
#         switch.baud_rate = 115200
#         switch.data_bits = 8
#         switch.parity = pyvisa.constants.Parity.none
#         switch.stop_bits = pyvisa.constants.StopBits.one
        
#         # Enable RTS/CTS Hardware Handshake
#         switch.flow_control = pyvisa.constants.ControlFlow.rts_cts
        
#         # Set terminators according to the manual (\n for write, \r\n for read)
#         switch.write_termination = '\n'
#         switch.read_termination = '\r\n'
        
#         # Test connection
#         identity = switch.query("I?")
#         print(f"Connected to: {identity}")
        
#         return switch
        
#     except Exception as e:
#         print(f"Failed to connect: {e}")
#         return None

# # --- Main Execution ---
# # Note: Check Device Manager to find your exact COM port (e.g., 'ASRL3::INSTR' for COM3)
# my_switch = setup_mems_switch('ASRL4::INSTR')

# if my_switch:
#     # Query current state
#     current_state = my_switch.query("S?")
#     print(f"Starting state is: {current_state}")
    
#     # Change to Cross State (State 2)
#     print("Switching to State 2...")
#     my_switch.write("S 2")
#     time.sleep(0.1) # Brief pause for mechanical actuation
    
#     # Verify the change
#     new_state = my_switch.query("S?")
#     print(f"New state is: {new_state}")
    
#     # Always close the connection when finished
#     my_switch.close()

import time
import pyvisa
from pulsestreamer import PulseStreamer, Sequence

# ==========================================================
# # STEP 1: Initialize absolute state via USB 
# # ==========================================================
# rm = pyvisa.ResourceManager()
# try:
#     # Replace with your actual COM port
#     switch = rm.open_resource('ASRL4::INSTR', baud_rate=115200)
#     switch.write_termination = '\n'
    
#     # Force the switch into State 1 (Bar State) before the sequence begins
#     print("Initializing switch to State 1...")
#     switch.write("S 1")
#     time.sleep(0.1) # Wait 100ms for mechanical actuation
#     switch.close()
# except Exception as e:
#     print(f"USB Init failed: {e}")

# ==========================================================
# STEP 2: Fire the fast toggle via Pulse Streamer
# ==========================================================
# Connect to your Pulse Streamer (Replace with your specific IP address)
ps = PulseStreamer('169.254.8.2') 
seq = Sequence()

# Define the toggle pulse pattern (durations are in nanoseconds)
# We hold the signal HIGH (1) for 10 microseconds, then drop it LOW (0).
# The exact moment it hits the '0' is the falling edge that toggles the switch.
toggle_pattern = [(5e7, 1), (1e3, 0),(5e7, 1), (1e3, 0),(5e7, 1)]

# Assign this pattern to Digital Channel 0 (Connected to the BNC CON6)
seq.setDigital(2, toggle_pattern)

# You can easily map this alongside your Pump AOM!
# Example: seq.setDigital(1, pump_aom_pattern)

# Stream the sequence! The switch will immediately jump to State 2
print("Streaming pulse... Toggling switch to State 2 via Hardware Trigger!")
ps.stream(seq,n_runs=1)
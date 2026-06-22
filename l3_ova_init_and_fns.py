# import pyvisa
# import time

# class SantecOVA:
#     def __init__(self, address):
#         """Initializes the connection to the attenuator."""
#         self.rm = pyvisa.ResourceManager('@py')
#         try:
#             self.instrument = self.rm.open_resource(address)
#             self.instrument.write_termination = '\n'
#             self.instrument.read_termination = '\n'
#             self.instrument.timeout = 2000
            
#             device_id = self.instrument.query("*IDN?")
#             print(f"Connected to OVA: {device_id}")
#         except pyvisa.errors.VisaIOError as e:
#             raise RuntimeError(f"Could not connect to attenuator at {address}. Error: {e}")

#     def wait_until_done(self):
#         """Pauses the code until the attenuator finishes moving its motors."""
#         # *OPC? returns '1' when all pending operations finish
#         while self.instrument.query("*OPC?") != '1':
#             time.sleep(0.1)

#     def set_shutter(self, closed: bool):
#         """True blocks the beam (>100dB). False lets light through."""
#         state = "1" if closed else "0"
#         self.instrument.write(f"OUTput:STATe {state}")
#         self.wait_until_done()

#     def set_wavelength(self, wavelength_nm):
#         """Sets the calibration wavelength in nanometers."""
#         self.instrument.write(f"INput:WAVelength {wavelength_nm}")
#         self.wait_until_done()

#     def set_attenuation_db(self, db_val):
#         """Attenuates the laser by a relative dB value."""
#         self.instrument.write(f"INput:ATTenuation {db_val}")
#         self.wait_until_done()
        
#     def set_power_dbm(self, dbm_val):
#         """Sets an absolute target output power in dBm (requires input calibration)."""
#         self.instrument.write(f"OUTput:POWer {dbm_val}")
#         self.wait_until_done()

#     def get_current_attenuation(self):
#         """Reads back the current dB setting."""
#         return self.instrument.query("INput:ATTenuation?")

#     def close(self):
#         """Safely closes the connection to the hardware."""
#         self.instrument.close()
#         print("Attenuator connection safely closed.")

#     # These allow the class to be used in a 'with' statement for maximum safety
#     def __enter__(self):
#         return self

#     def __exit__(self, exc_type, exc_val, exc_tb):
#         self.close()
# NOTE: This code needs very little modification and documentation since it's so fundamental. Once done this can be closed unless another import is required, in which case import it here first.

# =======================================================================================
# All imports needed for the code should start off here as well.
# =======================================================================================

import os
import socket
import pyvisa
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import sys
import numpy as np
import pathlib
import pyvisa
import time
import matplotlib.pyplot as plt
import math
import threading
import pandas as pd
import os
from datetime import datetime
import struct
from pathlib import Path
import matplotlib.ticker as ticker
import matplotlib.colors as mcolors
import re
import random
from pathlib import Path  # Import Path



# UNIVERSALTERMINATOR = "\t"  # terminator for server-proxy connection communication

# ========================================================================================================
# Laser connection via server (port 9999)
# ========================================================================================================

# def connect_laser():
#     """
#     Returns a lightweight interface to interact with the laser
#     via the persistent laser connector running in background.
#     """

#     class LaserProxy:
#         '''
#         Note:
#         - self.sock.recv will receive stuff from the server
#         - self.sock.sendall will send stuff to the server
#         Only write and query are accepted here
#         '''
#         def __init__(self, host="localhost", port=9999):    # laser socket on 9999 from server
#             self.host = host
#             self.port = port

#         def write(self, command):
#             with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#                 s.connect((self.host, self.port))
#                 s.sendall(f"__WRITE__{command}{UNIVERSALTERMINATOR}".encode())
        
#         def query(self, command):
#             with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#                 s.connect((self.host, self.port))
#                 s.sendall(f"__QUERY__{command}{UNIVERSALTERMINATOR}".encode())
#                 return s.recv(1024).decode().strip()        # Anything that comes from the laser wouldn't be more than 1024 bytes long
        

#         # def close(self):
#         #     self.sock.close()       # closes the socket, nothing to do with the server

#     # 
#     return LaserProxy()

# print("🔬 Connecting to laser server via proxy ...")
# TSL = connect_laser()
# print("✅ Laser proxy client ready, Laser ID:", TSL.query("*IDN?"))
# print()

    # def _reconnect(self):
    #     """
    #     To reconnect the TCP socket between the proxy and server.
    #     """
    #     try:
    #         self.sock.close()       # if this fails, we are dealing with something dead anyway
    #     except:
    #         pass
    #     self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    #     self.sock.connect((self.host, self.port))

    # def _ensure_connection(self):
    #     """
    #     Ensure we are not using a dead socket, and we are alive and ready to go.
    #     """
    #     try:
    #         self.sock.sendall(f"__PING__{UNIVERSALTERMINATOR}".encode())
    #         resp = self.read()
    #         if resp != "PONG":
    #             raise Exception("Invalid heartbeat")
    #     except:
    #         print("🔁 Socket broken. Reconnecting...")
    #         self._reconnect()
    
    # def read(self, chunk_size=1024, timeout=1.0):       # laser readout is small, doesn't need that much memory, 1024 is enough. 
    #     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    #         s.connect((self.host, self.port))
    #         s.sendall(command.encode())
    #     # self.sock.settimeout(timeout)       # Just a safety check; reading shouldn't take that long!

    #     data = "".encode()
    #     while not data.endswith(UNIVERSALTERMINATOR.encode()):
    #         chunk = self.sock.recv(chunk_size)
    #         if not chunk:   # Means that no more data is coming through, time to stop reading
    #             break
    #         data += chunk       # append to the empty byte string
    #     return data.decode().removesuffix(UNIVERSALTERMINATOR).strip()    # Decoding needed since received as encoded. 
    
# ========================================================================================================
# Oscilloscope connection via server (port 9998)
# ========================================================================================================

def connect_oscilloscope():
    """
    Connects to the oscilloscope.
    """
    scope = None
    is_connected = False

    try:
        print("Wait for it...")
        rm = pyvisa.ResourceManager('@py')      # force pyvisa-py usage instead of NI instruments
        #rm = pyvisa.ResourceManager() #Try without pyvisa-py
        print(rm)       # To confirm it's NI-VISA or pyvisa-py
        scope = rm.open_resource("TCPIP::169.254.112.67::INSTR", read_termination="\n")
        # scope = rm.open_resource("TCPIP::169.254.112.67::5555::SOCKET", read_termination="\n")
        print('changed')
        time.sleep(0.1)
        # scope = rm.open_resource("TCPIP::192.168.0.17::5025::SOCKET", read_termination="\n")
        # scope.timeout = 5000        # 5000 milliseconds s
        # print("✅ Connected to:", scope.query("*IDN?").strip())
        return scope
    
    except pyvisa.errors.VisaIOError as e:
        print("❌ VISA connection failed:", e)

        try:
            scope.close()  # if it exists
        except:
            pass

        return None


print("📡 Connecting to oscilloscope...")
oscilloscope = connect_oscilloscope()
print("✅ Oscilloscope ID:", oscilloscope.query("*IDN?"))
time.sleep(0.1)
print()

DEBUG_PRINT = False
def debug_print(statement):
    if DEBUG_PRINT:
        print(statement)
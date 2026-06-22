# ======================================================================================================
# Laser direct connection (no server proxy stuff)
# ======================================================================================================
import pyvisa
import socketserver
import time
from datetime import datetime

rm = pyvisa.ResourceManager('@py')
laser = None
is_connected = False

# print("Server v9")

# for _ in range(2):  # Try 2 times
#     if is_connected:
#         break

#     try:
#old : TCPIP::192.168.0.30::5000::SOCKET
laser = rm.open_resource("TCPIP::169.254.0.30::5000::SOCKET", read_termination="\r")
# termination character is to and from the oscilloscope. 
# Writing to the oscil adds it automatically, reading auto removes it. 
laser_id = laser.query("*IDN?").strip()
print("✅ Laser connection established.")
print(f"🔬 Laser ID: {laser_id}")
is_connected = True

    # except pyvisa.VisaIOError:
    #     if laser is not None:
    #         try:
    #             laser.close()
    #         except Exception:
    #             pass
    #     print("🔁 Retrying laser connection...")
    #     time.sleep(0.5)

TSL = laser 

# ========================================================================================================================

# # Other imports in the l1_imports_and_devices; these imports are only for the laser.

# import socket

# # UNIVERSALTERMINATOR = "\t"  # terminator for server-proxy connection communication

# # ========================================================================================================
# # Laser connection via server (port 9999)
# # ========================================================================================================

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
#             """General purpose command, most commonly used"""
#             with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#                 s.connect((self.host, self.port))
#                 s.sendall(command.encode())
        
#         def query(self, command):
#             if not command.endswith("?"):
#                 raise NameError("Queries must end with a ?")
#             with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#                 s.connect((self.host, self.port))
#                 s.sendall(command.encode())
#                 return s.recv(1024).decode().strip()        # Anything that comes from the laser wouldn't be more than 1024 bytes long
        
#         def read(self, command):
#             """Hardly ever used, added here for redundancy and robustness"""
#             with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#                 s.connect((self.host, self.port))
#                 s.sendall(f"_r_{command}".encode())
#                 return s.recv(1024).decode().strip()        # Anything that comes from the laser wouldn't be more than 1024 bytes long

#     return LaserProxy()

# print("🔬 Connecting to laser server via proxy ...")
# TSL = connect_laser()
# print("✅ Laser proxy client ready, Laser ID:", TSL.query("*IDN?"))
# print()


#     # def _reconnect(self):
#     #     """
#     #     To reconnect the TCP socket between the proxy and server.
#     #     """
#     #     try:
#     #         self.sock.close()       # if this fails, we are dealing with something dead anyway
#     #     except:
#     #         pass
#     #     self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#     #     self.sock.connect((self.host, self.port))

#     # def _ensure_connection(self):
#     #     """
#     #     Ensure we are not using a dead socket, and we are alive and ready to go.
#     #     """
#     #     try:
#     #         self.sock.sendall(f"__PING__{UNIVERSALTERMINATOR}".encode())
#     #         resp = self.read()
#     #         if resp != "PONG":
#     #             raise Exception("Invalid heartbeat")
#     #     except:
#     #         print("🔁 Socket broken. Reconnecting...")
#     #         self._reconnect()
    
#     # def read(self, chunk_size=1024, timeout=1.0):       # laser readout is small, doesn't need that much memory, 1024 is enough. 
#     #     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#     #         s.connect((self.host, self.port))
#     #         s.sendall(command.encode())
#     #     # self.sock.settimeout(timeout)       # Just a safety check; reading shouldn't take that long!

#     #     data = "".encode()
#     #     while not data.endswith(UNIVERSALTERMINATOR.encode()):
#     #         chunk = self.sock.recv(chunk_size)
#     #         if not chunk:   # Means that no more data is coming through, time to stop reading
#     #             break
#     #         data += chunk       # append to the empty byte string
#     #     return data.decode().removesuffix(UNIVERSALTERMINATOR).strip()    # Decoding needed since received as encoded. 
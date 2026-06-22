# base_idp.py v1.0
# based on cobrite-demo.py v1.0 by Felix Correll
# 2024-02-01
# Joseph Hopfmueller
# ID Photonics

import socket
import serial

class IDPInstrument:
    def __init__(self, host='192.168.0.1', port=2000, timeout=0, usb=False):
        self.usb = usb
        self.host = host
        self.port = port

        if self.usb:
            self.serial = serial.Serial(self.port, 115200, timeout=timeout)
        else:
            self.socket = socket.socket()
            if timeout == 0:
                self.socket.settimeout(None)
            else:
                self.socket.settimeout(timeout)
            self.socket.connect((self.host, int(self.port)))

    def sendScpi(self, command:str, verbose:int=0) -> str:
        '''
        sends a scpi command to device
        command: SCPI command string, refer to documentation for allowed commands and syntax
        verbose: verbosity setting. 1 for RX, 2 for RX and TX, no printing for any other setting
        '''
        command = command.rstrip('\n')
        if verbose>=2:
            print('TX: ' + command)
        if self.usb:
            self.serial.write((command + '\n').encode())
            self.serial.flush()
            reply = ''
            while reply.find('\n') < 0:
                reply = reply + self.serial.read(255).decode('latin1')
        else:
            self.socket.sendall(bytearray(command + '\n', 'utf-8'))
            reply = ''
            while reply.find('\n') < 0:
                reply = reply + self.socket.recv(1024).decode('utf-8')

        if verbose>=2:
            print('RX: ' + reply)
        elif verbose == 1:
            print(reply)
        return reply
    
    def writeScpi(self, command:str) -> None:
        '''
        sends a scpi command to device
        command: SCPI command string, refer to documentation for allowed commands and syntax
        '''
        command = command.rstrip('\n')
        if self.usb:
            self.serial.write((command + ';\n').encode())
            self.serial.flush()
        else:
            self.socket.sendall(bytearray(command + ';\n', 'utf-8'))

    def readScpi(self) -> str:
        '''
        reads a scpi response to device
        '''
        if self.usb:
            reply = ''
            while reply.find('\n') < 0:
                reply = reply + self.serial.read(255).decode('latin1')
        else:
            reply = ''
            while reply.find('\n') < 0:
                reply = reply + self.socket.recv(1024).decode('utf-8')
        return reply

    def close(self):
        if not self.usb:
            self.socket.close()

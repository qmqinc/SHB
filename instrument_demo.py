# instrument_demo.py v1.1
# based on cobrite-demo.py v1.0 by Felix Correll
# 2024-02-01
# Joseph Hopfmueller
# ID Photonics

from base_idp import IDPInstrument # import class definition

## connection over IP:
instrument = IDPInstrument(host='192.168.0.1', port=2000, timeout=0, usb=False)

## all options:
##  `host` is the ip or hostname (defaults to '192.168.0.1')
##  `port` is the port of the control connection (defaults to 2000)
##  `timeout` is the connection timeout (defaults to 0 -> no timeout)
##  `usb` controls whether the connection should be opened via usb or IP

## connection over usb:
instrument = IDPInstrument(usb=True, port='COM4', timeout=0)


idn = instrument.sendScpi('*idn?')          # get IDN string
print(f'IDN: {idn.strip()}')
mac = instrument.sendScpi('macaddress?')    # get MAC address
print(f'MAC: {mac.strip()}')
ip = instrument.sendScpi('ipaddr?')         # get IP address
print(f'IP:  {ip.strip()}')

instrument.close()
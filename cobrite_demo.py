# cobrite_demo.py v1.1
# based on cobrite-demo.py v1.0 by Felix Correll
# 2024-02-01
# Joseph Hopfmueller
# ID Photonics

from base_idp import IDPInstrument # import class definition

## connection over IP:
# cobrite = IDPInstrument(host='192.168.0.1', port=2000, timeout=0, usb=False)

## all options:
##  `host` is the ip or hostname (defaults to '192.168.0.1')
##  `port` is the port of the control connection (defaults to 2000)
##  `timeout` is the connection timeout (defaults to 0 -> no timeout)
##  `usb` controls whether the connection should be opened via usb or IP

## connection over usb:
cobrite = IDPInstrument(usb=True, timeout=0, port='COM4')


idn = cobrite.sendScpi('*idn?')             # get IDN string
print(f'IDN:        {idn.strip()}')
mac = cobrite.sendScpi('macaddress?')       # get MAC address
print(f'MAC:        {mac.strip()}')
ip = cobrite.sendScpi('ipaddr?')            # get IP address
print(f'IP:         {ip.strip()}')

cobrite.sendScpi('freq 1,1,1,193.4145')     # set frequency of laser 1 to 193.4145 THz
cobrite.sendScpi('pow 1,1,1,11.5')          # set power of laser 1 to 11.5 dBm
cobrite.sendScpi('stat 1,1,1,1')            # turn on laser 1
print('tuning laser 1...')
cobrite.sendScpi('bwai 1,1,1')              # wait for CoBrite to finish tuning laser 1
wav = cobrite.sendScpi('wav? 1,1,1')        # get wavelength of laser 1
print(f'wavelength: {wav.strip()}')
config = cobrite.sendScpi('conf? 1,1,1')    # get configuration of laser 1
print(f'config:     {config.strip()}')
cobrite.sendScpi('stat 1,1,1,0')            # turn off laser 1

cobrite.close()                             # close connection
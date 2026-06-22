from l3bufferlayer import *


'''
This file contains the following functions:
T1: performs experiment to measure T1 time on oscilloscope
'''

def T1_experiment_high_to_low(HIGH_TIME_ms = 2000, T_t1_ms = 40, pulsestreamer_ports: list[int] = None):
    '''
    This function sends a pulse at high for HIGH_TIME miliseconds and then triggers the oscilloscope before send a low pulse (no pulse sent by pulsestreamer)
    Data is recorded by oscilloscope while pulse is low
    Pulsestreamer sends a high pulse T_t1 miliseconds after a low pulse is sent.\n
    pulsestream_ports is the list of digital ports where you want to output the signal from the pulsestreamer. By default, the ports are 0 and 1
    '''

    if pulsestreamer_ports == None:
        pulsestreamer_ports = [0,1]
    oscilloscope.write(':STOP')     # Quickly "engineering reset" the oscilloscope
    time.sleep(0.1)                 # Small delay to let oscilloscope settle before running and arming trigger

    oscilloscope.write(':SINGLE')   # Need oscilloscope to set to single to catch the single trigger before it can capture anything
    time.sleep(1.0) # Small delay to confirm trigger preparation
    # The trigger will automatically start capturing once the trigger is detected

    # set_pulse_streamer_constant_state("HIGH")

    high_time_s = HIGH_TIME_ms / 10**3      # convert ms to s
    # Implement delay of h_t seconds
    time.sleep(high_time_s)

    print(f"Streamer high pulse for {HIGH_TIME_ms}ms")
    pulse_streamer_HIGH()               # Sends a constantly high pulse

    send_pulse_to_multi_port(T_t1_ms, pulse = 0)   # Trigger the pulse streamer to send low #does not fire yet
    
    #oscilloscope.write(':TRIGger:FORCe')  # Triggers oscilloscope
    # print("Oscilloscope is triggered, oscilloscope starting")       
    # print("Triggering the start of oscilloscope sequence now")
    PS.startNow()       # Sends trigger to pulsestreamer immediately after. startNow send the last pulse (send_pulse_to_multi_port(T_t1_ms, pulse = 0) in this case )
    print(f"Streamer low pulse for {T_t1_ms}ms")
    # print("Pulse streamer is back on perpetually high.")
    # REARM = False
    # while not REARM:
    #     REARM = PS.rearm()

    return 0

def T1_experiment_low_to_high(LOW_TIME_ms = 2000, T_t1_ms = 2, pulsestreamer_ports: list[int] = None):
    '''
    This function sends a pulse at high for HIGH_TIME miliseconds and then triggers the oscilloscope before send a low pulse (no pulse sent by pulsestreamer)
    Data is recorded by oscilloscope while pulse is low
    Pulsestreamer sends a high pulse T_t1 miliseconds after a low pulse is sent.\n
    pulsestream_ports is the list of digital ports where you want to output the signal from the pulsestreamer. By default, the ports are 0 and 1
    '''
    if pulsestreamer_ports == None:
        pulsestreamer_ports = [0, 1]
    low_time_s = LOW_TIME_ms / 10**3      # convert ms to s
    print(f"Streamer low pulse for {LOW_TIME_ms}ms")
    pulse_streamer_LOW()               # Sends a constantly low pulse

    oscilloscope.write(':STOP')     # Quickly "engineering reset" the oscilloscope
    time.sleep(0.1)                 # Small delay to let oscilloscope settle before running and arming trigger

    oscilloscope.write(':SINGLE')   # Need oscilloscope to set to single to catch the single trigger before it can capture anything
    time.sleep(1) # Small delay to confirm trigger preparation
    # The trigger will automatically start capturing once the trigger is detected

    # low_time_s = LOW_TIME_ms / 10**3      # convert ms to s
    # print(f"Streamer low pulse for {LOW_TIME_ms}ms")
    # pulse_streamer_LOW()               # Sends a constantly high pulse

    # Implement delay of h_t seconds
    time.sleep(low_time_s)

    print(f"Sending pulse via ports {pulsestreamer_ports}")
    send_pulse_to_multi_port(T_t1_ms, ch=pulsestreamer_ports, digital_ports_on_after_pattern=[])   # Trigger the pulse streamer to send low
    
    #oscilloscope.write(':TRIGger:FORCe')  # Triggers oscilloscope
    # print("Oscilloscope is triggered, oscilloscope starting")
    # print("Triggering the start of oscilloscope sequence now")
    PS.startNow()       # Sends trigger to pulsestreamer immediately after
    print(f"Streamer high pulse for {T_t1_ms}ms")
    # print("Pulse streamer is back on perpetually high.")
    # REARM = False
    # while not REARM:
    #     REARM = PS.rearm()

    return 0
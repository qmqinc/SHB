from l4bufferlayer import *
def T2_experiment_high_to_low(HIGH_TIME_1_ms = 200,HIGH_TIME_2_ms = 100,  T_t2_ms = 100,  pulsestreamer_ports: list[int] = None):
    '''
    This function sends a pulse at high for HIGH_TIME miliseconds and then triggers the oscilloscope before send a low pulse (no pulse sent by pulsestreamer)
    Data is recorded by oscilloscope while pulse is low
    Pulsestreamer sends a high pulse T_t1 miliseconds after a low pulse is sent.\n
    pulsestream_ports is the list of digital ports where you want to output the signal from the pulsestreamer. By default, the ports are 0 and 1
    '''

    if pulsestreamer_ports == None:
        pulsestreamer_ports = [0,1]
    # oscilloscope.write(':STOP')     # Quickly "engineering reset" the oscilloscope
    # time.sleep(0.1)                 # Small delay to let oscilloscope settle before running and arming trigger

    # oscilloscope.write(':SINGLE')   # Need oscilloscope to set to single to catch the single trigger before it can capture anything
    # time.sleep(1.0) # Small delay to confirm trigger preparation
    # # The trigger will automatically start capturing once the trigger is detected

    # # set_pulse_streamer_constant_state("HIGH")
    # #setup_trigger()
    # #oscilloscope.write(':TRIGger:SWEep AUTO')
    # oscilloscope.write(':TFORce')
    high_time_1_s = HIGH_TIME_1_ms / 10**3      # convert ms to s
    high_time_2_s = HIGH_TIME_2_ms / 10**3
    send_pulse_to_multi_port(T_t2_ms, pulse = 0)   # Trigger the pulse streamer to send low to close the AOM
    pulse_streamer_HIGH()               # Sends a constantly high pulse for 1st pulse
    # Implement delay of h_t seconds
    time.sleep(high_time_1_s)

    print(f"Streamer high pulse for {HIGH_TIME_1_ms}ms")

    PS.startNow() #send trigger to pulse streamer, close AOM, prepare to fire 2nd pulse
    # pulse_streamer_LOW()
    # time.sleep(T_t2_ms/10**3)


    pulse_streamer_HIGH()               # Sends the second constantly high pulse
    time.sleep(high_time_2_s)


    
    # oscilloscope.write(':TRIGger:FORCe')  # Triggers oscilloscope
    # print("Oscilloscope is triggered, oscilloscope starting")       
    # print("Triggering the start of oscilloscope sequence now")
    #PS.startNow()       # Sends trigger to pulsestreamer immediately after
    pulse_streamer_LOW()               # close the AOM to receive the echo
    
    print(f"Streamer low pulse for {2*T_t2_ms}ms")
    # print("Pulse streamer is back on perpetually high.")
    # REARM = False
    # while not REARM:
    #     REARM = PS.rearm()

    return 0
from l2bufferlayer import *
from pulsestreamer import PulseStreamer, Sequence, TriggerRearm, TriggerStart, OutputState


def pulse_streamer_pulsing(D:float, T:float, perpetually_on:bool=False, channels=None):
     # This is just for the AOM to be like it's not even there if set to True

    # Create a sequence object
    sequence = PS.createSequence()

    # Time period of one cycle in seconds, e.g. 1*10**(-6) is one microsecond
    # T = 0.05         # modify this according to what I want

    # Duty ratio (fraction of on-time during one cycle). A float from 0 to 1.
    # D = 0       # modify this according to what I want

    # =============================================================================
    # Remainder is just to convert accordingly and run an infinitely long sequence
    # =============================================================================

    if channels == None:
        channels = [0, 1]

    if perpetually_on:
        D = 1      
        # print()
        print("\x1b[1;31mThe AOM is permanently on, so it's like it's not there\x1b[0m")
    else:
        print(f"\x1b[1;31mThe AOM has a duty cycle {D} and time period of {T}s\x1b[0m")
        
    if D > 1 or D < 0:
        raise ValueError("D must be between 0 and 1, inclusive.")


    # # on-off sequence creation
    # Each time unit is 10**(-9) seconds
    # Example: A pulse with 10µs or 10000ns will be 10000 units HIGH (or 1), and 30µs (30000 units) LOW (or 0) levels
    # Convert T into time units
    pattern_T = math.ceil(T / (10**(-9)))
    on_time = math.ceil(pattern_T * D)
    off_time = math.ceil(pattern_T * (1-D))

    pattern = [(on_time, 1), (off_time, 0)]

    # Create sequence and assign pattern to digital channel 0
    sequence.setDigital(channels, pattern)

    ## Pattern implementation
    # Stream the sequence and repeat it indefinitely
    PS.setTrigger(start=TriggerStart.IMMEDIATE, rearm=TriggerRearm.AUTO)        # Need to explicity program the trigger 
    n_runs = PulseStreamer.REPEAT_INFINITELY
    PS.stream(sequence, n_runs)
    # PS.startNow()
    return 0

# def set_pulse_streamer_constant_state(constant_state):
#     if constant_state == "HIGH":
#         pass
#     elif constant_state == "LOW":
#         pass
#     else:
#         raise ValueError("Either LOW or HIGH mode in digital")



def pulse_streamer_HIGH(digital_ports_arr: list[int] = None):
    '''
    Sends a constantly high pulse to specified array of digital ports. By default, only digital port 0 and 1 are used
    '''
    if digital_ports_arr is None:
        digital_ports_arr = [0, 1]
    PS.constant((digital_ports_arr, 0, 0))

    return 0


def pulse_streamer_LOW():
    PS.constant()


def send_pulse_to_multi_port(t_ms: float, ch: list[int] = None, n: int = 1, digital_ports_on_after_pattern: list[int] = None, pulse: int = 1):
    '''
    t_ms: time you want to send a pulse in MILLISECONDS.\n
    ch: digital ports that you want to send signal to. Default is just digital port 0 and 1\n
    n: number of times you want to send this pulse pattern to specified ports. Default is 1.\n
    digital_ports_on_after_pattern: digital ports that you want at a constant state after pulse is sent. Default is port 0 and 1\n
    If you want low pulse to be the constant state, use [ ]\n
    '''
    # Error catcher
    # if type(ch) != list:
    #     raise TypeError("Only list with integers are allowed for variable: ch")
    # if  digital_ports_on_after_pattern != None:
    #     if type(digital_ports_on_after_pattern) != list:
    #         raise TypeError("Only list with integers are allowed for variable: digital_ports_on_after_pattern")
    # if  type(t_ms) != float and type(t_ms) != int:
    #     raise TypeError("Enter a time in milliseconds!")
    # if  type(n) != int:
    #     raise TypeError("Enter a valid integer to indicate number of times to send pulse!")

    # Convert from miliseconds to nanoseconds
    t_ns = int(t_ms * 10**6)        # Pulse streamer only accepts integer values

    print(f"Sending pulse via ports {ch}")
    # Making default array of digital ports
    if digital_ports_on_after_pattern == None:
        digital_ports_on_after_pattern = [0, 1]
    if ch == None:
        ch = [0, 1]

    # Create sequence pulsestreamer needs to send
    PS.setTrigger(start=TriggerStart.SOFTWARE, rearm=TriggerRearm.AUTO)
    # print("Manual Trigger set for pulsestreamer")
    seq = PS.createSequence()
    seq.setDigital(ch, [(t_ns, pulse)])         # Here the digital ports in array ch will have the same pattern
    # seq.setDigital([0,1], [(400000, 0)])
    '''
    TriggerStart.SOFTWARE starts the pulsestreamer by using startNow()
    TriggerRearm.Manual trigger from automatically rearming again. Ensures pattern is done only once.
    '''
    PS.stream(seq, n_runs=1, final=OutputState(digital_ports_on_after_pattern, 0, 0))       # page 39 of the pulse streamer manual

    return 0
    
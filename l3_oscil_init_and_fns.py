from l2bufferlayer import *

def oscil_init(chan_using:int):
    """
    Initialisation of the oscilloscope. No activity occurs here until this function is called upon in the main IPYNB file.
    """
        
    # ############################################# Don't change these variables ##################################
    # pd_transimpedance_gain = 5*10**3         # volts/amp. This number accounts for scale factor of 0.5 as well (see the data sheet). Verified using const power that this works as expected.
    # responsivity = 1                       # It's roughly unity for our wavelength range. Also is standard units (W/A)
    # set_laser_power_in_watts = set_laser_power*10**(-3)
    # ############################################# Don't change these variables ##################################

    # # Oscilloscope configure settings

    # Set attenuation to 1 because we don't have 10x probes
    oscilloscope.write('*CLS')
    oscilloscope.write(':CHANnel1:PROBe 1')
    time.sleep(0.1)
    print("✅ 1, " + (oscilloscope.query(":SYST:ERR?")))
    oscilloscope.write(':CHANnel2:PROBe 1')
    time.sleep(0.1)
    print("✅ 2, " + (oscilloscope.query(":SYST:ERR?")))
    oscilloscope.write(':CHANnel3:PROBe 1')
    time.sleep(0.1)
    oscilloscope.write(':CHANnel4:PROBe 1')
    time.sleep(0.1)
    print("✅ 3, " + (oscilloscope.query(":SYST:ERR?")))

    # NOTE: Important modifier!!
    oscilloscope.write(':TIMebase:MODE MAIN')      # ROLL for live (testing), MAIN for actual acquisition
    time.sleep(0.1)
    print("✅ 4, " + (oscilloscope.query(":SYST:ERR?")))
    oscilloscope.write(':TIMebase:REFerence CENTer')      # Because when we shift the trigger it's always relative to the centre
    time.sleep(0.1)
    if oscilloscope.query(':ACQuire:TYPE?').strip() != 'NORM':
        oscilloscope.write(':ACQuire:TYPE NORMal')          # NORM is the strict time decimation, HRES does an averaging
    time.sleep(0.1)
    print("✅ 5, " + (oscilloscope.query(":SYST:ERR?")))

    # # Channel 2 for the triggers
    oscilloscope.write(':CHANnel2:DISPlay 1')       # Turn on display of channel 2
    # We don't 
    time.sleep(0.1)
    print("✅ 6" + (oscilloscope.query(":SYST:ERR?")))

    oscilloscope.write(':CHANnel2:SCALe 2')      
    time.sleep(0.1)   
    oscilloscope.write(':CHANnel2:OFFSet 0')
    time.sleep(0.1)

    # ======================================================================================
    # low pass filters
    # ======================================================================================

    oscilloscope.write(f':CHANnel2:BWLimit OFF')     # Turn the low pass filter on/off for channel 2 
    time.sleep(0.1)
    oscilloscope.write(f':CHANnel{chan_using}:BWLimit OFF')     # Turn the low pass filter on/off
    time.sleep(0.1)

    # print(oscilloscope.query(f':CHANnel{chan_using}:BWLimit?'))
    if oscilloscope.query(f':CHANnel{chan_using}:BWLimit?').strip() == "0":
        time.sleep(0.1)
        print(f"25MHz filter for ch{chan_using} is OFF")    
    else:
        print(f"25MHz filter for ch{chan_using} is ON") 
    print("✅ 7" + (oscilloscope.query(":SYST:ERR?")))
    # ======================================================================================

    # # # Display of waveforms
    oscilloscope.write(f':CHANnel{chan_using}:DISPlay 1')
    time.sleep(0.1)
    # Turn off other channels
    for i in [1,2,3,4]:
        if i != chan_using:
            oscilloscope.write(f':CHANnel{i}:DISPlay 0')
            time.sleep(0.1)


    print(f"Acquisition mode is set to {oscilloscope.query(':ACQuire:TYPE?').strip()}")
    oscilloscope.write('*CLS')
    return None

threshold = 1     # Voltage threshold for triggering

def setup_trigger(trigger_level=1, trigger_source='CHAN2', trigger_sign='POSitive'):
    """
    Function to set up and enable triggering
    """
    oscilloscope.write(':STOP')     # Quickly "engineering reset" the oscilloscope
    time.sleep(0.1)                 # Small delay to let oscilloscope settle before running and arming trigger
    oscilloscope.write(f':TRIGger:MODE:EDGE')
    time.sleep(0.1)
    # Set the trigger source (e.g., Channel 1)
    oscilloscope.write(f':TRIGger:EDGE:SOURce {trigger_source}')
    time.sleep(0.1)
    # Set the trigger level (e.g., 0.5V)
    oscilloscope.write(f':TRIGger:EDGE:LEVel {trigger_level}')
    time.sleep(0.1)
    # Set the trigger type (e.g., edge trigger on a rising edge)
    oscilloscope.write(f':TRIGger:EDGE:SLOPe {trigger_sign}')
    time.sleep(0.1)
    # Set the trigger sweep mode
    oscilloscope.write(':TRIGger:SWEep NORMAL')
    time.sleep(0.1)

    print(f"Trigger set to {trigger_level}V on {trigger_source}.")

    trigger_single_mode_waiting()
    print("Oscilloscope in single mode")
    return 0

def oscil_setter(var_numer_str:str, unituse, dict_use:dict, channel_use):
    """
    Setting the oscilloscope voltage scale, position and time scale and position (IN THAT ORDER) using the pre-set dictionary from the variable setter script. \n
    Need to ensure that the string being inputted is uniquely named like deg_str or something to ensure that blind copy and pasting doesn't screw this up! \n
    The dict that should be used must be correctly identified as dict_to_use in the ipynb file. 
    """

    matched = False

    for key in dict_use:
        if re.search(rf"{var_numer_str}{unituse}", key):
            # TODO: SET SCALE BEFORE OFFSET! It's a coordinate transformation problem in disguise!
            oscilloscope.write(rf':CHANnel{channel_use}:SCALe {dict_use[key][0]}')
            time.sleep(0.1)
            oscilloscope.write(rf':CHANnel{channel_use}:OFFSET {dict_use[key][1]}')
            time.sleep(0.1)
            oscilloscope.write(rf':TIMebase:SCALE {dict_use[key][2]}')                # Time scale per division
            time.sleep(0.1)
            oscilloscope.write(rf':TIMebase:POSITION {dict_use[key][3]}')
            time.sleep(0.1)
            matched = True
            break

    if not matched:
        raise ValueError(f"The setting for {var_numer_str}{unituse} could not be found!")
    
    return None

def sampling_rate_acq_and_convert(timeend:float=None):
    """
    Quickly acquires and converts the sampling rate of the oscilloscope per its present settings and gives the formatted version of the sampling rate (in MSa per s, for instance)\n
    Can optionally include the t_end of the sweep so that the number of samples can be calculated.
    """
    sampling_rate = float(oscilloscope.query(':ACQuire:SRATe?').strip())
    time.sleep(0.1)
    if sampling_rate >= 1e9:
        format_rate = f"{sampling_rate / 1e9:.2f} GSa per s"
    elif sampling_rate >= 1e6:
        format_rate = f"{sampling_rate / 1e6:.2f} MSa per s"
    elif sampling_rate >= 1e3:
        format_rate = f"{sampling_rate / 1e3:.2f} kSa per s"
    else:
        format_rate = f"{sampling_rate:.2f} Sa per s"

    if timeend == None:
        return format_rate
    else:
        no_of_samples = sampling_rate//timeend
        return format_rate, no_of_samples
    
def force_trigger_oscil():
    '''
    Oscilloscope is manually triggered and will start recording data.
    '''
    oscilloscope.write(':TRIGger:FORCe')
    time.sleep(0.1)
    print("Manual trigger sent, oscilloscope starting")

    return 0

def trigger_single_mode_waiting():
    """
    Resets the oscilloscope to single trigger mode and awaits a command.
    """
    oscilloscope.write(':STOP')     # Quickly "engineering reset" the oscilloscope
    time.sleep(0.1)                 # Small delay to let oscilloscope settle before running and arming trigger

    oscilloscope.write(':SINGLE')   # Need oscilloscope to set to single to catch the single trigger before it can capture anything
    time.sleep(0.1) # Small delay to confirm trigger preparation
    # The trigger will automatically start capturing once the trigger is detected

    return 0


def turn_on__oscilloscope_display(channels_to_on: list[int]):
    '''
    Turns on oscilloscope display for only the channels specified.
    Input a list of integers only.
    '''
    for i in range(1,5):
        oscilloscope.write(rf':CHANNel{i}:DISPlay 0')
        time.sleep(0.1)
    for i in channels_to_on:
        oscilloscope.write(rf':CHANnel{i}:DISPlay 1')
        time.sleep(0.1)
    return 0

def adjust_time_disp(time_scale: float, time_offset: float, reference_point: str = "LEFT"):
    '''
    Sets up time axis in oscilloscope
    Inputs:
    time_scale: time scale per division in SECONDS\n
    time_offset: time between trigger reference point and display reference point
    '''
    oscilloscope.write(rf'TIMebase:REFerence {reference_point}')
    time.sleep(0.1)
    oscilloscope.write(rf':TIMebase:SCALE {str(time_scale)}')                   # Time scale per division
    time.sleep(0.1)
    oscilloscope.write(rf':TIMebase:POSITION {str(time_offset)}')               # Time between trigger and data displayed
    time.sleep(0.1)
    return 0

def adjust_voltage_disp(ch: int, volt_scale: float, volt_off: float):
    '''
    Adjusts specified channel to be of certain voltage scale and voltage offset\n
    ch: channel number. Input only integer between 1 and 4 inclusive\n
    volt_scale: voltage per division\n
    volt_off: value you want at the centre of the screen\n
    '''
    oscilloscope.write(rf':CHANnel{ch}:SCALe {str(volt_scale)}')
    time.sleep(0.1)
    oscilloscope.write(rf':CHANnel{ch}:OFFSET {str(volt_off)}')
    time.sleep(0.1)
    return 0

def adjust_voltage_disp_multi_channel(ch_arr: list[int], volt_scale_arr: list[float], volt_off_arr: list[float]):
    '''
    Adjusts specified channels to be of certain voltage scale and voltage offset.
    Uses adjust_voltage_disp function on multiple channels
    Adjusts specified channel to be of certain voltage scale and voltage offset\n
    !!!IMPORTANT: EACH ELEMENT OF EACH ARRAY INDEX MUST CORRESPOND TO THE SAME CHANNEL.!!!\n
    ch_arr: channel number. Input only integer between 1 and 4 inclusive\n
    volt_scale_arr: array of voltage per division\n
    volt_off_arr: array of value you want at the centre of the screen\n
    '''
    for i in range(len(ch_arr)):
        adjust_voltage_disp(ch_arr[i], volt_scale_arr[i], -volt_off_arr[i])
    return 0

def adjust_display(ch: int, volt_scale: int, volt_off: int, time_scale: float, time_offset: float):
    '''
    Adjusts display for ONE channel. Inputs:
    time_scale: time scale per division in SECONDS\n
    time_offset: time between trigger reference point and display reference point
    '''
    adjust_voltage_disp(ch, volt_scale, volt_off)
    adjust_time_disp(time_scale, time_offset)
    return 0

def adjust_display_multi_channel(ch_arr: list[int], volt_scale_arr: list[float], volt_off_arr: list[float], time_scale: float, time_offset: float):
    '''
    Adjusts display on oscilloscope for multiple channels. Calls upon 
    !!!IMPORTANT: EACH ELEMENT OF EACH ARRAY INDEX MUST CORRESPOND TO THE SAME CHANNEL.!!!\n
    ch_arr: channel number. Input only integer between 1 and 4 inclusive\n
    volt_scale_arr: array of voltage per division\n
    volt_off_arr: array of value you want at the centre of the screen\n
    '''
    adjust_voltage_disp_multi_channel(ch_arr, volt_scale_arr, volt_off_arr)
    adjust_time_disp(time_scale, time_offset)
    return 0

def get_voltage_scaling_and_offset(min_val: float, max_val: float):
    '''
    This function calculates the scaling and offset needed, assuming you want the entire screen to just display the data of that curve with little
    to no excess space wasted
    Inputs:\n
    min_val: value that you want at the bottom of the screen\n
    max_val: value that you want at the top of the screen\n
    OUTPUT:\n
    returns tuple with scale value and then offset value
    '''
    scale_val = (max_val - min_val) / 8     # Determines the voltage per unit division in oscilloscope
    offset_val = (max_val + min_val) / 2      # Determines the middle value on the voltage scale in oscilloscope (ie the offset)
    # print(f"scale_val is: {scale_val}, offset_val = {offset_val}")
    return scale_val, offset_val        # appropriately returns scale and offset value based on what we want for the max and min values.

def get_time_scaling_and_offset(min_val: float, max_val: float): #, offset_factor: float = 0.0):
    '''
    This function adjusts the time scale and offset of the time on the oscilloscope's display
    Inputs:\n
    min_val: minimum value of the time axis\n
    max_val: maximum value of the time axis\n
    '''
    # scale_value = (max_val - min_val) / 10
    # offset = offset_factor * scale_value

    # NOTE I'm recalculating this function; it's slightly wrong if we wish to lock the max and min values to the edges of the screen
    scale_value = (max_val - min_val) / 10
    offset = (max_val + min_val)/2  # The mid point of the two values, that MUST be in the middle, as oscil referenced to the centre
    oscilloscope.write(rf'TIMebase:SCALE {scale_value}')
    time.sleep(0.1)
    oscilloscope.write(rf'TIMebase:POSITION {offset}')
    time.sleep(0.1)

    return scale_value, offset
    
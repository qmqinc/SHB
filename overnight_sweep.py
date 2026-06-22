import glob
import matplotlib.cm as cm
import matplotlib as mpl
from scipy.signal import find_peaks

#If getting error: Exception: error creating link: 9, restart the oscilloscope
from l0_finallayer import *

TODAY_STR = datetime.now().strftime("%d.%m.%Y") # Format the date as DD.MM.YYYY
print(f"\x1b[1;3;4;96mDate of running the code:\x1b[0m \x1b[1;3;4;92m{TODAY_STR}\x1b[0m")
# print(f"Time of running the code: {datetime.now().strftime("%H:%M:%S")}")
print()
print(f"Cell run at {datetime.now().strftime("%H:%M:%S")}")

print(f"Cell run at {datetime.now().strftime("%H:%M:%S")}")
print()
# =======================================================================================================================

set_laser_power = 0.1       # TODO: Ensure this is correct. This is mostly important for non-power sweeps, but also needed for safety stuff in general
                            # For power sweeps, just put this at an arbitrary value first. This variable can later be called and re-defined.

which_crystal = "Test"      # TODO: Ensure this is correct

free_space_experiment = False        #TODO: Ensure this is correct. If false, it's a fibre experiment

var_for_this_expt = "Temperature"     # TODO: Ensure this is correct

set_temperature = 3 

set_polarisation_angle = 0      # TODO: Need to ensure that this is correct

var_str = str(set_polarisation_angle)       # Change according to the actual experiment

# outer_loop_N = 500
outer_loop_N = 1
# inner_loop_N = 10
inner_loop_N = 5
peaks_offset = 18
date_start = datetime.now().strftime("%Y%m%d")
# =======================================================================================================================
# =======================================================================================================================

print(f"Crystal is {which_crystal}")
print()

if free_space_experiment:
    print("Free space setup")
    experiment_type = "Freespace"
    channel_to_use = 3
else:
    print("Fibre setup")
    experiment_type = "Fibre"
    channel_to_use = 1
print()

vars_and_units = {
    "Temperature": "Kelvin",        
    "Polarisation": "deg",          
    "Power": "mW"                   
}

expt_unit = vars_and_units[var_for_this_expt]

print(f"We are varying {var_for_this_expt}, and the corresponding unit is {expt_unit}")
print()

if var_for_this_expt != "Power":
    print(f"The laser power will be maintained at {set_laser_power}mW")

    print(f"Cell run at {datetime.now().strftime("%H:%M:%S")}")
print()
# =======================================================================================================================

# ========================== Laser initialisation ===================================================
laser_init()
print()

# ========================== Oscil initialisation ===================================================
oscil_init(chan_using=channel_to_use)

# ================= Temperature setting to a constant value =====================================

time.sleep(1)

print(f"Cell run at {datetime.now().strftime("%H:%M:%S")}")
print()

# =======================================================================================================================
dip_to_analyse, WAV_START, WAV_END, t_end, setspeed = dip_analysis_arbitrary(dip_of_choice="Freespace", speed=2, start_wavelength=1500, end_wavelength=1600)      

print(WAV_START, WAV_END)

timescale = t_end /  9.5          # 10 max, 8-9 to be safe

# Horizontal axis adjustment
oscilloscope.write(":TIMebase:ROLL 0")
oscilloscope.write(f':TIMebase:SCALE {timescale}')                # Time scale per division
oscilloscope.write(f':TIMebase:OFFSet {timescale*4.75}')           # Offset of time axis to ensure full sweep can be seen. 5 max, 4 to be safe
oscilloscope.write(f"CHANnel1:SCALe {round((set_laser_power/0.1) * 0.05,2)}")
oscilloscope.write(':CHANnel2:SCALe 1')
oscilloscope.write(':CHANnel1:DISPlay 1')
oscilloscope.write(':CHANnel2:DISPlay 1')




first_dip_variables = {}

waveforms = {}

time.sleep(2)


for outer_n in range(outer_loop_N):
    for inner_n in range(inner_loop_N):
        laser_sweep_starter_phase_1(wav_start=WAV_START, wav_end=WAV_END, set_speed=setspeed)

        time.sleep(0.1)
        laser_sweep_starter_phase_2(power=set_laser_power)
        time.sleep(0.1)
        oscilloscope.write(':STOP') # Quickly "engineering reset" the oscilloscope
        time.sleep(0.2) # Small delay to let oscilloscope settle before running and arming trigger

        setup_trigger(trigger_level=0.05)
        time.sleep(1)
        while oscilloscope.query(':TRIGger:STATus?') != 'WAIT':
            time.sleep(0.1)
        # The trigger will automatically start capturing once the trigger is detected

        # # Arm the trigger, Unit of trigger_level is V
        # # Note that we run on single mode
        time.sleep(0.1) # Small delay to confirm trigger preparation  
        finished_sweep = False
        print('Triggering the laser')
        TSL.write(":TRIGger:OUTPut 2")
        TSL.write(":TRIGger:OUTPut:ACTive 0")
        TSL.write(':TRIGger:INPut:SOFTtrigger') #Trigger the laser
        # Wait for the sweep to finish
        while oscilloscope.query(':TRIGger:STATus?') != 'STOP':
            time.sleep(0.1)
            if TSL.query(':WAV:SWE:STAT?') != '+1' :
                oscilloscope.write('STOP')
        
        #Collecting the data
        oscilloscope.write(f":WAVeform:SOURce CHAN{channel_to_use}")           # Select channel
        oscilloscope.write(":WAVeform:MODE RAW")                  # Select RAW data transfer mode (full memory)
        oscilloscope.write(":WAVeform:FORMat BYTE")
        preamble = oscilloscope.query(":WAVeform:PREamble?").strip().split(',')
        time.sleep(0.1)

        print(preamble)

        x_increment = float(preamble[4])  # Time difference between points
        x_origin = float(preamble[5])     # First point time value
        x_reference = float(preamble[6])   
        y_increment = float(preamble[7])  # Voltage difference per bit
        y_origin = float(preamble[8])     # Voltage offset
        y_reference = float(preamble[9])

        raw_data = oscilloscope.query_binary_values(':WAVeform:DATA?', datatype='B', is_big_endian=False)
        data_points = np.array(raw_data)
        time_array = np.arange(len(data_points)) * x_increment # + x_origin
        voltage_array = (data_points - y_reference) * y_increment + y_origin

        sweep_time = (WAV_END - WAV_START)/setspeed #find the sweeping time

        # Get the trigger data for debugging
        oscilloscope.write(f":WAVeform:SOURce CHAN{2}")           # Select channel
        oscilloscope.write(":WAVeform:MODE RAW")                  # Select RAW data transfer mode (full memory)
        oscilloscope.write(":WAVeform:FORMat BYTE")
        preamble = oscilloscope.query(":WAVeform:PREamble?").strip().split(',')
        time.sleep(0.1)

        print(preamble)

        x_increment = float(preamble[4])  # Time difference between points
        x_origin = float(preamble[5])     # First point time value
        x_reference = float(preamble[6])   
        y_increment = float(preamble[7])  # Voltage difference per bit
        y_origin = float(preamble[8])     # Voltage offset
        y_reference = float(preamble[9])

        raw_data = oscilloscope.query_binary_values(':WAVeform:DATA?', datatype='B', is_big_endian=False)
        data_points = np.array(raw_data)
        trigger_array = (data_points - y_reference) * y_increment + y_origin
        datestamp = datetime.now().strftime("%Y%m%d")

        base_folder = Path.home() 

        # Use the / operator to build paths (it's cleaner!)
        output_folder = base_folder / "npz_Waveforms" / date_start / "long_sweep" /f"batch_{outer_n}_of_{outer_loop_N-1}"

        # Create the directory
        os.makedirs(output_folder, exist_ok=True)
        wav_file = os.path.join(output_folder, f"{datetime.now().strftime("%Y%m%d%H%M%S")}_frequency_sweep_{WAV_START}_to_{WAV_END}_of_{which_crystal}_run_{inner_n}_of_{inner_loop_N-1}.npz")
        save_data(wav_file,time_array,voltage_array,trigger_array)
        time.sleep(10)
    # turn_off_laser()
    # time.sleep(300)
    
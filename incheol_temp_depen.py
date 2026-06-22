import glob
import matplotlib.cm as cm
import matplotlib as mpl
from scipy.signal import find_peaks
import datetime
# ===================================================================================================================================================

#If getting error: Exception: error creating link: 9, restart the oscilloscope
from l0_finallayer import *
oscilloscope.clear()
oscilloscope.write('*CLS')
oscilloscope.write(":STOP")
time.sleep(0.5)
TODAY_STR = datetime.now().strftime("%d.%m.%Y") # Format the date as DD.MM.YYYY
print(f"\x1b[1;3;4;96mDate of running the code:\x1b[0m \x1b[1;3;4;92m{TODAY_STR}\x1b[0m")
# print(f"Time of running the code: {datetime.now().strftime("%H:%M:%S")}")
print()
print(f"Cell run at {datetime.now().strftime("%H:%M:%S")}")

#======================================================================================================================================================

print(f"Cell run at {datetime.now().strftime("%H:%M:%S")}")
print()
# =======================================================================================================================
# set_laser_power_array = [1]
set_laser_power_array = [19.95, 10, 1] #[8,6,4,2,1,0.5,0.1] #[19.95,18,16,14,12,10]       # TODO: set power list


which_crystal = "YSO"      

free_space_experiment = False        #TODO: Ensure this is correct. If false, it's a fibre experiment

var_for_this_expt = "Temperature"     

set_temperature = 15

set_polarisation_angle = 0

var_str = str(set_polarisation_angle)       # Change according to the actual experiment

# lmabda_range_array = [(1535,1538),(1537,1540),(1525,1528),(1522,1525)]
lmabda_range_array = [(1537,1540)] # TODO: set wavelength range as (WAV_START,WAV_END)
speed_set = 1

# =======================================================================================================================
# =======================================================================================================================

print(f"Crystal is {which_crystal}")
print()

if free_space_experiment:
    print("Free space setup") #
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

# if var_for_this_expt != "Power":
#     print(f"The laser power will be maintained at {set_laser_power}mW")

#===========================================================================================================================

print(f"Cell run at {datetime.now().strftime("%H:%M:%S")}")
print()
# =======================================================================================================================

# ========================== Laser initialisation ===================================================
laser_init()
print()

# ========================== Oscil initialisation ===================================================
oscil_init(chan_using=channel_to_use)



#=========================================================================================================================

print(f"Cell run at {datetime.now().strftime("%H:%M:%S")}")
print()

# =======================================================================================================================
# dip_to_analyse, WAV_START, WAV_END, t_end, setspeed = dip_analysis_arbitrary(dip_of_choice="Freespace", speed=speed_set, start_wavelength=start_lamda, end_wavelength=end_lamda)      

# print(WAV_START, WAV_END)

# timescale = t_end /  9.5          # 10 max, 8-9 to be safe

# # Horizontal axis adjustment
# oscilloscope.write(f':TIMebase:SCALE {timescale}')                # Time scale per division
# oscilloscope.write(f':TIMebase:OFFSet {timescale*4.5}')           # Offset of time axis to ensure full sweep can be seen. 5 max, 4 to be safe
#================================================================================================================================


# # =======================================================================================================================
# dip_to_analyse, WAV_START, WAV_END, t_end, setspeed = dip_analysis_arbitrary(dip_of_choice="Freespace", speed=speed_set, start_wavelength=start_lamda, end_wavelength=end_lamda)      

# print(WAV_START, WAV_END)

# timescale = t_end /  9.5          # 10 max, 8-9 to be safe


# # Horizontal axis adjustment

# outer_loop_N = 1
# inner_loop_N = 10
outer_loop_N = 1
inner_loop_N = 10
peaks_offset = 18
date_start = datetime.now().strftime("%Y%m%d")
channel_to_use = 1
for set_laser_power in set_laser_power_array:
    for wavelength_range in lmabda_range_array:
        start_lamda,end_lambda = wavelength_range
        print(start_lamda)
        print(end_lambda)
        dip_to_analyse, WAV_START, WAV_END, t_end, setspeed = dip_analysis_arbitrary(dip_of_choice="Freespace", speed=speed_set, start_wavelength=start_lamda, end_wavelength=end_lambda)      

        print(WAV_START, WAV_END)

        timescale = t_end /  9.5          # 10 max, 8-9 to be safe

        # Horizontal axis adjustment
        oscilloscope.write(f':TIMebase:SCALE {timescale}')                # Time scale per division
        oscilloscope.write(f':TIMebase:OFFSet {timescale*4.5}')           # Offset of time axis to ensure full sweep can be seen. 5 max, 4 to be safe
        oscilloscope.write(":TIMebase:ROLL 0")
        oscilloscope.write(':CHANnel1:DISPlay 1')
        oscilloscope.write(':CHANnel2:DISPlay 1')
        oscilloscope.write(f':TIMebase:SCALE {timescale}')                # Time scale per division
        oscilloscope.write(f':TIMebase:OFFSet {timescale*4.75}')           # Offset of time axis to ensure full sweep can be seen. 5 max, 4 to be safe
        oscilloscope.write(f"CHANnel1:SCALe {round(5/3,2)}")
        # oscilloscope.write(f"CHANnel1:SCALe 0.05")
        # oscilloscope.write(f"CHANnel1:OFFSet {round((set_laser_power/0.1) * 0.001,2)*2}")
        oscilloscope.write("CHANnel1:OFFSet 0")
        oscilloscope.write(':CHANnel2:SCALe 1')
        oscilloscope.write(f":ACQuire:MDEPth {25000000}")
        actual_sample_rate = float(oscilloscope.query(":ACQuire:SRATe?"))
        for outer_n in range(outer_loop_N):
            for inner_n in range(inner_loop_N):
                if TSL.query(':POWer:STATe?').strip():
                    print('\033[91mLaser is on')
                else:
                    print('\033[91mLaser is off')
                laser_sweep_starter_phase_1(wav_start=WAV_START, wav_end=WAV_END, set_speed=setspeed)

                time.sleep(0.1)
                laser_sweep_starter_phase_2(power=set_laser_power)
                time.sleep(0.1)
                speed = float(TSL.query(':WAVelength:SWEep:SPEed?')) # e.g., 20 nm/s

                # 2. Ask Scope for Sample Rate
                # (Command varies by scope brand, usually :ACQuire:SRATe?)

                # 3. Calculate Resolution
                resolution_nm = speed / actual_sample_rate

                print(f"Current Sweep Resolution: {resolution_nm} nm per point")
                time.sleep(0.1)
                print(f"Current Sample Rate: {actual_sample_rate / 1e6:.2f} MSa/s")
                # oscilloscope.write(":RUN")
                # time.sleep(0.1)
                # oscilloscope.write(":STOP")
                # time.sleep(0.1)
                # # logging.info("Started laser sweep phase 2")
                # time.sleep(0.1)
                oscilloscope.write(':STOP') # Quickly "engineering reset" the oscilloscope
                time.sleep(0.2) # Small delay to let oscilloscope settle before running and arming trigger

                setup_trigger(trigger_level=1)
                time.sleep(1)

                while oscilloscope.query(":TRIGger:SWEep?") != 'SING':
                    oscilloscope.write(':SINGLE')
                    time.sleep(0.1)

                while oscilloscope.query(':TRIGger:STATus?') != 'WAIT':
                    time.sleep(0.1)
                # logging.info("Oscilloscope set to single trigger")
                # The trigger will automatically start capturing once the trigger is detected

                # # Arm the trigger, Unit of trigger_level is V
                # # Note that we run on single mode
                # setup_trigger(trigger_level=threshold)  
                # oscilloscope.write(':TRIGger:MODE EDGE')
                # oscilloscope.write(':TRIGger:SLOPe:SOURce CHANnel1')
                # oscilloscope.write(":TRIGger:SLOPe:POLarity POSitive") # Trigger on RISING edge
                time.sleep(0.1) # Small delay to confirm trigger preparation  
                # print('Force trigger on the oscilloscope')
                # oscilloscope.write(':TFORce') #Trigger the oscilloscope 
                # logging.info("Oscilloscope triggered")
                finished_sweep = False
                print('Triggering the laser')
                # TSL.write(":TRIGer:THRough 1")
                TSL.write(":TRIGer:OUTPut 1")
                TSL.write(":TRIGer:OUTPut:ACTive 0")
                TSL.write(":TRIG:INP:STAN 1")
                TSL.write(':TRIGger:INPut:SOFTtrigger') #Trigger the laser
                # logging.info("Laser triggered")
                while oscilloscope.query(':TRIGger:STATus?') != 'STOP':
                    time.sleep(0.1)
                    if TSL.query(':WAV:SWE:STAT?') != '+1' :
                        oscilloscope.write('STOP')
                # logging.info(f"Writing to oscilloscope channel: {channel_to_use}")
                TSL.write(':POWer:STATe 0')
                oscilloscope.write(f":WAVeform:SOURce CHAN{channel_to_use}")           # Select channel
                oscilloscope.write(":WAVeform:MODE RAW")                  # Select RAW data transfer mode (full memory)
                oscilloscope.write(":WAVeform:FORMat BYTE")
                preamble = oscilloscope.query(":WAVeform:PREamble?").strip().split(',')
                time.sleep(0.1)


                # # # Extract relevant preamble values
                # # format = float(preamble[0])   # Not used here
                # # type = float(preamble[1])     # Not used here
                # # points = float(preamble[2])   # Not used here
                # # count = float(preamble[3])    # Not used here
                x_increment = float(preamble[4])  # Time difference between points
                x_origin = float(preamble[5])     # First point time value
                x_reference = float(preamble[6])   
                y_increment = float(preamble[7])  # Voltage difference per bit
                y_origin = float(preamble[8])     # Voltage offset
                y_reference = float(preamble[9])

                # logging.info(f"Preamble:{x_increment=}, {x_origin=}, {x_reference=}, {y_increment=}, {y_origin=}, {y_reference=}")

                raw_data = oscilloscope.query_binary_values(':WAVeform:DATA?', datatype='B', is_big_endian=False)
                data_points = np.array(raw_data)
                time_array = np.arange(len(data_points)) * x_increment # - x_origin
                voltage_array = (data_points - y_reference) * y_increment - y_origin

                sweep_time = (WAV_END - WAV_START)/setspeed #find the sweeping time
                start_index = 0
                # rise = 0
                # trimmed_voltage_array = voltage_array
                # trimmed_voltage_array = voltage_array[start_index:]
                # trimmed_time_array = np.linspace(WAV_START,WAV_END,len(trimmed_voltage_array))


                # Get the trigger data for debugging
                oscilloscope.write(f":WAVeform:SOURce CHAN{2}")           # Select channel
                oscilloscope.write(":WAVeform:MODE RAW")                  # Select RAW data transfer mode (full memory)
                oscilloscope.write(":WAVeform:FORMat BYTE")
                preamble = oscilloscope.query(":WAVeform:PREamble?").strip().split(',')
                time.sleep(0.1)


                # # Extract relevant preamble values
                # format = float(preamble[0])   # Not used here
                # type = float(preamble[1])     # Not used here
                # points = float(preamble[2])   # Not used here
                # count = float(preamble[3])    # Not used here
                x_increment = float(preamble[4])  # Time difference between points
                x_origin = float(preamble[5])     # First point time value
                x_reference = float(preamble[6])   
                y_increment = float(preamble[7])  # Voltage difference per bit
                y_origin = float(preamble[8])     # Voltage offset
                y_reference = float(preamble[9])
                
                raw_data = oscilloscope.query_binary_values(':WAVeform:DATA?', datatype='B', is_big_endian=False)
                data_points = np.array(raw_data)
                trigger_array = (data_points - y_reference) * y_increment - y_origin
                datestamp = datetime.now().strftime("%Y%m%d")

                print('Saving file...')
                base_folder = Path.home() 

                #TODO check the output file below
                output_folder = base_folder / "npz_Waveforms" / date_start /f"temp_depen_incheol_4K_"/f"{set_laser_power}mW"/ f"[ICE]_{str(start_lamda).replace('.','p')}_to_{str(end_lambda).replace('.','p')}_{set_laser_power}mW_scan_{outer_loop_N}sweep" /f"batch_{outer_n}_of_{outer_loop_N-1}"                # Create the directory               os.makedirs(output_folder, exist_ok=True)
                #wav_file = os.path.join(output_folder, f"{datetime.now().strftime("%Y%m%d%H%M%S")}_frequency_sweep_{WAV_START}_to_{WAV_END}_of_{which_crystal}_at_{set_laser_power}_mW_laser_input_run_{inner_n}_of_{inner_loop_N-1}_debug.npz")
                wav_file = os.path.join(output_folder, f"frequency_sweep_{WAV_START}_to_{WAV_END}_of_{which_crystal}_at_{set_laser_power}_mW_laser_input_run_{inner_n}_of_{inner_loop_N-1}.npz")
                save_data(wav_file,time_array,voltage_array,trigger_array)
                # time.sleep(60*60)
                # time.sleep(60*inner_n)
                oscilloscope.clear()
                oscilloscope.write('*CLS')
                time.sleep(0.5)
                oscilloscope.write('STOP')
                # logging.info("Wrote NPZ file to storage")
                # logging.info(f"End of loop {i} of {max_loop}")
print('Sweep done')
    
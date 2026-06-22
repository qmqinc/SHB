from l0_finallayer import *
oscilloscope.clear()
oscilloscope.write('*CLS')
oscilloscope.write(":STOP")
time.sleep(0.5)
TODAY_STR = datetime.now().strftime("%d.%m.%Y") # Format the date as DD.MM.YYYY
date_start = datetime.now().strftime("%Y%m%d")
print(f"\x1b[1;3;4;96mDate of running the code:\x1b[0m \x1b[1;3;4;92m{TODAY_STR}\x1b[0m")

wavelength = 1536.8
channel_to_use = [1,3] #TODO: first channel is for backward direction, second is forward direction
laser_power = 19.95
laser_time_on = 0.001
time_to_measurement = 10
timescale = time_to_measurement /  9.5
laser_init()
for channel in channel_to_use:
    oscil_init(chan_using=channel)
TSL.write(':POWer:STATe 0')
# Configuring the oscilloscope

oscilloscope.write(":TIMebase:ROLL 0")
for channel in channel_to_use:
    oscilloscope.write(f':CHANnel{channel}:DISPlay 1')
    oscilloscope.write(f"CHANnel{channel}:SCALe {round(5/3,2)}")        # To be set
    oscilloscope.write(f"CHANnel{channel}:OFFSet 0")
oscilloscope.write(f':TIMebase:SCALE {timescale}')                # Time scale per division
oscilloscope.write(f':TIMebase:OFFSet {timescale*4.75+laser_time_on}')           # Offset of time axis to ensure full sweep can be seen. 5 max, 4 to be safe
oscilloscope.write(f":ACQuire:MDEPth {10000000}")
setup_trigger(trigger_level=0.2,trigger_source=channel_to_use[0])
while oscilloscope.query(":TRIGger:SWEep?") != 'SING':
    oscilloscope.write(':SINGLE')
    time.sleep(0.1)

#configure laser

TSL.write(f":WAVelength {wavelength}")
TSL.write(f":POWer {laser_power}")
while oscilloscope.query(':TRIGger:STATus?') != 'WAIT':
    time.sleep(0.1)
oscilloscope.write(":TFORce")
TSL.write(':POWer:STATe 1')
time.sleep(laser_time_on)
TSL.write(':POWer:STATe 0')
print("Laser turn on")
while oscilloscope.query(':TRIGger:STATus?') != 'STOP':
    print(oscilloscope.query(':TRIGger:STATus?'))
    time.sleep(0.1)

#Get data 

print("Getting data")
all_data = list()
for channel in channel_to_use:
    oscilloscope.write(f":WAVeform:SOURce CHAN{channel}")           # Select channel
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
    all_data.append(voltage_array)

base_folder = Path.home() 

print("Saving file")

#TODO check the output file below
output_folder = base_folder / "npz_Waveforms" / date_start /f"T_1measurement_test"            # Create the directory               os.makedirs(output_folder, exist_ok=True)
#wav_file = os.path.join(output_folder, f"{datetime.now().strftime("%Y%m%d%H%M%S")}_frequency_sweep_{WAV_START}_to_{WAV_END}_of_{which_crystal}_at_{set_laser_power}_mW_laser_input_run_{inner_n}_of_{inner_loop_N-1}_debug.npz")
wav_file = os.path.join(output_folder, f"T_1_measurement_at_{laser_power}mW_at_{wavelength}nm.npz")
folder_path = os.path.dirname(wav_file)  # Extract the folder path

if not os.path.exists(folder_path):
    os.makedirs(folder_path, exist_ok=True)
    time.sleep(0.1)

np.savez_compressed(wav_file, time_data=time_array, back_direction=all_data[0], forward_direction = all_data[1])
time.sleep(0.1)
print("DONE")
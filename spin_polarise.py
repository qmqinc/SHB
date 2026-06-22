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
pump_power = input("Enter pump power in dBm: ")
# set_laser_power_array = [1]
set_laser_power_array = [5]       # TODO: Ensure this is correct. This is mostly important for non-power sweeps, but also needed for safety stuff in general
                            # For power sweeps, just put this at an arbitrary value first. This variable can later be called and re-defined.

which_crystal = "YSO"      # TODO: Ensure this is correct

free_space_experiment = False        #TODO: Ensure this is correct. If false, it's a fibre experiment

var_for_this_expt = "Temperature"     # TODO: Ensure this is correct


# lmabda_range_array = [(1535,1538),(1537,1540)] # Different sweep range repeat experiment twice
# lmabda_range_array = [(1537,1540)]
# lmabda_range_array_spectroscope = [(1538,1540)]
lmabda_range_array_spectroscope = [(1538.8,1540)]
lmabda_range_array_spin_polarise = (1538.80,1538.815)

speed_set_array = [10]


laser_power_polarise = 1 # mW
speed_set_polarise = 50 # nm/s
time_polarise = 0.5  #seconds
# =======================================================================================================================
# =======================================================================================================================

print(f"Crystal is {which_crystal}")
print()

channel_to_use = 1
#==============================================================================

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
# ========================== spin polarise sweep ===================================================
santec_laser_delay = int(0.112868e9-0.90e6-0.15e6 ) # delay for 10nm/s
pump_duration_array = [100e6]#time base unit is in ns
# tau_array = [160e6,170e6,180e6,190e6,200e6,250e6] # delay time between the pump and the sweep
tau_array = [0]
from pulsestreamer import *

ip = '169.254.8.2'
ps = PulseStreamer(ip)
number_of_sweep = 20

for tau in tau_array:
    for pump_duration in pump_duration_array:
        
        outer_loop_N = 1
        inner_loop_N =  1
        peaks_offset = 18
        date_start = datetime.now().strftime("%Y%m%d")
        
        for speed_set in speed_set_array:
            seq = ps.createSequence()
            
            # 1. Cast EVERYTHING to strict integers
            pump_ns = int(pump_duration)
            tau_ns = int(tau)
            
            # 2. Calculate base absolute timings (in nanoseconds)
            T_pump_start = int(max(0, santec_laser_delay - pump_ns - tau_ns))
            T_laser_trig = int(max(0, pump_ns + tau_ns - santec_laser_delay))
            T_laser_arrival = int(T_pump_start + pump_ns + tau_ns)
            
            # 3. Apply the 1 nm/s shift safely
            if speed_set == 1:
                T_laser_trig -= int(8e6)  # Laser needs 10ms headstart
                if T_laser_trig < 0:
                    shift_offset = abs(T_laser_trig)
                    T_laser_trig = 0
                    T_pump_start += shift_offset
                    T_laser_arrival += shift_offset
            
            # 4. Apply a 1ms global buffer to guarantee clean rising edges at start
            GLOBAL_BUFFER = int(1e6)
            T_pump_start += GLOBAL_BUFFER
            T_laser_trig += GLOBAL_BUFFER
            T_laser_arrival += GLOBAL_BUFFER
            
            TOTAL_SEQ_TIME = int(6e9) + GLOBAL_BUFFER
            
            # --- THE FIX: Helper function to bypass 32-bit hardware limits ---
            def safe_append(pattern_list, duration_ns, state):
                """Slices long durations into 2-second chunks to prevent Pulse Streamer C++ integer overflow"""
                duration_ns = int(duration_ns)
                chunk_size = int(2e9) # 2 seconds
                while duration_ns > chunk_size:
                    pattern_list.append((chunk_size, state))
                    duration_ns -= chunk_size
                if duration_ns > 0:
                    pattern_list.append((duration_ns, state))

            # Channel 4: Pump (Starts at T_pump_start, stays HIGH for pump_ns)
            pattern = []
            safe_append(pattern, T_pump_start, 0)
            safe_append(pattern, pump_ns, 1)
            safe_append(pattern, TOTAL_SEQ_TIME - sum(t for t, v in pattern), 0)
            
            # Channel 0: Laser Trigger (Starts at T_laser_trig, stays HIGH for 10us)
            pattern_laser = []
            safe_append(pattern_laser, T_laser_trig, 0)
            safe_append(pattern_laser, int(1e4), 1)  # 10us trigger spike
            safe_append(pattern_laser, TOTAL_SEQ_TIME - sum(t for t, v in pattern_laser), 0)
            
            # Channel 1: Probe AOM (Blocks probe until T_laser_arrival, then OPEN)
            pattern_aom = []
            safe_append(pattern_aom, T_laser_arrival, 0)
            safe_append(pattern_aom, TOTAL_SEQ_TIME - sum(t for t, v in pattern_aom), 1)
            
            #Channel 2: mems switch, initial set to two
            # pattern_osw = []
            # safe_append(pattern_osw, T_laser_arrival, 1)
            # safe_append(pattern_osw, TOTAL_SEQ_TIME - sum(t for t, v in pattern_aom), 0)
            # 5. Upload safe, chunked sequences to Pulse Streamer
            seq.setDigital(1, pattern)
            seq.setDigital(0, pattern_laser)
            seq.setDigital(4, pattern_aom)
            # # seq.setDigital(2,pattern_osw)

            for set_laser_power in set_laser_power_array:
                for wavelength_range in lmabda_range_array_spectroscope:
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
                    oscilloscope.write(":ACQuire:MDEPth 1000000")
                    time.sleep(0.1)
                    actual_depth = oscilloscope.query(":ACQuire:MDEPth?")
                    print(f"The oscilloscope is actually using: {actual_depth}")
                    actual_sample_rate = float(oscilloscope.query(":ACQuire:SRATe?"))
                    # start sweeping 
                    for times in range(number_of_sweep):
                        if TSL.query(':POWer:STATe?').strip():
                            print('\033[91mLaser is on')
                        else:
                            print('\033[91mLaser is off')
                        laser_sweep_starter_phase_1(wav_start=WAV_START, wav_end=WAV_END, set_speed=setspeed,step_size=1e-12)

                        time.sleep(0.1)
                        laser_sweep_starter_phase_2(power=set_laser_power)
                        time.sleep(0.1)
                        speed = float(TSL.query(':WAVelength:SWEep:SPEed?')) # e.g., 20 nm/s
                        print(f"sweep speed:{speed}")
                        time.sleep(0.1)
                        TSL.write(":TRIGger:OUTPut:STEP 1e-12")
                        time.sleep(0.1)
                        TSL.write(':TRIGger:OUTPut 3')
                        time.sleep(0.1)
                        print(f'Pulse step: {TSL.query(":TRIGger:OUTPut:STEP?")}m')
                        TSL.write(":WAVelength:SWEep:STATe 1") 
                        time.sleep(0.1)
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

                        setup_trigger(trigger_level=0.5)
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
                        time.sleep(0.2) # Small delay to confirm trigger preparation  
                        # print('Force trigger on the oscilloscope')
                        # oscilloscope.write(':TFORce') #Trigger the oscilloscope 
                        # logging.info("Oscilloscope triggered")
                        finished_sweep = False
                        print('Triggering the laser')
                        # TSL.write(":TRIGer:THRough 1")
                        TSL.write(":TRIGger:OUTPut:ACTive 0")
                        TSL.write(":TRIGger:INPut:STATe 1")     # Enable trigger input function
                        TSL.write(":TRIGger:INPut:EXTernal 1")   # 1 = Execute sweep on external trigger pulse
                        time.sleep(0.05)                        # Short settling delay
                        
                        print('Arming laser for external trigger...')
                        # 2. Put the laser into the Sweep Standby/Armed state (Waiting for pulse)
                        
                        print('Triggering the external pulse stream...')
                        # 3. Fire your external trigger source pulse
                        ps.stream(seq, n_runs=1)
                        # logging.info("Laser triggered")
                        # while oscilloscope.query(':TRIGger:STATus?') != 'STOP':
                        #     time.sleep(0.1)
                        #     if TSL.query(':WAV:SWE:STAT?') != '+1' :
                        #         oscilloscope.write('STOP')
                            
                        timeout_counter = 0
                        while oscilloscope.query(':TRIGger:STATus?') != 'STOP':
                            time.sleep(0.1)
                            timeout_counter += 1
                            if timeout_counter > 50:  # 5 seconds max wait time
                                print("\033[91mOscilloscope timeout! Forcing stop.\033[0m")
                                oscilloscope.write(':STOP')
                                break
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

                        # Path.home() automatically finds the correct home directory
                        # (e.g., "C:/Users/qmqin" if you run it, 
                        # or "C:/Users/Administrator" if they run it)
                        print('Saving file...')
                        base_folder = Path.home() 

                        # Use the / operator to build paths (it's cleaner!)
                        # output_folder = base_folder / "npz_Waveforms" / date_start /f"[ICE]YSO_{str(start_lamda).replace('.','p')}_to_{str(end_lamda).replace('.','p')}_scan_heating_up"/ f"[ICE]_{str(start_lamda).replace('.','p')}_to_{str(end_lamda).replace('.','p')}_{set_laser_power}mW_scan_10sweep" /f"batch_{outer_n}_of_{outer_loop_N-1}"
                        output_folder = base_folder / "npz_Waveforms" / date_start /f"Pump_probe_power"/f"{pump_power}_dBm"/f"{tau/1e6}_ms_delay,_{pump_duration/1e6}_ms_pump_duration,_{speed_set}_nm_s_sweep_speed,_{set_laser_power}_mW_sweep_power"
                        # Create the directory  
                        os.makedirs(output_folder, exist_ok=True)
                        #wav_file = os.path.join(output_folder, f"{datetime.now().strftime("%Y%m%d%H%M%S")}_frequency_sweep_{WAV_START}_to_{WAV_END}_of_{which_crystal}_at_{set_laser_power}_mW_laser_input_run_{inner_n}_of_{inner_loop_N-1}_debug.npz")
                        wav_file = os.path.join(output_folder, f"{tau/1e6}_ms_delay,_{pump_duration/1e6}_ms_pump_duration,_{speed_set}_nm_s_sweep_speed,_{set_laser_power}_mW_sweep_power_{times}.npz")
                        save_data(wav_file,time_array,voltage_array,trigger_array)
                        # time.sleep(60*60)
                        # time.sleep(60*inner_n)
                        oscilloscope.clear()
                        oscilloscope.write('*CLS')
                        time.sleep(0.5)
                        oscilloscope.write('STOP')
                        # logging.info("Wrote NPZ file to storage")
                        # logging.info(f"End of loop {i} of {max_loop}")
                        time.sleep(3) #letting the spins to relax back
print('Sweep done')
    
from l1bufferlayer import *

def save_data(file_path, time_data_acquired, signal_data_acquired, triggered_data_acquired):
    """
    Save data to an NPZ file with 2 columns. \n
    file_path: file path that we intend to save it to (full directory) \n
    time_data_acquired: First column of data (the name is a legacy feature) \n
    signal_data_acquired: Second column of data (the name is a legacy feature)
    """
    # Saving one of the headers as "time_data" and another as "signal_data"
    # So that the load_data function can read it out accordingly
    folder_path = os.path.dirname(file_path)  # Extract the folder path

    if not os.path.exists(folder_path):
        os.makedirs(folder_path, exist_ok=True)
        time.sleep(0.1)

    np.savez_compressed(file_path, time_data=time_data_acquired, signal_data=signal_data_acquired, trigger_data = triggered_data_acquired)
    time.sleep(0.1)

    return 0


# Feel free to read files and implement this!
def load_data(file_path):
    """
    Load data from an NPZ file. \n
    This function assumes that you have used the save_data function from before, which saves as two columns only \n
    The function returns the first column and the second column
    """

    data = np.load(file_path)
    time_data = data['time_data']
    signal_data = data['signal_data']
    trigger_data = data['trigger_data']
    return time_data, signal_data, trigger_data


def plot_and_save_waveform(channels: list[int], opticalnpzfilenamesarray: list, triggernpzfilenamesarray: list, folder_to_save, var_of_choice_num, var_of_choice_unit, diptoanalysevar, sarateformatted, iter):
    """
    Function to save the waveform as npz file from Keysight DSOX1204G. \n
    Also needs to correctly identify the folder name with the relevant parameters as listed in the function input parameters \n
    Be sure that everything is keyed in before running!
    """

    for ch in channels:
        # Select the channel
        oscilloscope.write(f":WAVeform:SOURce CHAN{ch}")
        time.sleep(0.1)

        # # TODO: Original ASCII code (slow)
        # Set waveform format (ASCII for simplicity, BYTE/WORD for speed)
        oscilloscope.write(":WAVeform:FORMat BYTE")
        time.sleep(0.1)

        # # Acquire a number of points (can do WAVeform:POINts:MODE MAX if we want the highest possible)
        oscilloscope.write(":WAVeform:POINts:MODE RAW")
        time.sleep(0.1)

        # Query waveform preamble (contains all necessary scale factors)
        preamble = oscilloscope.query(":WAVeform:PREamble?").strip().split(',')
        time.sleep(0.1)

        # # # Extract relevant preamble values
        # print(preamble)
        # # format = float(preamble[0])   # Not used here
        # # type = float(preamble[1])     # Not used here
        # # points = float(preamble[2])   # Not used here
        # # count = float(preamble[3])    # Not used here
        x_increment = float(preamble[4])  # Time difference between points
        x_origin = float(preamble[5])     # First point (n=0) time value
        x_reference = float(preamble[6])   # 0 by default
        y_increment = float(preamble[7])  # Voltage difference per bit
        y_origin = float(preamble[8])     # Voltage offset
        y_reference = float(preamble[9])    # 128 by default

        
        # Query the waveform binary data
        oscilloscope.write(":WAVeform:DATA?")
        time.sleep(0.1)
        raw_data = oscilloscope.read_raw()
        time.sleep(0.1)

        # print(raw_data)

        # Decode SCPI binary header
        header_len_digits = int(raw_data[1:2]) 
        header_len = 2 + header_len_digits
        num_bytes = int(raw_data[2:2 + header_len_digits])
        waveform_bytes = raw_data[header_len:header_len + num_bytes]

        # print(waveform_bytes)

        # Convert binary data to uint8 array
        digital_data = np.frombuffer(waveform_bytes, dtype=np.uint8).astype(float)    

        # print(digital_data)

        # Scale to volts
        waveform_data = (digital_data - y_reference) * y_increment + y_origin

        # Generate time axis
        time_axis = (np.arange(len(waveform_data)) - x_reference) * x_increment + x_origin

        # # Store for plotting or later use
        # waveforms[f"waveform_ch{ch}"] = waveform_data
        # waveforms[f"time_axis_ch{ch}"] = time_axis
        
        # time.sleep(1)       # To ensure the file names don't overlap!!! Need to be at least 1 second apart
        # Generate a timestamp for the file name
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
       
        if ch in [1, 3]:  # Optical data (not trigger)
            npzfilename = os.path.join(folder_to_save, f"wvls_{diptoanalysevar}_{var_of_choice_num}{var_of_choice_unit}", f"{timestamp}_iter{iter}_raw_optical_ch{ch}_sarate{sarateformatted}.npz")
            opticalnpzfilenamesarray.append(npzfilename)
            
        elif ch == 2:  # Trigger data
            npzfilename = os.path.join(folder_to_save, f"{timestamp}_iter{iter}_raw_triggers_ch{ch}_sarate{sarateformatted}.npz")
            triggernpzfilenamesarray.append(npzfilename)
    
        # Save waveform data as npz
        save_data(npzfilename, time_axis, waveform_data)
        print(f"Channel {ch} saved to {npzfilename}")


def create_new_folder(expt_type, var_numer, unit_used, dipanalyse, crystal, defaultlaser_power):
    """
    Creates the new output folder for the data. Determines whether or not the folder already exists \n
    Creating this as a function so that I can copy and paste the ipynb values across files safely \n
    Also need to name the experiment type (temperature, power, polarisation) for indexing during data processing
    """

    name_of_new_folder = f"{expt_type}_variation_{var_numer}{unit_used}_dip{dipanalyse}_{crystal}"
    # name_of_new_folder = f"initialise_sweeps_for_final_data for 1530 (z1y2) transition"

    if unit_used != "mW":
        name_of_new_folder += f"_{defaultlaser_power}mW"

    # Generate a datestamp for the overall folder name
    datestamp = datetime.now().strftime("%Y%m%d")     # format the data in YYYYmmdd

    output_folder = f"C:/Users/qmqin/npz_Waveforms/{datestamp}/" + name_of_new_folder       
    print(f"Name of the new folder: \x1b[0;92m{os.path.basename(output_folder)}\x1b[0m")

    if os.path.exists(output_folder) and os.listdir(output_folder):
        raise FileExistsError("Cannot write more data into the same file! Check variables again! \n If repeating the experiment, move the old file elsewhere!")

    else:
        os.makedirs(output_folder, exist_ok=True)
    
    return output_folder

def create_new_folder_ck(expt_type, wavelength_used, crystal, defaultlaser_power):
    """
    CK: Chan Kye's version \n
    Creates the new output folder for the data. Determines whether or not the folder already exists \n
    Creating this as a function so that I can copy and paste the ipynb values across files safely \n
    This file is for T1 and T2 measurement etc.
    """
    i = 1
    name_of_new_folder = f"{expt_type}_{wavelength_used}nm_{crystal}_{defaultlaser_power}mW"
    # name_of_new_folder = f"initialise_sweeps_for_final_data for 1530 (z1y2) transition"

    # Generate a datestamp for the overall folder name
    datestamp = datetime.now().strftime("%Y%m%d")     # format the data in YYYYmmdd

    output_folder = f"C:/Users/groov/npz_Waveforms/{datestamp}/" + name_of_new_folder       
    print(f"Name of the new folder: \x1b[0;92m{os.path.basename(output_folder)}\x1b[0m")

    if os.path.exists(output_folder) and os.listdir(output_folder):
        raise FileExistsError("Cannot write more data into the same file! Check variables again! \n If repeating the experiment, move the old file elsewhere!")

    else:
        os.makedirs(output_folder, exist_ok=True)
    
    return output_folder

def figure_creator(x = 10, y = 6):
    """
    Figure creating function using plt library
    """
    fig, ax = plt.subplots(figsize=(x, y))
    formatter = ticker.ScalarFormatter(useOffset=False, useMathText=False)
    formatter.set_scientific(False)
    ax.xaxis.set_major_formatter(formatter)
    return fig, ax

def oscil_plot_and_save_data_ONCE(channel: int, folder_to_save:str, wavelength_used, sarateformatted, iter:int):
    '''
    Function to save the waveform as npz file from Keysight DSOX1204G. \n
    Also needs to correctly identify the folder name with the relevant parameters as listed in the function input parameters \n
    Be sure that everything is keyed in before running!
    '''
    # Select the channel
    oscilloscope.write(f":WAVeform:SOUR CHANnel{channel}")
    debug_print((oscilloscope.query(":SYST:ERR?")))
    time.sleep(0.1)

    # # TODO: Original ASCII code (slow)
    # Set waveform format (ASCII for simplicity, BYTE/WORD for speed)
    oscilloscope.write(":WAVeform:FORMat ASCII")
    time.sleep(0.1)
    debug_print((oscilloscope.query(":SYST:ERR?")))

    # # Acquire a number of points (can do WAVeform:POINts:MODE MAX if we want the highest possible)
    oscilloscope.write(":WAVeform:POINts:MODE RAW")
    time.sleep(0.1)
    debug_print((oscilloscope.query(":SYST:ERR?")))

    # oscilloscope.write(":STOP")     # Forces oscilloscope to stop what it's doing
    # time.sleep(0.1)

    # Query waveform preamble (contains all necessary scale factors)
    preamble = oscilloscope.query(":WAVeform:PREamble?").strip().split(',')
    time.sleep(0.1)
    debug_print((oscilloscope.query(":SYST:ERR?")))

    # # # Extract relevant preamble values
    # print(preamble)
    format = float(preamble[0])         # Not used here
    TYPE = float(preamble[1])           # Not used here
    points = float(preamble[2])         # Not used here
    count = float(preamble[3])          # Not used here
    x_increment = float(preamble[4])    # Time difference between points
    x_origin = float(preamble[5])       # First point (n=0) time value
    x_reference = float(preamble[6])    # 0 by default
    y_increment = float(preamble[7])    # Voltage difference per bit
    y_origin = float(preamble[8])       # Voltage offset
    y_reference = float(preamble[9])    # 128 by default
    preamble_stuff = [format, TYPE, points, count, x_increment, x_origin, x_reference, y_increment, y_origin, y_reference]
    for i, data in enumerate(preamble_stuff):
        debug_print(f"preamble[{i}] = {data} and type is {type(data)}")


    # Query the waveform binary data
    # Change the waveform mode to raw
    oscilloscope.write(":WAVeform:DATA?")       # Write = query + read
    time.sleep(0.1)
    raw_data = oscilloscope.read()
    debug_print((oscilloscope.query(":SYST:ERR?")))
    debug_print("RAWDATA: " + raw_data)
    time.sleep(1)
    debug_print(oscilloscope.query(':WAVeform:PREamble?'))
    time.sleep(0.1)

    # print(raw_data)

    # # Decode SCPI binary header
    # header_len_digits = int(raw_data[1:2]) 
    # header_len = 2 + header_len_digits
    # num_bytes = int(raw_data[2:2 + header_len_digits])
    # waveform_bytes = raw_data[header_len:header_len + num_bytes]

    # print(waveform_bytes)

    # # Convert binary data to uint8 array
    # digital_data = np.frombuffer(waveform_bytes, dtype=np.uint8).astype(float)
    # time.sleep(0.1)

    # print(digital_data)

    # # Scale to volts
    # waveform_data = (digital_data - y_reference) * y_increment + y_origin
    # time.sleep(0.1)

    # raw_data is now an ASCII string. By splitting it, you get strings of values.
    raw_data_str = raw_data.strip().split(',')
    # print(raw_data_str)
    # Converts strings into float
    waveform_data = np.array([float(val) for val in raw_data_str])
    # waveform_data = (digital_data - y_reference) * y_increment + y_origin

    # Generate time axis
    time_axis = (np.arange(len(waveform_data)) - x_reference) * x_increment + x_origin
    time.sleep(0.1)
    # debug_print(waveform_data, type(waveform_data[0]))
    # debug_print(time_axis, type(time_axis[0]))

    # # Store for plotting or later use
    # waveforms[f"waveform_ch{ch}"] = waveform_data
    # waveforms[f"time_axis_ch{ch}"] = time_axis
    
    # time.sleep(1)       # To ensure the file names don't overlap!!! Need to be at least 1 second apart
    ## This is now redundant as the iterations guarantees that it won't
    # Generate a timestamp for the file name
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    npzfilename = os.path.join(folder_to_save, f"rawdata_{wavelength_used}", f"{timestamp}_iter{iter}_raw_ch{channel}_sarate{sarateformatted}.npz")

    # Save waveform data as npz
    save_data(npzfilename, time_axis, waveform_data)
    print(f"Channel {channel} saved to {npzfilename}")
    return npzfilename, timestamp


## Reinventing the wheel of time.sleep()
# def delay(t: float, units: str = "ms"):
#     '''
#     Adds a delay of time t
#     Default units is in miliseconds. If you want to change it to seconds, microseconds, nanoseconds, or picoseconds:
#     Add units = "s", "us", "ns", or "ps"
#     '''
#     st = time()

#     if units == "s":
#         factor = 1
#     elif units == "ms":
#         factor = 10**3
#     elif units == "us":
#         factor = 10**6
#     elif units == "ns":
#         factor = 10**9
#     elif units == "ps":
#         factor = 10**12
#     else:
#         raise ValueError(f"Unspported time unit: {units}")

#     t_in_s = t / factor
#     while time() - st < t:
#         continue
#     return 0

def convert_to_prefix_units(factor):
    '''
    Gives appropriate prefix based on factor input.
    Note that the factor is the number, when multiplied to a value given the prefix, gives original result
    A factor of 10**3 correspond to a "m" prefix as that is the factor that when multiplied to, for example, 0.02V gives 20mV
    '''
    if factor == 1:
        return ""
    if factor == 10**3:
        return "m"
    if factor == 10**6:
        return "u"
    if factor == 10**9:
        return "n"
    if factor == 10**12:
        return "p"
    if factor == 10**-3:
        return "k"
    if factor == 10**-6:
        return "M"
    if factor == 10**-9:
        return "G"
    if factor == 10**-12:
        return "T"

def get_prefix_units_and_val(val: float, rounding: int = 3):
    '''
    Converts a number below 1 into something above one, followed by factor that it was multiplied by
    I.e, 0.02 will return "20m"; 0.0002 will return "200u"\n
    By default, number will be rounded off to 3d.p. after conversion\n
    Returns tuple that contains value rounded to specified d.p., prefix, and its factor.
    '''
    factor = 1
    if val == 0:
        return round(val, rounding), factor
    if abs(val) >= 1000:
        while abs(val) >= 1000:
            val /= 10**3
            factor /= 10**3
    else:
        while abs(val) < 1:
            val *= 10**3
            factor *= 10**3
    return round(val, rounding), convert_to_prefix_units(factor), factor

def get_value_rounded_to_prefix_units(val: float, rounding: int = 3):
    '''
    Calls upon get_prefix_units_and_val to return you a string that does the conversion.
    This is seperated as sometimes you just want the prefix, or you just want the value. Hence, this function combines both if you want to.\n
    Otherwise, use get_prefix_units_and_val to get either just prefix or value.
    '''
    output = get_prefix_units_and_val(val, rounding)
    return str(output[0]) + str(output[1])


def plot_graph_2_lines(file_path_1, x_lim, y_lim_1):
    '''
    Used to create plots for T1 experiment.
    Inputs:\n
    file_path_1: file path for trigger data\n
    file_path_2: file path for optical data\n
    laser_wavelength: wavelength of laser beign used\n
    output_folder_path: output folder where you want to store graph generated\n
    x_lim: tuple of lower and upper limit of time axis. Note that it should follow that order\n
    y_lim_1: tuple of lower and upper limit of trigger voltage axis. Note that it should follow taht order.\n
    y_lim_2: tuple of lower and upper limit of optical voltage axis. Note that it shoudl follow that order.\n
    '''
    # # Plot data
    # timestamp_filename = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    # timestamp_chart_title = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    fig, ax = figure_creator()
    # ax2 = ax.twinx()

    # The factors now contain a tuple which includes:
    # 1. Value (not used in this case)
    # 2. Prefix unit
    # 3. factor it is scaled by
    plot_1_factor = get_prefix_units_and_val(get_higher_lim(y_lim_1))
    # plot_2_factor = get_prefix_units_and_val(get_higher_lim(y_lim_2))
    time_factor = get_prefix_units_and_val(get_higher_lim(x_lim))

    # print(f"Trigger limits: {y_lim_1}; plot 1 limits: {plot_1_factor}")
    # print(f"Optical limits: {y_lim_2}; plot 2 limits: {plot_2_factor}")

    x_lim = (x_lim[0] * time_factor[2], x_lim[1] * time_factor[2])
    y_lim_1 = (y_lim_1[0] * plot_1_factor[2], y_lim_1[1] * plot_1_factor[2])
    # y_lim_2 = (y_lim_2[0] * plot_2_factor[2], y_lim_2[1] * plot_2_factor[2])

    # print("Post manipulation:")
    # print(f"Trigger limits: {y_lim_1}; plot 1 limits: {plot_1_factor}")
    # print(f"Optical limits: {y_lim_2}; plot 2 limits: {plot_2_factor}")

    # timedata = np.array(timedata, dtype=float)
    # signaldata = np.array(signaldata, dtype=float)

    # time_scaling = 10**9 # Note that it has been scaled to nanoseconds

    time_axis_trigger, waveform_data_trigger = load_data(file_path_1)
    # time_axis_optical, waveform_data_optical = load_data(file_path_2)

    # print(f"Trigger data first 5: {waveform_data_trigger[:5]}")
    # print(f"Optical data first 5: {waveform_data_optical[:5]}")

    ax.plot(time_axis_trigger * time_factor[2], waveform_data_trigger * plot_1_factor[2], marker='o', markersize=2, label="PDA channel 1", color='tab:green')
    # ax2.plot(time_axis_optical * time_factor[2], waveform_data_optical * plot_2_factor[2], marker='o', markersize=2, label="T1 measurement", color='tab:blue')     
    
    # Code to generate graph for trigger data
    ax.set_xlabel(rf"Time in {time_factor[1]}s")
    ax.set_ylabel(f"PD Voltage ({plot_1_factor[1]}V)")
    ax.set_title(f"Coupling measurement")
    ax.set_xlim(x_lim[0], x_lim[1])
    ax.set_ylim(y_lim_1[0], y_lim_1[1])
    # ax.legend(loc="lower left")
    ax.tick_params(axis='y', labelcolor='tab:green')
    ax.grid()

    # Code to generate graph for optical data.
    # ax2.set_ylabel(f"Photodetector voltage ({plot_2_factor[1]}V)")
    # ax2.set_ylim(y_lim_2[0], y_lim_2[1])
    # # ax2.legend(loc="lower right")
    # ax2.tick_params(axis='y', labelcolor='tab:blue')
    # ax2.grid()

    fig.legend(loc="upper right", ncol = 2)

    # File path where you want to save this graph as png picture
    # save_pic_to = os.path.join(output_folder_path, rf"laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    
    # Save graph as picture and show it in output cell
    # plt.savefig(save_pic_to, dpi=300, bbox_inches='tight')
    plt.show()

    return 0

    #===================================================================================================================

def plot_single_axis_line(file_path, laser_wavelength, x_lim, y_lim):
    '''
    Used to create plots for T1 experiment.
    Inputs:\n
    file_path: file path for trigger data\n
    laser_wavelength: wavelength of laser beign used\n
    output_folder_path: output folder where you want to store graph generated\n
    x_lim: tuple of lower and upper limit of time axis. Note that it should follow that order\n
    y_lim: tuple of lower and upper limit of optical voltage axis. Note that it should follow that order.\n
    '''
    # Plot data
    timestamp_filename = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    timestamp_chart_title = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    fig, ax = figure_creator()

    # The factors now contain a tuple which includes:
    # 1. Value (not used in this case)
    # 2. Prefix unit
    # 3. factor it is scaled by
    plot_1_factor = get_prefix_units_and_val(get_higher_lim(y_lim))
    time_factor = get_prefix_units_and_val(get_higher_lim(x_lim))

    # print(f"Trigger limits: {y_lim_1}; plot 1 limits: {plot_1_factor}")
    print(f"Optical limits: {y_lim}; plot 2 limits: {plot_1_factor}")
    print(f"Time limits: {x_lim}; plot 2 limits: {time_factor}")

    x_lim = (x_lim[0] * time_factor[2], x_lim[1] * time_factor[2])
    y_lim = (y_lim[0] * plot_1_factor[2], y_lim[1] * plot_1_factor[2])

    print("Post manipulation:")
    # print(f"Trigger limits: {y_lim_1}; plot 1 limits: {plot_1_factor}")
    print(f"Optical limits: {y_lim}; plot 2 limits: {plot_1_factor}")
    print(f"Time limits: {x_lim}; plot 2 limits: {time_factor}")

    # timedata = np.array(timedata, dtype=float)
    # signaldata = np.array(signaldata, dtype=float)

    # time_scaling = 10**9 # Note that it has been scaled to nanoseconds

    time_axis_optical, waveform_data_optical = load_data(file_path)

    # print(f"Trigger data first 5: {waveform_data_trigger[:5]}")
    # print(f"Optical data first 5: {waveform_data_optical[:5]}")

    ax.plot(time_axis_optical * time_factor[2], waveform_data_optical * plot_1_factor[2], marker='o', markersize=2, label="Chan 1", color='tab:blue')     
    
    # Code to generate graph for trigger data
    ax.set_xlabel(rf"Time in {time_factor[1]}s")
    ax.set_ylabel(f"Optical Voltage ({plot_1_factor[1]}V)")
    ax.set_title(f"Coupling measurement at {timestamp_chart_title}")
    ax.set_xlim(x_lim[0], x_lim[1])
    ax.set_ylim(y_lim[0], y_lim[1])
    # ax.legend(loc="lower left")
    ax.tick_params(axis='y', labelcolor='tab:green')
    ax.grid()

    # File path where you want to save this graph as png picture
    # save_pic_to = os.path.join(output_folder_path, rf"laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    
    # Save graph as picture and show it in output cell
    # plt.savefig(save_pic_to, dpi=300, bbox_inches='tight')
    plt.show()

    return 0

    #===================================================================================================================


# Colour names to plot graphs
# Used to plot multiple lines without overlapping colours


def luminance(rgb):
    r, g, b = rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def generate_sorted_colormap_colors(cmap_name='plasma', n_colors=10, reverse=False):
    """
    Generate n_colors from a colormap sorted by perceived luminance.

    Parameters:
    - cmap_name: Name of matplotlib colormap (e.g., 'viridis', 'plasma')
    - n_colors: Number of distinct colors
    - reverse: Sort from lightest to darkest if True

    Returns:
    - List of RGB tuples sorted by luminance\n

    cmap_name:\n
    'plasma': good contrast, perceptually uniform\n
    'viridis': default, colorblind-friendly\n
    'cividis': designed for visual impairments\n
    'tab10': categorical (very distinct but limited to 10)\n
    'Set1': bold distinct colors, great for publication\n
    """
    cmap = plt.get_cmap(cmap_name)
    colors = [cmap(i / (n_colors - 1))[:3] for i in range(n_colors)]
    colors_sorted = sorted(colors, key=luminance, reverse=reverse)
    return colors_sorted

basic_colour_names = generate_sorted_colormap_colors('plasma', n_colors=8, reverse=False)

def plot_dual_axis_graph_multi_lines(
    file_paths: list,
    labels: list,
    laser_wavelength,
    experiment_name,
    output_folder_path,
    x_axis_info: tuple,
    y_axis_1_info: tuple,
    y_axis_2_info: tuple,
    x_lim: tuple,
    y_lim_1: tuple,
    y_lim_2: tuple,
    x_length: int = 10,
    y_length: int = 6
):
    '''
    Generates plots for multiple lines given multiple sets of data. This displays ALL data on the same graph.
    Sort of overlaying/superimposing graphs onto each other.
    NOTE: The data should have the same x and y axis limits so that it is a fair comparison.\n
    NOTE: Python only allows 8 basic colours. So, if you have more than 8 data sets, try not to use this as it will cause the graphs to look very messy.\n
    Inputs:\n
    file_paths: list of file paths for trigger data\n
    laser_wavelength: wavelength of laser beign used\n
    output_folder_path: output folder where you want to store graph generated\n
    x_axis_info: tuple with information of the x axis in the following order: name, SI units\n
    y_axis_info: tuple with information of the y axis in the following order: name, SI units\n
    x_lim: tuple of lower and upper limit of time axis. Note that it should follow that order\n
    y_lim_1: tuple of tuples of lower and upper limit of trigger voltage axis. Note that it should follow taht order.\n
    y_lim_2: tuple of tuples of lower and upper limit of optical voltage axis. Note that it shoudl follow that order.\n
    '''

    # fail safe to ensure that this function does not interupt the code that is running
    if not (len(file_paths) == len(labels)):
        print("Unable to plot graphs! Please ensure that file_paths, axis_names, and labels have the same length!")
        return 0
    
    # Plot data

    n_files = len(file_paths)
    n_colours = len(basic_colour_names)

    timestamp_filename = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    timestamp_chart_title = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    plot_1_factor = get_prefix_units_and_val(get_higher_lim(y_lim_1))
    plot_2_factor = get_prefix_units_and_val(get_higher_lim(y_lim_2))
    x_axis_factor = get_prefix_units_and_val(get_higher_lim(x_lim))
    x_lim = (x_lim[0] * x_axis_factor[2], x_lim[1] * x_axis_factor[2])
    y_lim_1 = (y_lim_1[0] * plot_1_factor[2], y_lim_1[1] * plot_1_factor[2])
    y_lim_2 = (y_lim_2[0] * plot_2_factor[2], y_lim_2[1] * plot_2_factor[2])

    fig, ax = figure_creator(x = x_length, y = y_length)
    ax2 = ax.twinx()

    for i in range(n_files):
        x1_axis, y1_axis = load_data(file_paths[i][0])
        x2_axis, y2_axis = load_data(file_paths[i][1])
        ax.plot(x1_axis * x_axis_factor[2], y1_axis * plot_1_factor[2], marker='o', markersize=2, label=f"{labels[i][0]}", color=basic_colour_names[i % n_colours])
        ax2.plot(x2_axis * x_axis_factor[2], y2_axis * plot_2_factor[2], marker='o', markersize=2, label=f"{labels[i][1]}", color=basic_colour_names[(i + 1) % n_colours])     

    fig.legend(loc="upper right", ncol = len(labels) * 2)

    # Sets limit of time axis (x axis)
    ax.set_xlim(x_lim[0], x_lim[1])

    # Sets x axis, in the format: x axis name, SI unit
    ax.set_xlabel(rf"{x_axis_info[0]} ({x_axis_factor[2]}{x_axis_info[1]})")
    ax.set_title(f"{experiment_name} for {laser_wavelength}nm, at {timestamp_chart_title}")

    # Sets y axis, in the format: y axis name, SI unit
    ax.set_ylabel(rf"{y_axis_1_info[0]} ({plot_1_factor[2]}{y_axis_1_info[1]})")
    ax2.set_ylabel(rf"{y_axis_2_info[0]} ({plot_2_factor[2]}{y_axis_2_info})")
    
    ax.tick_params(axis='y', labelcolor='tab:green')
    ax2.tick_params(axis='y', labelcolor='tab:blue')

    ax.grid()
    ax2.grid()

    save_pic_to = os.path.join(output_folder_path, rf"combined_plot_for_laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    plt.savefig(save_pic_to, dpi=300, bbox_inches='tight')
    plt.show()
    return save_pic_to

    #===================================================================================================================

def plot_single_axis_graph_multi_lines(
    file_paths: list,
    labels: list,
    laser_wavelength,
    experiment_name,
    output_folder_path,
    x_axis_info: tuple,
    y_axis_info: tuple,
    x_lim: tuple,
    y_lim: tuple,
    x_length: int = 10,
    y_length: int = 6,
    set_offset: bool = True
):
    '''
    Generates plots for multiple lines given multiple sets of data. This displays ALL data on the same graph.
    Sort of overlaying/superimposing graphs onto each other.
    NOTE: The data should have the same x and y axis limits so that it is a fair comparison.\n
    NOTE: Python only allows 8 basic colours. So, if you have more than 8 data sets, try not to use this as it will cause the graphs to look very messy.\n
    Inputs:\n
    file_paths: list of file paths for trigger data\n
    laser_wavelength: wavelength of laser beign used\n
    output_folder_path: output folder where you want to store graph generated\n
    x_axis_info: tuple with information of the x axis in the following order: name, SI units\n
    y_axis_info: tuple with information of the y axis in the following order: name, SI units\n
    x_lim: tuple of lower and upper limit of time axis. Note that it should follow that order\n
    y_lim_1: tuple of tuples of lower and upper limit of trigger voltage axis. Note that it should follow taht order.\n
    y_lim_2: tuple of tuples of lower and upper limit of optical voltage axis. Note that it shoudl follow that order.\n
    '''

    # fail safe to ensure that this function does not interupt the code that is running
    if not (len(file_paths) == len(labels)):
        print("Unable to plot graphs! Please ensure that file_paths, axis_names, and labels have the same length!")
        return 0
    
    # Plot data

    vertical_offset = np.arange(-0.9, 0.91, 0.3)
    vertical_offset = [0]

    n_offsets = len(vertical_offset)
    n_colours = len(basic_colour_names)
    n_files = len(file_paths)

    timestamp_filename = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    timestamp_chart_title = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    plot_factor = get_prefix_units_and_val(get_higher_lim(y_lim))
    x_axis_factor = get_prefix_units_and_val(get_higher_lim(x_lim))

    # print(f"x_lim = {x_lim}, y_lim = {y_lim}")
    x_lim = (x_lim[0] * x_axis_factor[2], x_lim[1] * x_axis_factor[2])
    y_lim = (y_lim[0] * plot_factor[2], y_lim[1] * plot_factor[2])
    # vertical_offset = [offset / plot_factor[2] for offset in vertical_offset_label]
    # print("Post manipulation:")
    # print(f"x_lim = {x_lim}, y_lim = {y_lim}")

    fig, ax = figure_creator(x = x_length, y = y_length)
    fig_avg, ax_avg = figure_creator(x=x_length, y=y_length)
    fig_bin, ax_bin = figure_creator(x=x_length, y=y_length)

    y_avg_min = 0
    # y_avg_max = 0

    for i in range(n_files):
        x_axis, y_axis = load_data(file_paths[i])
        ax.plot(x_axis * x_axis_factor[2], y_axis * plot_factor[2], marker='', markersize=2, label=f"{labels[i]}", color=basic_colour_names[i % n_colours], alpha = 0.2)
        x_rolling_avg, y_rolling_avg = apply_rolling_average(x=x_axis, y=y_axis, window_size=10000)
        y_rolling_min = min(y_rolling_avg) + (vertical_offset[i % n_offsets] / plot_factor[2])
        y_rolling_max = max(y_rolling_avg) + (vertical_offset[i % n_offsets] / plot_factor[2])
        if y_rolling_min < y_avg_min:
            y_avg_min = y_rolling_min
        # if y_rolling_max > y_avg_max:
        #     y_avg_max = y_rolling_max
        ax_avg.plot(x_rolling_avg * x_axis_factor[2],
                    y_rolling_avg * plot_factor[2] + vertical_offset[i % n_offsets],
                    marker='', markersize=2,
                    label=f"{labels[i]}, {'+' if vertical_offset[i % n_offsets] >= 0 else ''}{vertical_offset[i % n_offsets]:.2f}",
                    color=basic_colour_names[i % n_colours], alpha = 1.0)

    fig.legend(loc='upper center', bbox_to_anchor=(0.5, 0), ncol=7, frameon=False)
    fig_avg.legend(loc='upper center', bbox_to_anchor=(0.5, -0.05), ncol=7, frameon=False)

    # Sets limit of time axis (x axis)
    ax.set_xlim(x_lim[0], x_lim[1])
    ax_avg.set_xlim(x_lim[0], x_lim[1])

    # Sets limit of time axis (x axis)
    ax.set_ylim(y_lim[0], y_lim[1])
    ax_avg.set_ylim(y_avg_min * plot_factor[2] * 1.25, y_lim[1] + vertical_offset[-1])

    # Sets x axis, in the format: x axis name, SI unit
    ax.set_xlabel(rf"{x_axis_info[0]} ({x_axis_factor[1]}{x_axis_info[1]})")
    ax.set_title(f"Combined plot: {experiment_name} for {laser_wavelength}nm, at {timestamp_chart_title}")
    ax_avg.set_xlabel(rf"{x_axis_info[0]} ({x_axis_factor[1]}{x_axis_info[1]})")
    ax_avg.set_title(f"Rolling Average Combined plot: {experiment_name} for {laser_wavelength}nm, at {timestamp_chart_title}")

    # Sets y axis, in the format: y axis name, SI unit
    ax.set_ylabel(rf"{y_axis_info[0]} ({plot_factor[1]}{y_axis_info[1]})")
    ax_avg.set_ylabel(rf"{y_axis_info[0]} ({plot_factor[1]}{y_axis_info[1]})")
    
    ax.tick_params(axis='y', labelcolor='tab:green')
    ax_avg.tick_params(axis='y', labelcolor='tab:green')

    # Save figure as png file
    save_pic_to = os.path.join(output_folder_path, rf"combined_plot_for_laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    save_pic_to_avg = os.path.join(output_folder_path, rf"average_combined_plot_for_laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    fig.savefig(save_pic_to, dpi=600, bbox_inches='tight')
    fig_avg.savefig(save_pic_to_avg, dpi=600, bbox_inches='tight')

    plt.show()
    return save_pic_to

    #===================================================================================================================

def plot_single_axis_graph_multi_lines_average(
    file_paths: list,
    labels: list,
    laser_wavelength,
    experiment_name,
    output_folder_path,
    x_axis_info: tuple,
    y_axis_info: tuple,
    x_lim: tuple,
    y_lim: tuple,
    x_length: int = 10,
    y_length: int = 6,
    set_offset: bool = True,
    mode: str = "Rolling Average",
    bin_size: int = 100
):
    '''
    Generates plots for multiple lines given multiple sets of data. This displays ALL data on the same graph.
    Sort of overlaying/superimposing graphs onto each other.
    NOTE: The data should have the same x and y axis limits so that it is a fair comparison.\n
    NOTE: Python only allows 8 basic colours. So, if you have more than 8 data sets, try not to use this as it will cause the graphs to look very messy.\n
    Inputs:\n
    file_paths: list of file paths for trigger data\n
    laser_wavelength: wavelength of laser beign used\n
    output_folder_path: output folder where you want to store graph generated\n
    x_axis_info: tuple with information of the x axis in the following order: name, SI units\n
    y_axis_info: tuple with information of the y axis in the following order: name, SI units\n
    x_lim: tuple of lower and upper limit of time axis. Note that it should follow that order\n
    y_lim_1: tuple of tuples of lower and upper limit of trigger voltage axis. Note that it should follow taht order.\n
    y_lim_2: tuple of tuples of lower and upper limit of optical voltage axis. Note that it shoudl follow that order.\n
    '''

    # fail safe to ensure that this function does not interupt the code that is running
    if not (len(file_paths) == len(labels)):
        print("Unable to plot graphs! Please ensure that file_paths, axis_names, and labels have the same length!")
        return 0
    
    # Plot data

    x_vals = []
    y_vals = []
    vertical_offset = np.arange(-0.9, 0.91, 0.3)
    if set_offset:
        vertical_offset = [0]

    n_offsets = len(vertical_offset)
    n_colours = len(basic_colour_names)
    n_files = len(file_paths)

    timestamp_filename = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    timestamp_chart_title = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    plot_factor = get_prefix_units_and_val(get_higher_lim(y_lim))
    x_axis_factor = get_prefix_units_and_val(get_higher_lim(x_lim))

    # print(f"x_lim = {x_lim}, y_lim = {y_lim}")
    x_lim = (x_lim[0] * x_axis_factor[2], x_lim[1] * x_axis_factor[2])
    y_lim = (y_lim[0] * plot_factor[2], y_lim[1] * plot_factor[2])
    # vertical_offset = [offset / plot_factor[2] for offset in vertical_offset_label]
    # print("Post manipulation:")
    # print(f"x_lim = {x_lim}, y_lim = {y_lim}")

    fig_avg, ax_avg = figure_creator(x=x_length, y=y_length)

    y_avg_min = 0
    # y_avg_max = 0

    for i in range(n_files):
        x_axis, y_axis = load_data(file_paths[i])
        x_rolling_avg, y_rolling_avg = apply_rolling_average(x=x_axis, y=y_axis, window_size=10000)
        y_rolling_min = min(y_rolling_avg) + (vertical_offset[i % n_offsets] / plot_factor[2])
        y_rolling_max = max(y_rolling_avg) + (vertical_offset[i % n_offsets] / plot_factor[2])
        if y_rolling_min < y_avg_min:
            y_avg_min = y_rolling_min
        # if y_rolling_max > y_avg_max:
        #     y_avg_max = y_rolling_max
        ax_avg.plot(x_rolling_avg * x_axis_factor[2],
                    y_rolling_avg * plot_factor[2] + vertical_offset[i % n_offsets],
                    marker='', markersize=2,
                    label=f"{labels[i]}, {'+' if vertical_offset[i % n_offsets] >= 0 else ''}{vertical_offset[i % n_offsets]:.2f}",
                    color=basic_colour_names[i % n_colours], alpha = 1.0)

    fig_avg.legend(loc="upper right", ncol = len(labels))

    # Sets limit of time axis (x axis)
    ax_avg.set_xlim(x_lim[0], x_lim[1])

    # Sets limit of time axis (x axis)
    ax_avg.set_ylim(y_avg_min * plot_factor[2] * 1.25, y_lim[1] + vertical_offset[-1])

    # Sets x axis, in the format: x axis name, SI unit
    ax_avg.set_xlabel(rf"{x_axis_info[0]} ({x_axis_factor[1]}{x_axis_info[1]})")
    ax_avg.set_title(f"Rolling Average Combined plot: {experiment_name} for {laser_wavelength}nm, at {timestamp_chart_title}")

    # Sets y axis, in the format: y axis name, SI unit
    ax_avg.set_ylabel(rf"{y_axis_info[0]} ({plot_factor[1]}{y_axis_info[1]})")
    
    ax_avg.tick_params(axis='y', labelcolor='tab:green')

    save_pic_to = os.path.join(output_folder_path, rf"combined_plot_for_laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    save_pic_to_avg = os.path.join(output_folder_path, rf"{mode}_combined_plot_for_laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    fig_avg.savefig(save_pic_to_avg, dpi=300, bbox_inches='tight')
    plt.show()
    return save_pic_to

    #===================================================================================================================

def create_new_folder_general(folder_name: str):
    """
    Just creates a new folder of a specified name. Name it how you want there is not format. \n
    Creates the new output folder for the data. Determines whether or not the folder already exists \n
    Creating this as a function so that I can copy and paste the ipynb values across files safely \n
    """
    i = 1
    # name_of_new_folder = f"initialise_sweeps_for_final_data for 1530 (z1y2) transition"

    # Generate a datestamp for the overall folder name
    datestamp = datetime.now().strftime("%Y%m%d")     # format the data in YYYYmmdd

    output_folder = f"C:/Users/qmqin/npz_Waveforms/{datestamp}/" + folder_name       
    print(f"Name of the new folder: \x1b[0;92m{os.path.basename(output_folder)}\x1b[0m")

    if os.path.exists(output_folder) and os.listdir(output_folder):
        raise FileExistsError("Cannot write more data into the same file! Check variables again! \n If repeating the experiment, move the old file elsewhere!")

    else:
        os.makedirs(output_folder, exist_ok=True)
    
    return output_folder

def get_higher_lim(limits):
    '''
    Figures out which is the higher limit so graph can be scaled according to that.
    '''
    if abs(limits[0]) > abs(limits[1]):
        return limits[0]
    else:
        return limits[1]

def apply_rolling_average(x, y, window_size=50):
    """
    Apply rolling average to dense (x, y) data from an oscilloscope.\n

    Parameters:\n
    - x: 1D numpy array of x-axis values (e.g. time)\n
    - y: 1D numpy array of y-axis values (e.g. voltage)\n
    - window_size: Number of points to average over\n

    Returns:
    - x_smooth: Cropped x values matching the smoothed y
    - y_smooth: Smoothed y values
    """

    y_smooth = np.convolve(y, np.ones(window_size)/window_size, mode='valid')
    x_smooth = x[(window_size - 1)//2 : -(window_size//2)]  # center the x-values

    return x_smooth, y_smooth

def bin_and_average_multiple_datasets(x_all, y_all, num_bins=100):
    """
    Bin x-axis and average y-values across multiple (x, y) datasets.

    Parameters:
    - x_all: list of 1D numpy arrays for x values
    - y_all: list of 1D numpy arrays for y values
    - num_bins: number of bins to divide x-axis

    Returns:
    - bin_centers: array of bin center x values
    - y_binned_avg: array of y averages across all datasets per bin
    """
    # Combine all x values to get global bin edges
    all_x = np.concatenate(x_all)
    bin_edges = np.linspace(np.min(all_x), np.max(all_x), num_bins + 1)
    bin_centers = 0.5 * (bin_edges[:-1] + bin_edges[1:])

    # Accumulate y-values into bins for all datasets
    y_bin_accumulator = [[] for _ in range(num_bins)]

    for x, y in zip(x_all, y_all):
        bin_indices = np.digitize(x, bin_edges) - 1  # bin index per point
        for xi, yi, b_idx in zip(x, y, bin_indices):
            if 0 <= b_idx < num_bins:
                y_bin_accumulator[b_idx].append(yi)

    # Average the values in each bin
    y_binned_avg = np.array([
        np.mean(bin_vals) if bin_vals else np.nan
        for bin_vals in y_bin_accumulator
    ])

    return bin_centers, y_binned_avg
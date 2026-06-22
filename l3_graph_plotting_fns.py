from l2bufferlayer import *

def plot_graph_2_lines(file_path_1, file_path_2, laser_wavelength, output_folder_path, x_lim, y_lim_1, y_lim_2):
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
    # Plot data
    timestamp_filename = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    timestamp_chart_title = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    fig, ax = figure_creator()
    ax2 = ax.twinx()

    # The factors now contain a tuple which includes:
    # 1. Value (not used in this case)
    # 2. Prefix unit
    # 3. factor it is scaled by
    plot_1_factor = get_prefix_units_and_val(get_higher_lim(y_lim_1))
    plot_2_factor = get_prefix_units_and_val(get_higher_lim(y_lim_2))
    time_factor = get_prefix_units_and_val(get_higher_lim(x_lim))

    # print(f"Trigger limits: {y_lim_1}; plot 1 limits: {plot_1_factor}")
    # print(f"Optical limits: {y_lim_2}; plot 2 limits: {plot_2_factor}")

    x_lim = (x_lim[0] * time_factor[2], x_lim[1] * time_factor[2])
    y_lim_1 = (y_lim_1[0] * plot_1_factor[2], y_lim_1[1] * plot_1_factor[2])
    y_lim_2 = (y_lim_2[0] * plot_2_factor[2], y_lim_2[1] * plot_2_factor[2])

    # print("Post manipulation:")
    # print(f"Trigger limits: {y_lim_1}; plot 1 limits: {plot_1_factor}")
    # print(f"Optical limits: {y_lim_2}; plot 2 limits: {plot_2_factor}")

    # timedata = np.array(timedata, dtype=float)
    # signaldata = np.array(signaldata, dtype=float)

    # time_scaling = 10**9 # Note that it has been scaled to nanoseconds

    time_axis_trigger, waveform_data_trigger = load_data(file_path_1)
    time_axis_optical, waveform_data_optical = load_data(file_path_2)

    # print(f"Trigger data first 5: {waveform_data_trigger[:5]}")
    # print(f"Optical data first 5: {waveform_data_optical[:5]}")

    ax.plot(time_axis_trigger * time_factor[2], waveform_data_trigger * plot_1_factor[2], marker='o', markersize=2, label="Trigger", color='tab:green', alpha=1.0)
    ax2.plot(time_axis_optical * time_factor[2], waveform_data_optical * plot_2_factor[2], marker='o', markersize=2, label="T1 measurement", color='tab:blue', alpha=0.5)     
    
    # Code to generate graph for trigger data
    ax.set_xlabel(rf"Time in {time_factor[1]}s")
    ax.set_ylabel(f"Trigger Voltage ({plot_1_factor[1]}V)")
    ax.set_title(f"T1 Experiment for {laser_wavelength}nm, at {timestamp_chart_title}")
    ax.set_xlim(x_lim[0], x_lim[1])
    ax.set_ylim(y_lim_1[0], y_lim_1[1])
    # ax.legend(loc="lower left")
    ax.tick_params(axis='y', labelcolor='tab:green')
    ax.grid()

    # Code to generate graph for optical data.
    ax2.set_ylabel(f"Photodetector voltage ({plot_2_factor[1]}V)")
    ax2.set_ylim(y_lim_2[0], y_lim_2[1])
    # ax2.legend(loc="lower right")
    ax2.tick_params(axis='y', labelcolor='tab:blue')
    ax2.grid()

    fig.legend(loc="upper right", ncol = 2)

    # File path where you want to save this graph as png picture
    save_pic_to = os.path.join(output_folder_path, rf"laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    
    # Save graph as picture and show it in output cell
    plt.savefig(save_pic_to, dpi=300, bbox_inches='tight')
    plt.show()

    return 0

#===================================================================================================================

def plot_single_axis_line(expt_name, file_path, laser_wavelength, output_folder_path, x_lim, y_lim):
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

    ax.plot(time_axis_optical * time_factor[2], waveform_data_optical * plot_1_factor[2], marker='o', markersize=2, label="T1 measurement", color='tab:blue')     
    
    # Code to generate graph for trigger data
    ax.set_xlabel(rf"Time in {time_factor[1]}s")
    ax.set_ylabel(f"Optical Voltage ({plot_1_factor[1]}V)")
    ax.set_title(f"{expt_name} for {laser_wavelength}nm, at {timestamp_chart_title}")
    ax.set_xlim(x_lim[0], x_lim[1])
    ax.set_ylim(y_lim[0], y_lim[1])
    # ax.legend(loc="lower left")
    ax.tick_params(axis='y', labelcolor='tab:green')
    ax.grid()

    # File path where you want to save this graph as png picture
    save_pic_to = os.path.join(output_folder_path, rf"{expt_name} at laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    
    # Save graph as picture and show it in output cell
    plt.savefig(save_pic_to, dpi=300, bbox_inches='tight')
    plt.show()

    return 0

#===================================================================================================================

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
    fig.savefig(save_pic_to, dpi=300, bbox_inches='tight')
    fig_avg.savefig(save_pic_to_avg, dpi=300, bbox_inches='tight')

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
    x_lim_raw: tuple,
    y_lim_raw: tuple,
    x_length: int = 10,
    y_length: int = 6,
    set_offset: bool = True,
    mode: str = "Rolling Average",
    binning_style = "mean",
    file_paths_2 = None,
    bin_size: int = 100,
    min_x = 0.01E-3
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
    y_lim: tuple of tuples of lower and upper limit of trigger voltage axis. Note that it should follow taht order.\n
    x_length: horizontal length of graph\n
    y_length: vertical length of graph\n
    set_offset: boolean where you indicate if you want an offset to better visualise the data\n
    mode: set mode of the average you want. Currently, there are 3 modes:\n
    Rolling Average, Binning, Binning Difference\n
    file_paths_2: only applicable for Binning Difference mode. The data from this file will be subtracted from the data in file_paths\n
    bin_size: number of bins given a time period
    min_x: minimum x value that you want for the bar chart.
    '''

    # fail safe to ensure that this function does not interupt the code that is running
    if (len(file_paths) != len(labels)):
        print("Unable to plot graphs! Please ensure that file_paths, and labels have the same length!")
        return 0
    if file_paths_2 != None:
        if len(file_paths) != len(file_paths_2):
            print("Unable to plot graphs! Please ensure that file_paths, file_paths_2, have the same length!")
            return 0
    
    # Plot data

    x_vals = []
    y_vals = []
    x_vals_2 = []
    y_vals_2 = []
    vertical_offset = np.arange(-0.9, 0.91, 0.3)
    if set_offset:
        vertical_offset = [0]

    n_offsets = len(vertical_offset)
    n_colours = len(basic_colour_names)
    n_files = len(file_paths)

    timestamp_filename = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    timestamp_chart_title = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    plot_factor = get_prefix_units_and_val(get_higher_lim(y_lim_raw))
    x_axis_factor = get_prefix_units_and_val(get_higher_lim(x_lim_raw))

    # print(f"x_lim = {x_lim}, y_lim = {y_lim}")
    x_lim = (x_lim_raw[0] * x_axis_factor[2], x_lim_raw[1] * x_axis_factor[2])
    y_lim = (y_lim_raw[0] * plot_factor[2], y_lim_raw[1] * plot_factor[2])
    # vertical_offset = [offset / plot_factor[2] for offset in vertical_offset_label]
    # print("Post manipulation:")
    # print(f"x_lim = {x_lim}, y_lim = {y_lim}")

    fig_avg, ax_avg = figure_creator(x=x_length, y=y_length)

    for i in range(n_files):
        x_axis, y_axis = load_data(file_paths[i])
        if file_paths_2 != None:
            x_axis_2, y_axis_2 = load_data(file_paths_2[i])
        if mode == "Rolling Average":
            x_rolling_avg, y_rolling_avg = apply_rolling_average(x=x_axis, y=y_axis, window_size=10000)
            ax_avg.plot(x_rolling_avg * x_axis_factor[2],
                        y_rolling_avg * plot_factor[2] + vertical_offset[i % n_offsets],
                        marker='', markersize=2,
                        label=f"{labels[i]}, {'+' if vertical_offset[i % n_offsets] >= 0 else ''}{vertical_offset[i % n_offsets]:.2f}",
                        color=basic_colour_names[i % n_colours], alpha = 1.0)
        elif mode == "Binning" or mode == "Binning Difference":
            useful_x_axis = next((i for i, x in enumerate(x_axis) if x > min_x), 0)
            x_vals.append(x_axis[useful_x_axis:])
            y_vals.append(y_axis[useful_x_axis:])
            if mode == "Binning Difference":
                useful_x_axis_2 = next((i for i, x in enumerate(x_axis_2) if x > min_x), 0)
                x_vals_2.append(x_axis_2[useful_x_axis_2:])
                y_vals_2.append(y_axis_2[useful_x_axis_2:])
    
    if mode == "Binning" or mode == "Binning Difference":
        bins_lim = (min_x, x_lim_raw[1])
        bin_centres, y_binned_avg, bin_widths = bin_and_average_multiple_datasets(x_vals, y_vals, bins_lim, binning_mode=binning_style, num_bins=bin_size)
        x_lim = (min_x * x_axis_factor[2], x_lim[1])
        bin_widths_scaled = bin_widths * x_axis_factor[2]
        if mode == "Binning Difference":
            bin_centres_2, y_binned_avg_2, bin_widths_2 = bin_and_average_multiple_datasets(x_vals_2, y_vals_2, bins_lim, binning_mode=binning_style, num_bins=bin_size)

        if mode == "Binning":
            y_binned_plot = np.array(y_binned_avg)
        elif mode == "Binning Difference":
            y_binned_diff = [a - b for a, b in zip(y_binned_avg, y_binned_avg_2)]
            y_binned_plot = np.array(y_binned_diff)
        
        if max(y_binned_plot) > 0:
                y_lim = (min(y_binned_plot), max(y_binned_plot))
        elif max(y_binned_plot) <= 0:
            y_lim = (min(y_binned_plot), 0)
        
        plot_factor = get_prefix_units_and_val(get_higher_lim(y_lim))
        y_lim = (y_lim[0] * plot_factor[2], y_lim[1] * plot_factor[2])
        ax_avg.bar(bin_centres * x_axis_factor[2], y_binned_plot * plot_factor[2],
                align = 'center', edgecolor = 'black', color = 'blue', label=mode,
                width=bin_widths_scaled)

    fig_avg.legend(loc='upper center', bbox_to_anchor=(0.5, 0), ncol=7, frameon=False)

    # Sets limit of time axis (x axis)
    ax_avg.set_xlim(x_lim[0], x_lim[1])

    # Sets limit of time axis (x axis)
    ax_avg.set_ylim(y_lim[0] + vertical_offset[0], y_lim[1] + vertical_offset[-1])

    # Sets x axis, in the format: x axis name, SI unit
    ax_avg.set_xlabel(rf"{x_axis_info[0]} ({x_axis_factor[1]}{x_axis_info[1]})")
    ax_avg.set_title(f"{mode} Combined plot: {experiment_name} for {laser_wavelength}nm, at {timestamp_chart_title}")

    # Sets y axis, in the format: y axis name, SI unit
    ax_avg.set_ylabel(rf"{y_axis_info[0]} ({plot_factor[1]}{y_axis_info[1]})")
    
    ax_avg.tick_params(axis='y', labelcolor='tab:green')
    ax_avg.set_xticks(np.arange(round(x_lim[0]), round(x_lim[1]) + 0.1, 1))

    ax_avg.yaxis.set_major_locator(ticker.AutoLocator())
    curr_ticks = ax_avg.get_yticks()
    new_ticks = np.unique(np.append(curr_ticks, [y_lim[0], y_lim[1]]))
    ax_avg.set_yticks(new_ticks)

    # Adds grid lines to the plot for better visualisation
    ax_avg.grid(True)

    save_pic_to_avg = os.path.join(output_folder_path, rf"{mode}_combined_plot_for_laser_wavelength_at_{laser_wavelength}nm_{timestamp_filename}.png")
    fig_avg.savefig(save_pic_to_avg, dpi=300, bbox_inches='tight')
    plt.show()
    return save_pic_to_avg

#===================================================================================================================
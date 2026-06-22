import glob
import matplotlib.cm as cm
import matplotlib as mpl
from scipy.signal import find_peaks

# ===================================================================================================================================================

#If getting error: Exception: error creating link: 9, restart the oscilloscope
from l0_finallayer import *

channel_to_use = 4

output_folder = r"C:\Users\groov\npz_Waveforms\heterodyne_test"
file_title = r'20260108_heterodyne_signal_10Hz_RF_3_polarization_matched_without_isolators_before_PD'

oscilloscope.write(f":WAVeform:SOURce CHAN{channel_to_use}")           # Select channel
oscilloscope.write(":WAVeform:MODE RAW")                  # Select RAW data transfer mode (full memory)
oscilloscope.write(":WAVeform:FORMat BYTE")
preamble = oscilloscope.query(":WAVeform:PREamble?").strip().split(',')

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

wav_file = os.path.join(output_folder, f"{file_title}.npz")
save_data(wav_file,time_array,voltage_array,np.zeros(len(voltage_array)))

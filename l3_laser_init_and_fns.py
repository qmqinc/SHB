from l2bufferlayer import *

def laser_init():
    """
    Initialisation of the laser. No activity occurs here until this function is called upon in the main IPYNB file.
    """
    TSL.write(":POW:UNIT 1")        # Set the power unit to mW
    time.sleep(0.1)
    TSL.write("WAVELENGTH 1550E-9")
    time.sleep(0.1)

    # NOTE: Already did speed tests (27 Jan '25) on the sweep and finding the triggers. The speed is reliable
    # It is the same regardless of one trigger at the start or stepping triggers at each step.
    print(TSL.query(":TRIG:OUTP?"))
    time.sleep(0.1)
    TSL.write(":TRIG:OUTP 3")     # 0: None 1: Stop 2: Start 3: Step
    time.sleep(0.1)
    print("Trigger output in " + TSL.query(":TRIG:OUTP?") + " mode.")
    time.sleep(0.1)
    # print("\n0: None \n1: Stop (means trigger at end of sweep) \n2: Start (means trigger at start of sweep) \n3: Step (Trigger every 1nm or whatever I set it to)")
    # print()

    print(TSL.query(':TRIG:INP:STAN?'))       # Turn on manual trigger mode
    time.sleep(0.1)
    TSL.write(':TRIG:INP:STAN 1')       # Turn on manual trigger mode
    time.sleep(0.1)
    print("trigger standby mode " + TSL.query(':TRIG:INP:STAN?'))       # Turn on manual trigger mode
    time.sleep(0.1)

    print("\x1b[0;92mLaser initialised \x1b[0m") 

    if TSL.query(":SYSTem:ALERt?") == "No alerts.":
        time.sleep(0.1)
        print("Nominal laser operation")              
    else:
        print(TSL.query(":SYSTem:ALERt?"))
        time.sleep(0.1)
        print("Note that some time might be needed for laser to warm up; See page 101 of TSL manual")

    return None

def laser_sweep_starter_phase_1(wav_start, wav_end, set_speed, step_size=5e-12):
    """
    This laser starter phase just sets the wavelength range of a sweep by first quickly resetting then setting (and querying) the laser wavelengths.\n
    Speed of the sweep is also set here, hence the input requirement. \n
    Split into two phases for speed reasons
    """
    # Write in laser code here
    print(TSL.query(":WAVelength:SWEep?"))
    time.sleep(0.1)
    TSL.write(":WAVelength:SWEep 0")  # Engineering reset
    time.sleep(0.1)

    # print(TSL.query(f":WAVelength:SWEep:STARt?"))
    print(TSL.query(":WAVelength:SWEep:STARt?"))
    time.sleep(0.1)
    TSL.write(f":WAVelength:SWEep:STARt {wav_start}E-9") # Set start wavelength
    time.sleep(0.1)
    # print(f"Starting wavelength: ")
    print(TSL.query(":WAVelength:SWEep:STARt?"))
    time.sleep(0.1)
    # print(TSL.query(":WAVelength:SWEep:STOP?"))
    # time.sleep(0.1)
    TSL.write(f":WAVelength:SWEep:STOP {wav_end}E-9")   # Set stop wavelength
    time.sleep(0.1)
    # print(f"Stopping wavelength: ") 
    print(TSL.query(":WAVelength:SWEep:STOP?"))
    time.sleep(0.1)

    TSL.write(f":WAVelength:SWEep:SPEed {set_speed}")  
    time.sleep(0.1)
    TSL.write(":WAVelength:SWEep:MODe 1")   # Continuous and one-way sweep, for finest wavelength change per unit time.
    time.sleep(0.1)
    print(TSL.query(":WAVelength:SWEep:SPEed?"))
    time.sleep(0.1)
    TSL.write(f":WAVelength:SWEep:SPEed {set_speed}")  # Set the speed again, just to be sure
    time.sleep(0.1)
    print() 
    print(f"Speed set to {TSL.query(":WAVelength:SWEep:SPEed?")} nm/s")
    time.sleep(0.1)
    print("\x1b[1;31mNote that changing the speed changes the wavelength limit\x1b[0m")

    # print(TSL.query(":TRIGger:OUTPut:STEP:WIDTh?"))      # Changes how often the electronic trigger goes off by width of steps 
    # time.sleep(0.1)
    TSL.write(f":TRIGger:OUTPut:STEP {step_size}")
    time.sleep(0.1)
    # TSL.write(":TRIGer:OUTPut:ACT 0")
    # TSL.write(":TRIGger:OUTPut 2")
    # TSL.write(":TRIGer:THRough 1")
    # print(TSL.query(":TRIGger:OUTPut:STEP:WIDTh?"))
    return None


def laser_sweep_starter_phase_2(power):
    """
    The second phase of the laser start before a sweep. \n
    Need to set the sweep mode to on and officially set the power value. 
    Laser comes on here.
    """
    print(TSL.query(":WAVelength:SWEep?"))
    time.sleep(0.1)
    TSL.write(":WAVelength:SWEep 0")      # Reset sweep mode   
    time.sleep(0.1)
    # Talk first by query and then command
    TSL.write(":POWer:STATe 1")
    time.sleep(0.1)

    TSL.write(f":POW {power}")
    time.sleep(1) # Ensure laser power set correctly
    # TSL.write(f":POW 8")
    print(TSL.query(':POWer?'))
    time.sleep(0.1)
    # true_power_level = float(TSL.query(':POWer:ACTual?').strip())
    print(f"Laser is on, power set to {power}mW") # actual power is {true_power_level}mW")

    # if true_power_level*1.1 <= float(set_laser_power):
    #     raise ValueError(f"Laser power too low — measurement aborted.")

    print(TSL.query(":WAVelength:SWEep?"))
    time.sleep(0.1)
    TSL.write(":WAVelength:SWEep 1")      # Turn on sweep mode   
    time.sleep(0.1)
    print(TSL.query(":WAVelength:SWEep?"))
    time.sleep(0.1)
    return None

def turn_off_laser():
    while int(TSL.query(":POWer:STATe?")):
        time.sleep(0.1)
        print("Turning off laser.")
        TSL.write(":POWer:STATe 0")     #Turns off laser
        time.sleep(0.1)
    print("Laser turned off successfully.")
    return 0

def config_laser_single_wavelength(single_wavelength: float, power: float):
    '''
    Sets up laser based on specified power and wavelength.
    Only sets laser to output at one wavelength, not a sweep.
    '''
    TSL.write(":WAVelength:SWEep 0")  # Engineering reset
    time.sleep(0.1)
    TSL.write(f":POWER {power}")
    time.sleep(0.1)
    TSL.write(f":WAVELENGTH {single_wavelength}E-9")
    time.sleep(0.1)
    print(f"You have set the laser to be at {single_wavelength}nm and at {power}mW")
    return 0

def create_wavelength_arr(middle_wavelength, upvalue, downvalue, increment):
    minimum_wavelength = middle_wavelength - downvalue
    maximum_wavelength = middle_wavelength + upvalue
    output = [minimum_wavelength]
    wavelength = minimum_wavelength
    while wavelength < maximum_wavelength:
        wavelength += increment
        output.append(wavelength)
    return output
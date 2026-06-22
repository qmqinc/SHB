from l1bufferlayer import *

def dip_analysis_yso(dip_choice):
    """
    Function to analyse the two most significant individual dips of erbium in YSO (z1y1 at site 1 and site 2), as well as having the capability to do a full range sweep of the Santec Laser. \n
    For full sweep, enter "fullsweep" \n
    For z1y1 site 1 dip, enter 0 \n
    For z1y1 site 2 dip, enter 1
    """

    # dips_options = ["1530 (z1y2)", "1532 (z1y1)", "fullsweep (1483_1540)"]
    dips_options = []    # TODO: Change this! This is just a placeholder for the actual 6 dips
    dips_options += ["1536.48 (z1y1 site 1)"]
    dips_options += ["1538.91 (z1y1 site 2)"]

    if dip_choice not in (["fullsweep"] + [i for i in range(len(dips_options))]):
        raise ValueError ("Please read the docstring and enter a valid number")

    if dip_choice == 'fullsweep':
        dip_of_choice = "fullsweep (1483_1540)"
        speed = 200     # Much faster speed for full sweeps 

        start_wavelength = 1483
        end_wavelength = 1540

    else: 
        dip_of_choice = dips_options[dip_choice]
        speed = 1           # default speed for individual dips must be 1nm/s

        if dip_choice == 0:
            centre_wavelength = 1536.48
                   
        elif dip_choice == 1:
            centre_wavelength = 1538.905    

        else:
            raise ValueError("No other dip choices")
        
        start_wavelength = centre_wavelength - 0.25
        end_wavelength = centre_wavelength + 0.25

    if start_wavelength >= end_wavelength:
        raise ValueError("Starting wavelength must be smaller than ending wavelength")
    
    time_to_fullsweep = (end_wavelength - start_wavelength)/speed

    return dip_of_choice, start_wavelength, end_wavelength, time_to_fullsweep, speed

def dip_analysis_arbitrary(dip_of_choice:str, speed, start_wavelength:float=None, end_wavelength:float=None, centre_wavelength:float=None, range_about_centre:float=None):
    """
    Function that arbitrarily returns whatever dip you wish to analyse. \n
    Need to either provide a starting and stopping wavelength, or a centre wavelength and some range about the centre.
    """

    if all(param is not None for param in [start_wavelength, end_wavelength, centre_wavelength, range_about_centre]):
        raise ValueError("It's only start/end or centre/range, not all at once!")

    elif start_wavelength is None or end_wavelength is None:
        if centre_wavelength is None or range_about_centre is None:
            raise ValueError("You need to indicate a centre wavelength as well as a range about the centre.\nOtherwise indicate a start and end wavelength")
        else:
            start_wavelength = centre_wavelength - range_about_centre/2
            end_wavelength = centre_wavelength + range_about_centre/2
    else:
        pass
    
    time_to_fullsweep = (end_wavelength - start_wavelength)/speed
    print("Dip of choice, start wavelength, stop wavelength, time for fullsweep and speed: ")
    print(dip_of_choice, start_wavelength, end_wavelength, time_to_fullsweep, speed)

    return dip_of_choice, start_wavelength, end_wavelength, time_to_fullsweep, speed
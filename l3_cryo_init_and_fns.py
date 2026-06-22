from l2bufferlayer import *

def temperature_stabilisation_loop(temperature_target:float, settle_time:float=10):
    """
    This function simply acts to call upon a loop that stabilises the cryostat to a particular target temperature, which must be specified.
    """

    settling_time = settle_time          # shorten for non temperature dependet studies since it's not needed
    crystal_temp_target = temperature_target         # Set temperature to fixed value for non temperature dependent study

        # if crystal_temp_target not in temperatures:
        #     raise ValueError("This is not one of the specified temperatures!")

    print(f"Setting platform temperature to target {crystal_temp_target} K... with a settling time of {settling_time} seconds")
    print()

                                                                # NOTE: user 2 is the crystal
    cryo.set_user2_temperature_controller_enabled(False)        # NOTE: Although the heater on user2 is fixed, the stability isn't that good. Don't use it. 
    # cryo.set_user2_target_temperature(temp_target)
    # platform_temp_target = crystal_temp_target*1
    cryo.set_platform_target_temperature(crystal_temp_target)

    # Give some time for the temperature setting to register
    time.sleep(settling_time)

    loop_time_start = time.time()

    while 1:        # temperature settling loop; can ignore for polarisation and power dependence study

        crystal_temp_sample = cryo.get_user2_temperature_sample() # get the present parameters
        crystal_temp_okay = crystal_temp_sample['temperatureOK']           
        crystal_temp_actual = crystal_temp_sample['temperature']
        crystal_stab_okay = crystal_temp_sample['temperatureStabilityOK']
        crystal_stability_actual = crystal_temp_sample['temperatureStability']
        crystal_stable = crystal_temp_sample['temperatureStable']

        platform_temp_sample = cryo.get_platform_temperature_sample() # get the present parameters
        platform_temp_okay = platform_temp_sample['temperatureOK']           
        platform_temp_actual = platform_temp_sample['temperature']
        platform_stab_okay = platform_temp_sample['temperatureStabilityOK']
        platform_stability_actual = platform_temp_sample['temperatureStability']
        platform_stable = platform_temp_sample['temperatureStable']

        print(f"Crystal temperature is now: {crystal_temp_actual}")
        print(f"Platform temperature is now: {platform_temp_actual}")
        print(f"Crystal temperature stability is now: {crystal_stability_actual}")
        print(f"Platform temperature stability is now: {platform_stability_actual}")
        print()

        # tempdiff = np.abs(crystal_temp_actual-platform_temp_actual)

        if platform_stability_actual <= 80e-3:  # If all conditions are met
            print("\x1b[0;92mTemperature is stable and okay! \x1b[0m")
            print()
            break
            # Due to the need to quickly acquire data, we set the platform temperature and forget trying to control the crystal. Then we simply use the crystal as a reading.
        
        elif time.time()-loop_time_start >= 60*7:        # 7 minutes for temperature to be achieved? Might need to change to an unconditional break.
            if crystal_stability_actual <= 50e-3:
                print("Timeout reached; crystal temperature stable enough, so I'm setting it as is")
                break
            else:
                print("Timeout reached; crystal temperature NOT stable")
            
        else:
            print("5 second wait time to settle the cryostat")
            print()
            time.sleep(5) # give it some time to achieve its target temperature

def save_temp_data(outputfolder, iteration:int):
    """
    A function to summarise the temperature saving block \n
    Relies on the save_data function from a previous level.
    """

    crystal_temp_sample = cryo.get_user2_temperature_sample() # get the present parameters     
    crystal_temp_actual = crystal_temp_sample['temperature']
    temp_file = os.path.join(outputfolder, f"crystal_temp_at_sweep_iter{iteration}")
    save_data(temp_file, 0, crystal_temp_actual)
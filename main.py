#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#% main.py
#%
#% Author: Austin Scholten
#% Contact me on Slack @ Hugo Filmer
#%
#% Description: This project is for the Fluids Onboarding Project and
#% calculates the pressure drop of Liquid Oxygen through a tank exit, valve,
#% and series of tubes and bends.
#%
#% You will need the Python CoolProp and Numpy libraries to run this
#% script.
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
import numpy as np

import LOxPropertyFinder
import selector
import pressureCalculator

#Read Inputs.csv
#For now, variables are defined here
storagePressure = 40 * 6894.76 #PSI to Pascals
massFlowRate = 3 * 0.4535924 #lbm/s to kg/s

#Retrieve Saturation Temperature and Density from LOxPropertyFinder and print results

Temperature, Density = LOxPropertyFinder.findSatTemperatureDensity(storagePressure)

print(f"Saturation Storage Temperature for LOX at {storagePressure:.3f} bar is {Temperature:.3f} Kelvin")
print(f"Density of Liquid Oxygen at {Temperature:.3f} Kelvin is {Density:.3f} Kg/m^3")

#Select and retrieve data for best tube stock and valve
outerDiameter,innerDiameter,wallThickness,bendRadius = selector.findBestTube(storagePressure,30.48)
Kv,Cv = selector.findBestValve(storagePressure,Temperature)

#Retrieve Velocity and Reynold's number from LOxPropertyFinder
Velocity, Reynolds = LOxPropertyFinder.findVelocityReynolds(massFlowRate,Density,innerDiameter,Temperature)

print(f"Velocity of Liquid Oxygen in lines {Velocity:.3f} m/s")
print(f"Reynold's Number for Liquid Oxygen in {innerDiameter:.3f} m wide pipe is {Reynolds:.3f}")

#Calculate Pressure Drop
dP_Valve = pressureCalculator.getDrop_Valve(massFlowRate, Density, Kv)
print(f"Pressure Drop Across Valve is {dP_Valve:.3f} bar")
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#% main.py
#%
#% Author: Austin Scholten
#% Contact me on Slack @Austin Scholten
#%
#% Description: This project is for the Fluids Onboarding Project and
#% calculates the pressure drop of Liquid Oxygen through a tank exit, valve,
#% and series of tubes and bends.
#%
#% You will need the Python CoolProp library to run this
#% script.
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

import LOxPropertyFinder
import selector
import pressureCalculator
import units as u

#Read Inputs.csv
#For now, variables are defined here
storagePressure = 40 * u.psi_to_pascals #Pa
runningPressure = 240 * u.psi_to_pascals #Pa
massFlowRate = 3 * u.lbm_to_kg #kg/s
entranceRoundingRadius = 0.24 * u.in_to_m #m
totalStraightPipeLength = 12 * u.ft_to_m #m
surfaceRoughness = 0.3 * u.microm_to_m #m

print("========== FLOW CHARACTERISTICS ==========")
print("")

#Retrieve Saturation Temperature and Density from LOxPropertyFinder and print results

Temperature, Density = LOxPropertyFinder.findSatTemperatureDensity(storagePressure)

print(f"Saturation Storage Temperature for LOX at {storagePressure:.3f} Pascals is {Temperature:.3f} Kelvin")
print(f"Density of Liquid Oxygen at {Temperature:.3f} Kelvin is {Density:.3f} Kg/m^3")

#Select and retrieve data for best tube stock and valve
outerDiameter,innerDiameter,wallThickness,bendRadius = selector.findBestTube(runningPressure, 30.48)
Kv,Cv = selector.findBestValve(runningPressure,Temperature)

#Retrieve Velocity and Reynold's number from LOxPropertyFinder
Velocity, Reynolds = LOxPropertyFinder.findVelocityReynolds(massFlowRate,Density,innerDiameter,Temperature)

print(f"Velocity of Liquid Oxygen in lines {Velocity:.3f} m/s")
print(f"Reynold's Number for Liquid Oxygen in {innerDiameter:.3f} m wide pipe is {Reynolds:.3f}")

#Calculate Pressure Drop
print("")
print("========== PRESSURE DROP CALCULATIONS ==========")
print("")

dP_Valve = pressureCalculator.getDrop_Valve(massFlowRate, Density, Kv)
print(f"Valve: {dP_Valve:.3f} pascals")

dP_tankNeck = pressureCalculator.getDrop_tankNeck(entranceRoundingRadius, innerDiameter, Density, Velocity)
print(f"Tank Neck: {dP_tankNeck:.3f} pascals")

dP_straightPipes = pressureCalculator.getDrop_straightPipes(totalStraightPipeLength, innerDiameter, surfaceRoughness, Density, Velocity, Reynolds)
print(f"Straight Pipes: {dP_straightPipes:.3f} pascals")

dP_pipeBend = pressureCalculator.getDrop_pipeBend(90, bendRadius, innerDiameter, surfaceRoughness, Density, Velocity, Reynolds)
print(f"Pipe Bend: {dP_pipeBend:.3f} pascals")

dP_Total = dP_Valve + dP_tankNeck + dP_straightPipes + dP_pipeBend
print("")
print(f"Total pressure loss: {dP_Total:.3f} pascals")
flightPressure = storagePressure + dP_Total
print(f"Tank Pressure Required to Run Engine: {flightPressure:.3f} pascals")
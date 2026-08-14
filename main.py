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
import tankSizer

import units as u

#Read Inputs.csv
#For now, variables are defined here

#Runtime Conditions
storagePressure = 40 * u.psi_to_pascals #Pa
runningPressure = 240 * u.psi_to_pascals #Pa
massFlowRate = 3 * u.lbm_to_kg #kg/s
runtime = 13

#Plumbing and Practical Considerations
marginFuelOfTotal = 0.07
marginUllageOfTotal = 0.1
tankInnerDiameter = 6 * u.in_to_m - 3.6 * u.mm_to_m
entranceRoundingRadius = 0.24 * u.in_to_m #m
totalStraightPipeLength = 12 * u.ft_to_m #m
surfaceRoughness = 0.3 * u.microm_to_m #m
pressureReliefFactor = 1.5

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

#Size LOx Tank
print("")
print("========== LOX TANK PARAMETERS ==========")
print("")
tank_cylinder_height, total_Tank_Volume, used_LOx_Volume, extra_LOx_Volume, ullage_LOx_Volume = tankSizer.sizeLOxTank(massFlowRate * runtime, Density, marginFuelOfTotal, marginUllageOfTotal, tankInnerDiameter / 2)

print(f"Tank is a capsule with a cylinder height of {tank_cylinder_height:.3f} meters, diameter of {tankInnerDiameter:.3f} meters, and volume of {total_Tank_Volume:.3f} cubic meters")
print(f"Needed LOx Volume: {used_LOx_Volume:.3f} m^3")
print(f"Total LOx Volume with margin: {(used_LOx_Volume + extra_LOx_Volume):.3f} m^3")
print(f"Total Ullage Volume: {ullage_LOx_Volume:.3f} m^3")

#Size Helium System
print("")
print("========== PRESSURIZATION SYSTEM ==========")
print("")

heliumMass, heliumMassFlowRate = tankSizer.sizeHeTank(flightPressure, total_Tank_Volume, Temperature, massFlowRate)
print(f"Required mass of helium to displace LOx: {heliumMass:.3f} kg")
print(f"Required mass flow rate of helium {heliumMassFlowRate:.3f} kg/s")

#Size Relief Valve

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#% main.py
#%
#% Author: Austin Scholten
#% Contact me on Slack @Austin Scholten
#%
#% Description: This project is for the Fluids Onboarding Project and
#% sizes a liquid oxygen system given a set of input values and available
#% tube stock
#%
#% You will need the Python CoolProp and Numpy libraries to run this
#% script.
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

import numpy as np
import matplotlib.pyplot as plt
import os

import LOxPropertyFinder
import selector
import pressureCalculator
import tankSizer

import units as u

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Input Processing
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

#Specify file directory in case script is run from a higher directory, read Inputs.csv
containingPath = os.path.dirname(__file__)
os.chdir(containingPath)
inputs = np.genfromtxt('Inputs.csv', skip_header=1, delimiter=',', dtype=None)

#Take in variable name, return value from Inputs.csv
def getInputVariable(variableName):
    nameCol = tuple(map(lambda x: x[0], inputs))
    varRow = tuple.index(nameCol, variableName)
    value = inputs[varRow][1]
    return(value)

#Runtime Conditions
ambientPressure = getInputVariable('ambientPressure') #Pa
storagePressure = getInputVariable('storagePressure') * u.psi_to_pascals #Pa
runningPressure = getInputVariable('runningPressure') * u.psi_to_pascals #Pa
massFlowRate = getInputVariable('massFlowRate') * u.lbm_to_kg #kg/s
runtime = getInputVariable('runtime')

#Plumbing and Practical Considerations
runValveKv = getInputVariable('runValveKv')
runValveCv = getInputVariable('runValveCv')
marginFuelOfTotal = getInputVariable('marginFuelOfTotal')
marginUllageOfTotal = getInputVariable('marginUllageOfTotal')
tankInnerDiameter = getInputVariable('tankSchedule') * u.in_to_m - getInputVariable('tankDiameterSubtractor') * u.mm_to_m
entranceRoundingRadius = getInputVariable('entranceRoundingRadius') * u.in_to_m #m
totalStraightPipeLength = getInputVariable('totalStraightPipeLength') * u.ft_to_m #m
surfaceRoughness = getInputVariable('surfaceRoughness') * u.microm_to_m #m
pressureReliefFactor = getInputVariable('pressureReliefFactor')
tubeSafetyFactor = getInputVariable('tubeSafetyFactor')
maxVelocity = getInputVariable('maxVelocity') * u.ft_to_m #m
minReynolds = getInputVariable('minReynolds')
maxReynolds = getInputVariable('maxReynolds')

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Find Flow Characteristics using LOxPropertyFinder
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

print("========== FLOW CHARACTERISTICS ==========")
print("")

#Retrieve Saturation Temperature and Density from LOxPropertyFinder and print results

Temperature, Density = LOxPropertyFinder.findSatTemperatureDensity(storagePressure)

print(f"Saturation Storage Temperature for LOX at {storagePressure:.3f} Pascals is {Temperature:.3f} Kelvin")
print(f"Density of Liquid Oxygen at {Temperature:.3f} Kelvin is {Density:.3f} Kg/m^3")

#Select and retrieve data for best tube stock and valve
outerDiameter,innerDiameter,wallThickness,bendRadius = selector.findBestTube(runningPressure,  maxVelocity, minReynolds, maxReynolds, tubeSafetyFactor, massFlowRate, Density, Temperature)

#Retrieve Velocity and Reynold's number from LOxPropertyFinder
Velocity, Reynolds = LOxPropertyFinder.findVelocityReynolds(massFlowRate,Density,innerDiameter,Temperature)

#Print results
print(f"Velocity of Liquid Oxygen in lines {Velocity:.3f} m/s")
print(f"Reynold's Number for Liquid Oxygen in {innerDiameter:.3f} m wide pipe is {Reynolds:.3f}")

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Find total pressure drop using pressureCalculator
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

print("")
print("========== PRESSURE DROP CALCULATIONS ==========")
print("")

#Call for pressure drop from each element

dP_Valve = pressureCalculator.getDrop_Valve(massFlowRate, Density, runValveKv)
print(f"Valve: {dP_Valve:.3f} pascals")

dP_tankNeck = pressureCalculator.getDrop_tankNeck(entranceRoundingRadius, innerDiameter, Density, Velocity)
print(f"Tank Neck: {dP_tankNeck:.3f} pascals")

dP_straightPipes = pressureCalculator.getDrop_straightPipes(totalStraightPipeLength, innerDiameter, surfaceRoughness, Density, Velocity, Reynolds)
print(f"Straight Pipes: {dP_straightPipes:.3f} pascals")

dP_pipeBend = pressureCalculator.getDrop_pipeBend(90, bendRadius, innerDiameter, surfaceRoughness, Density, Velocity, Reynolds)
print(f"Pipe Bend: {dP_pipeBend:.3f} pascals")

#Add up all the pressure drops
dP_Total = dP_Valve + dP_tankNeck + dP_straightPipes + dP_pipeBend

#Find flight pressure by adding pressure drop to required injector pressure
flightPressure = runningPressure + dP_Total

#Print results
print("")
print(f"Total pressure loss: {dP_Total:.3f} pascals")
print(f"Tank Pressure Required to Run Engine: {flightPressure:.3f} pascals")

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Size LOx Tank
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

print("")
print("========== LOX TANK PARAMETERS ==========")
print("")

#Call tankSizer to obtain all relevant volumes and dimensions
tank_cylinder_height, total_Tank_Volume, used_LOx_Volume, extra_LOx_Volume, ullage_LOx_Volume = tankSizer.sizeLOxTank(massFlowRate * runtime, Density, marginFuelOfTotal, marginUllageOfTotal, tankInnerDiameter / 2)

#Print results
print(f"Tank is a capsule with a cylinder height of {tank_cylinder_height:.3f} meters, diameter of {tankInnerDiameter:.3f} meters, and volume of {total_Tank_Volume:.3f} cubic meters")
print(f"Needed LOx Volume: {used_LOx_Volume:.3f} m^3")
print(f"Total LOx Volume with margin: {(used_LOx_Volume + extra_LOx_Volume):.3f} m^3")
print(f"Total Ullage Volume: {ullage_LOx_Volume:.3f} m^3")

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Size Helium System
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

print("")
print("========== PRESSURIZATION SYSTEM ==========")
print("")

#Call tankSizer to obtain all relevant information about helium tank
heliumMass, heliumMassFlowRate, heliumDensity = tankSizer.sizeHeTank(flightPressure, total_Tank_Volume, Temperature, massFlowRate)
print(f"Required mass of helium to displace LOx: {heliumMass:.3f} kg")
print(f"Required mass flow rate of helium {heliumMassFlowRate:.3f} kg/s")

#Find maximum allowable pressure from given factor in inputs.csv
maxPressure = flightPressure * pressureReliefFactor
print(f"Maximum allowable helium pressure is {maxPressure:.3f}")

#Use CoolProp from LOxPropertyFinder to find helium's standard density
heliumStdDensity = LOxPropertyFinder.PropsSI('D','T',Temperature,'P',ambientPressure,'Helium')

#Send relevant values to pressureCalculator to get Kv / Cv required for the relief valve
KvHe,CvHe = pressureCalculator.getMinKvReliefValve(heliumMassFlowRate, heliumStdDensity, heliumDensity, maxPressure, ambientPressure)
print(f"To vent this pressure, the relief valve must have a Kv of {KvHe:.4f} m^3/hr or a Cv of {CvHe:.4f} ft^3/min")
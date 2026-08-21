#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% selector.py
#%
#% this script selects the optimal tube stock and valve from csv files
#% named 'tubes.csv' and 'valves.csv'
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

import numpy as np
import units as u
import statistics

import LOxPropertyFinder

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Tube Stock Selector
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

#Calls search function to narrow tube stock options based on pressure rating, flow speed, reynolds number, and size, before settling on a final option
def findBestTube(minPressure, maxVelocity, minReynolds, maxReynolds, tubeSafetyFactor, massFlowRate, Density, Temperature):

    #Retrieve tube stock information and store into 2D numpy array
    tubes = np.genfromtxt('tubes.csv', skip_header=3, delimiter=',')

    #Search functions to narrow down array until settling on final tubes
    pressureOKTubes = filterPressure(tubes, minPressure * tubeSafetyFactor)
    velocityReynoldsOKTubes = filterVelocityReynolds(pressureOKTubes, maxVelocity, minReynolds, maxReynolds, massFlowRate, Density, Temperature)

    #Get the median tube based on the narrow list of acceptable tubes
    selectedTube = returnMidsizeTube(velocityReynoldsOKTubes)

    outerDiameter = selectedTube[0] * u.in_to_m
    wallThickness = selectedTube[1] * u.in_to_m
    innerDiameter = outerDiameter - 2 * wallThickness
    bendRadius = selectedTube[2] * u.in_to_m

    print("")
    print("========== TUBE STOCK SELECTION ==========")
    print("")
    print(f"Outer Diameter: {outerDiameter} m")
    print(f"Wall Thickness: {wallThickness} m")
    print(f"Inner Diameter: {innerDiameter} m")
    print(f"Bend Radius: {bendRadius} m")
    print(f"Max Pressure Rating: {selectedTube[3] * u.psi_to_pascals} Pascals")

    return (outerDiameter,innerDiameter,wallThickness,bendRadius)

#Narrows search down to tubes with acceptable pressure ratings
def filterPressure(tubes, minPressure):

    #Convert units for pressure
    minPressurePSI = minPressure * u.pascals_to_psi

    #Transpose and separate pressure column as a tuple
    pressCol = tuple(map(lambda x: x[3], tubes))

    #Initialize array for tubes with acceptable pressure ratings
    OKTubes = np.empty((0, 4), dtype=float)
    print(minPressurePSI)

    #Iterate through list of tubes and append tubes with acceptable pressure ratings to new array
    for i in range (len (pressCol)):

        if(pressCol[i] >= minPressurePSI):

            newRow = ([tubes[i,:]])
            OKTubes = np.append(OKTubes, newRow, 0)

    return OKTubes

#Narrows search down to array of tubes with acceptable flow conditions
def filterVelocityReynolds(pressureOKTubes, maxVelocity, minReynolds, maxReynolds, massFlowRate, Density, Temperature):

    #Initialize array for tubes with acceptable flow conditions
    OKTubes = np.empty((0, 4), dtype=float)

    for i in range (len (pressureOKTubes)):

        #Find inner Diameter
        innerDiameter = pressureOKTubes[i,0] * u.in_to_m - 2 * pressureOKTubes[i,1] * u.in_to_m

        #Find Velocity and Reynolds Number
        velocity, reynolds = LOxPropertyFinder.findVelocityReynolds(massFlowRate, Density, innerDiameter, Temperature)

        print(f"Velocity: {velocity}")

        #Check if values are acceptable and add to list if so
        if(velocity <= maxVelocity * u.ft_to_m and reynolds <= maxReynolds and reynolds >= minReynolds):

            newRow = ([pressureOKTubes[i,:]])
            OKTubes = np.append(OKTubes, newRow, 0)

    return OKTubes

#Takes the remaining available tubes and finds the median inner diameter

def returnMidsizeTube(finalOKTubes):

    pipeSizeColumn = finalOKTubes[:,0] - 2 * finalOKTubes[:,1]
    midDiameter = statistics.median_high(pipeSizeColumn)
    midSizeIndex = tuple.index(tuple(pipeSizeColumn), midDiameter)
    return finalOKTubes[midSizeIndex, :]

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Valve Selector
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%


def findBestValve(pressure,temperature):

    valveDiameter = 0.5 * 0.0254 #Inches * conversion to meters
    Kv = 6.9 #Metric (Cubic Metres per hour 303K water at 1 bar gradient)
    Cv = 8 #Imperial (Gallons per minute 60dF water at 1 psi gradient)

    return(Kv,Cv)
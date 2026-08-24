#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% selector.py
#%
#% this script selects the optimal tube stock from what's available in a 
#% csv file: tubes.csv
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

import numpy as np
import units as u
import statistics

import LOxPropertyFinder

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% This function returns the best tube using filter functions that follow
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

def findBestTube(minPressure, maxVelocity, minReynolds, maxReynolds, tubeSafetyFactor, massFlowRate, Density, Temperature):

    #Retrieve tube stock information and store into 2D numpy array
    tubes = np.genfromtxt('tubes.csv', skip_header=3, delimiter=',')

    #Remove all tubes with unnacceptable pressure ratings
    pressureOKTubes = filterPressure(tubes, minPressure * tubeSafetyFactor)

    #Remove all tubes with unnacceptable flow conditions
    velocityReynoldsOKTubes = filterVelocityReynolds(pressureOKTubes, maxVelocity, minReynolds, maxReynolds, massFlowRate, Density, Temperature)

    #Return the middle tube
    selectedTube = returnMidsizeTube(velocityReynoldsOKTubes)

    #Set dimension values
    outerDiameter = selectedTube[0] * u.in_to_m
    wallThickness = selectedTube[1] * u.in_to_m
    innerDiameter = outerDiameter - 2 * wallThickness
    bendRadius = selectedTube[2] * u.in_to_m

    #Display results
    print("")
    print("========== TUBE STOCK SELECTION ==========")
    print("")
    print(f"Outer Diameter: {outerDiameter:.3f} m")
    print(f"Wall Thickness: {wallThickness:.3f} m")
    print(f"Inner Diameter: {innerDiameter:.3f} m")
    print(f"Bend Radius: {bendRadius} m")
    print(f"Max Pressure Rating: {selectedTube[3] * u.psi_to_pascals} Pascals")

    return (outerDiameter,innerDiameter,wallThickness,bendRadius)

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Remove all tubes with unnacceptable pressure ratings
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

def filterPressure(tubes, minPressure):

    #Convert units for pressure
    minPressurePSI = minPressure * u.pascals_to_psi

    #Transpose and separate pressure column as a tuple
    pressCol = tuple(map(lambda x: x[3], tubes))

    #Initialize array for tubes with acceptable pressure ratings
    OKTubes = np.empty((0, 4), dtype=float)

    #Iterate through list of tubes and append tubes with acceptable pressure ratings to new array
    for i in range (len (pressCol)):

        if(pressCol[i] >= minPressurePSI):

            newRow = ([tubes[i,:]])
            OKTubes = np.append(OKTubes, newRow, 0)

    return OKTubes

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Remove all tubes that would result in unfavorable flow conditions
#% Uses minReynolds, maxReynolds, and maxVelocity from Inputs.csv
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
def filterVelocityReynolds(pressureOKTubes, maxVelocity, minReynolds, maxReynolds, massFlowRate, Density, Temperature):

    #Initialize array for tubes with acceptable flow conditions
    OKTubes = np.empty((0, 4), dtype=float)

    for i in range (len (pressureOKTubes)):

        #Find inner Diameter
        innerDiameter = pressureOKTubes[i,0] * u.in_to_m - 2 * pressureOKTubes[i,1] * u.in_to_m

        #Find Velocity and Reynolds Number
        velocity, reynolds = LOxPropertyFinder.findVelocityReynolds(massFlowRate, Density, innerDiameter, Temperature)

        #Check if values are acceptable and add to list if so
        if(velocity <= maxVelocity * u.ft_to_m and reynolds <= maxReynolds and reynolds >= minReynolds):

            newRow = ([pressureOKTubes[i,:]])
            OKTubes = np.append(OKTubes, newRow, 0)

    return OKTubes

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Take whatever tubes are leftover and return the high median
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
def returnMidsizeTube(finalOKTubes):

    #Create a column of pipe inner diameters
    pipeSizeColumn = finalOKTubes[:,0] - 2 * finalOKTubes[:,1]

    #Find the high median of the list and return its index
    midDiameter = statistics.median_high(pipeSizeColumn)
    midSizeIndex = tuple.index(tuple(pipeSizeColumn), midDiameter)

    return finalOKTubes[midSizeIndex, :]
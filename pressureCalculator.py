#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% pressureCalculator.py
#%
#% this script contains functions to calculate each pressure drop in the
#% system as well as the Cv value for the helium pressure relief valve
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

import LOxPropertyFinder as LOx
import darcySolver
import math
import units as u

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Pressure Drops Across Elements
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

#Returns the pressure drop across the valve
def getDrop_Valve(massFlowRate, density, Kv):
    volumeFlowRate = (massFlowRate / density) * 3600 #CONVERSION FROM m^3/s TO m^3/hr BECAUSE KV IS m^3/hr!!!
    standardGravity = density/1000 #ratio of LOx density to water density
    dP_Valve = standardGravity * math.pow(volumeFlowRate / Kv,2) #Formula from simplifying and rearranging "ISA_750101_SPBd" p. 15 Eq. 3 found in Fluids References
    return dP_Valve

#Returns the pressure drop across the tank neck
def getDrop_tankNeck(roundingRadius, diameter, density, velocity):

    #This equation is Eq. (9.3) from page 103 of Pipe Flow, or page 121 of the pdf
    roundingRatio = roundingRadius / diameter
    K = 0.57 - 1.07 * math.pow(roundingRatio,0.5) - 2.13 * roundingRatio + 8.24 * math.pow(roundingRatio,1.5) - 8.48 * math.pow(roundingRatio, 2) + 2.90 * math.pow(roundingRatio, 2.5)

    #This loss coefficient can then be used to find the pressure drop
    dP_tankNeck = K * 0.5 * density * math.pow(velocity, 2)
    return dP_tankNeck

#Find Pressure Drop through straight pipes
def getDrop_straightPipes(totalPipeLength, diameter, surfaceRoughness, density, velocity, Reynolds):

    F = darcySolver.findDarcyFrictionFactor(surfaceRoughness, diameter, Reynolds)

    K = F * totalPipeLength / diameter

    dP_Straight_Pipes = 0.5 * K * density * math.pow(velocity, 2)
    return dP_Straight_Pipes

#Find Pressure Drop through pipe bend
def getDrop_pipeBend(angle, bendRadius, diameter, surfaceRoughness, density, velocity, Reynolds):
    #Equation 15.2 from Pipe Flow pdf page 196, split into terms 1, 2, 3, and 4 for easier interpretation
    F = darcySolver.findDarcyFrictionFactor(surfaceRoughness, diameter, Reynolds)
    
    ratio=bendRadius/diameter

    angleRad = math.radians(angle)

    K_term1 = F * angleRad * ratio

    K_term2 = (0.1 + 2.4 * F) * math.sin(angleRad / 2)

    K_term3 = (6.6 * F * (math.sqrt(math.sin(angleRad / 2)) + math.sin(angleRad / 2))) / (math.pow(ratio, (4 / math.pi) * angleRad))

    K_term4 = 0.08 * (1 - math.pow(diameter / 36, 0.25))

    K = K_term1 + K_term2 + K_term3 + K_term4

    dP_pipeBend = 0.5 * K * density * math.pow(velocity, 2)

    return dP_pipeBend

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Helium Relief Valve
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

def getMinKvReliefValve(massFlowRate, stdDensity, density, pressure, ambientPressure):
    #SI Kv Calculation
    Q = (massFlowRate / stdDensity) * 60 #Kg per second to Cubic meters per minute
    SG = density / 1000
    dP = (pressure - ambientPressure) * u.pascals_to_bar #Pressure minus 1 atmosphere expressed in bar
    Kv = Q * math.sqrt(SG/dP) * 60 #Cubic meters per hour

    #Imperial Cv Calculation
    Cv = Kv * u.m3_to_ft3 / 60 #Cubic feet per minute
    return Kv,Cv
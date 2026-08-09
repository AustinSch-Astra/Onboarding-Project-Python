import LOxPropertyFinder as LOx
import darcySolver
import math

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

    darcyFrictionFactor = darcySolver

    F = darcySolver.findDarcyFrictionFactor(surfaceRoughness, diameter, Reynolds)

    K = F * totalPipeLength / diameter

    dP_Straight_Pipes = 0.5 * K * density * math.pow(velocity, 2)
    return dP_Straight_Pipes
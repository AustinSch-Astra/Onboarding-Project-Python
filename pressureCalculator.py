import LOxPropertyFinder as LOx
import math

#Returns the pressure drop across the valve
def getDrop_Valve(massFlowRate, density, Kv):
    volumeFlowRate = (massFlowRate / density) * 3600 #CONVERSION FROM m^3/s TO m^3/hr BECAUSE KV IS m^3/hr!!!
    standardGravity = density/1000 #ratio of LOx density to water density
    dP_Valve = standardGravity * math.pow(volumeFlowRate / Kv,2) #Formula from simplifying and rearranging "ISA_750101_SPBd" p. 15 Eq. 3 found in Fluids References
    return dP_Valve

#Returns the pressure drop across the tank neck
def getDrop_tankNeck(roundingRadius, diameter, density, velocity):
    roundingRatio = roundingRadius / diameter
    K=0.57 - 1.07 * math.pow(roundingRatio,0.5) - 2.13 * roundingRatio + 8.24 * math.pow(roundingRatio,1.5)
    dP_tankNeck = K * 0.5 * density * math.pow(velocity, 2)
    return dP_tankNeck

#Find Pressure Drop through straight pipes
#Step 2: Find Darcy Friction Factor from surface roughness (actually used in straight sections lol)
#darcyFrictionFactor=math.pow(1/2*math.log10(3.7*(innerDiameter/surfaceRoughness)),2)
#dP_Straight_Pipes = (totalPipeLength/innerDiameter)*(0.5*Rho*math.pow(Velocity,2))
#print(f"Pressure drop through Straight Pipe Sections: {dP_Straight_Pipes:.3f}")

#Find total pressure drop and proper tank pressure
#dP_Total = dP_Valve+dP_Neck
#tankPressure = P+dP_Total
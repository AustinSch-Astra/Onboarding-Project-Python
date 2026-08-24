#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% LOxPropertyFinder.py
#%
#% this script uses CoolProp and textbook methods to find all the
#% parameters of LOx flow when called upon.
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

from CoolProp.CoolProp import PropsSI
import math

fluid = 'Oxygen' #duh

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Temperature & Density
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

#Calls findLOxTemp and findLOxDensity in series
def findSatTemperatureDensity(P):
    temp = findLOxTemp(P)
    density = findLOxDensity(temp)
    return (temp, density)

#Find Temperature from Pressure
def findLOxTemp(p):
    satTemp = PropsSI('T','P',p,'Q',0,fluid)
    return satTemp

#Find Density from Temperature
def findLOxDensity(t):
    rho=PropsSI('D','T',t,'Q',0,fluid)
    return rho

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% Velocity & Reynolds number
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

#Calls findLOxVelocity and findReynolds in series
def findVelocityReynolds(massFlowRate, Density, diameter, Temperature):
    velocity = findLOxVelocity(massFlowRate, Density, diameter)
    reynolds = findReynolds(velocity, Density, diameter, Temperature)
    return (velocity, reynolds)

#Find Velocity from Mass Flow Rate, Density, Diameter
def findLOxVelocity(massFlowRate, density, length):
    volumeFlowRate = massFlowRate / density #Volumetric Flow Rate
    pipeArea = math.pi * math.pow(length / 2 , 2)
    velocity = volumeFlowRate / pipeArea
    return velocity

#Find Reynold's Number
def findReynolds(velocity, density, length, temperature):
    viscosity = PropsSI('V','T',temperature,'Q',0,fluid) #compared this viscosity value to value I manually interpolated from a NASA fluids handling catalog and they were very close
    Re = (density * velocity * length) / viscosity
    return Re
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% tankSizer.py
#%
#% this script contains functions for sizing the LOx and Helium tank
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

import math
from CoolProp.CoolProp import PropsSI

#Size LOx Tank
def sizeLOxTank(mass, density, extra_of_total, ullage_of_total, radius):
    used_LOx_Volume = mass / density
    total_Tank_Volume = used_LOx_Volume * (1 / (1 - (extra_of_total + ullage_of_total)))
    extra_LOx_Volume = total_Tank_Volume * extra_of_total
    ullage_LOx_Volume = total_Tank_Volume * ullage_of_total

    tank_cylinder_height = total_Tank_Volume / (math.pi * radius**2) - (4/3) * radius #Derived height of capsule based on volume and radius
    return tank_cylinder_height, total_Tank_Volume, used_LOx_Volume, extra_LOx_Volume, ullage_LOx_Volume

#Size Helium Tank
def sizeHeTank(pressure, volume, temperature, loxMassFlowRate):
    #Find Required Mass of Helium
    density = PropsSI('D','T',temperature,'P',pressure,'Helium')
    heliumMass = density * volume

    #Find Volume Flow Rate of LOx
    loxDensity = PropsSI('D','T',temperature,'Q',0,'Oxygen')
    loxVolumeFlowRate = loxMassFlowRate / loxDensity

    #Find Equivalent mass flow rate of helium to replace LOx
    heliumMassFlowRate = loxVolumeFlowRate * density

    return heliumMass, heliumMassFlowRate, density
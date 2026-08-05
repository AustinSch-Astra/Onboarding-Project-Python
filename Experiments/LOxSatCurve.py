from CoolProp.CoolProp import PropsSI
import matplotlib.pyplot as plt

atm = 14.7 * 6894.76 #1 Atmosphere in Pascals
fluid = 'Oxygen'

i=0 #iteration variable
steps=30 #amount of pressure steps to consider
dP=3 #step size in atm - is added to i for start value

Pressures=list(range(steps))
satTemps=list(range(steps))

while i<steps:
    P=atm*(i+dP)
    Pressures[i]=i+dP

    sT=PropsSI('T','P',P,'Q',0,fluid)
    satTemps[i]=sT

    i=i+1

print(Pressures)
print(satTemps)

plt.plot(Pressures, satTemps)

plt.xlabel('Pressure (atmospheres)')
plt.ylabel('Saturation Temperature (K)')
plt.title('Saturation Curve of Liquid Oxygen')
plt.show()
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#%
#% darcySolver.py
#%
#% this script uses an iterative method to solve for the
#% Darcy Friction Factor
#%
#% It uses the Colebrook - White equation and assigns a variable, h, to
#% the 1/sqrt(f) term
#%
#% Then, it finds how unequal each side of the equation is at each guess
#% and uses the slope of the equation to take a tiny step in the right
#% direction until it converges within a tolerance of the correct
#% value for h, which is 1/sqrt(f)
#%
#% matplotlib is included but not necessary because it's fun to visualize
#% there's a line commented out at the bottom to run as a standalone script
#% and graph the convergence process
#%
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

import math
import units
import matplotlib.pyplot as plt

#Parameters of solver
initial_guess = 0.02
tolerance = 0.001
correctiveness = 0.005 #Multiplier to prevent from overshooting target value on correction step
maxIterations = 500

#Initialize arrays for matplotlib
iterationNumbers = list(range(maxIterations))
hches = [0] * (maxIterations)

#This function returns the darcy friction factor given the surface roughness, pipe diameter, and reynolds number
def findDarcyFrictionFactor(surfaceRoughness, pipeDiameter, reynolds):

    #Setup first iteration
    i = 0

    #h is the 1/sqrt(f) term
    h = 1 / math.sqrt(initial_guess)
    rd_ratio = surfaceRoughness/pipeDiameter

    #Main iteration loop
    while(i<maxIterations):

        #Colebrook-White Equation where h = 1/sqrt(f) (Look at eq.3.4 on page 46 of Pipe Flow pdf)
        x = -2 * math.log10((rd_ratio / 3.7) + (2.51 * h / reynolds))

        #x and h should be equal. How far off are we and in what direction?
        error = x - h

        #If h and x are pretty much equal, we solved the equation!
        if(abs(error) <= tolerance):
            print(f" Darcy solver converged after {i} attempts")
            break

        #How much will the x value change if we change h?
        hSlope = -5.02 / ( ((rd_ratio * reynolds / 3.7) + (2.51 * h)) * math.log(10) ) #Compute the derivative of the curve of 1/sqrt(f)

        #Take a step in the direction that will bring x and h closer together given current slope
        #But multiply by a tiny number so we don't go too far
        correction = correctiveness * (-error / hSlope)
        h = h + correction

        #Update arrays to keep track of iteration process
        iterationNumbers[i] = i
        hches[i] = h

        i = i + 1

    if (i == maxIterations):
        print(f"Darcy solver failed and maxed out at {maxIterations} iterations :/")

    #h is 1/sqrt(f), so use algebra to get f back
    F = math.pow(1/h,2)
    
    return F

#test = findDarcyFrictionFactor(0.00005*units.in_to_m, 0.008, 1370148.704)
#print(f"Darcy Friction Factor is {test:.3f}")

#plt.plot(iterationNumbers, hches)
#plt.show()
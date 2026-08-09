import math
import units

initial_guess = 0.02
tolerance = 0.001
correctiveness = 0.5 #Multiplier to prevent from overshooting target value
maxIterations = 500

def findDarcyFrictionFactor(surfaceRoughness, pipeDiameter, reynolds):

    i = 0

    h = 1 / math.sqrt(initial_guess)
    rd_ratio = surfaceRoughness/pipeDiameter
    print(h)
    print(rd_ratio)

    while(i<maxIterations):

        x = -2 * math.log10(rd_ratio / 3.7 + 2.51 * h / reynolds) #Colebrook-White Equation where h = 1/sqrt(f) (Look at eq.3.4 on page 46 of the pdf)

        error = x - h

        if(abs(error) <= tolerance):
            print(f"Converged! After {i} attempts")
            break

        hSlope = -5.02 / ( (rd_ratio * reynolds / 3.7 + 2.51 * h) * math.log(10) ) #Computer the derivative of the curve of 1/sqrt(f)

        correction = correctiveness * (error / hSlope)

        h = h + correction #Apply correction to next h value to obtain a closer number

        i = i + 1

    if (i == maxIterations-1):
        print(f"Results failed to converge within {maxIterations} iterations :/")
    else:
        print("Converged! :D")

    f = math.pow(1 / h, 2)

    return h

test = findDarcyFrictionFactor(0.00005*units.in_to_m, 0.008, 100000)
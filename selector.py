def findBestTube(pressure,velocity):
    outerDiameter = 0.5 * 0.0254 #Inches * conversion to meters
    wallThickness = 0.083 * 0.0254 #Inches * conversion to meters
    innerDiameter = outerDiameter-2*wallThickness
    bendRadius = 1.5 * 0.0254 #Inches * conversion to meters
    return (outerDiameter,innerDiameter,wallThickness,bendRadius)

def findBestValve(pressure,temperature):
    valveDiameter = 0.5 * 0.0254 #Inches * conversion to meters
    Kv = 6.9 #Metric (Cubic Metres per hour 303K water at 1 bar gradient)
    Cv = 8 #Imperial (Gallons per minute 60dF water at 1 psi gradient)
    return(Kv,Cv)
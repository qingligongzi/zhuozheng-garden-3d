# The axes follow the main hall. East is +X, the pond is +Y, metres.
from math import sin,cos,pi,exp
def lane(x):
    w=min(1,max(0,(x-8.2)/31))
    return 6.54+2.61*(w*w*(3-2*w)) + (sin(2*pi*w)*.68-.25*sin(4*pi*w))*sin(pi*w)**2
def edgeY(x):return lane(x)+1.78+.22*sin(1.25*x)+.35*cos(.61*x)
def roadZ(x):
    if x<8.2:return -.45*min(1,max(0,(x-6.68)/1.35))
    return -.45+.245*max(0,1-abs(x-43.4)/4.4)**1.25
def other(x):return 25.7+2.7*cos(x*.243)+1.43*sin(x*.414)+.45*cos(x*.973)+4.7*exp(-((x-14)/3)**2)
def cape(y):return 46.8-.84*cos(y*.535)+.64*sin(y*1.9)-4.6*exp(-((y-24)/5.4)**2)

"""Easing and the fixed-length two-link construction used by the animators."""
from math import pi, sin, sqrt

def blend(u):
    u=min(1.,max(0.,u))
    return u*u*(3-2*u)
def ramp(f,a,b):return blend((f-a)/(b-a))
def pulse(u):return sin(pi*max(0,min(1,u)))**2
def frames(a,b,n):return tuple(round(a+(b-a)*i/n)for i in range(n+1))
def elbow(a,b,guide,upper,lower):
    delta=b-a
    d=delta.length
    along=delta.normalized()
    joint=(d*d+upper**2-lower**2)/(2*d)
    radius=sqrt(max(0,upper**2-joint**2))
    lateral=(guide-along*guide.dot(along)).normalized()
    return a+along*joint+lateral*radius

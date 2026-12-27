"""The 95% interval of a rate measured at a few places that differ: Wilson's, for the effective sample size of Korn and
Graubard as CDC writes it out (https://wwwn.cdc.gov/nchs/nhanes/tutorials/reliabilityofestimates.aspx). Written from
those formulas, not from inject.blood, with Student's t integrated here and not read from a table."""
import math,sys
from statistics import NormalDist
Z=NormalDist().inv_cdf(.975)
def t975(d):
    c=math.exp(math.lgamma((d+1)/2)-math.lgamma(d/2))/math.sqrt(d*math.pi)
    def upto(x,n=2000):                             # Simpson's rule from 0 to x
        f=lambda u:c*(1+u*u/d)**(-(d+1)/2); h=x/n
        return h/3*(f(0)+f(x)+sum((4 if i%2 else 2)*f(i*h) for i in range(1,n)))
    lo,hi=0,50
    for _ in range(60): mid=(lo+hi)/2; lo,hi=(mid,hi) if upto(mid)<.475 else (lo,mid)
    return lo
def interval(hits,n):
    k,N=len(n),sum(n); p=sum(hits)/N
    variance=k/(k-1)*sum((h-p*m)**2 for h,m in zip(hits,n))/N**2
    deff=variance/(p*(1-p)/N)
    m=min(N,N/deff*(Z/t975(k-1))**2)
    mid,half=(p+Z*Z/2/m)/(1+Z*Z/m),Z*math.sqrt(p*(1-p)/m+Z*Z/4/m/m)/(1+Z*Z/m)
    return mid-half,mid+half
for hits,n in (([9,16,12,13],[20]*4),([5,14,10],[10,20,20])): print(hits,n,"%.4f to %.4f"%interval(hits,n),"t %.3f"%t975(len(n)-1))

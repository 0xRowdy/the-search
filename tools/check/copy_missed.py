"""How often `lookalikes` says that a tone survived though a copy of it, as loud as the tone, is in the data. SIMULATED numbers, no scans.
Written from the rule in docs/adr/0005, not from checks.blood. Six equally long scans in turn, on and off the target, with noise of spread 1 in the S/N of
each. The copy is off during one turn away, which leaves three scans of the target and two of other places. A line is found above S/N 8. A copy counts if
it is found in three scans, one of them elsewhere."""
from statistics import NormalDist
import numpy as np
rng=np.random.default_rng(1)
N,FOUND=2_000_000,8
z=NormalDist().inv_cdf(1-1/300)                                 # one of three scans is this low once in 100 times
# What the copy should have in one scan follows from three scans of the target, which are uncertain by 1 together.
enough=FOUND+z*np.sqrt(1+1/3)
print("the copy should have S/N %.2f or more in each scan (%.3f spreads above 8)"%(enough,z))
for snr in (8,8.5,9,9.5,10,11,12,13):
    tone=snr+rng.normal(size=(N,3)); found=(tone>FOUND).all(1); told=tone.sum(1)/3
    copy=snr+rng.normal(size=(N,5))>FOUND; seen=(copy.sum(1)>=3)&copy[:,3:].any(1)
    wrong=found&~seen
    print("S/N %4.1f in each scan: %5.1f%% of the tones are found; of those survived beside a copy: %5.2f%% before, %.3f%% if a copy as loud must be found; asked at all: %3.0f%%"
          %(snr,100*found.mean(),100*wrong.sum()/found.sum(),100*(wrong&(told>=enough)).sum()/found.sum(),100*(found&(told>=enough)).sum()/found.sum()))

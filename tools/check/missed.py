"""How often a tone is missed in a scan of another place where the S/N it should have there, as told from the target, is 5.9.
Written from the physics, not from checks.blood. The tone has the same power in three scans of the target and in the one
elsewhere, all of 107 spectra, each an average of 64 transforms. It is heard elsewhere if one of 25 paths, of which it
lies on one, is louder than noise alone makes any of them once in 100 times."""
import numpy as np
rng=np.random.default_rng(1)
N,SPECTRA,PATHS=2_000_000,107,25
shape=64*SPECTRA
noise=lambda k,n:(rng.gamma(k,1/k,n)-1)*np.sqrt(k)               # S/N of a sum, with a spread of 1
loud=np.quantile(noise(shape,(N//2,PATHS)).max(1),.99)
told=5.9*np.sqrt(3)                                             # S/N measured in the three scans of the target added up
for name,true in ("the strength as told by the target",told-noise(3*shape,N)),("the strength known exactly",told):
    there=true/np.sqrt(3)+noise(shape,N)
    others=noise(shape,(N,PATHS-1)).max(1)
    print("loud from S/N %.2f; %s: missed in %.2f of 100"%(loud,name,100*np.mean(np.maximum(there,others)<loud)))

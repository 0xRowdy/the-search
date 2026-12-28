"""How often a steady tone of a given strength passes S/N 14 in one scan of 16 spectra. Written from the physics,
not from inject.blood: each spectrum averages M power spectra of (tone + complex noise), simulated wave by wave. Lines
are summed exactly, and by the fast tree of Taylor (1974) that searches use, which rounds their paths and loses a little.
Takes eight minutes."""
import numpy as np
rng=np.random.default_rng(1)
rows,M=16,1111          # mean 1000, spread 30: (1000/30)^2 = 1111 spectra averaged
def tree(u):
    # Joins sums over 1, 2, 4 ... spectra. A drift of D over 2h spectra is D//2 in each half, and the second starts (D+1)//2 further.
    a=[x[None,:] for x in u]
    while len(a)>1:
        a=[np.array([x[D//2]+np.roll(y[D//2],-((D+1)//2)) for D in range(2*len(x))]) for x,y in zip(a[::2],a[1::2])]
    return a[0]
def one(level,steps,phase):
    n=48; c0=16+phase; q=np.arange(n)
    amp2=level/rows*np.sqrt(M)*np.sqrt(rows)   # tone power per row, in units of the noise mean / sqrt(M): sum over rows has S/N = level
    # power per row p (units of mean noise=1): sum over rows p*rows / (sqrt(rows)/sqrt(M)) = level
    p=level/(np.sqrt(M)*np.sqrt(rows))
    x=np.empty((rows,n))
    for t in range(rows):
        f=c0+steps/15*(t+(np.arange(M)+.5)/M)      # where it is during each of the M spectra
        a=np.sqrt(p)*np.sinc(q[None,:]-f[:,None])*np.exp(1j*(rng.uniform(0,2*np.pi,(M,1))+np.pi*(q[None,:]-f[:,None])))
        z=(rng.normal(size=(M,n))+1j*rng.normal(size=(M,n)))/np.sqrt(2)
        x[t]=(np.abs(a+z)**2).mean(0)
    u=(x-1)*np.sqrt(M)/np.sqrt(rows)
    best=-9
    for c in range(13,20):
        for d in range(int(np.floor(steps))-3,int(np.ceil(steps))+4):
            if d==0: continue
            i=c+np.round(d*np.arange(rows)/15).astype(int)
            best=max(best,u[np.arange(rows),i].sum())
    lo,hi=max(1,int(np.floor(steps))-3),min(16,int(np.ceil(steps))+4)
    return best,tree(u)[lo:hi,13:20].max()
for level in (15,20,30):
    for lo,hi in ((.5,3.75),(3.75,15)):         # up to a quarter of a channel per spectrum, and up to one
        v=np.array([one(level,rng.uniform(lo,hi),rng.uniform(0,1)) for _ in range(1500)])
        print(level,"%g to %g steps, share above 14: exact %.3f, fast %.3f"%(lo,hi,*(v>14).mean(0)),flush=True)

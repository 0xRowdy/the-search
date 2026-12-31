"""The expected values in air/within_tests.blood, by numpy and without any code or method of the program.

    python3 -I tools/check/detector_errors/expected.py     half a minute

First the likelihood of seven points, with dense covariances. Then ln B of one gas on the made-up planet: a plain mean over 40,000 random guesses, for air of one
temperature over a cloud, with straight rays through 200 layers."""
import numpy as np

print("likelihood: kind, size, then for the model and for a flat line")
wave=np.array([3.0,3.1,3.2,3.35,3.4,3.5,3.7]); d=np.array([1010.,1030.,990.,1105.,1120.,1090.,1130.]); e=np.array([20.,25.,30.,20.,22.,28.,35.]); m=np.array([1000.,1005.,1010.,1020.,1015.,1010.,1000.])
extra=np.exp(np.linspace(0,np.log(1000),40))
def lnl(shapes,size,r):
    out=[]
    for x in extra:
        for h in shapes:
            S=np.diag(e**2+x**2)+size**2*np.outer(h,h); I=np.linalg.inv(S); one=np.ones(len(r)); a=one@I@one
            out.append(-.5*(len(r)-1)*np.log(2*np.pi)-.5*np.linalg.slogdet(S)[1]-.5*np.log(a)-.5*(r@I@r-(one@I@r)**2/a))
    out=np.array(out); t=out.max(); return t+np.log(np.exp(out-t).mean())
slope=(wave-3.0)/0.7-.5; jumps=[(np.arange(7)>=k).astype(float) for k in (3,4)]
for name,sh in (("slope",[slope]),("jump",jumps)):
    for size in (0,50,200):
        print(name,size,*(f"{lnl(sh,size,r):.6f}" for r in (d-m,d-1000)))

print("ln B without freedom, with a slope and a jump of 50 ppm, with a slope and a jump of 200 ppm")
rng=np.random.default_rng(5); N=40000
Rs,R,M,T0=.411*6.957e8,2.37*6.371e6,8.92*5.972e24,290.
k,G,u=1.380649e-23,6.6743e-11,1.66053907e-27
def height(T,cloud,x):
    """How much more the planet blocks where the gas absorbs (exp(-46) m2 for each molecule) than where nothing does, ppm."""
    m=(1-x)*(2.016+.17*4.0026)/1.17+x*20; b=k*T/(m*u*G*M)
    P=np.exp(np.linspace(np.log(1e-9),np.log(cloud),201)); inv=1/R+b*np.log(P/.01)
    if inv.min()<.2/R: return None
    r=1/inv; mid=np.sqrt(r[1:]*r[:-1]); n=1e5*np.sqrt(P[1:]*P[:-1])/(k*T)*x*np.exp(-46.)
    low=r[1:]; s=np.sqrt(np.maximum(r[:-1][None]**2-low[:,None]**2,0))-np.sqrt(np.maximum(r[1:][None]**2-low[:,None]**2,0))
    tau=2*(s*n[None]*(np.arange(200)[None]<=np.arange(200)[:,None])).sum(1)
    return 1e6*(2*r[1:]*(r[:-1]-r[1:])*(1-np.exp(-tau))).sum()/Rs**2
edge=lambda i:12.0217129*np.exp(-.01*i)
wave=np.array([(edge(111-j)+edge(112-j))/2 for j in range(12)]); e=3.
noise=np.array([-1.982,.540,-3.681,-.069,3.024,-.758,1.940,-.935,-3.617,1.708,.806,-.835])
U=rng.random((N,3)); H=[height(T0*(.5+a),10**(-6+7*b),10**(-10+10*c)) for a,b,c in U]
ok=np.array([h is not None for h in H]); H=np.array([h if h is not None else 0. for h in H])
extra=np.exp(np.linspace(0,np.log(1000),40)); one=np.ones(12)
def lnz(d,band,shapes,size):
    """ln evidence with the gas (guesses H) and without."""
    models=np.outer(np.append(H,0.),band); r=d[None]-models; out=[]
    for x in extra:
        for h in shapes:
            I=np.linalg.inv(np.eye(12)*(e*e+x*x)+size**2*np.outer(h,h)); s,ld=np.linalg.slogdet(I); a=one@I@one
            q=np.einsum('ij,jk,ik->i',r,I,r)-(r@I@one)**2/a
            out.append(-.5*11*np.log(2*np.pi)+.5*ld-.5*np.log(a)-.5*q)
    out=np.array(out); t=out.max(0); L=t+np.log(np.exp(out-t).mean(0))
    g=np.where(ok,L[:-1],-np.inf); m=g.max(); return m+np.log(np.exp(g-m).mean()), L[-1]
slope=[(wave-wave[0])/(wave[-1]-wave[0])-.5]; jumps=[(np.arange(12)>=j).astype(float) for j in range(3,10)]
A=(np.arange(12)>=8).astype(float); B=((np.arange(12)>=4)&(np.arange(12)<8)).astype(float)
for band,ppm,name in ((A,100,"A 100"),(A,400,"A 400"),(B,200,"B 200")):
    d=noise+ppm*band; row=[]
    for sh,size in ((slope,0),(slope,50),(jumps,50),(slope,200),(jumps,200)):
        a,b=lnz(d,band,sh,size); row.append(f"{a-b:.2f}")
    print(name,*row)

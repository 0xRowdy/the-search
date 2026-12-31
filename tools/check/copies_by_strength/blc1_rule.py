"""blc1_rule.py FOLDER: whether blc1 could be each of its two lookalikes, by the rule in FOLDER, with the S/N that note 06 has for each scan."""
import sys, numpy as np
sys.path.insert(0, sys.argv[1]); import rule as R
on=[1,0,1,0,0,1,0,1,0]; on=[bool(x) for x in on]; k=(18/107)**.5
line={"712":[125,20,159,11,7,262,20,92,11],"856":[19,5,59,3,4,24,8,26,4]}; tone=[12,25,19,17]; off=[4,4,4,3,4]
for name,a in line.items():
    a=np.array([a],float); a[a<5]=np.nan if name=="856" else 5
    long=np.array([1 if x else k for x in on]); b=a/long; t_on=np.array(tone,float); lim=(np.array(off)+2.33)/k
    R.FOUND=5/k if name=="856" else 5
    for p in (1,2,3): print(name,"power",p,{s:bool(R.could_be(t_on,lim,on,b,s,p)[0]) for s in (0,.1,.2,.3,.4,.5,.6)})
steady=np.array([[100.]*9]); print("a steady line of S/N 100:",{s:bool(R.could_be(np.array(tone,float),(np.array(off)+2.33)/k,on,steady,s)[0]) for s in (0,.1,.3,.5)})

"""Corrected statistics helpers based on the six rules in the assessment.

NOTE: The assignment requires first committing the supplied buggy starter file unchanged,
then fixing each bug in a separate test+fix commit. This corrected copy is a learning aid,
not a substitute for that required Git history.
"""
import math
from statistics import NormalDist

def pct_change(old,new):
    return round((new-old)/old*100,1)

def sample_std(values):
    if len(values)<2: raise ValueError("sample standard deviation needs at least two values")
    mean=sum(values)/len(values)
    return round(math.sqrt(sum((v-mean)**2 for v in values)/(len(values)-1)),3)

def proportion_ci(successes,n,z=1.96):
    if n<=0: raise ValueError("n must be positive")
    p=successes/n
    se=math.sqrt(p*(1-p)/n)
    return round(p-z*se,4),round(p+z*se,4)

def two_sided_p(z):
    return round(2*(1-NormalDist().cdf(abs(z))),4)

def bonferroni(p_values):
    k=len(p_values)
    if k==0:return []
    return [round(min(1.0,p*k),4) for p in p_values]

def mape(actual,forecast):
    pairs=[(a,f) for a,f in zip(actual,forecast) if a!=0]
    if not pairs: return 0.0
    return round(sum(abs(a-f)/abs(a) for a,f in pairs)/len(pairs)*100,1)

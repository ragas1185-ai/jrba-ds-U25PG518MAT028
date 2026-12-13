"""Task 2: checkout A/B test analysis."""
import sys, math
from pathlib import Path
from statistics import NormalDist
import pandas as pd
from scipy import stats

def load_experiment(path="data/experiment.csv"):
    return pd.read_csv(path)

def sample_size_per_group(p_base, mde, alpha=0.05, power=0.80):
    p1, p2 = p_base, p_base + mde
    p_bar = (p1 + p2) / 2
    z_a = NormalDist().inv_cdf(1 - alpha / 2)
    z_b = NormalDist().inv_cdf(power)
    n = ((z_a * math.sqrt(2*p_bar*(1-p_bar)) +
          z_b * math.sqrt(p1*(1-p1) + p2*(1-p2))) / mde) ** 2
    return math.ceil(n)

def srm_check(n_a, n_b):
    return round(float(stats.chisquare([n_a, n_b]).pvalue), 4)

def proportion_test(conv_a, n_a, conv_b, n_b):
    ra, rb = conv_a/n_a, conv_b/n_b
    diff = rb-ra
    pooled = (conv_a+conv_b)/(n_a+n_b)
    se_pool = math.sqrt(pooled*(1-pooled)*(1/n_a+1/n_b))
    z = diff/se_pool
    p = 2*(1-NormalDist().cdf(abs(z)))
    se_unpooled = math.sqrt(ra*(1-ra)/n_a + rb*(1-rb)/n_b)
    return {"rate_a": round(ra,4), "rate_b": round(rb,4), "diff": round(diff,4),
            "z": round(z,3), "p_value": round(p,4),
            "ci_low": round(diff-1.96*se_unpooled,4),
            "ci_high": round(diff+1.96*se_unpooled,4)}

def test_groups(df):
    a, b = df[df.group=="A"], df[df.group=="B"]
    return proportion_test(int(a.converted.sum()), len(a), int(b.converted.sum()), len(b))

def revenue_test(df):
    a = df.loc[df.group=="A", "revenue"]
    b = df.loc[df.group=="B", "revenue"]
    result = stats.ttest_ind(b, a, equal_var=False)
    return {"mean_a": round(float(a.mean()),2), "mean_b": round(float(b.mean()),2),
            "t": round(float(result.statistic),3), "p_value": round(float(result.pvalue),4)}

def segment_report(df, by="device"):
    rows=[]
    for segment, part in df.groupby(by):
        a, b = part[part.group=="A"], part[part.group=="B"]
        result = proportion_test(int(a.converted.sum()),len(a),int(b.converted.sum()),len(b))
        rows.append({"segment":segment,"users_a":len(a),"users_b":len(b),
                     "rate_a_pct":round(result["rate_a"]*100,2),
                     "rate_b_pct":round(result["rate_b"]*100,2),
                     "diff_pts":round(result["diff"]*100,2),"p_value":result["p_value"]})
    out=pd.DataFrame(rows).set_index("segment").sort_index()
    if len(out): out["p_bonferroni"]=(out.p_value*len(out)).clip(upper=1).round(4)
    return out

def main(argv=None):
    path = (sys.argv[1:] if argv is None else argv)
    path = path[0] if path else "data/experiment.csv"
    if not Path(path).exists():
        raise FileNotFoundError(f"Missing {path}. Add the official starter-pack CSV.")
    df=load_experiment(path)
    a,b=df[df.group=="A"],df[df.group=="B"]
    print("Sample size per group:", sample_size_per_group(.04,.008))
    print("SRM p-value:", srm_check(len(a),len(b)))
    print("Conversion:", test_groups(df))
    print("Revenue:", revenue_test(df))
    print(segment_report(df))
    return 0

if __name__=="__main__": sys.exit(main())

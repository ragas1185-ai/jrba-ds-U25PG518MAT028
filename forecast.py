"""Task 3: weekly orders regression forecast."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt

FORMULA = "orders ~ week_no + festival + ad_spend_k + discount_pct"
NO_FESTIVAL = "orders ~ week_no + ad_spend_k + discount_pct"

def load_weekly(path="data/weekly_orders.csv"):
    df=pd.read_csv(path,parse_dates=["week_start"])
    df["week_no"]=range(1,len(df)+1)
    return df

def time_split(df,test_weeks=16):
    return df.iloc[:-test_weeks].copy(), df.iloc[-test_weeks:].copy()

def fit_model(train,formula=FORMULA):
    return smf.ols(formula,data=train).fit()

def coef_table(results):
    ci=results.conf_int()
    return pd.DataFrame({"coef":results.params,"ci_low":ci[0],"ci_high":ci[1],
                         "p_value":results.pvalues}).round(3)

def baseline_forecast(train,test):
    return pd.Series(train["orders"].tail(8).mean(),index=test.index)

def mae(actual,predicted):
    return round(float(np.mean(np.abs(np.asarray(actual)-np.asarray(predicted)))),1)

def mape(actual,predicted):
    a=np.asarray(actual,dtype=float); p=np.asarray(predicted,dtype=float)
    mask=a!=0
    return round(float(np.mean(np.abs((a[mask]-p[mask])/a[mask]))*100),1)

def what_if(results,week_no,festival,ad_spend_k,discount_pct):
    row=pd.DataFrame([{"week_no":week_no,"festival":festival,
                       "ad_spend_k":ad_spend_k,"discount_pct":discount_pct}])
    sf=results.get_prediction(row).summary_frame(alpha=.05).iloc[0]
    return tuple(round(float(sf[c])) for c in ["mean","obs_ci_lower","obs_ci_upper"])

def main(argv=None):
    path=(sys.argv[1:] if argv is None else argv)
    path=path[0] if path else "data/weekly_orders.csv"
    if not Path(path).exists():
        raise FileNotFoundError(f"Missing {path}. Add the official starter-pack CSV.")
    df=load_weekly(path); train,test=time_split(df)
    model=fit_model(train); pred=model.predict(test); base=baseline_forecast(train,test)
    no_festival=fit_model(train,NO_FESTIVAL)
    print("Train/test weeks:",len(train),len(test))
    print("R-squared:",round(model.rsquared,3))
    print(coef_table(model))
    print("Test MAE model/baseline:",mae(test.orders,pred),mae(test.orders,base))
    print("Test MAPE model/baseline:",mape(test.orders,pred),mape(test.orders,base))
    print("NO_FESTIVAL ad_spend_k coefficient:",round(no_festival.params["ad_spend_k"],3))
    full=fit_model(df)
    print("Pongal 2026 forecast:",what_if(full,107,1,25,15))
    out=Path("out");out.mkdir(exist_ok=True)
    ax=df.plot(x="week_no",y="orders",label="Actual")
    pred.plot(ax=ax,label="Model forecast");base.plot(ax=ax,label="Baseline")
    plt.legend();plt.tight_layout();plt.savefig(out/"forecast.png");plt.close()
    return 0

if __name__=="__main__": sys.exit(main())

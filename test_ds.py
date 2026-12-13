import math
import pandas as pd
import pytest
import analysis, abtest, forecast, stats_utils

def test_pct_change():
    assert stats_utils.pct_change(200,250)==25.0
    assert stats_utils.pct_change(250,200)==-20.0

def test_sample_std():
    assert stats_utils.sample_std([2,4,4,4,5,5,7,9])==2.138

def test_proportion_ci():
    assert stats_utils.proportion_ci(48,1200)==(0.0289,0.0511)

def test_two_sided_p():
    assert stats_utils.two_sided_p(1.96)==0.05
    assert stats_utils.two_sided_p(-2.896)==0.0038
    assert stats_utils.two_sided_p(0)==1.0

def test_bonferroni():
    assert stats_utils.bonferroni([.0001,.1343,.0384])==[.0003,.4029,.1152]
    assert stats_utils.bonferroni([.02,.5])==[.04,1.0]

def test_mape_skips_zero():
    assert stats_utils.mape([100,0,200],[90,5,230])==12.5

def test_sample_std_requires_two_values():
    with pytest.raises(ValueError):
        stats_utils.sample_std([4])

def test_sample_size():
    assert abtest.sample_size_per_group(.04,.008)==10317

def test_srm():
    assert abtest.srm_check(5000,5300)==.0031

def test_proportion_test():
    r=abtest.proportion_test(200,5000,250,5000)
    assert r["z"]==2.412 and r["p_value"]==.0159

def test_forecast_split():
    d=pd.DataFrame({"orders":range(104)})
    train,test=forecast.time_split(d)
    assert (len(train),len(test))==(88,16)

def test_mae():
    assert forecast.mae([10,20],[12,17])==2.5

def test_mape():
    assert forecast.mape([100,200],[110,180])==10.0

def test_clean_orders_input_unchanged():
    raw=pd.DataFrame([{"order_id":"NH00001","order_date":"2025-01-01","customer_id":"C0001",
      "state":"Tamil Nadu","zone":"Tamil Nadu","category":"saree","quantity":"2",
      "unit_price":"Rs 1,250","payment":"cod","courier":"Vel Couriers",
      "delivered_late":"Yes","returned":"No"}])
    before=raw.copy(deep=True)
    cleaned=analysis.clean_orders(raw)
    pd.testing.assert_frame_equal(raw,before)
    assert cleaned.loc[0,"revenue"]==2500

def test_kpis():
    d=pd.DataFrame({"customer_id":["C1","C1"],"revenue":[100,200],
                    "delivered_late":[0,1],"returned":[0,0]})
    k=analysis.kpis(d)
    assert k["orders"]==2 and k["customers"]==1 and k["revenue"]==300

def test_time_split_order():
    d=pd.DataFrame({"week_no":range(1,5)})
    train,test=forecast.time_split(d,1)
    assert list(train.week_no)==[1,2,3]
    assert list(test.week_no)==[4]

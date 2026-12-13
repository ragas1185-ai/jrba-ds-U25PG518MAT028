"""Task 1: order cleaning, KPIs, SQL and charts."""
import sys
from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

ORIGINAL_COLUMNS = ["order_id", "order_date", "customer_id", "state", "zone",
                    "category", "quantity", "unit_price", "payment", "courier",
                    "delivered_late", "returned"]

def load_raw(path="data/orders.csv"):
    return pd.read_csv(path, dtype=str, keep_default_na=False)

def clean_orders(raw):
    df = raw.copy(deep=True)
    df = df.apply(lambda col: col.str.strip() if col.dtype == "object" else col)
    df["category"] = df["category"].str.title()
    df["payment"] = df["payment"].str.upper()
    df["unit_price"] = (df["unit_price"].str.replace("Rs", "", regex=False)
                        .str.replace(",", "", regex=False).str.strip())
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    # Explicit formats avoid interpreting DD-MM-YYYY as MM-DD-YYYY.
    raw_dates = df["order_date"]
    parsed = pd.to_datetime(raw_dates, format="%Y-%m-%d", errors="coerce")
    mask = parsed.isna()
    parsed.loc[mask] = pd.to_datetime(raw_dates[mask], format="%d-%m-%Y", errors="coerce")
    df["order_date"] = parsed
    for col in ["delivered_late", "returned"]:
        df[col] = df[col].str.lower().map({"yes": 1, "no": 0})
    df = df.drop_duplicates(subset="order_id", keep="first")
    qty = pd.to_numeric(df["quantity"], errors="coerce")
    df = df.loc[qty.ge(1) & qty.notna()].copy()
    df["quantity"] = qty.loc[df.index].astype(int)
    df["unit_price"] = df["unit_price"].astype("Int64")
    df["revenue"] = (df["quantity"] * df["unit_price"]).astype("Int64")
    df = df[ORIGINAL_COLUMNS + ["revenue"]].reset_index(drop=True)
    return df

def kpis(df):
    orders = len(df)
    customers = df["customer_id"].nunique()
    revenue = int(df["revenue"].sum())
    counts = df.groupby("customer_id").size()
    repeat_pct = (counts.ge(2).sum() / customers * 100) if customers else 0
    return {"orders": orders, "customers": customers, "revenue": revenue,
            "aov": round(revenue / orders, 2) if orders else 0.0,
            "repeat_customer_pct": round(repeat_pct, 1),
            "late_pct": round(df["delivered_late"].mean() * 100, 1) if orders else 0.0,
            "return_pct": round(df["returned"].mean() * 100, 1) if orders else 0.0}

def late_rate_table(df):
    table = (df.pivot_table(index="courier", columns="zone", values="delivered_late",
                            aggfunc="mean") * 100)
    for zone in ["Tamil Nadu", "Other South", "Rest of India"]:
        if zone not in table.columns:
            table[zone] = float("nan")
    table["All"] = df.groupby("courier")["delivered_late"].mean() * 100
    return table[["Tamil Nadu", "Other South", "Rest of India", "All"]].round(1).sort_index()

def run_queries(df, sql_path="queries.sql"):
    con = sqlite3.connect(":memory:")
    try:
        sql_df = df.copy()
        sql_df["order_date"] = pd.to_datetime(sql_df["order_date"]).dt.strftime("%Y-%m-%d")
        sql_df.to_sql("orders", con, index=False, if_exists="replace")
        text = Path(sql_path).read_text(encoding="utf-8")
        chunks = []
        current = []
        name = None
        for line in text.splitlines():
            if line.strip().startswith("-- name:"):
                if current and name:
                    chunks.append((name, "\n".join(current)))
                name = line.split(":", 1)[1].strip()
                current = []
            else:
                current.append(line)
        if current and name:
            chunks.append((name, "\n".join(current)))
        return {n: pd.read_sql_query(q, con) for n, q in chunks}
    finally:
        con.close()

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = argv[0] if argv else "data/orders.csv"
    if not Path(path).exists():
        raise FileNotFoundError(f"Missing {path}. Add the official starter-pack CSV; do not use invented data.")
    raw = load_raw(path)
    df = clean_orders(raw)
    out = Path("out"); out.mkdir(exist_ok=True)
    stats = kpis(df)
    print(f"Raw rows: {len(raw)}")
    print(f"Clean rows: {len(df)}")
    print(f"Revenue: Rs {stats['revenue']}")
    print(f"Average order value: Rs {stats['aov']:.2f}")
    print(f"Repeat customers: {stats['repeat_customer_pct']:.1f}%")
    print(f"Late deliveries: {stats['late_pct']:.1f}%")
    df.to_csv(out / "orders_clean.csv", index=False, date_format="%Y-%m-%d")
    monthly = df.assign(month=df["order_date"].dt.to_period("M").astype(str)).groupby("month")["revenue"].sum()
    monthly.plot(kind="bar", title="Monthly revenue"); plt.tight_layout()
    plt.savefig(out / "monthly_revenue.png"); plt.close()
    late_rate_table(df).plot(kind="bar", title="Late delivery rate by courier and zone")
    plt.ylabel("Late deliveries (%)"); plt.tight_layout()
    plt.savefig(out / "late_by_courier.png"); plt.close()
    run_queries(df)
    return 0

if __name__ == "__main__":
    sys.exit(main())

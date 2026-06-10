import pandas as pd

WOLVERINE_ACCOUNTS = ["695CWEXAL", "74AB1209", "60901300D4", "60907300D8", "WEXS-ClearStreet"]

def get_issue(row):
    if pd.isna(row["Price_fog"]):
        return "Missing from Fog"
    elif row["Price_wolv"] != row["Price_fog"]:
        return "Price Mismatch"
    elif row["Clearing Instructions"] != row["Relevant Sub Account"]:
        return "Account Mismatch"
    else:
        return "Match"

def run_reconciliation(wolv_path, fog_path):
    df_wolv = pd.read_csv(wolv_path)
    df_wolv.rename(columns={"Product": "Symbol"}, inplace=True)
    df_wolv.columns = df_wolv.columns.str.strip()
    df_wolv["Buy/Sell"] = df_wolv["Buy/Sell"].replace({
        "SELL SHORT": "SSH",
        "SELL LONG": "L"
    })
    df_wolv["Quantity"] = pd.to_numeric(
        df_wolv["Quantity"].str.replace(",", ""),
        errors="coerce"
    )
    df_wolv["Quantity"] = df_wolv["Quantity"].fillna(0).astype(int)
    df_wolv = df_wolv.dropna(subset=["Symbol"])
    df_wolv["Clearing Instructions"] = df_wolv["Clearing Instructions"].replace({
        "WEXA 695CWEXAL 695": "695CWEXAL",
        "WEXX 74AB 005": "74AB1209",
        "ML 551 60901300D4": "60901300D4",
        "ML 551 60907300D8": "60907300D8",
        "WEXS 111632 9132": "WEXS-ClearStreet"
    })

    df_fog = pd.read_csv(fog_path)
    df_fog.columns = df_fog.columns.str.strip()
    df_fog.rename(columns={"Qty": "Quantity"}, inplace=True)

    df_fog_wolv_trades = df_fog[
        df_fog["Buy Sub Account"].isin(WOLVERINE_ACCOUNTS) |
        df_fog["Sell Sub Account"].isin(WOLVERINE_ACCOUNTS)
    ].copy()

    df_fog_wolv_trades["Relevant Sub Account"] = df_fog_wolv_trades.apply(
        lambda row: row["Buy Sub Account"] if row["Buy Sub Account"] in WOLVERINE_ACCOUNTS
        else row["Sell Sub Account"], axis=1
    )

    df_merged = pd.merge(
        df_wolv[["Buy/Sell", "Symbol", "Quantity", "Price", "Clearing Instructions"]],
        df_fog_wolv_trades[["Symbol", "Quantity", "Price", "Relevant Sub Account"]],
        on=["Symbol", "Quantity"],
        how="left",
        suffixes=("_wolv", "_fog")
    )

    df_merged["Issue"] = df_merged.apply(get_issue, axis=1)

    return df_merged
import pandas as pd

df_wolv = pd.read_csv(r"C:\Users\ChristianLopez\Downloads\Wolverine 4.6.2026.csv")
df_wolv.rename(columns={"Product": "Symbol"}, inplace=True)

df_wolv.columns = df_wolv.columns.str.strip()

df_wolv["Buy/Sell"] = df_wolv["Buy/Sell"].replace({
    "SELL SHORT": "SSH",
    "SELL LONG" : "L"
})
df_wolv["Quantity"] = pd.to_numeric(
    df_wolv["Quantity"].str.replace(",", ""),
    errors="coerce"
)

df_wolv["Clearing Instructions"] = df_wolv["Clearing Instructions"].replace({
    "WEXA 695CWEXAL 695" : "695CWEXAL",
    "WEXX 74AB 005" : "74AB1209",
    "ML 551 60901300D4" : "60901300D4",
    "ML 551 60907300D8" : "60907300D8",
    "WEXS 111632 9132" : "WEXS-ClearStreet"

})
df_wolv["Quantity"] = df_wolv["Quantity"].fillna(0)

df_wolv["Quantity"] = df_wolv["Quantity"].astype(int)


wolverine_accounts = ["695CWEXAL","74AB1209","60901300D4","60907300D8","WEXS-ClearStreet"]
df_fog = pd.read_csv(r"C:\Users\ChristianLopez\Downloads\Allocations_2026_04_06_2026.csv")
df_fog.columns = df_fog.columns.str.strip()
df_fog.rename(columns={"Qty" : "Quantity"}, inplace=True)

df_fog_wolv_trades = df_fog[
    df_fog["Buy Sub Account"].isin(wolverine_accounts) |
    df_fog["Sell Sub Account"].isin(wolverine_accounts)
].copy()

df_fog_wolv_trades["Relevant Sub Account"] = df_fog_wolv_trades.apply(
    lambda row: row["Buy Sub Account"] if row["Buy Sub Account"] in wolverine_accounts
    else row["Sell Sub Account"], axis=1
)

print(df_fog_wolv_trades[["Symbol", "Quantity", "Price", "Relevant Sub Account", "Trade Short Ind"]].to_string())



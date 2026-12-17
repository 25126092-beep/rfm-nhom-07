import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DATA_PATH = "online_retail_II.csv"      # file dữ liệu gốc

pd.set_option("display.max_columns", 30)
pd.set_option("display.width", 160)


def load_raw(path):
    """Đọc file gốc, đổi tên cột về dạng thống nhất, ép kiểu."""
    if path.lower().endswith((".xlsx", ".xls")):
        df = pd.concat(pd.read_excel(path, sheet_name=None).values(), ignore_index=True)
    else:
        df = pd.read_csv(path)
    df = df.rename(columns={"Invoice": "InvoiceNo", "Price": "UnitPrice", "Customer ID": "CustomerID"})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)
    return df


def drop_reversed_purchases(df):
    """Bỏ các dòng MUA đã bị một dòng hủy (mã C) hủy hoàn toàn."""
    is_c = df["InvoiceNo"].str.upper().str.startswith("C")
    key = ["CustomerID", "StockCode", "q"]

    canc = df[is_c & (df["Quantity"] < 0)]
    n_cancel = canc.assign(q=-canc["Quantity"]).groupby(key).size().rename("n_cancel")

    buy = df[~is_c & (df["Quantity"] > 0)].copy()
    buy["q"] = buy["Quantity"]
    buy["rank"] = buy.sort_values("InvoiceDate", ascending=False).groupby(key).cumcount() + 1

    buy = buy.join(n_cancel, on=key)
    drop_idx = buy.index[buy["n_cancel"].notna() & (buy["rank"] <= buy["n_cancel"])]
    return df.drop(index=drop_idx)


def clean(df):
    """Làm sạch dữ liệu 6 bước. Trả về (bảng sạch, bảng log số dòng sau từng bước)."""
    log = [("Dữ liệu gốc", len(df))]

    def step(name, d):
        log.append((name, len(d)))
        return d

    df = step("Bước 1: Thiếu CustomerID", df.dropna(subset=["CustomerID"]))
    df = step("Bước 2: Dòng trùng hoàn toàn", df.drop_duplicates())
    df = step("Bước 3: Dòng mua đã bị hủy hoàn toàn", drop_reversed_purchases(df))
    df = step("Bước 4a: Hóa đơn hủy, điều chỉnh (mã C, A)",
              df[~df["InvoiceNo"].str.upper().str.startswith(("C", "A"))])
    df = step("Bước 4b: Quantity <= 0", df[df["Quantity"] > 0])
    df = step("Bước 5: UnitPrice <= 0", df[df["UnitPrice"] > 0])
    df = step("Bước 6: StockCode không bắt đầu bằng 5 chữ số", df[df["StockCode"].str.match(r"^\d{5}")])

    df = df.copy()
    df["CustomerID"] = df["CustomerID"].astype(int).astype(str)
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]
    df["Description"] = df["Description"].fillna("").str.strip()

    log_df = pd.DataFrame(log, columns=["Bước", "Số dòng còn lại"])
    log_df["Số dòng bị loại"] = (-log_df["Số dòng còn lại"].diff()).fillna(0).astype(int)
    return df.reset_index(drop=True), log_df


def kiem_tra(ten, so_dong_vi_pham):
    if so_dong_vi_pham == 0:
        print("ĐẠT  |", ten)
    else:
        print("LỖI  |", ten, "- còn", so_dong_vi_pham, "dòng")


# ==================================================================
# HÀM DUY NHẤT ĐỂ main.py GỌI SANG
# ==================================================================
def clean_online_retail(filepath=DATA_PATH):
    """Đọc dữ liệu gốc và chạy 6 bước làm sạch, trả về bảng df_clean."""
    raw = load_raw(filepath)
    df_clean, _ = clean(raw)
    return df_clean


# ==================================================================
# PHẦN CHẠY THỬ RIÊNG (Không chạy khi main.py import)
# ==================================================================
if __name__ == "__main__":
    raw = load_raw(DATA_PATH)
    print("Số dòng, số cột:", raw.shape)
    print(raw.head())
    raw.info()

    overview = pd.Series({
        "Số dòng giao dịch": len(raw),
        "Số hóa đơn (InvoiceNo)": raw["InvoiceNo"].nunique(),
        "Số khách hàng (CustomerID)": raw["CustomerID"].nunique(),
        "Số mã sản phẩm (StockCode)": raw["StockCode"].nunique(),
        "Số quốc gia": raw["Country"].nunique(),
        "Giao dịch đầu tiên": raw["InvoiceDate"].min(),
        "Giao dịch cuối cùng": raw["InvoiceDate"].max(),
    })
    print(overview.to_string())
    print()
    print((raw["Country"].value_counts(normalize=True).head(4) * 100).round(2).to_string())

    df, log = clean(raw)
    log["% so với gốc"] = (log["Số dòng còn lại"] / len(raw) * 100).round(2)
    print(log.to_string(index=False))

    fig, ax = plt.subplots(figsize=(8, 3.8))
    nhan = log["Bước"][::-1]
    gia_tri = log["Số dòng còn lại"][::-1]
    cot = ax.barh(nhan, gia_tri, color="#4C3FA0", height=0.6)
    for c, v in zip(cot, gia_tri):
        ax.text(v + 8000, c.get_y() + c.get_height() / 2, f"{v:,.0f}".replace(",", "."), va="center", fontsize=9)
    ax.set_xlim(0, gia_tri.max() * 1.15)
    ax.set_xticks([])
    ax.set_title("Phễu làm sạch dữ liệu Online Retail II", loc="left")
    plt.tight_layout()
    plt.show()

    kiem_tra("Không còn dòng thiếu CustomerID", df["CustomerID"].isna().sum())
    kiem_tra("Không còn dòng trùng hoàn toàn", df.duplicated().sum())
    kiem_tra("Không còn hóa đơn hủy (C) hoặc điều chỉnh (A)", df["InvoiceNo"].str.upper().str.startswith(("C", "A")).sum())
    kiem_tra("Không còn Quantity <= 0", (df["Quantity"] <= 0).sum())
    kiem_tra("Không còn UnitPrice <= 0", (df["UnitPrice"] <= 0).sum())
    kiem_tra("Không còn mã không phải sản phẩm", (~df["StockCode"].str.match(r"^\d{5}")).sum())

    print()
    print("Số dòng sạch  :", len(df))
    print("Số khách      :", df["CustomerID"].nunique())
    print("Số hóa đơn    :", df["InvoiceNo"].nunique())
    print("Số mã sản phẩm:", df["StockCode"].nunique())
    print("Số quốc gia   :", df["Country"].nunique())
    print("Doanh thu     :", round(df["TotalPrice"].sum(), 2), "bảng Anh")

import pandas as pd
import numpy as np

# ==============================================================================
# MODULE: rfm_segmentation.py (Phụ trách: Trần Khả Di - MSSV: 25126028)
# Chức năng:
#   1. Tách dữ liệu Năm 1 (12/2009 - 11/2010), tính chỉ số R, F, M theo CustomerID
#   2. Chấm điểm phân vị 1-5 cho R, F, M
#   3. Tự động gán nhãn 5 phân khúc trọng tâm:
#      Champions, Loyal Customers, Potential Loyalists, At Risk, Lost Customers
#   4. Các hàm phân tích tính năng cho 3 nhóm Giá trị cao:
#      (sort_values, groupby, diff, value_counts, query)
# ==============================================================================

Y1_START = "2009-12-01"
Y1_END = "2010-11-30"


def _assign_segment(row):
    """Quy tắc gán nhãn 5 phân khúc từ điểm R_Score và F_Score (thang 1-5)."""
    r, f = row["R_Score"], row["F_Score"]
    if r >= 4 and f >= 4:
        return "Champions"
    elif f >= 4 and r == 3:
        return "Loyal Customers"
    elif r >= 4 and f in (2, 3):
        return "Potential Loyalists"
    elif r <= 2 and f >= 3:
        return "At Risk"
    elif r <= 2 and f <= 2:
        return "Lost Customers"
    else:
        return "Others"


# ==============================================================================
# HÀM CHÍNH ĐỂ main.py GỌI SANG
# ==============================================================================
def build_rfm_segments(df_clean, y1_start=Y1_START, y1_end=Y1_END):
    """
    Nhận bảng dữ liệu sạch df_clean từ data_cleaning.py.
    Trả về bảng rfm_df gồm: CustomerID, Recency, Frequency, Monetary,
    R_Score, F_Score, M_Score, RFM_Score, Segment.
    """
    df = df_clean.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    # Lọc tập dữ liệu Năm 1
    y1 = df[(df["InvoiceDate"] >= y1_start) & (df["InvoiceDate"] <= y1_end)].copy()
    snapshot_date = y1["InvoiceDate"].max() + pd.Timedelta(days=1)

    # Tính 3 chỉ số R, F, M cho từng khách hàng
    rfm = (
        y1.groupby("CustomerID")
        .agg(
            Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
            Frequency=("InvoiceNo", "nunique"),
            Monetary=("TotalPrice", "sum"),
        )
        .reset_index()
    )

    # Chấm điểm phân vị 1-5 (R: càng gần đây điểm càng cao)
    rfm["R_Score"] = pd.qcut(rfm["Recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M_Score"] = pd.qcut(rfm["Monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

    rfm["RFM_Score"] = (
        rfm["R_Score"].astype(str)
        + rfm["F_Score"].astype(str)
        + rfm["M_Score"].astype(str)
    )
    rfm["Segment"] = rfm.apply(_assign_segment, axis=1)
    return rfm


# ==============================================================================
# CÁC HÀM TÍNH NĂNG CHO 3 NHÓM GIÁ TRỊ CAO (Mục 3.3.1 - 3.3.2)
# ==============================================================================
def analyze_champions(df_clean, rfm_df, top_n=10):
    """Nhóm Champions: xếp hạng VIP theo Monetary & sản phẩm họ mua nhiều nhất."""
    champ_ids = rfm_df.query("Segment == 'Champions'")["CustomerID"]
    vip_rank = (
        rfm_df[rfm_df["CustomerID"].isin(champ_ids)]
        .sort_values("Monetary", ascending=False)
        .head(top_n)
    )
    top_products = (
        df_clean[df_clean["CustomerID"].isin(champ_ids)]
        .groupby("Description")["Quantity"]
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
        .reset_index()
    )
    return vip_rank, top_products


def analyze_loyal_customers(df_clean, rfm_df):
    """Nhóm Loyal Customers: tính chu kỳ mua TB (diff) & so Monetary với trung vị Champions."""
    loyal_ids = rfm_df.query("Segment == 'Loyal Customers'")["CustomerID"]
    loyal_tx = df_clean[df_clean["CustomerID"].isin(loyal_ids)].copy()
    loyal_tx["InvoiceDate"] = pd.to_datetime(loyal_tx["InvoiceDate"])

    # Lấy ngày mua duy nhất theo từng hóa đơn để tính khoảng cách giữa 2 lần mua
    inv_dates = (
        loyal_tx[["CustomerID", "InvoiceNo", "InvoiceDate"]]
        .drop_duplicates(subset=["CustomerID", "InvoiceNo"])
        .sort_values(["CustomerID", "InvoiceDate"])
    )
    inv_dates["Gap_Days"] = inv_dates.groupby("CustomerID")["InvoiceDate"].diff().dt.days
    avg_cycle = inv_dates.groupby("CustomerID")["Gap_Days"].mean().round(1).reset_index()

    champ_median_m = rfm_df.query("Segment == 'Champions'")["Monetary"].median()
    loyal_compare = rfm_df[rfm_df["CustomerID"].isin(loyal_ids)].merge(
        avg_cycle, on="CustomerID", how="left"
    )
    loyal_compare["Gap_To_Champ_Median"] = (champ_median_m - loyal_compare["Monetary"]).round(2)
    return loyal_compare.sort_values("Monetary", ascending=False)


def analyze_potential_loyalists(df_clean, rfm_df, top_n=10):
    """Nhóm Potential Loyalists: lọc nhóm đầu & top sản phẩm bán chạy (value_counts)."""
    pot_ids = rfm_df.query("Segment == 'Potential Loyalists'")["CustomerID"]
    top_items = (
        df_clean[df_clean["CustomerID"].isin(pot_ids)]["Description"]
        .value_counts()
        .head(top_n)
        .reset_index()
    )
    top_items.columns = ["Description", "So_Lan_Mua"]
    return top_items


# ==============================================================================
# PHẦN CHẠY THỬ RIÊNG (Chỉ chạy khi Di tự mở chạy file rfm_segmentation.py)
# ==============================================================================
if __name__ == "__main__":
    print("=== CHẠY THỬ rfm_segmentation.py ===")
    # Tạo dữ liệu giao dịch mẫu để kiểm tra logic khi chưa ghép với file của Dương
    np.random.seed(42)
    dates = pd.date_range("2009-12-01", "2010-11-30", freq="D")
    n_rows = 2000
    sample_df = pd.DataFrame({
        "CustomerID": np.random.choice([str(i) for i in range(10001, 10201)], size=n_rows),
        "InvoiceNo": [f"INV{i}" for i in range(n_rows)],
        "InvoiceDate": np.random.choice(dates, size=n_rows),
        "Description": np.random.choice(["WHITE HANGING HEART", "REGENCY CAKESTAND", "JUMBO BAG RED", "PARTY BUNTING"], size=n_rows),
        "Quantity": np.random.randint(1, 15, size=n_rows),
        "TotalPrice": np.round(np.random.uniform(20, 500, size=n_rows), 2),
    })

    rfm_result = build_rfm_segments(sample_df)
    print("\nPhân bố 5 phân khúc (dữ liệu mẫu):")
    print(rfm_result["Segment"].value_counts())

    vip, top_p = analyze_champions(sample_df, rfm_result, top_n=5)
    print("\nTop 5 sản phẩm nhóm Champions mua nhiều nhất:")
    print(top_p.to_string(index=False))

    loyal_info = analyze_loyal_customers(sample_df, rfm_result)
    print("\n3 dòng đầu phân tích chu kỳ nhóm Loyal Customers:")
    print(loyal_info[["CustomerID", "Monetary", "Gap_Days", "Gap_To_Champ_Median"]].head(3).to_string(index=False))

    pot_items = analyze_potential_loyalists(sample_df, rfm_result, top_n=3)
    print("\nTop 3 sản phẩm nhóm Potential Loyalists:")
    print(pot_items.to_string(index=False))

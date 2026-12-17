import pandas as pd
import numpy as np

# ==============================================================================
# MODULE: validation_and_risk.py (Phụ trách: Lê Thị Thục Quyên - MSSV: 25126158)
# Chức năng:
#   1. Tách dữ liệu Năm 2 (12/2010 - 11/2011), merge đối chiếu với phân khúc Năm 1
#   2. Đo lường tỷ lệ mua lại, tỷ trọng doanh thu Năm 2 và chỉ số AUC
#   3. Cảnh báo sớm khách trễ chu kỳ mua cho nhóm At Risk
#   4. Lọc theo trung vị (median) Monetary cho nhóm Lost Customers để tối ưu chi phí
# ==============================================================================

Y2_START = "2010-12-01"
Y2_END = "2011-11-30"


def _compute_auc_manual(y_true, y_score):
    """Tính chỉ số AUC bằng công thức xếp hạng (không cần cài thêm scikit-learn)."""
    y_true = np.asarray(y_true, dtype=int)
    y_score = np.asarray(y_score, dtype=float)

    n_pos = int((y_true == 1).sum())
    n_neg = int((y_true == 0).sum())
    if n_pos == 0 or n_neg == 0:
        return 0.5

    ranks = pd.Series(y_score).rank(method="average").to_numpy()
    sum_pos_ranks = ranks[y_true == 1].sum()
    auc = (sum_pos_ranks - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)
    return float(auc)


def analyze_at_risk_alerts(df_clean, rfm_df):
    """Nhóm At Risk: so sánh Recency hiện tại với chu kỳ mua trung bình riêng."""
    at_risk = rfm_df[rfm_df["Segment"] == "At Risk"].copy()
    if at_risk.empty:
        return at_risk

    tx = df_clean[df_clean["CustomerID"].isin(at_risk["CustomerID"])].copy()
    tx["InvoiceDate"] = pd.to_datetime(tx["InvoiceDate"])

    inv_dates = (
        tx[["CustomerID", "InvoiceNo", "InvoiceDate"]]
        .drop_duplicates(subset=["CustomerID", "InvoiceNo"])
        .sort_values(["CustomerID", "InvoiceDate"])
    )
    inv_dates["Gap_Days"] = inv_dates.groupby("CustomerID")["InvoiceDate"].diff().dt.days
    avg_cycle = inv_dates.groupby("CustomerID")["Gap_Days"].mean().round(1).reset_index()
    avg_cycle.columns = ["CustomerID", "Avg_Cycle_Days"]

    at_risk = at_risk.merge(avg_cycle, on="CustomerID", how="left")
    at_risk["Overdue_Days"] = (at_risk["Recency"] - at_risk["Avg_Cycle_Days"]).round(1)
    at_risk["Action"] = np.where(
        at_risk["Overdue_Days"] > 0,
        "Can thiệp ngay (Trễ chu kỳ)",
        "Theo dõi thêm",
    )
    return at_risk.sort_values(["Overdue_Days", "Monetary"], ascending=[False, False])


def analyze_lost_customers(rfm_df):
    """Nhóm Lost Customers: chia theo median Monetary để cắt giảm chi phí gửi ưu đãi."""
    lost = rfm_df[rfm_df["Segment"] == "Lost Customers"].copy()
    if lost.empty:
        return lost

    median_m = lost["Monetary"].median()
    lost["Action"] = np.where(
        lost["Monetary"] >= median_m,
        "Gửi 1 đợt ưu đãi lớn + khảo sát",
        "Ngừng gửi để tiết kiệm ngân sách",
    )
    return lost.sort_values("Monetary", ascending=False)


# ==============================================================================
# HÀM CHÍNH ĐỂ main.py GỌI SANG
# ==============================================================================
def validate_year2_and_risk(df_clean, rfm_df, y2_start=Y2_START, y2_end=Y2_END):
    """
    Nhận df_clean (từ data_cleaning.py) và rfm_df (từ rfm_segmentation.py).
    Trả về:
      - metrics (dict): auc, champions_rev_pct, summary_table
      - risk_df (DataFrame): danh sách khách hàng At Risk & Lost kèm cột Action
    """
    df = df_clean.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    # 1. Tách dữ liệu Năm 2 và tổng hợp theo CustomerID
    y2 = df[(df["InvoiceDate"] >= y2_start) & (df["InvoiceDate"] <= y2_end)].copy()
    y2_cust = (
        y2.groupby("CustomerID")
        .agg(Y2_Monetary=("TotalPrice", "sum"), Y2_Orders=("InvoiceNo", "nunique"))
        .reset_index()
    )
    y2_cust["Returned_Y2"] = 1

    # 2. Merge với bảng phân khúc Năm 1
    val = rfm_df.merge(y2_cust, on="CustomerID", how="left")
    val["Y2_Monetary"] = val["Y2_Monetary"].fillna(0.0)
    val["Y2_Orders"] = val["Y2_Orders"].fillna(0).astype(int)
    val["Returned_Y2"] = val["Returned_Y2"].fillna(0).astype(int)

    # 3. Tính chỉ số AUC dựa trên tổng điểm R + F + M dự báo khả năng quay lại Năm 2
    val["Score_Sum"] = val["R_Score"] + val["F_Score"] + val["M_Score"]
    auc = _compute_auc_manual(val["Returned_Y2"], val["Score_Sum"])

    # 4. Bảng tổng hợp theo từng phân khúc
    total_y2_rev = val["Y2_Monetary"].sum()
    summary = (
        val.groupby("Segment")
        .agg(
            So_KH=("CustomerID", "count"),
            Ty_Le_Mua_Lai_Pct=("Returned_Y2", lambda s: round(s.mean() * 100, 1)),
            Doanh_Thu_Y2=("Y2_Monetary", "sum"),
        )
        .reset_index()
    )
    if total_y2_rev > 0:
        summary["Ty_Trong_DT_Y2_Pct"] = (summary["Doanh_Thu_Y2"] / total_y2_rev * 100).round(1)
    else:
        summary["Ty_Trong_DT_Y2_Pct"] = 0.0

    champ_row = summary[summary["Segment"] == "Champions"]
    champ_rev_pct = float(champ_row["Ty_Trong_DT_Y2_Pct"].iloc[0]) if not champ_row.empty else 0.0

    # 5. Xử lý 2 nhóm rủi ro (At Risk & Lost Customers)
    at_risk_df = analyze_at_risk_alerts(df, rfm_df)
    lost_df = analyze_lost_customers(rfm_df)
    risk_df = pd.concat([at_risk_df, lost_df], ignore_index=True, sort=False)

    metrics = {
        "auc": round(auc, 3),
        "champions_rev_pct": champ_rev_pct,
        "summary_table": summary,
    }
    return metrics, risk_df


# ==============================================================================
# PHẦN CHẠY THỬ RIÊNG (Chỉ chạy khi Quyên tự mở chạy file validation_and_risk.py)
# ==============================================================================
if __name__ == "__main__":
    print("=== CHẠY THỬ validation_and_risk.py ===")
    np.random.seed(42)

    sample_rfm = pd.DataFrame({
        "CustomerID": [str(i) for i in range(1, 201)],
        "Recency": np.random.randint(10, 300, size=200),
        "Frequency": np.random.randint(1, 15, size=200),
        "Monetary": np.round(np.random.uniform(100, 5000, size=200), 2),
        "R_Score": np.random.randint(1, 6, size=200),
        "F_Score": np.random.randint(1, 6, size=200),
        "M_Score": np.random.randint(1, 6, size=200),
        "Segment": np.random.choice(
            ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost Customers"],
            size=200,
        ),
    })

    dates_all = pd.date_range("2009-12-01", "2011-11-30", freq="D")
    sample_tx = pd.DataFrame({
        "CustomerID": np.random.choice(sample_rfm["CustomerID"], size=1200),
        "InvoiceNo": [f"INV{i}" for i in range(1200)],
        "InvoiceDate": np.random.choice(dates_all, size=1200),
        "TotalPrice": np.round(np.random.uniform(20, 600, size=1200), 2),
    })

    metrics, risk_df = validate_year2_and_risk(sample_tx, sample_rfm)
    print(f"AUC kiểm chứng (mẫu): {metrics['auc']}")
    print("\nBảng tổng hợp Năm 2:")
    print(metrics["summary_table"].to_string(index=False))
    print(f"\nSố dòng nhóm rủi ro (At Risk & Lost): {len(risk_df)}")
    print(risk_df[["CustomerID", "Segment", "Monetary", "Action"]].head(6).to_string(index=False))

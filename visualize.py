import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ==============================================================================
# MODULE: visualize.py (Phụ trách: Võ Thị Như Quỳnh - MSSV: 25126163)
# Chức năng: Vẽ 4 biểu đồ trực quan hóa kết quả phân khúc khách hàng RFM
#   1. Biểu đồ cột: Phân bố số lượng khách hàng theo phân khúc
#   2. Biểu đồ cột: Tổng doanh thu đóng góp theo phân khúc
#   3. Biểu đồ cột nhóm: So sánh điểm R, F, M trung bình giữa các phân khúc
#   4. Biểu đồ tròn: Tỷ trọng doanh thu đóng góp theo phân khúc
# ==============================================================================

# Thứ tự và bảng màu thống nhất cho 5 phân khúc trọng tâm
SEG_ORDER = [
    "Champions",
    "Loyal Customers",
    "Potential Loyalists",
    "At Risk",
    "Lost Customers",
]

SEG_COLORS = {
    "Champions": "#0F4C5C",            # Xanh cổ vịt đậm
    "Loyal Customers": "#1B7A8A",      # Xanh cổ vịt vừa
    "Potential Loyalists": "#5FA8B5",  # Xanh ngọc nhạt
    "At Risk": "#E07A5F",              # Cam đất
    "Lost Customers": "#C84B31",       # Đỏ san hô
}


def _prepare_summary(rfm_df):
    """Tổng hợp số liệu theo đúng 5 phân khúc trọng tâm."""
    df_5 = rfm_df[rfm_df["Segment"].isin(SEG_ORDER)].copy()
    summary = (
        df_5.groupby("Segment")
        .agg(
            So_KH=("CustomerID", "count"),
            Tong_Doanh_Thu=("Monetary", "sum"),
            R_TB=("R_Score", "mean"),
            F_TB=("F_Score", "mean"),
            M_TB=("M_Score", "mean"),
        )
        .reindex(SEG_ORDER)
        .dropna(how="all")
        .reset_index()
    )
    return summary


def plot_customer_count(summary, output_dir="output"):
    """Biểu đồ 1: Cột phân bố số lượng khách hàng theo phân khúc."""
    fig, ax = plt.subplots(figsize=(9.0, 4.8), dpi=200)
    colors = [SEG_COLORS[s] for s in summary["Segment"]]
    bars = ax.bar(summary["Segment"], summary["So_KH"], color=colors, width=0.58, zorder=3)

    total_kh = summary["So_KH"].sum()
    for bar, val in zip(bars, summary["So_KH"]):
        pct = val / total_kh * 100
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + max(summary["So_KH"]) * 0.02,
            f"{int(val):,}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#1E293B",
        )

    ax.set_title("Biểu đồ 1: Phân bố số lượng khách hàng theo 5 phân khúc RFM", fontsize=12, fontweight="bold", color="#0F4C5C", pad=12)
    ax.set_ylabel("Số lượng khách hàng", fontsize=10, fontweight="bold")
    ax.set_ylim(0, max(summary["So_KH"]) * 1.22)
    ax.grid(axis="y", linestyle="--", alpha=0.6, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="x", labelsize=9.5)

    plt.tight_layout()
    save_path = os.path.join(output_dir, "bieu_do_1_so_khach_hang.png")
    plt.savefig(save_path, dpi=200, facecolor="white")
    plt.close(fig)
    return save_path


def plot_revenue_contribution(summary, output_dir="output"):
    """Biểu đồ 2: Cột tổng doanh thu đóng góp theo phân khúc (triệu bảng Anh)."""
    fig, ax = plt.subplots(figsize=(9.0, 4.8), dpi=200)
    rev_m = summary["Tong_Doanh_Thu"] / 1e6
    colors = [SEG_COLORS[s] for s in summary["Segment"]]
    bars = ax.bar(summary["Segment"], rev_m, color=colors, width=0.58, zorder=3)

    for bar, val in zip(bars, rev_m):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + max(rev_m) * 0.02,
            f"£{val:,.2f}M",
            ha="center",
            va="bottom",
            fontsize=9.2,
            fontweight="bold",
            color="#1E293B",
        )

    ax.set_title("Biểu đồ 2: Doanh thu đóng góp theo 5 phân khúc RFM (triệu bảng Anh)", fontsize=12, fontweight="bold", color="#0F4C5C", pad=12)
    ax.set_ylabel("Doanh thu (£ triệu)", fontsize=10, fontweight="bold")
    ax.set_ylim(0, max(rev_m) * 1.22)
    ax.grid(axis="y", linestyle="--", alpha=0.6, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="x", labelsize=9.5)

    plt.tight_layout()
    save_path = os.path.join(output_dir, "bieu_do_2_doanh_thu_dong_gop.png")
    plt.savefig(save_path, dpi=200, facecolor="white")
    plt.close(fig)
    return save_path


def plot_rfm_score_comparison(summary, output_dir="output"):
    """Biểu đồ 3: Cột nhóm so sánh điểm R, F, M trung bình (thang 1-5)."""
    fig, ax = plt.subplots(figsize=(9.8, 5.0), dpi=200)
    x = np.arange(len(summary["Segment"]))
    w = 0.25

    b_r = ax.bar(x - w, summary["R_TB"], width=w, label="Điểm R TB (Gần đây)", color="#0F4C5C", zorder=3)
    b_f = ax.bar(x,     summary["F_TB"], width=w, label="Điểm F TB (Tần suất)", color="#1B7A8A", zorder=3)
    b_m = ax.bar(x + w, summary["M_TB"], width=w, label="Điểm M TB (Chi tiêu)", color="#D97706", zorder=3)

    for bars in (b_r, b_f, b_m):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 0.08,
                f"{h:.1f}",
                ha="center",
                va="bottom",
                fontsize=8,
                fontweight="bold",
                color="#1E293B",
            )

    ax.set_title("Biểu đồ 3: So sánh điểm R, F, M trung bình giữa 5 phân khúc (Thang 1–5)", fontsize=12, fontweight="bold", color="#0F4C5C", pad=12)
    ax.set_ylabel("Điểm trung bình (1–5)", fontsize=10, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(summary["Segment"], fontsize=9.5)
    ax.set_ylim(0, 5.8)
    ax.grid(axis="y", linestyle="--", alpha=0.6, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=9, loc="upper right")

    plt.tight_layout()
    save_path = os.path.join(output_dir, "bieu_do_3_so_sanh_diem_rfm.png")
    plt.savefig(save_path, dpi=200, facecolor="white")
    plt.close(fig)
    return save_path


def plot_revenue_share_pie(summary, output_dir="output"):
    """Biểu đồ 4: Biểu đồ tròn tỷ trọng doanh thu theo phân khúc."""
    fig, ax = plt.subplots(figsize=(8.0, 5.5), dpi=200)
    colors = [SEG_COLORS[s] for s in summary["Segment"]]
    explode = [0.05 if s == "Champions" else 0.0 for s in summary["Segment"]]

    wedges, texts, autotexts = ax.pie(
        summary["Tong_Doanh_Thu"],
        labels=summary["Segment"],
        colors=colors,
        explode=explode,
        autopct="%1.1f%%",
        startangle=140,
        pctdistance=0.72,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
        textprops={"fontsize": 9.5, "color": "#1E293B"},
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontweight("bold")
        at.set_fontsize(9)

    ax.set_title("Biểu đồ 4: Tỷ trọng doanh thu đóng góp theo 5 phân khúc RFM", fontsize=12, fontweight="bold", color="#0F4C5C", pad=12)

    plt.tight_layout()
    save_path = os.path.join(output_dir, "bieu_do_4_ty_trong_doanh_thu.png")
    plt.savefig(save_path, dpi=200, facecolor="white")
    plt.close(fig)
    return save_path


# ==============================================================================
# HÀM CHÍNH ĐỂ main.py GỌI SANG
# ==============================================================================
def plot_all_rfm_charts(rfm_df, output_dir="output"):
    """Vẽ và lưu toàn bộ 4 biểu đồ Matplotlib vào thư mục output_dir."""
    os.makedirs(output_dir, exist_ok=True)
    summary = _prepare_summary(rfm_df)

    paths = [
        plot_customer_count(summary, output_dir),
        plot_revenue_contribution(summary, output_dir),
        plot_rfm_score_comparison(summary, output_dir),
        plot_revenue_share_pie(summary, output_dir),
    ]
    print(f"   -> Đã lưu thành công {len(paths)} biểu đồ Matplotlib vào thư mục '{output_dir}/'")
    return paths


# ==============================================================================
# PHẦN CHẠY THỬ RIÊNG (Chỉ chạy khi Quỳnh tự mở chạy file visualize.py)
# ==============================================================================
if __name__ == "__main__":
    # Tạo dữ liệu mẫu theo đúng số liệu thực của Nhóm 07 để Quỳnh test độc lập
    sample_data = pd.DataFrame({
        "CustomerID": [str(i) for i in range(1, 3553)],
        "Segment": (
            ["Champions"] * 1029
            + ["Loyal Customers"] * 327
            + ["Potential Loyalists"] * 518
            + ["At Risk"] * 695
            + ["Lost Customers"] * 983
        ),
        "R_Score": (
            [5] * 1029 + [3] * 327 + [4] * 518 + [2] * 695 + [1] * 983
        ),
        "F_Score": (
            [5] * 1029 + [4] * 327 + [3] * 518 + [3] * 695 + [1] * 983
        ),
        "M_Score": (
            [5] * 1029 + [4] * 327 + [3] * 518 + [3] * 695 + [1] * 983
        ),
        "Monetary": (
            [5500.0] * 1029
            + [2000.0] * 327
            + [960.0] * 518
            + [940.0] * 695
            + [310.0] * 983
        ),
    })

    print("Đang chạy thử visualize.py với dữ liệu mẫu...")
    saved = plot_all_rfm_charts(sample_data, output_dir="output")
    for p in saved:
        print("  + Đã tạo:", p)

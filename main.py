# -*- coding: utf-8 -*-
"""
Created on Wed Dec 16 21:26:53 2026

@author: admin
"""

import os  # Thư viện có sẵn của Python để tạo thư mục

# 1. Gọi (import) đúng 4 hàm từ 4 file của các bạn trong nhóm
from data_cleaning import clean_online_retail
from rfm_segmentation import build_rfm_segments
from validation_and_risk import validate_year2_and_risk
from visualize import plot_all_rfm_charts


def main():
    # Tạo sẵn thư mục "output" để chứa biểu đồ và file CSV xuất ra
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    # Đường dẫn file dữ liệu gốc
    data_path = "online_retail_II.csv"

    # Dùng try...except để bắt lỗi (nếu thiếu file hoặc lỗi code sẽ báo rõ, không văng đột ngột)
    try:
        print("=== BẮT ĐẦU CHẠY HỆ THỐNG PHÂN KHÚC RFM - NHÓM 07 ===")

        # BƯỚC 1: Gọi code của Dương để làm sạch dữ liệu
        print("\n[1/5] Đang đọc và làm sạch dữ liệu (data_cleaning.py)...")
        df_clean = clean_online_retail(data_path)
        print(f"   -> Thành công! Số dòng sạch: {len(df_clean):,}")

        # BƯỚC 2: Đẩy dữ liệu sạch qua cho code của Di tính RFM & chia 5 nhóm
        print("\n[2/5] Đang tính chỉ số RFM và phân 5 nhóm (rfm_segmentation.py)...")
        rfm_df = build_rfm_segments(df_clean)
        print(f"   -> Thành công! Đã phân khúc {len(rfm_df):,} khách hàng Năm 1.")

        # BƯỚC 3: Đẩy qua cho code của Quyên kiểm chứng Năm 2 & lọc nhóm rủi ro
        print("\n[3/5] Đang kiểm chứng Năm 2 và lọc nhóm Rủi ro (validation_and_risk.py)...")
        metrics, risk_df = validate_year2_and_risk(df_clean, rfm_df)
        print(f"   -> Thành công! Chỉ số AUC = {metrics['auc']:.3f}")

        # BƯỚC 4: Đẩy bảng RFM qua cho code của Quỳnh vẽ 4 biểu đồ
        print("\n[4/5] Đang vẽ và lưu 4 biểu đồ Matplotlib (visualize.py)...")
        plot_all_rfm_charts(rfm_df, output_dir=output_dir)

        # BƯỚC 5: Phần Mi tự xử lý — Xuất các file CSV danh sách hành động cho Marketing
        print("\n[5/5] Đang xuất file CSV danh sách chiến dịch Marketing...")

        # Xuất bảng RFM tổng hợp (dùng utf-8-sig để mở bằng Excel không bị lỗi font tiếng Việt)
        rfm_df.to_csv(f"{output_dir}/rfm_all_customers.csv", index=False, encoding="utf-8-sig")

        # Lọc riêng nhóm VIP (Champions) để gửi quà tri ân
        champions_df = rfm_df[rfm_df["Segment"] == "Champions"]
        champions_df.to_csv(f"{output_dir}/champions_vip.csv", index=False, encoding="utf-8-sig")

        # Xuất danh sách nhóm rủi ro (At Risk & Lost) từ module của Quyên
        risk_df.to_csv(f"{output_dir}/at_risk_and_lost.csv", index=False, encoding="utf-8-sig")

        print(f"   -> Đã xuất 3 file CSV vào thư mục '{output_dir}/'")
        print("\n=== HOÀN THÀNH 100% PIPELINE! ===")

    except FileNotFoundError:
        print(f"[LỖI] Không tìm thấy file '{data_path}'. Hãy kiểm tra xem đã copy file vào đúng thư mục chưa!")
    except KeyError as e:
        print(f"[LỖI TÊN CỘT] Thiếu cột dữ liệu {e}. Cần kiểm tra lại tên cột giữa các module.")
    except Exception as e:
        print(f"[LỖI HỆ THỐNG] Đã xảy ra lỗi: {e}")


# Dòng này đảm bảo hàm main() chỉ chạy khi Mi trực tiếp chạy file main.py
if __name__ == "__main__":
    main()
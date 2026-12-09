# Báo cáo cá nhân · Day 23

- MSSV: 2A202603124
- Họ và tên: Bùi Lê Đình Văn
- Tên nhóm: Nhom54

## Phần việc và bằng chứng

- Trưởng nhóm: tích hợp bốn mô-đun vào `src/kiem_cabin.py` (bỏ lời gọi checker thiếu phiếu cơ bản sau TODO-1, thay checker danh tính cơ bản để không cờ "GPS tắt"), chạy lô luyện bằng `cham_report.py` (phần bắt buộc recall 100 %, precision 100 %) và lô chấm ra `ket-qua/report_CAB-B01.csv` (69 cờ).
- TODO-6 mặt nạ dây an toàn trong `src/qc_oms.py`: thiếu mặt nạ dây chéo khi `belt=fastened` (chỉ xét khi vai thấy được, ghép mặt nạ theo seat hoặc theo box người), cổ tay visible nằm trong mặt nạ (vẽ polygon ra ảnh nhị phân bằng PIL), hai mặt nạ trùng > 30 %. Thêm OMS nâng cao: seat theo hông, belt thiếu căn cứ, trẻ lệch ghế trẻ, ghế trẻ không có trẻ.
- Xác nhận cờ OMS Bài 1–2 bằng `src/xem.py oms`: I-001 đến I-006, I-011 đến I-015, I-045 đến I-047.
- Viết Ô 4 (`report/team/group_report.md`) và đề xuất **Hold**; soát `TEAM.md` và fork.

## Điều rút ra

Cờ `ghe_tre_khong_tre` ở mức thấp là ví dụ "máy chỉ hỏi, người quyết": 6 cờ thì 4 là ghế trẻ trống hợp lệ (I-012, I-013, I-045, I-046), nhưng ảnh 36 (I-011) có trẻ ngồi trong ghế mà thiếu nhãn person. Nếu tắt quy tắc này vì nhiều cờ nhầm thì sẽ bỏ lọt một trẻ, lỗi nặng nhất của OMS. Tôi giữ quy tắc ở mức `thap` và bắt buộc mở ảnh cho từng cờ.

Code các mô-đun viết có hỗ trợ trợ lý AI; tôi chạy thử trên lô luyện, đọc từng cờ nhầm để sửa quy tắc (ví dụ thêm điều kiện vai thấy được để `thieu_mat_na` không cờ ca dây đoán).

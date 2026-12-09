# Quy tắc nhờ trợ lý AI viết · TODO-1 kiểm phiếu đồng ý (Ô 2)

Người phụ trách: Nguyễn Văn Hoà (2A202603139). Trợ lý: Claude. Code nằm ở `src/qc_hoso.py`, hàm `phieu`; bộ thử ở `tests/test_quy_tac_ai.py`.

## Prompt (4 phần)

1. **Dữ liệu vào**
   - `hoso/manifest.csv`: cột `file, person_id, scenario, camera, light, source, consent_id, ghi_chu`; `source` là `real` hoặc `synth`.
   - `hoso/phieu_dong_y.csv`: cột `consent_id, person_id, phien_ban, muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi, nguoi_tick, trang_thai, ngay_rut`; 6 ô tick nhận `1` hoặc `0`; `trang_thai` là `hieu_luc` hoặc `da_rut`.
   - Lô đã nạp sẵn thành `L["manifest"]` (list dict) và `L["phieu"]` (dict theo `consent_id`).
2. **Quy tắc** (chép từ guideline Ô 2, Day 23, không để AI tự đoán)
   - Chỉ dòng `source=real` cần phiếu. Ảnh synthetic không có người thật nên không cần phiếu.
   - `consent_id` trống → `thieu_phieu`.
   - `consent_id` không có trong `phieu_dong_y.csv` → `phieu_khong_ton_tai`.
   - `person_id` của phiếu khác `person_id` của clip → `phieu_sai_nguoi`.
   - Phiếu thiếu một trong 6 ô tick (`muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi`), hoặc `nguoi_tick` khác `nguoi_tham_gia` (người tham gia phải tự tick), hoặc `trang_thai=da_rut` → `phieu_khong_hop_le`.
3. **Kết quả ra**: gọi `flag("hoso", <tên file>, "consent_id", <mã quy tắc>, "cao", "Ô 2", <chi tiết>)`; mỗi clip tối đa một cờ, theo thứ tự kiểm ở trên.
4. **Ràng buộc**: chỉ thư viện chuẩn; dưới 30 dòng; không đọc ảnh hay video; không dán dữ liệu thật vào trợ lý, chỉ dán tên cột và vài dòng giả.

## Thử trước khi tin

| Bộ thử | Dòng | Kỳ vọng | Kết quả |
|---|---|---|---|
| 5 ca SAI | `sai_1` không có mã phiếu; `sai_2` mã C99 không tồn tại; `sai_3` dùng phiếu của người khác; `sai_4` phiếu đã rút; `sai_5` thiếu ô `rut_lai` | 5 cờ | **5 cờ**: `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` × 2 |
| 5 ca ĐÚNG | 3 clip thật có phiếu đủ 6 ô, đúng người, còn hiệu lực; 2 ảnh synthetic không có mã phiếu | 0 cờ | **0 cờ** |
| Thêm | phiếu do `nhan_vien` tick thay | 1 cờ | 1 cờ `phieu_khong_hop_le` |

Chạy lại: `python -m pytest -q tests/test_quy_tac_ai.py` (2 test qua).

## Chỗ phải sửa code AI viết

- Bản đầu cờ cả ảnh synthetic thiếu phiếu (đúng cái bẫy "synthetic không cần phiếu"), phải thêm điều kiện `source == "real"`.
- Bản đầu dùng một mã `phieu_khong_hop_le` cho cả "mã không tồn tại" và "sai người"; tách thành ba mã theo bảng mã QC để grader chấm đúng loại.
- Bản đầu chưa kiểm `nguoi_tick`; thêm theo guideline "người tham gia tự tick".

## Kết quả trên lô

- Lô luyện CAB-L01: bắt đủ `thieu_phieu` (cab_2071), phiếu đã rút C012 (6 clip) và phiếu thiếu ô C015 (4 clip); 0 cờ cho 21 ảnh synthetic.
- Lô chấm CAB-B01: 17 cờ, gồm 2 `thieu_phieu` (cab_2033 "phiếu gửi sau", cab_2275 "đã đồng ý miệng"), 1 `phieu_sai_nguoi` (cab_2094 dùng C001 của P001) và 14 `phieu_khong_hop_le` (C021 đã rút, C026 thiếu ô `rut_lai`, C045 do nhân viên tick).

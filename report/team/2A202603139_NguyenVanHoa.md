# Báo cáo cá nhân · Day 23

- MSSV: 2A202603139
- Họ và tên: Nguyễn Văn Hoà
- Tên nhóm: Nhom54

## Phần việc và bằng chứng

- Phụ trách `src/qc_hoso.py`: TODO-1 kiểm phiếu (chỉ clip `real`; thiếu phiếu, mã không tồn tại, sai người, đã rút, thiếu ô tick, không do người tham gia tick); TODO-2 synthetic trong test, một người ở cả train và test, ô ma trận phụ kiện × ánh sáng dưới 10 clip thật; danh tính (tên dạng Ho_Ten và ho.ten, toạ độ có hoặc không chữ GPS, biển số; không cờ "GPS tắt").
- Viết `ket-qua/prompt_ai.md` và bộ thử `tests/test_quy_tac_ai.py`: 5 ca sai ra 5 cờ, 5 ca đúng ra 0 cờ.
- Xác nhận cờ hồ sơ bằng cách đối chiếu bảng: I-027 đến I-034, I-039 đến I-044.

## Điều rút ra

Cờ "thiếu phiếu" là chỗ dễ sai nhất: bản cơ bản cờ cả 54 ảnh synthetic vì không có `consent_id`. Ảnh synthetic không có người thật nên không cần phiếu, cờ đó là nhầm. Ngược lại, clip cab_2275 có ghi chú "đã đồng ý miệng" vẫn là thiếu phiếu thật (I-044): đồng ý phải có phiếu ký.

Lỗi có thể bỏ lọt: tên người viết theo mẫu khác hai mẫu đã biết. Code viết có hỗ trợ trợ lý AI; tôi sửa ba chỗ trong bản AI viết (ghi trong `prompt_ai.md`).

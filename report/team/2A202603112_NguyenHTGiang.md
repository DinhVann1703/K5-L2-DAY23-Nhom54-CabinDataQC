# Báo cáo cá nhân · Day 23

- MSSV: 2A202603112
- Họ và tên: Nguyễn H.T. Giang
- Tên nhóm: Nhom54

## Phần việc và bằng chứng

- Phụ trách `src/qc_dms.py`: TODO-3 đối chiếu hai chiều sự kiện ↔ nhãn frame (`su_kien_vs_frame`, `frame_thieu_su_kien`), giá trị ngoài tập (`gia_tri_khong_hop_le`), sự kiện chồng (`chong_lan`); TODO-4 EAR với ngưỡng 45 % trung vị EAR lúc mở **của từng clip** (`ear_vs_nhan`); thêm MAR (`mar_vs_nhan`).
- Chạy thử trên lô luyện: bắt đủ 6 lỗi DMS bắt buộc; clip đeo kính cab_9002 không bị cờ EAR nhầm nhờ ngưỡng theo clip.
- Xác nhận cờ DMS bằng biểu đồ `xem.py ear` và frame `xem.py dms`: I-016 đến I-022, I-035, I-036.

## Điều rút ra

Cờ EAR ở cab_1003 frame 154–171 (I-018) chỉ có mắt trái EAR thấp trong khi nhãn `eye=open`. Mở frame 160 thấy người đeo kính, mắt vẫn mở nhưng có đốm lóa trên tròng trái làm 8 điểm `mattrai` dồn lại. Vậy nhãn mắt đúng, lỗi nằm ở điểm Bài 3: việc cần làm là đặt lại điểm, không sửa nhãn. Một cờ đúng nhưng chỗ sửa khác với điều cờ gợi ý.

Lỗi có thể bỏ lọt: ranh giới sự kiện lệch dưới nửa đoạn không bị cờ (quy tắc chỉ cờ khi phủ dưới một nửa). Code viết có hỗ trợ trợ lý AI; tôi kiểm lại từng ngưỡng theo guideline Day 21.

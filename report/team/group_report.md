# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Bùi Lê Đình Văn (2A202603124), nhóm Nhom54   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Script: `src/kiem_cabin.py` gọi bốn mô-đun nhóm viết (`src/qc_hoso.py`, `src/qc_dms.py`, `src/qc_diem.py`, `src/qc_oms.py`). Trên lô luyện CAB-L01, phần bắt buộc đạt recall 100 % (26/26) và precision 100 %; phần nâng cao recall 100 % (5/5), precision 62,5 %. Report lô chấm: `ket-qua/report_CAB-B01.csv` (69 cờ), danh sách đã xác nhận: `ket-qua/issue_list.csv` (47 issue).

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu, 110 người, 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2 880 frame, 11 sự kiện, 50 điểm mỗi frame | 19 | 10 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (97 person, 150 mặt nạ dây, 10 ghế trẻ, 7 item) và pose | 21 | 10 |

Ghi chú quy tắc: không cờ "thiếu phiếu" cho 54 ảnh synthetic; không cờ ghi chú "GPS tắt khi thu" (cab_2019, không có toạ độ); ngưỡng EAR tính theo từng clip (45 % trung vị EAR lúc mở) để không cờ nhầm người đeo kính; cờ trùng một lỗi gốc (sự kiện đảo và "thiếu sự kiện", sự kiện quá ngắn và "lệch nhãn") được bỏ bớt.

## 2. Người xem gì
- Đã mở ảnh/video: 47 issue, phủ 69/69 cờ (một issue có thể gồm vài cờ cùng lỗi gốc, ví dụ I-016 gồm cờ `su_kien_vs_frame` và `frame_thieu_su_kien` của cab_1001). Cách chọn: **tất cả 10 cờ OMS mức cao**; toàn bộ 11 cờ OMS nâng cao (gồm 4 ghế trẻ trống để kiểm cờ nhầm); toàn bộ cờ sự kiện, EAR, MAR và Bài 3 của 8 clip DMS; với hồ sơ, mỗi mã quy tắc và mỗi phiếu lỗi ít nhất một mẫu và đối chiếu bảng gốc (manifest, phiếu, chia tập, người tham gia).
- Bằng chứng: ảnh `ket-qua/issue/xem_oms_<id>.png` (box, mặt nạ, pose), `xem_<clip>_f<frame>.png` (50 điểm + nhãn frame), `xem_<clip>_ear.png` (EAR/MAR theo thời gian + nhãn + sự kiện); hồ sơ ghi bảng, khoá dòng, cột.
- Trong số đã mở: **43 lỗi thật, 4 hợp lệ** (I-012, I-013, I-045, I-046: ghế trẻ trống thật) → precision ước lượng = **91 %**. Riêng cờ `ghe_tre_khong_tre` (mức thấp) chỉ 2/6 trỏ tới lỗi thật: I-011 (ghế trẻ ảnh 36 có trẻ nhưng thiếu nhãn person) và ảnh 15 (trẻ ghi sai ghế, đã ghi ở I-014); 4 ghế còn lại trống thật.
- Mẫu kiểm tay ngoài cờ: 6 ảnh OMS không bị cờ (2, 6, 13, 25, 34, 40), thấy 0 lỗi → ước lượng lỗi lọt ở OMS thấp, nhưng mẫu nhỏ (6/22 ảnh không cờ).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: box lỏng hoặc lệch nhưng thuộc tính đúng; người bị thiếu nhãn hẳn khi không ngồi trong ghế trẻ (script chỉ gợi ý khi có `child_seat` trống); `belt` sai khi vai vẫn thấy; hình mặt nạ dây thiếu một đoạn nhưng không phủ tay; vị trí điểm pose lệch vài chục pixel nhưng đúng trái/phải; ranh giới sự kiện lệch dưới nửa đoạn; nhãn `head`, `gaze` sai mà không có sự kiện đi kèm; tên người viết kiểu khác hai mẫu đã biết.
- Quy tắc còn báo nhầm nhiều: `ghe_tre_khong_tre` (ghế trẻ trống là hợp lệ; giữ ở mức `thap` vì đã bắt được trẻ thiếu nhãn ở ảnh 36); `seat_theo_hong` có thể nhầm khi người nghiêng nhiều hoặc pose hông sai, nên luôn mở ảnh. Lệch kịch bản (`lech_kich_ban`) đã thử trên lô luyện: 3/3 cờ chỉ là hệ quả của lỗi sự kiện khác, nên không bật.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Hold**, kèm Rework phần nhãn đã định vị.
- Lý do (dẫn mã issue):
  - Pháp lý chưa xong, không được giao dù nhãn đúng: phiếu đã rút C021 (I-031), thiếu phiếu cab_2033 (I-029) và cab_2275 (I-044), phiếu sai người cab_2094 (I-030), phiếu C026 thiếu ô `rut_lai` (I-042) và C045 do nhân viên tick (I-043); lộ danh tính trong tên file và ghi chú (I-027, I-028, I-039, I-040, I-041).
  - Chia tập sai làm hỏng đánh giá model: 3 ảnh synthetic trong test (I-032), P002 rò giữa train/test (I-033); ma trận thiếu 3 ô khẩu trang (I-034).
  - Lỗi nhãn ảnh hưởng an toàn: trẻ thiếu nhãn trong ghế trẻ (I-011), người ghế lái gán trẻ (I-002), thiếu mặt nạ dây (I-004), sự kiện nhắm mắt bị thiếu (I-017) và ngáp bỏ sót (I-022).
- Việc phải xong trước khi gửi khách:
  1. Loại clip của P021, xin lại phiếu C026, C045, cab_2033, cab_2275, cab_2094; xoá tên, toạ độ, biển số.
  2. Chuyển ảnh synthetic khỏi test, dồn clip của P002 về một tập; thu thêm clip cho ô khẩu trang × đêm IR, nắng gắt, hầm.
  3. Sửa 29 lỗi nhãn DMS/OMS trong `issue_list.csv`, chạy lại `kiem_cabin.py` và xem lại mẫu không cờ rộng hơn (tối thiểu 10 ảnh, 2 clip) trước khi chuyển Release.

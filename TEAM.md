# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: Nhom54
- Level/lớp: L2, ca sáng
- URL fork public: https://github.com/DinhVann1703/K5-L2-DAY23-Nhom54-CabinDataQC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603124 | Bùi Lê Đình Văn | Trưởng nhóm. TODO-6 mặt nạ dây (`src/qc_oms.py`), OMS nâng cao; tích hợp `kiem_cabin.py`; xác nhận cờ OMS Bài 1–2; Ô 4 và quyết định lô | Đức |
| 2A202603112 | Nguyễn H.T. Giang | TODO-3 sự kiện ↔ frame, TODO-4 EAR theo clip, MAR (`src/qc_dms.py`); xác nhận cờ DMS bằng video và biểu đồ EAR | Văn |
| 2A202603042 | Cù Việt Đức | TODO-5 Bài 3, TODO-7 pose, vị trí Bài 3 (`src/qc_diem.py`); xác nhận cờ Bài 3 và pose | Giang |
| 2A202603139 | Nguyễn Văn Hoà | TODO-1 phiếu, TODO-2 chia tập và ma trận, danh tính (`src/qc_hoso.py`); xác nhận cờ hồ sơ; `ket-qua/prompt_ai.md` | Văn |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Văn | `src/kiem_cabin.py`, lô luyện recall 100 %, precision 100 % (`python src/cham_report.py ...`) |
| Đối chiếu cờ DMS, OMS và hồ sơ | Giang (DMS), Đức (Bài 3, pose), Văn (OMS Bài 1–2), Hoà (hồ sơ) | `ket-qua/issue_list.csv` cột `nguoi_xu_ly`, ảnh trong `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | Văn | `report/team/group_report.md` |
| Soát fork và hồ sơ nộp | Văn, Hoà | `ket-qua/report_CAB-B01.csv` chạy lại từ commit nộp, `git status` |

Ghi chú: code các mô-đun viết có hỗ trợ trợ lý AI (Claude); mỗi thành viên phụ trách đọc hiểu, chạy thử trên lô luyện và giải thích mô-đun được giao. Ảnh bằng chứng do `src/xem.py` tạo từ dữ liệu mô phỏng của bài.

"""qc_hoso.py — TODO-1, TODO-2 và danh tính (Ô 1, Ô 2, Ô 3 của hồ sơ gói dữ liệu).

Phụ trách giải thích và kiểm thử: Hoà. Viết có hỗ trợ trợ lý AI (xem ket-qua/prompt_ai.md).
Mỗi hàm nhận L (lô đã nạp bằng nap_lo) và flag (hàm ghi cờ của kiem_cabin).
"""
import re
from collections import Counter, defaultdict

O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

# Danh tính: Ho_Ten_... hoặc ho.ten.lot (chữ thường, có dấu chấm); toạ độ dạng 21.0131, 105.7768
TEN_HOA = re.compile(r"(?<![A-Za-z])[A-Z][a-z]+(?:_[A-Z][a-z]+){1,3}(?![A-Za-z])")
TEN_CHAM = re.compile(r"(?<![a-z])[a-z]{2,}(?:\.[a-z]{2,}){1,3}_")
TOA_DO = re.compile(r"-?\d{1,3}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")
BIEN_SO = re.compile(r"\b\d{2}[A-Z]{1,2}-?\d{3}\.?\d{2}\b")


def danh_tinh(L, flag):
    """Thay hoso_danh_tinh_co_ban: tên người trong tên file, toạ độ trong ghi_chu, biển số.
    Không cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    for r in L["manifest"]:
        ten_file = r["file"].rsplit(".", 1)[0]
        if TEN_HOA.search(ten_file):
            flag("hoso", r["file"], "file", "danh_tinh_ten", "cao", "Ô 2", "tên người trong tên file")
        elif TEN_CHAM.search(ten_file + "_"):
            flag("hoso", r["file"], "file", "danh_tinh_ten_nang_cao", "cao", "Ô 2", "tên người dạng ho.ten trong tên file")
        ghi_chu = r.get("ghi_chu", "")
        if TOA_DO.search(ghi_chu):
            ma = "danh_tinh_gps" if "gps" in ghi_chu.lower() else "danh_tinh_gps_nang_cao"
            flag("hoso", r["file"], "ghi_chu", ma, "cao", "Ô 2", f"toạ độ trong ghi_chu: {ghi_chu}")
        if BIEN_SO.search(ghi_chu):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2", f"biển số trong ghi_chu: {ghi_chu}")


def phieu(L, flag):
    """TODO-1. Chỉ clip source=real cần phiếu; phiếu phải tồn tại, đúng người, đủ 6 ô tick,
    người tham gia tự tick và chưa rút."""
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        f, cid = r["file"], r["consent_id"].strip()
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật không có mã phiếu (ghi_chu: {r.get('ghi_chu') or '-'})")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} của {p['person_id']}, clip của {r['person_id']}")
            continue
        loi = [k for k in O_TICK if p.get(k, "").strip() != "1"]
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            loi.append(f"nguoi_tick={p.get('nguoi_tick')}")
        if p.get("trang_thai") == "da_rut":
            loi.append(f"da_rut {p.get('ngay_rut', '')}".strip())
        if loi:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}: " + ", ".join(loi))


def chia_tap_ma_tran(L, flag):
    """TODO-2. a) synthetic ở test; một person_id ở cả train và test.
    b) ma trận phủ (phụ kiện × ánh sáng) đếm clip thật, ô < mục tiêu là thiếu."""
    nguon = {r["file"]: r for r in L["manifest"]}
    tap_cua_nguoi = defaultdict(set)
    for f, split in L["chia_tap"].items():
        r = nguon.get(f)
        if r is None:
            continue
        if r["source"] == "synth" and split == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", "ảnh synthetic nằm trong tập test")
        if r["source"] == "real":
            tap_cua_nguoi[r["person_id"]].add(split)
    for pid, taps in sorted(tap_cua_nguoi.items()):
        if "train" in taps and "test" in taps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", f"{pid} có clip ở cả train và test")

    mt = L["muc_tieu"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        pk = L["nguoi"].get(r["person_id"], {}).get("phu_kien")
        dem[(pk, r["light"])] += 1
    for pk in mt["hang"]:
        for light in mt["cot"]:
            n = dem[(pk, light)]
            if n < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{n}/{mt['muc_tieu_moi_o']} clip thật")

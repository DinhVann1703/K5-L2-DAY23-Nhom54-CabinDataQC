"""qc_diem.py — TODO-5 (Bài 3, 50 điểm mặt), TODO-7 (Bài 4, pose 17 điểm) và vị trí Bài 3 (+).

Phụ trách giải thích và kiểm thử: Đức. Viết có hỗ trợ trợ lý AI.
Trái/phải luôn tính THEO ẢNH.
"""
import statistics
from collections import Counter, defaultdict

from cabin_chuan import SKELETON, NGUONG_POSE_VISIBLE, MOC_DAU


def _gop(frames):
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


def _tb_x(ds, ids):
    xs = [ds[i][0] for i in ids if i in ds]
    return sum(xs) / len(xs) if len(xs) >= 2 else None


def bai3_cau_truc(L, flag):
    """TODO-5."""
    loi = defaultdict(list)                      # (clip, quy_tac, chi_tiet) -> frames
    for (clip, frame), rows in L["diem"].items():
        theo_group = defaultdict(list)
        for p in rows:
            theo_group[p["group"]].append(p)
        for g, ps in theo_group.items():
            dem = Counter(int(p["point_id"]) for p in ps)
            for pid, n in dem.items():
                if n > 1:
                    loi[(clip, "trung_point_id", f"Point ID {pid} lặp trong group {g}")].append(frame)
            co = {int(p["point_id"]) for p in ps}
            for sk, ids in SKELETON.items():
                if not co & set(ids):
                    loi[(clip, "thieu_skeleton", f"thiếu hẳn skeleton {sk}")].append(frame)
            for p in ps:
                if p["occluded"] == "1" and p["outside"] == "1":
                    loi[(clip, "occ_va_out", f"điểm {p['point_id']} vừa occluded vừa outside")].append(frame)
            xy = {int(p["point_id"]): (float(p["x"]), float(p["y"]))
                  for p in ps if p["x"] != "" and p["outside"] == "0"}
            for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                a, b = _tb_x(xy, SKELETON[trai]), _tb_x(xy, SKELETON[phai])
                if a is not None and b is not None and a > b:
                    loi[(clip, "dao_trai_phai", f"{trai} nằm bên phải {phai} trên ảnh")].append(frame)
    gop = defaultdict(list)                      # (clip, quy_tac) -> [(frames, chi_tiet)]
    for (clip, ma, ct), frames in loi.items():
        gop[(clip, ma)].append((frames, ct))
    for (clip, ma), ds in sorted(gop.items()):
        frames = sorted({f for fs, _ in ds for f in fs})
        ct = "; ".join(sorted({c for _, c in ds}))[:200]
        for s, t in _gop(frames):
            flag("dms", clip, f"{s}-{t}", ma, "cao" if ma != "occ_va_out" else "tb", "Bài 3", ct)


def _frame_dao(L, clip):
    out = set()
    for (c, f), rows in L["diem"].items():
        if c != clip:
            continue
        xy = {int(p["point_id"]): (float(p["x"]), float(p["y"])) for p in rows if p["x"] != "" and p["outside"] == "0"}
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            a, b = _tb_x(xy, SKELETON[trai]), _tb_x(xy, SKELETON[phai])
            if a is not None and b is not None and a > b:
                out.add(f)
    return out


def bai3_vi_tri(L, flag):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame liền nhau."""
    for clip, frames in L["frames"].items():
        hop = {int(r["frame"]): r for r in frames}
        ngoai, nhay = [], []
        truoc = None
        for r in frames:
            f = int(r["frame"])
            x1, y1, x2, y2 = (float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            rong = x2 - x1
            le = 0.15 * rong
            xy = {int(p["point_id"]): (float(p["x"]), float(p["y"]))
                  for p in L["diem"][(clip, f)] if p["x"] != "" and p["outside"] == "0"}
            if any(not (x1 - le <= x <= x2 + le and y1 - le <= y <= y2 + le) for x, y in xy.values()):
                ngoai.append(f)
            if truoc is not None and truoc[0] == f - 1:
                for sk, ids in SKELETON.items():
                    a = [xy[i] for i in ids if i in xy and i in truoc[1]]
                    b = [truoc[1][i] for i in ids if i in xy and i in truoc[1]]
                    if len(a) >= 3:
                        dx = statistics.mean(p[0] - q[0] for p, q in zip(a, b))
                        dy = statistics.mean(p[1] - q[1] for p, q in zip(a, b))
                        # trừ chuyển động chung của cả khuôn mặt
                        hx = (x1 - float(hop[f - 1]["face_x1"]))
                        hy = (y1 - float(hop[f - 1]["face_y1"]))
                        if ((dx - hx) ** 2 + (dy - hy) ** 2) ** 0.5 > 0.10 * rong:
                            nhay.append(f)
                            break
            truoc = (f, xy)
        # Bỏ cờ nhảy điểm sinh ra bởi lỗi đã có cờ riêng: điểm ngoài hộp, hoặc đầu/cuối đoạn đảo trái/phải.
        bo = set(ngoai) | {f + 1 for f in ngoai}
        dao = _frame_dao(L, clip)
        bo |= dao | {f + 1 for f in dao}
        nhay = [f for f in nhay if f not in bo and (f - 1) not in dao]
        for s, t in _gop(ngoai):
            flag("dms", clip, f"{s}-{t}", "diem_ngoai_hop", "thap", "Bài 3", "điểm visible nằm ngoài hộp mặt")
        for s, t in _gop(nhay):
            flag("dms", clip, f"{s}-{t}", "nhay_diem", "thap", "Bài 3", "skeleton nhảy > 10% bề rộng mặt")


def bai4_pose(L, flag):
    """TODO-7. L = trái ảnh = số lẻ: x(7) < x(6), x(13) < x(12). Không kiểm cổ tay."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pid = a["id"]
            ds = L["pose"].get(pid)
            if not ds:
                flag("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4", "person không có skeleton")
                continue
            occ_out = [k for k, r in ds.items() if r["occluded"] == "1" and r["outside"] == "1"]
            if occ_out:
                flag("oms", img, f"ann={pid}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm {sorted(occ_out)} vừa occluded vừa outside")
            visible = [k for k, r in ds.items() if r["occluded"] == "0" and r["outside"] == "0" and r["x"] != ""]
            scope = {r.get("scope", "") for r in ds.values()}
            con_dau = any(k in visible for k in MOC_DAU)
            if len(visible) < NGUONG_POSE_VISIBLE and con_dau and "UNCERTAIN_SCOPE" not in scope:
                flag("oms", img, f"ann={pid}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(visible)} điểm visible mà không ghi UNCERTAIN_SCOPE")

            def x(k):
                r = ds.get(k)
                return float(r["x"]) if r and r["x"] != "" and r["outside"] == "0" else None
            dao = [f"{l}/{p}" for p, l in ((6, 7), (12, 13))
                   if x(l) is not None and x(p) is not None and x(l) > x(p)]
            if dao:
                flag("oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     "x(lẻ) > x(chẵn) ở cặp " + ", ".join(dao) + " (L phải nằm bên trái ảnh)")

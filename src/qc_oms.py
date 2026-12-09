"""qc_oms.py — TODO-6 (Bài 2, mặt nạ dây an toàn) và OMS nâng cao (+).

Phụ trách giải thích và kiểm thử: Văn. Viết có hỗ trợ trợ lý AI.
"""
import json

import numpy as np
from PIL import Image, ImageDraw


def _polys(a):
    seg = a.get("segmentation")
    if isinstance(seg, str):
        seg = json.loads(seg) if seg.strip() else []
    if isinstance(seg, dict):            # RLE — bài này không dùng
        return []
    return [p for p in (seg or []) if len(p) >= 6]


def _mask(a, w, h):
    m = Image.new("1", (w, h), 0)
    d = ImageDraw.Draw(m)
    for p in _polys(a):
        d.polygon(list(zip(p[0::2], p[1::2])), fill=1)
    return np.array(m, dtype=bool)


def _trong(pt, a, w, h, cache):
    if a["id"] not in cache:
        cache[a["id"]] = _mask(a, w, h)
    x, y = int(round(pt[0])), int(round(pt[1]))
    m = cache[a["id"]]
    return 0 <= x < w and 0 <= y < h and bool(m[y, x])


def bai2_mat_na(L, flag):
    """TODO-6."""
    ten = L["ten_lop"]
    co = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        w, h = co.get(img, (1280, 800))
        day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        cache = {}
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            pose = L["pose"].get(a["id"], {})
            vai_thay = any(pose.get(k) and pose[k]["occluded"] == "0" and pose[k]["outside"] == "0" for k in (6, 7))
            if at.get("belt") == "fastened" and vai_thay:
                # Mặt nạ dây chéo của người này: cùng seat, hoặc nằm trong box người (seat có thể gán sai).
                bx, by, bw, bh = a["bbox"]
                def cua_nguoi(d):
                    if d.get("attributes", {}).get("seat") == at.get("seat"):
                        return True
                    x, y, w_, h_ = d["bbox"]
                    cx, cy = x + w_ / 2, y + h_ / 2
                    return bx <= cx <= bx + bw and by <= cy <= by + bh
                cheo = [d for d in day if d.get("attributes", {}).get("part") == "diagonal" and cua_nguoi(d)]
                if not cheo:
                    flag("oms", img, f"ann={a['id']}", "thieu_mat_na", "cao", "Bài 2",
                         f"belt=fastened ghế {at.get('seat')} nhưng không có mặt nạ diagonal")
            for k in (10, 11):
                r = pose.get(k)
                if not r or r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
                    continue
                pt = (float(r["x"]), float(r["y"]))
                for d in day:
                    if d.get("attributes", {}).get("part") == "diagonal" and _trong(pt, d, w, h, cache):
                        flag("oms", img, f"ann={d['id']};{a['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"cổ tay {k} visible nằm trong mặt nạ dây chéo {d['id']}")
                        break
        for i, d1 in enumerate(day):
            for d2 in day[i + 1:]:
                for d in (d1, d2):
                    if d["id"] not in cache:
                        cache[d["id"]] = _mask(d, w, h)
                m1, m2 = cache[d1["id"]], cache[d2["id"]]
                nho = min(m1.sum(), m2.sum())
                if nho and (m1 & m2).sum() > 0.30 * nho:
                    flag("oms", img, f"ann={d1['id']};{d2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ trùng {(m1 & m2).sum() / nho:.0%} diện tích mặt nạ nhỏ")


def _trong_box(pt, b, le=0):
    x, y, w, h = b
    return x - le <= pt[0] <= x + w + le and y - le <= pt[1] <= y + h + le


def _ghe_chua(pt, vung):
    for s, (x1, y1, x2, y2) in vung.items():
        if x1 <= pt[0] <= x2 and y1 <= pt[1] <= y2:
            return s
    return None


def oms_nang_cao(L, flag):
    """(+) seat theo hông; belt=fastened mà hai vai không visible; trẻ trong ghế trẻ khác seat;
    ghế trẻ không có trẻ (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    vung = L["vung_ghe"]
    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        ghe_tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        for a in nguoi:
            at = a.get("attributes", {})
            pose = L["pose"].get(a["id"], {})

            def xy(k):
                r = pose.get(k)
                if r and r["x"] != "" and r["outside"] == "0":
                    return float(r["x"]), float(r["y"])
                return None
            h12, h13 = xy(12), xy(13)
            if h12 and h13 and at.get("seat"):
                g = _ghe_chua(((h12[0] + h13[0]) / 2, (h12[1] + h13[1]) / 2), vung)
                if g and g != at["seat"]:
                    flag("oms", img, f"ann={a['id']}", "seat_theo_hong", "tb", "Bài 1",
                         f"hông nằm trong vùng {g} nhưng seat={at['seat']}")
            if at.get("belt") == "fastened" and pose:          # không có pose thì đã có cờ thieu_pose
                vai = [pose.get(k) for k in (6, 7)]
                if all(v is None or v["occluded"] == "1" or v["outside"] == "1" for v in vai):
                    flag("oms", img, f"ann={a['id']}", "belt_khong_can_cu", "thap", "Bài 1",
                         "belt=fastened nhưng hai vai không visible")
            if at.get("age") == "child":
                cx, cy = a["bbox"][0] + a["bbox"][2] / 2, a["bbox"][1] + a["bbox"][3] / 2
                for c in ghe_tre:
                    if _trong_box((cx, cy), c["bbox"]) and c.get("attributes", {}).get("seat") != at.get("seat"):
                        flag("oms", img, f"ann={a['id']};{c['id']}", "ghe_tre_lech", "tb", "Bài 1",
                             f"trẻ seat={at.get('seat')} trong ghế trẻ seat={c['attributes'].get('seat')}")
        for c in ghe_tre:
            s = c.get("attributes", {}).get("seat")
            if not any(a.get("attributes", {}).get("age") == "child" and a.get("attributes", {}).get("seat") == s
                       for a in nguoi):
                flag("oms", img, f"ann={c['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"ghế trẻ {s} không có trẻ: ghế trống hay thiếu nhãn trẻ? mở ảnh")

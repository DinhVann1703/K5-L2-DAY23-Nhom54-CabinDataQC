"""qc_dms.py — TODO-3 (sự kiện ↔ nhãn frame), TODO-4 (EAR theo từng clip) và MAR/kịch bản (+).

Phụ trách giải thích và kiểm thử: Giang. Viết có hỗ trợ trợ lý AI.
"""
import statistics

from cabin_chuan import GIA_TRI, SO_FRAME_TOI_THIEU, ear_mat, mar, runs

# Nhãn frame ứng với từng sự kiện: (cột, giá trị)
COT_SU_KIEN = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}


def _su_kien_hop_le(L, clip, ca_dao=False):
    """Sự kiện có start <= end. ca_dao=True: lấy cả dòng đảo (đã bị cờ end_nho_hon_start)
    theo khoảng [min, max] để tính độ phủ, tránh cờ "thiếu sự kiện" trùng một lỗi gốc."""
    out = []
    for e in L["events"].get(clip, []):
        s, t = int(e["start"]), int(e["end"])
        if t >= s:
            out.append((e, s, t))
        elif ca_dao:
            out.append((e, t, s))
    return out


def _gop(dsach):
    out = []
    for f in sorted(set(dsach)):
        if out and f - out[-1][1] <= 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


def su_kien_vs_frame(L, flag):
    """TODO-3."""
    for clip, frames in L["frames"].items():
        so = {int(r["frame"]): r for r in frames}
        n = max(so) + 1 if so else 0
        evs = _su_kien_hop_le(L, clip)
        evs_phu = _su_kien_hop_le(L, clip, ca_dao=True)

        # a) mỗi sự kiện phải khớp nhãn frame bên trong
        for e, s, t in evs:
            ten = e["event"]
            if ten not in COT_SU_KIEN:
                continue
            cot, gt = COT_SU_KIEN[ten]
            if t - s + 1 < SO_FRAME_TOI_THIEU[ten]:
                continue                      # đã cờ su_kien_qua_ngan, không cờ trùng
            trong = [so[f] for f in range(s, t + 1) if f in so]
            if not trong:
                continue
            if ten == "eyes_closed":
                mo = [int(r["frame"]) for r in trong if r["eye"] == "open"]
                if mo:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed có {len(mo)} frame eye=open")
            else:
                khop = sum(r[cot] == gt for r in trong)
                if khop * 2 < len(trong):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: {ten} chỉ {khop}/{len(trong)} frame {cot}={gt}")

        # b) đoạn nhãn đủ dài mà thiếu sự kiện cùng loại phủ ít nhất một nửa
        for ten, (cot, gt) in COT_SU_KIEN.items():
            day = [so.get(i, {}).get(cot) == gt for i in range(n)]
            for s, t in runs(day):
                dai = t - s + 1
                if dai < SO_FRAME_TOI_THIEU[ten]:
                    continue
                phu = 0
                for e, es, et in evs_phu:
                    if e["event"] == ten:
                        phu = max(phu, min(t, et) - max(s, es) + 1)
                if phu * 2 < dai:
                    flag("dms", clip, f"{s}-{t}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {dai} frame nhưng không có sự kiện {ten}")

        # c) nhãn frame ngoài tập giá trị
        for cot, gts in GIA_TRI.items():
            sai = [int(r["frame"]) for r in frames if r.get(cot, "") not in gts]
            for s, t in _gop(sai):
                vd = so[s].get(cot, "")
                flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "tb", "DMS",
                     f"{cot}='{vd}' không thuộc {gts}")

        # d) hai sự kiện cùng loại chồng nhau
        for i, (e1, s1, t1) in enumerate(evs):
            for e2, s2, t2 in evs[i + 1:]:
                if e1["event"] == e2["event"] and s1 <= t2 and s2 <= t1:
                    flag("dms", clip, f"{max(s1, s2)}-{min(t1, t2)}", "chong_lan", "tb", "DMS",
                         f"dòng {e1['row']} và {e2['row']}: {e1['event']} chồng nhau")


def ear_vs_nhan(L, flag, diem_dung_duoc):
    """TODO-4. Ngưỡng theo từng clip: 45% trung vị EAR lúc eye=open của chính clip."""
    for clip, frames in L["frames"].items():
        for mat in ("mattrai", "matphai"):
            ear = {}
            for r in frames:
                f = int(r["frame"])
                ear[f] = ear_mat(diem_dung_duoc(L, clip, f), mat)
            mo = [ear[int(r["frame"])] for r in frames if r["eye"] == "open" and ear[int(r["frame"])] is not None]
            if len(mo) < 10:
                continue
            muc_mo = statistics.median(mo)
            nguong = 0.45 * muc_mo
            n = max(ear) + 1
            nhan = {int(r["frame"]): r["eye"] for r in frames}
            day = [nhan.get(i) == "open" and ear.get(i) is not None and ear[i] < nguong for i in range(n)]
            for s, t in runs(day):
                if t - s + 1 >= 5:
                    flag("dms", clip, f"{s}-{t}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                         f"{mat}: eye=open nhưng EAR < {nguong:.3f} (45% trung vị mở {muc_mo:.3f}), {t-s+1} frame")


def mar_kich_ban(L, flag, diem_dung_duoc):
    """(+) MAR cao >= 10 frame mà mouth không phải yawn."""
    for clip, frames in L["frames"].items():
        m = {int(r["frame"]): mar(diem_dung_duoc(L, clip, int(r["frame"]))) for r in frames}
        dong = [v for r in frames if r["mouth"] == "closed" for v in [m[int(r["frame"])]] if v is not None]
        if len(dong) >= 10:
            nen = statistics.median(dong)
            nguong = max(0.35, 3 * nen)
            mouth = {int(r["frame"]): r["mouth"] for r in frames}
            n = max(m) + 1
            day = [m.get(i) is not None and m[i] > nguong and mouth.get(i) not in ("yawn", "occluded") for i in range(n)]
            for s, t in runs(day):
                if t - s + 1 >= 10:
                    flag("dms", clip, f"{s}-{t}", "mar_vs_nhan", "tb", "DMS × Bài 3",
                         f"MAR > {nguong:.2f} trong {t-s+1} frame nhưng mouth không phải yawn")
    # Lệch kịch bản (lech_kich_ban) đã thử trên lô luyện: 3/3 cờ chỉ là hệ quả của lỗi sự kiện
    # đã có cờ riêng (sự kiện đảo, lệch, thiếu), nên không bật để giữ precision.

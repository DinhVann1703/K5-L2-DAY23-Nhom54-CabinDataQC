"""Thử quy tắc phiếu đồng ý (TODO-1) do trợ lý AI viết: 5 ca sai phải ra 5 cờ, 5 ca đúng ra 0 cờ.
Xem ket-qua/prompt_ai.md."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import qc_hoso

COT = "consent_id,person_id,muc_dich,du_lieu,thoi_han,rut_lai,lien_he,don_vi,nguoi_tick,trang_thai".split(",")


def P(cid, pid, tick="1,1,1,1,1,1", ai="nguoi_tham_gia", tt="hieu_luc"):
    return dict(zip(COT, [cid, pid, *tick.split(","), ai, tt]))


def M(f, pid, src, cid):
    return dict(file=f, person_id=pid, source=src, consent_id=cid, ghi_chu="")


PHIEU = {p["consent_id"]: p for p in [P("C1", "P1"), P("C2", "P2"), P("C3", "P3"),
                                      P("C4", "P4", tt="da_rut"), P("C5", "P5", tick="1,1,1,0,1,1")]}
SAI = [M("sai_1.mp4", "P9", "real", ""), M("sai_2.mp4", "P1", "real", "C99"), M("sai_3.mp4", "P2", "real", "C1"),
       M("sai_4.mp4", "P4", "real", "C4"), M("sai_5.mp4", "P5", "real", "C5")]
DUNG = [M("dung_1.mp4", "P1", "real", "C1"), M("dung_2.mp4", "P2", "real", "C2"), M("dung_3.mp4", "P3", "real", "C3"),
        M("dung_4.png", "SYN-1", "synth", ""), M("dung_5.png", "SYN-2", "synth", "")]


def chay(ds):
    out = []
    qc_hoso.phieu({"manifest": ds, "phieu": PHIEU}, lambda *a: out.append(a))
    return out


class QuyTacPhieu(unittest.TestCase):
    def test_5_ca_sai_ra_5_co(self):
        co = chay(SAI)
        self.assertEqual(len(co), 5)
        self.assertEqual([c[3] for c in co], ["thieu_phieu", "phieu_khong_ton_tai", "phieu_sai_nguoi",
                                              "phieu_khong_hop_le", "phieu_khong_hop_le"])

    def test_5_ca_dung_ra_0_co(self):
        self.assertEqual(chay(DUNG), [])


if __name__ == "__main__":
    unittest.main()

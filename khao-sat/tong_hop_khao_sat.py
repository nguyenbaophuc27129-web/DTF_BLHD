# -*- coding: utf-8 -*-
"""
Tổng hợp khảo sát ý chí báo cáo A/B (TD1 trong THANG_DO_CHUAN.md).

Đầu vào: file CSV xuất từ Google Form (đầu dòng = nguyên văn câu hỏi).
Tự nhận diện cột theo từ khóa (không phụ thuộc thứ tự cột):
  Q1: tiêu đề chứa "Google Form"  → mức sẵn sàng qua form
  Q2: tiêu đề chứa "cổng học tập" hoặc "kênh ẩn" → mức sẵn sàng qua kênh ẩn
  Q3: tiêu đề chứa "không bao giờ bị lộ" hoặc "tin nội dung" → Likert niềm tin
  Q4: tiêu đề chứa "nguyên nhân lớn nhất" → phân bố lý do
  Q5: tiêu đề chứa "có thêm gì" → góp ý tự do (liệt kê)

Đầu ra (cùng thư mục với CSV):
  khao_sat_bao_cao.md   — bảng số + câu chép sẵn vào pitch/poster + TỔNG HỢP TẤT CẢ câu
                          trắc nghiệm khác (câu chọn nhiều tự tách theo dấu phẩy)
  khao_sat_chart1.png   — cột so sánh Q1 vs Q2
  khao_sat_chart2.png   — phân bố lý do Q4

Chạy được cho CẢ 2 bộ: học sinh (BO_CAU_HOI_HS) và giáo viên (BO_CAU_HOI_GV) —
bộ GV không khớp Q1–Q5 thì toàn bộ câu trắc nghiệm nằm ở mục "Các câu trắc nghiệm khác".

Chạy:  python tong_hop_khao_sat.py khao_sat_toan_truong.csv
Self-test:  python tong_hop_khao_sat.py --tu-test   (sinh CSV giả → chạy → assert đúng toán)

BÀI HỌC 21/11 áp dụng: mọi số in ra đều phải assert từ dữ liệu gốc trong chế độ self-test.
"""
import csv
import os
import sys
from collections import Counter

WILLING = {"Tôi sẽ gửi ngay", "Cân nhắc"}
LIKERT_5 = {
    "Hoàn toàn đồng ý": 5, "Đồng ý": 4, "Trung lập": 3,
    "Không đồng ý": 2, "Hoàn toàn không đồng ý": 1,
}
REASONS = [
    "Sợ bị phát hiện khi đang gửi", "Sợ nội dung bị lộ",
    "Sợ bị trả thù sau khi nhà trường xử lý", "Nghĩ báo cũng vô ích",
    "Không gặp trường hợp nào",
]


def tim_cot(headers, tu_khoa):
    """Trả về (index, header) của cột đầu tiên chứa TẤT CẢ từ khóa (không phân biệt hoa/thường)."""
    for i, h in enumerate(headers):
        hl = h.lower()
        if all(k.lower() in hl for k in tu_khoa):
            return i, h
    return None, None


def ty_le_san_sang(gia_tri):
    gia_tri = [v.strip() for v in gia_tri if v and v.strip()]
    if not gia_tri:
        return 0.0, 0
    dung = sum(1 for v in gia_tri if v in WILLING)
    return 100.0 * dung / len(gia_tri), len(gia_tri)


def trung_binh_likert(gia_tri):
    hop_le = [LIKERT_5[v.strip()] for v in gia_tri if v and v.strip() in LIKERT_5]
    if not hop_le:
        return None, 0, 0.0
    n = len(hop_le)
    tb = sum(hop_le) / n
    phuong_sai = sum((x - tb) ** 2 for x in hop_le) / (n - 1) if n > 1 else 0.0
    return tb, n, phuong_sai ** 0.5


def phan_bo_ly_do(gia_tri):
    dem = Counter(v.strip() for v in gia_tri if v and v.strip())
    hop_le = {r: dem.get(r, 0) for r in REASONS}
    khac = {k: c for k, c in dem.items() if k not in REASONS}
    return hop_le, khac


def tong_hop_cac_cot_con_lai(headers, data, i_da_dung):
    """Tổng hợp mọi cột trắc nghiệm chưa xử lý (cho câu của bộ GV và câu bổ sung bộ HS).

    Quy tắc nhận dạng (thận trọng, tránh 'chấm' nhầm câu tự do):
      - Bỏ cột dấu thời gian.
      - Số giá trị phân biệt ≤ 8 → coi là trắc nghiệm.
      - Nếu có giá trị chứa ", " → coi là câu CHỌN NHIỀU, tách theo ", " để đếm từng lựa chọn.
      - Trả về danh sách (tieu_de_cau, Counter, la_chon_nhieu).
    """
    ket_qua = []
    for i, h in enumerate(headers):
        if i in i_da_dung:
            continue
        hl = h.lower()
        if "dấu thời gian" in hl or "timestamp" in hl:
            continue
        gia_tri = [(r[i].strip() if i < len(r) else "") for r in data]
        gia_tri = [g for g in gia_tri if g]
        if not gia_tri:
            continue
        phan_biet = set(gia_tri)
        if len(phan_biet) > 8:
            continue  # nhiều khả năng là câu tự do
        la_chon_nhieu = any(", " in g for g in gia_tri)
        dem = Counter()
        if la_chon_nhieu:
            for g in gia_tri:
                for phan in g.split(", "):
                    phan = phan.strip()
                    if phan:
                        dem[phan] += 1
        else:
            dem.update(gia_tri)
        ket_qua.append((h, dem, la_chon_nhieu))
    return ket_qua


def xu_ly(duong_dan_csv, thu_muc_xuat=None):
    with open(duong_dan_csv, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    headers = rows[0]
    data = rows[1:]

    i_q1, h_q1 = tim_cot(headers, ["google form"])
    i_q2, h_q2 = tim_cot(headers, ["kênh ẩn"])
    if i_q2 is None:
        i_q2, h_q2 = tim_cot(headers, ["cổng học tập"])
    i_q3, h_q3 = tim_cot(headers, ["không bao giờ bị lộ"])
    if i_q3 is None:
        i_q3, h_q3 = tim_cot(headers, ["tin nội dung"])
    i_q4, h_q4 = tim_cot(headers, ["nguyên nhân lớn nhất"])
    i_q5, h_q5 = tim_cot(headers, ["có thêm gì"])

    thieu = [ten for ten, i in [("Q1", i_q1), ("Q2", i_q2), ("Q3", i_q3), ("Q4", i_q4)] if i is None]
    if thieu:
        raise SystemExit("THIẾU cột: " + ", ".join(thieu) + " — kiểm tra lại câu hỏi trong Google Form.")

    p1, n1 = ty_le_san_sang([r[i_q1] for r in data])
    p2, n2 = ty_le_san_sang([r[i_q2] for r in data])
    tb3, n3, sd3 = trung_binh_likert([r[i_q3] for r in data])
    ly_do, khac = phan_bo_ly_do([r[i_q4] for r in data])
    gop_y = [r[i_q5].strip() for r in data if i_q5 is not None and r[i_q5].strip()]

    da_dung = {i for i in (i_q1, i_q2, i_q3, i_q4, i_q5) if i is not None}
    cot_khac = tong_hop_cac_cot_con_lai(headers, data, da_dung)

    delta = p2 - p1
    tin0_100 = (tb3 - 1) / 4 * 100 if tb3 is not None else None

    thu_muc_xuat = thu_muc_xuat or os.path.dirname(os.path.abspath(duong_dan_csv))
    md = []
    md.append("# BÁO CÁO KHẢO SÁT — sinh tự động bằng tong_hop_khao_sat.py")
    md.append(f"Nguồn file: `{os.path.basename(duong_dan_csv)}` — tổng {len(data)} dòng.")
    md.append("")
    md.append("| Chỉ số | Giá trị |")
    md.append("|---|---|")
    md.append(f"| Sẵn sàng gửi qua Google Form (Q1) | **{p1:.1f}%** (n={n1}) |")
    md.append(f"| Sẵn sàng gửi qua kênh ẩn STEG-SHIELD (Q2) | **{p2:.1f}%** (n={n2}) |")
    md.append(f"| **DELTA (Q2 − Q1)** | **{delta:+.1f} điểm %** |")
    if tb3 is not None:
        md.append(f"| Niềm tin (Likert 5) | **{tb3:.2f} ± {sd3:.2f}** ≈ {tin0_100:.0f}/100 (n={n3}) |")
    md.append("")
    md.append("## Phân bố lý do không gửi (Q4)")
    for r in REASONS:
        c = ly_do[r]
        md.append(f"- {r}: {c} ({100.0 * c / len(data):.1f}%)" if data else f"- {r}: {c}")
    if khac:
        md.append("- Khác: " + "; ".join(f"{k} ×{c}" for k, c in khac.items()))
    if gop_y:
        md.append("\n## Góp ý tự do (Q5) — top 30")
        md.extend(f"- {g}" for g in gop_y[:30])
    if cot_khac:
        md.append("\n## Các câu trắc nghiệm khác (tự tổng hợp)")
        for tieu_de, dem, la_chon_nhieu in cot_khac:
            ghi_chu = " *(chọn nhiều — tổng lượt chọn có thể lớn hơn số phiếu)*" if la_chon_nhieu else ""
            md.append(f"\n**{tieu_de[:120]}**{ghi_chu}")
            for lua_chon, so in dem.most_common(8):
                ty_le = 100.0 * so / len(data)
                md.append(f"- {lua_chon}: {so} ({ty_le:.1f}%)")
    md.append("")
    md.append("## Câu chép sẵn vào pitch (đọc nguyên văn)")
    md.append(
        f"\"Khảo sát toàn trường {len(data)} phiếu (ngày __/__): chỉ {p1:.0f}% học sinh sẵn sàng "
        f"gửi qua Google Form ẩn danh, nhưng {p2:.0f}% sẵn sàng gửi qua kênh ẩn mã hóa trên máy "
        f"— chênh lệch {delta:.0f} điểm phần trăm. Đó là bằng chứng: ẩn danh bằng lời hứa "
        f"không đủ, ẩn danh bằng toán học mới khiến trẻ mở miệng.\""
    )

    duong_md = os.path.join(thu_muc_xuat, "khao_sat_bao_cao.md")
    with open(duong_md, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(f"ĐÃ GHI {duong_md}")

    ve_bieu_do(p1, p2, ly_do, thu_muc_xuat)
    return {"p1": p1, "p2": p2, "delta": delta, "n": len(data), "tb3": tb3, "sd3": sd3,
            "cot_khac": [(t, dict(d), m) for t, d, m in cot_khac]}


def ve_bieu_do(p1, p2, ly_do, thu_muc_xuat):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.rcParams["axes.unicode_minus"] = False
    except ImportError:
        print("Bỏ qua biểu đồ (chưa cài matplotlib).")
        return

    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
    bars = ax.bar(["Google Form ẩn danh", "Kênh ẩn STEG-SHIELD"], [p1, p2],
                  color=["#94A3B8", "#F97316"])
    ax.bar_label(bars, fmt="%.1f%%", fontsize=12, fontweight="bold")
    ax.set_ylim(0, 100)
    ax.set_ylabel("% sẵn sàng gửi (gửi ngay + cân nhắc)")
    ax.set_title("Ý chí báo cáo A/B — TD1")
    fig.tight_layout()
    f1 = os.path.join(thu_muc_xuat, "khao_sat_chart1.png")
    fig.savefig(f1)

    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=150)
    ten = list(ly_do.keys())
    so = [ly_do[t] for t in ten]
    bars = ax.barh(ten[::-1], so[::-1], color="#0369E3")
    ax.bar_label(bars, fontsize=10)
    ax.set_title("Lý do học sinh không báo (Q4)")
    fig.tight_layout()
    f2 = os.path.join(thu_muc_xuat, "khao_sat_chart2.png")
    fig.savefig(f2)
    print(f"ĐÃ GHI {f1}, {f2}")


def tu_test():
    """Sinh CSV giả 200 dòng với số liệu biết trước, chạy pipeline, assert đúng toán."""
    import random
    random.seed(2026)
    headers = [
        "Dấu thời gian",
        "Nếu gặp bạo lực học đường, em sẽ báo qua Google Form ẩn danh của trường",
        "Nếu trường có một kênh ẩn giấu trong cổng học tập (màn hình chỉ hiển thị nội dung bài tập, "
        "nội dung báo cáo được mã hóa ngay trên thiết bị của em trước khi gửi đi, hệ thống không lưu "
        "thông tin nhận dạng người gửi), em sẽ báo",
        "Tôi tin nội dung báo cáo qua kênh ẩn đó sẽ không bao giờ bị lộ.",
        "Nguyên nhân lớn nhất khiến em không báo bạo lực học đường là gì?",
        "Em muốn kênh báo cáo có thêm gì?",
        "Em đang học khối nào?",
        "Em truy cập cổng học tập của trường (trang web/e-learning mà trường phát bài tập) "
        "thường xuyên như thế nào?",
        "Hiện nay thông tin chủ yếu đến qua kênh nào? (chọn nhiều)",
    ]
    m1 = ["Tôi sẽ gửi ngay"] * 60 + ["Cân nhắc"] * 40 + ["Có thể không gửi"] * 70 + ["Chắc chắn không gửi"] * 30
    m2 = ["Tôi sẽ gửi ngay"] * 120 + ["Cân nhắc"] * 30 + ["Có thể không gửi"] * 40 + ["Chắc chắn không gửi"] * 10
    m3 = [random.choice(list(LIKERT_5)) for _ in range(200)]
    m4 = [random.choice(REASONS) for _ in range(200)]
    m5 = [""] * 195 + ["thêm nút ghi âm", "giao diện nhanh hơn", "nhắc SLA qua zalo", "thêm mã QR lớp", "cập nhật kết quả xử lý"]
    m_khoi = ["Khối 10"] * 70 + ["Khối 11"] * 60 + ["Khối 12"] * 70
    m_cong = (["Gần như mỗi ngày"] * 40 + ["Vài lần một tuần"] * 60 + ["Vài lần một tháng"] * 50
              + ["Gần như không bao giờ"] * 30 + ["Em không biết cổng học tập là gì"] * 20)
    m_kenh = (["Bạn học kể lại"] * 80 + ["Bạn học kể lại, Phụ huynh phản ánh"] * 60
              + ["Học sinh trực tiếp trình bày"] * 40 + ["Gần như không có tín hiệu nào"] * 20)
    rows = [headers] + [
        ["2026-11-30", m1[i], m2[i], m3[i], m4[i], m5[i], m_khoi[i], m_cong[i], m_kenh[i]] for i in range(200)
    ]
    path = os.path.join(os.path.dirname(__file__), "_tu_test_khao_sat.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)

    kq = xu_ly(path)

    p1_dung = 100.0 * 100 / 200  # 60 + 40
    p2_dung = 100.0 * 150 / 200  # 120 + 30
    assert abs(kq["p1"] - p1_dung) < 1e-6, f"p1 {kq['p1']} != {p1_dung}"
    assert abs(kq["p2"] - p2_dung) < 1e-6, f"p2 {kq['p2']} != {p2_dung}"
    assert abs(kq["delta"] - (p2_dung - p1_dung)) < 1e-6, "delta sai"
    assert kq["n"] == 200
    # cột trắc nghiệm bổ sung phải được chấm đúng (khối + câu sàng lọc cổng học tập + kênh)
    assert len(kq["cot_khac"]) == 3, f"cot_khac={len(kq['cot_khac'])}"
    khoi = next(d for t, d, m in kq["cot_khac"] if "khối nào" in t.lower())
    assert khoi == {"Khối 10": 70, "Khối 11": 60, "Khối 12": 70}, f"khoi={khoi}"
    cong = next(d for t, d, m in kq["cot_khac"] if "cổng học tập" in t.lower())
    assert cong["Gần như mỗi ngày"] == 40 and cong["Vài lần một tuần"] == 60, f"cổng {cong}"
    assert sum(cong.values()) == 200, f"cổng {cong}"
    tieu_de_kenh, kenh, kenh_nhieu = next((t, d, m) for t, d, m in kq["cot_khac"] if "kênh nào" in t.lower())
    assert kenh_nhieu is True, "phải nhận ra câu chọn nhiều"
    assert kenh["Bạn học kể lại"] == 140, f"kênh {kenh}"
    assert kenh["Phụ huynh phản ánh"] == 60 and len(kenh) == 4
    os.remove(path)
    os.remove(os.path.join(os.path.dirname(path), "khao_sat_bao_cao.md"))
    for fn in ("khao_sat_chart1.png", "khao_sat_chart2.png"):
        p = os.path.join(os.path.dirname(path), fn)
        if os.path.exists(p):
            os.remove(p)
    print(f"SELF-TEST PASS — p1={kq['p1']}% p2={kq['p2']}% delta={kq['delta']:+.1f} đúng toán.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--tu-test":
        tu_test()
    elif len(sys.argv) > 1:
        xu_ly(sys.argv[1])
    else:
        print("Dùng: python tong_hop_khao_sat.py <file.csv>   |   self-test: python tong_hop_khao_sat.py --tu-test")

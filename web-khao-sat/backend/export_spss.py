# -*- coding: utf-8 -*-
"""
Xuất dữ liệu khảo sát cho SPSS/R — 5 định dạng, tất cả trả về io.BytesIO
(không ghi disk; main.py bọc StreamingResponse).

Wide table (1 dòng/phiếu):
  - single/likert5: mã số option = index + 1 (trống = missing '.')
  - GV03_KENH (chọn nhiều): one-hot GV03_1..GV03_6 (định dạng multiple-response SPSS)
  - freetext: chuỗi nguyên văn

Đường chính khi MÁY KHÔNG CÓ pyreadstat (đã xác minh Python 3.13.7 máy này
không import được): CSV (utf-8-sig, BOM cho Excel mở tiếng Việt đúng) +
.sps syntax (GET DATA /TYPE=TXT) — .sps LUÔN hoạt động, SPSS tự đọc lại CSV.
File .sav chỉ có khi pip install -r requirements-export.txt thành công.
"""
from __future__ import annotations

import csv
import io

from .survey_config import ALL_QUESTIONS, FORM_VERSION, GV_QUESTIONS, HS_QUESTIONS

try:
    import pyreadstat  # type: ignore
    HAS_PYREADSTAT = True
except ImportError:
    pyreadstat = None  # type: ignore[assignment]
    HAS_PYREADSTAT = False

MULTI_CODES = {"GV03_KENH"}
MULTI_SPLIT_COLS = {q["code"]: len(q["options"])
                    for q in GV_QUESTIONS if q["code"] in MULTI_CODES}

# Nhãn biến (bỏ dấu hỏi bảng mã khó chịu SPSS vẫn giữ tiếng Việt tốt khi UTF-8,
# nhưng cắt ở 220 ký tự để an toàn độ dài label SPSS cũ)
_LABEL_LIMIT = 220


def _shorten(s: str, limit: int = _LABEL_LIMIT) -> str:
    return s if len(s) <= limit else s[: limit - 1] + "…"


def _multi_selected(chosen: list, idx: int) -> bool:
    """Câu multiselect: có chọn option tại vị trí idx (theo thứ tự config) không."""
    q = next(q for q in GV_QUESTIONS if q["code"] == "GV03_KENH")
    if not (0 <= idx < len(q["options"])):
        return False
    return q["options"][idx] in chosen


def _rows_and_meta(responses: list[dict]) -> tuple[list[dict], list[dict]]:
    """Chuyển phiếu JSON → wide rows + meta biến.

    Mỗi meta: {code, label, kind ('num'|'str'), values ({mã số: option} cho single/likert)}.
    """
    cols: list[dict] = []
    for q in HS_QUESTIONS + GV_QUESTIONS:
        if q["code"] in MULTI_SPLIT_COLS:
            for i in range(MULTI_SPLIT_COLS[q["code"]]):
                cols.append({
                    # Tên biến one-hot GV03_1..GV03_6 (plan SPSS multiple-response);
                    # "src" trỏ về mã câu gốc trong answers để lấy dữ liệu.
                    "code": f"GV03_{i + 1}",
                    "src": q["code"],
                    "label": _shorten(f'{q["text"]} — {q["options"][i]}'),
                    "kind": "num",
                    "values": {1: "Được chọn", 0: "Không"},
                })
        elif q["type"] == "freetext":
            cols.append({"code": q["code"], "label": _shorten(q["text"]),
                         "kind": "str", "values": None})
        else:
            cols.append({
                "code": q["code"], "label": _shorten(q["text"]), "kind": "num",
                "values": {i + 1: opt for i, opt in enumerate(q["options"])},
            })
    rows: list[dict] = []
    for r in sorted(responses, key=lambda x: str(x.get("created_at"))):
        created = r.get("created_at")
        ngay = created.strftime("%Y-%m-%d") if hasattr(created, "strftime") else str(created or "")
        row: dict = {
            "id": len(rows) + 1,
            "role": 1 if r.get("role") == "hs" else 2,
            "ngay": ngay,
        }
        ans = r.get("answers") or {}
        for c in cols:
            code = c["code"]
            if "src" in c:  # cột one-hot của câu multiselect
                chosen = ans.get(c["src"]) or []
                idx = int(code.rsplit("_", 1)[1]) - 1
                row[code] = 1 if _multi_selected(chosen, idx) else 0
                continue
            v = ans.get(code)
            if c["kind"] == "str":
                row[code] = v if isinstance(v, str) else ""
                continue
            # mã số option = index + 1; missing → None (xuất CSV = ô trống)
            opts = c.get("values") or {}
            by_opt = {opt: num for num, opt in opts.items()}
            row[code] = by_opt.get(v) if isinstance(v, str) else None
        rows.append(row)
    return rows, cols


def _meta_rows(rows: list[dict], cols: list[dict]) -> tuple[list[str], list[list]]:
    headers = ["id", "role", "ngay"] + [c["code"] for c in cols]
    body = [[row.get(h, "") for h in headers] for row in rows]
    return headers, body


# ---------------------------------------------------------------------------
# Exporter 1/5: SPSS .sav (OPTIONAL — cần pyreadstat)
# ---------------------------------------------------------------------------
def export_sav(responses: list[dict]) -> io.BytesIO:
    """Ghi .sav vào BytesIO. Ngoại lệ RuntimeError nếu thiếu pyreadstat
    (main.py đổi thành 503 trỏ sang CSV + .sps)."""
    if not HAS_PYREADSTAT:
        raise RuntimeError(
            "pyreadstat chua cai — dung export CSV + export SPS (luon hoat dong), "
            "hoac: pip install -r requirements-export.txt"
        )
    rows, cols = _rows_and_meta(responses)
    headers, body = _meta_rows(rows, cols)
    import pandas as pd

    df = pd.DataFrame(body, columns=headers)
    variable_labels = {
        "id": "STT phieu",
        "role": "Nhom phieu (1=HS, 2=GV)",
        "ngay": "Ngay nop (UTC+7)",
    }
    value_labels: dict[str, dict] = {"role": {1: "Học sinh", 2: "Giáo viên"}}
    for c in cols:
        variable_labels[c["code"]] = _shorten(c["label"], 120)
        if c.get("values"):
            value_labels[c["code"]] = {int(k): v for k, v in c["values"].items()}
    buf = io.BytesIO()
    pyreadstat.write_sav(
        df, buf,
        file_label=f"Khao sat STEG-SHIELD ban {FORM_VERSION}",
        variable_labels=variable_labels,
        variable_value_labels=value_labels,
    )
    buf.seek(0)
    return buf


# ---------------------------------------------------------------------------
# Exporter 2/5: CSV utf-8-sig (BOM cho Excel; SPSS đọc qua .sps vẫn parse được
# vì BOM nằm ở header row → GET DATA dùng FIRSTCASE=2)
# ---------------------------------------------------------------------------
def export_csv(responses: list[dict]) -> io.BytesIO:
    rows, cols = _rows_and_meta(responses)
    headers, body = _meta_rows(rows, cols)
    sio = io.StringIO()
    writer = csv.writer(sio)
    writer.writerow(headers)
    writer.writerows(body)
    buf = io.BytesIO()
    buf.write(sio.getvalue().encode("utf-8-sig"))  # BOM đầu file cho Excel
    buf.seek(0)
    return buf


# ---------------------------------------------------------------------------
# Exporter 3/5: Codebook markdown
# ---------------------------------------------------------------------------
def export_codebook(responses: list[dict]) -> io.BytesIO:
    rows, cols = _rows_and_meta(responses)
    n = len(rows)
    md: list[str] = [
        "# CODEBOOK — Khảo sát STEG-SHIELD (bản " + FORM_VERSION + ")",
        "",
        f"- Số phiếu: **{n}** (missing toàn cột khi n=0)",
        "- Mã số biến: option thứ `k` trong config → giá trị `k`; bỏ trống = missing",
        "- GV03_KENH (chọn nhiều) tách one-hot `GV03_1..GV03_6`: 1=được chọn, 0=không",
        "- `role`: 1=Học sinh, 2=Giáo viên · `ngay`: ngày nộp theo UTC+7",
        "",
    ]
    md += ["| Biến | Kiểu | Nhãn | Giá trị |", "|---|---|---|---|"]
    md.append("| id | num | STT phiếu | 1..n |")
    md.append("| role | num | Nhóm phiếu | 1=Học sinh · 2=Giáo viên |")
    md.append("| ngay | str | Ngày nộp (UTC+7) | YYYY-MM-DD |")
    for c in cols:
        if c["kind"] == "str":
            gt = "chuỗi tự do (≤2000 ký tự)"
        elif c["code"].startswith("GV03_"):
            gt = "0=Không · 1=Được chọn (one-hot)"
        else:
            gt = " · ".join(f"{k}={v}" for k, v in c["values"].items())
        md.append(f"| {c['code']} | {c['kind']} | {_md_escape(c['label'])} | {gt} |")
    md += ["", "## Thống kê mô tả kèm (n, missing)", ""]
    md += ["| Biến | n phản hồi | missing |", "|---|---|---|"]
    md.append(f"| id | {n} | 0 |")
    for c in cols:
        if c["code"].startswith("GV03_"):
            continue  # one-hot cùng n với GV03_KENH
        filled = sum(1 for r in rows
                     if r.get(c["code"]) not in (None, ""))
        md.append(f"| {c['code']} | {filled} | {n - filled} |")
    buf = io.BytesIO()
    buf.write("\n".join(md).encode("utf-8"))
    buf.seek(0)
    return buf


def _md_escape(s: str) -> str:
    return s.replace("|", "\\|")


# ---------------------------------------------------------------------------
# Exporter 4/5: analysis.R — kiểm định thật (Delta, chisq, t.test)
# ---------------------------------------------------------------------------
def export_analysis_r(responses: list[dict]) -> io.BytesIO:
    """Script R đọc CSV (UTF-8-BOM) rồi chạy: prop.test Delta A/B,
    chisq.test khối×chứng kiến, t.test niềm tin theo khối, descriptives kèm n."""
    script = f'''# analysis.R — kiểm định thống kê khảo sát STEG-SHIELD (bản {FORM_VERSION})
# Sinh tự động bởi web-khao-sat/export_spss.py — KHÔNG sửa tay khi tái xuất.
# Chạy: mở RStudio → setwd() tới thư mục chứa khao_sat_raw.csv → source('analysis.R')
# Yêu cầu: khao_sat_raw.csv (nút "CSV" trong dashboard, utf-8-sig)

dat <- read.csv("khao_sat_raw.csv", fileEncoding = "UTF-8-BOM")
cat("n =", nrow(dat), "(HS:", sum(dat$role == 1), "| GV:", sum(dat$role == 2), ")\\n\\n")

## 1. ĐÒN CHỐT DELTA — prop.test so sánh 2 tỷ lệ (ý nghĩa thống kê của Delta)
##   H0: p(Form) = p(Kênh ẩn)  —  H1: hai tỷ lệ khác nhau
willing <- c("Tôi sẽ gửi ngay", "Cân nhắc")  # tham chiếu mã số: option 1-2 của HS04/HS05
# Mã số trong CSV: option thứ k = giá trị k. Sẵn sàng = 1 (gửi ngay) hoặc 2 (cân nhắc).
a <- dat$HS04_FORM[dat$role == 1 & !is.na(dat$HS04_FORM)]
b <- dat$HS05_KENH[dat$role == 1 & !is.na(dat$HS05_KENH)]
ok_a <- a %in% c(1, 2); ok_b <- b %in% c(1, 2)
p_a <- mean(a[ok_a] %in% c(1, 2)); p_b <- mean(b[ok_b] %in% c(1, 2))
cat(sprintf("%% sẵn sàng Google Form (cánh A) = %.1f%% (n=%d)\\n", 100 * p_a, sum(ok_a)))
cat(sprintf("%% sẵn sàng kênh ẩn     (cánh B) = %.1f%% (n=%d)\\n", 100 * p_b, sum(ok_b)))
cat(sprintf("DELTA = %+.1f điểm %%\\n\\n", 100 * (p_b - p_a)))
pt <- prop.test(c(sum(b[ok_b] %in% c(1, 2)), sum(a[ok_a] %in% c(1, 2))),
                c(sum(ok_b), sum(ok_a)), correct = FALSE)
print(pt)
cat("Kết luận:", ifelse(pt$p.value < 0.05,
    "Delta CÓ ý nghĩa thống kê (p < 0,05) — chênh lệch A/B không do ngẫu nhiên.",
    "Delta CHƯA đạt ý nghĩa thống kê (p ≥ 0,05) — cẩn thận khi nói trong pitch.\\n\\n"))

## 2. CHI-SQUARE — Khối (HS01) × Chứng kiến bạo lực (HS03)
##   H0: tỷ lệ từng chứng kiến độc lập với khối
tab <- table(dat$HS01_KHOI[dat$role == 1], dat$HS03_CHUNG[dat$role == 1])
tab <- tab[rowSums(tab) > 0, colSums(tab) > 0, drop = FALSE]
cat("\\nBảng khối × chứng kiến:\\n"); print(tab)
if (nrow(tab) >= 2 && ncol(tab) >= 2) {{
  ct <- chisq.test(tab)
  print(ct)
  cat("Kết luận:", ifelse(ct$p.value < 0.05,
      "Mức độ chứng kiến KHÁC NHAU theo khối (p < 0,05).\\n\\n",
      "Không phát hiện khác biệt theo khối (p ≥ 0,05).\\n\\n"))
}} else cat("Không đủ dữ liệu để chi-square.\\n\\n")

## 3. T-TEST — Niềm tin (HS06, thang 5) theo cặp khối liên tiếp (10 vs 11 làm ví dụ)
t10 <- dat$HS06_TIN[dat$role == 1 & dat$HS01_KHOI == 1 & !is.na(dat$HS06_TIN)]
t11 <- dat$HS06_TIN[dat$role == 1 & dat$HS01_KHOI == 2 & !is.na(dat$HS06_TIN)]
if (length(t10) >= 2 && length(t11) >= 2) {{
  tt <- t.test(t10, t11, var.equal = FALSE)
  cat(sprintf("\\nNiềm tin Khối 10 = %.2f ± %.2f (n=%d) | Khối 11 = %.2f ± %.2f (n=%d)\\n",
      mean(t10), sd(t10), length(t10), mean(t11), sd(t11), length(t11)))
  print(tt)
}} else cat("\\nChưa đủ dữ liệu t.test niềm tin theo khối (cần ≥2 phiếu mỗi khối).\\n")

## 4. DESCRIPTIVES kèm n — mọi câu Likert + headline 2 mức đầu
likert_cols <- c("HS06_TIN", "HS09_PANIC", "HS10_MAM",
                 "GV06_TINAI", "GV07_READY", "GV09_CAN")
cat("\\n--- Descriptives (thang 5, headline = % 2 mức đầu) ---\\n")
for (col in likert_cols) {{
  v <- dat[[col]]; v <- v[!is.na(v)]
  if (length(v) == 0) next
  tb <- mean(v); s <- if (length(v) > 1) sd(v) else NA
  top2 <- mean(v %in% c(4, 5))  # 4=mức thứ 2, 5=mức đầu của thang 5→1
  cat(sprintf("%-12s mean=%.2f sd=%.2f n=%d | norm0-100=%.0f | top2=%.1f%%\\n",
      col, tb, s, length(v), (tb - 1) / 4 * 100, 100 * top2))
}}
cat("\\nGV03 one-hot (lượt chọn):\\n")
gv3 <- grep("^GV03_[0-9]+$", names(dat), value = TRUE)
print(colSums(dat[dat$role == 2, gv3, drop = FALSE], na.rm = TRUE))
'''
    buf = io.BytesIO()
    buf.write(script.encode("utf-8"))
    buf.seek(0)
    return buf


# ---------------------------------------------------------------------------
# Exporter 5/5: SPSS syntax .sps — LUÔN hoạt động khi không có pyreadstat
# ---------------------------------------------------------------------------
def export_sps(responses: list[dict]) -> io.BytesIO:
    """GET DATA /TYPE=TXT đọc khao_sat_raw.csv + VARIABLE/VALUE LABELS.
    CSV có BOM ở header row → dùng FIRSTCASE=2 (SPSS bỏ dòng đầu)."""
    rows, cols = _rows_and_meta(responses)
    lines: list[str] = []
    a = lines.append
    a(f"* SPSS syntax — Khao sat STEG-SHIELD ban {FORM_VERSION}.")
    a("* Sinh tu dong boi web-khao-sat/export_spss.py.")
    a("* Yeu cau: khao_sat_raw.csv (nut CSV trong dashboard) cung thu muc voi file .sps nay.")
    a("* CSV la utf-8-sig (BOM o dong header) -> FIRSTCASE=2 de bo dong do.")
    a("")
    a("GET DATA")
    a("  /TYPE=TXT")
    a("  /ENCODING='UTF-8'")
    a("  /FILE='khao_sat_raw.csv'")
    a("  /DELIMITERS=\",\"")
    a("  /QUALIFIER='\"'")
    a("  /FIRSTCASE=2")
    a("  /VARIABLES:")
    headers = ["id", "role", "ngay"] + [c["code"] for c in cols]
    var_types = {"id": "F5.0", "role": "F1.0"}
    for c in cols:
        var_types[c["code"]] = "A2000" if c["kind"] == "str" else "F1.0"
    # ngay giữ dạng chuỗi YYYY-MM-DD
    var_types["ngay"] = "A10"
    a("\n".join(f"    {h} {var_types[h]}" for h in headers))
    a(".")
    a("")
    a("VARIABLE LABELS")
    label_parts = [
        "id 'STT phieu'", "role 'Nhom phieu'", "ngay 'Ngay nop (UTC+7)'",
    ]
    for c in cols:
        label = c["label"].replace("'", " ").replace("\n", " ")
        label_parts.append(f"{c['code']} '{_sps_truncate(label)}'")
    a("\n  /".join(label_parts))
    a(".")
    a("")
    a("VALUE LABELS")
    a("  /role 1 'Học sinh' 2 'Giáo viên'")
    for c in cols:
        if c.get("values") and c["kind"] == "num" and not c["code"].startswith("GV03_"):
            parts = " ".join(f"{k} '{v.replace(chr(39), ' ')}'" for k, v in c["values"].items())
            a(f"  /{c['code']} {parts}")
    a(".")
    a("")
    a("* GV03_KENH (chon nhieu) da one-hot GV03_1..GV03_6: phan tich MULTIPLE RESPONSE")
    a("MULTIPLE RESPONSE GROUPS=GV03 'Kenh thong tin hien tai (chon nhieu)' (GV03_1 TO GV03_6 (1))")
    a("  /FREQUENCIES=GV03.")
    a("")
    a("* Du lieu da san sang: FREQUENCIES het cac cau.")
    a("FREQUENCIES VARIABLES=role " + " ".join(
        c["code"] for c in cols if c["kind"] == "num" and not c["code"].startswith("GV03_"))
    )
    a("  /ORDER=ANALYSIS.")
    a("")
    buf = io.BytesIO()
    buf.write("\n".join(lines).encode("utf-8"))
    buf.seek(0)
    return buf


def _sps_truncate(s: str, limit: int = 200) -> str:
    return s if len(s) <= limit else s[: limit - 3] + "..."


def export_filename(kind: str) -> str:
    """Tên file ASCII-only (Content-Disposition an toàn mọi header)."""
    return {
        "sav": "khao_sat_raw.sav",
        "csv": "khao_sat_raw.csv",
        "codebook": "codebook.md",
        "r": "analysis.R",
        "sps": "khao_sat_syntax.sps",
    }.get(kind, "khao_sat_export.txt")

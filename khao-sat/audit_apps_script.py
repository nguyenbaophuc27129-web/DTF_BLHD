# -*- coding: utf-8 -*-
"""Audit 1 lần: apps_script_tao_gg_form.js phải khớp NGUYÊN VĂN survey_config.py."""
import re
import sys

sys.path.insert(0, "web-khao-sat")
from backend.survey_config import (
    GV_CONSENT, GV_CONFIRM_MESSAGE, GV_QUESTIONS, HS_CONSENT, HS_CONFIRM_MESSAGE,
    HS_QUESTIONS, HS_TRIGGER_WARNING,
)

js = open("khao-sat/apps_script_tao_gg_form.js", encoding="utf-8").read()
# Làm phẳng: nối các literal JS chia nhiều dòng ('...' + '\n ...') thành chuỗi liền mạch
flat = re.sub(r"'\s*\+\s*\n\s*'", "", js)
flat = re.sub(r"'\n\s*'", "", flat)
errors = []

for name, s in [
    ("HS_CONSENT", HS_CONSENT),
    ("HS_TRIGGER", HS_TRIGGER_WARNING),
    ("HS_CONFIRM", HS_CONFIRM_MESSAGE.replace("**", "")),
    ("GV_CONSENT", GV_CONSENT),
    ("GV_CONFIRM", GV_CONFIRM_MESSAGE.replace("**", "")),
]:
    if s not in flat:
        errors.append(f"THIEU {name}")

for q in HS_QUESTIONS + GV_QUESTIONS:
    if q["text"] not in flat:
        errors.append(f"THIEU text {q['code']}")
    for opt in q["options"]:
        if opt not in flat:
            errors.append(f"THIEU option {q['code']}: {opt}")

hs = js[js.index("function taoFormHocSinh"):js.index("function taoFormGiaoVien")]
gv = js[js.index("function taoFormGiaoVien"):js.index("Sau khi chạy xong")]
assert hs.count("addMultipleChoiceItem") == 10 and hs.count("addParagraphTextItem") == 1
assert hs.count("setRequired(true)") == 10 and hs.count("setRequired(false)") == 1
assert gv.count("addMultipleChoiceItem") == 8 and gv.count("addCheckboxItem") == 1
assert gv.count("addParagraphTextItem") == 1 and gv.count("setRequired(true)") == 9

for key in [
    "setCollectEmail(false)", "setLimitOneResponsePerUser(false)",
    "setShowLinkToRespondAgain(false)", "Tổng đài Quốc gia Bảo vệ Trẻ em 111",
    "phòng ___, SĐT ___", "getEditUrl", "getPublishedUrl",
]:
    assert key in js, "THIEU: " + key

if errors:
    print("LOI:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
n_opt = sum(len(q["options"]) for q in HS_QUESTIONS + GV_QUESTIONS)
print(f"AUDIT PASS: 11 cau HS + 10 cau GV + consent/trigger/confirm + {n_opt} options NGUYEN VAN khop SSOT")
print("An danh: collectEmail(false)/limit1(false)/linkAgain(false); hotline 111 + phong tham van o ca 2 form")

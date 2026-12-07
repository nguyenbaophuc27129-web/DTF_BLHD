# STEG-SHIELD 2.0 — INTERNATIONAL JURY PRESENTATION GUIDE (23 SLIDES)
**Target Template:** `S260120-DoimoiGDDH-ChuyenDoiSo-Tuyetkypowerpoint.pptx`  
**Audience:** International Jury (Associate Professors / PhDs, AI Singapore Experts, Deputy Minister of Public Security — C06)  
**Event:** Data for Life 2026 (Season 4: *"Build Together"*) — Top 30 International Finalists  
**Canonical Data Source:** Every number strictly matches [`02_SO_CHUAN_DUY_NHAT.md`](../02_SO_CHUAN_DUY_NHAT.md), [`03_AUDIT_GOP_Y_CHOT_01_12.md`](../03_AUDIT_GOP_Y_CHOT_01_12.md), [`tools/so_lieu_*.md`](../tools/), and implemented code in [`steg-shield/backend/app/main.py`](../steg-shield/backend/app/main.py).

---

## 0. CRITICAL PRE-EDIT CHECKLIST (READ BEFORE TOUCHING POWERPOINT)

### A. Install Template Fonts First
Before opening `S260120-DoimoiGDDH-ChuyenDoiSo-Tuyetkypowerpoint.pptx`, open the `Fonts/` folder inside `S260120-DoimoiGDDH-ChuyenDoiSo-Tuyetkypowerpoint/` and install all `.ttf` files (`1FTV-VIP-Neusharp`, `Cobe`, `UTM Aurora`). Otherwise PowerPoint will substitute fonts and break text wrapping.

### B. MANDATORY IMAGE & BRANDING CLEANUP (DO NOT SKIP!)
The original template is about **Marxist–Leninist Philosophy & Higher Education Digital Transformation** and contains sensitive/unrelated imagery and third-party watermarks. Before presenting to an international jury & the Ministry of Public Security:
1. **Remove Tuyetkypowerpoint branding** on Slides 2 and 23 (`Trình bày: Tuyetkypowerpoint`).
2. **Slide 3:** **DELETE** `Huân Chương Mờ©Tuyetkypowerpoint.com` (giant faded hammer-and-sickle medal behind the center shield).
3. **Slide 4:** **DELETE** `Picture 2` (full-screen Lenin speech photo — `bg2` is already cleanly behind it!). **DELETE/REPLACE** `Picture 11` (Marx & Engels oil painting!) and `Picture 9`, `Picture 10`.
4. **Slide 11:** **REPLACE** `Picture 38` (university lecture hall) & `Picture 39` (handshake laptop stock photo).
5. **Slide 12:** **REPLACE** `Picture 9` (woman waving at laptop).
6. **Slide 19:** **REPLACE** `Picture 7`, `Picture 13`, `Picture 14`, `Picture 24`, `Picture 25` (FPT/VNU/HUST university photos & "Industry 4.0" stage banner).
7. **Slide 22:** **DELETE/REPLACE** `Picture 7` (giant red Marx–Engels–Lenin portrait!).

### C. THE "MORPH" OFF-CANVAS TRAP (VERY IMPORTANT!)
This template uses **PowerPoint Morph (`Transition → Morph`)**. Several slides keep **off-canvas duplicate shapes** outside the 13.33×7.50 inch slide frame so they smoothly fly in on the next slide:
- **Slide 2** has off-canvas elements for Slide 3 (`Picture 2`, `Picture 3`, `Group 10`).
- **Slide 8** has off-canvas elements for Slide 9 (shapes `[24]–[29]`), and **Slide 9** has off-canvas elements from Slide 8 (shapes `[14]–[31]`).
- **Slide 13** has off-canvas boxes for Slide 14 (`TextBox 60`, `Rounded Rectangle 61, 62, 2047, 2048`).
- **Slide 17** has off-canvas elements for Slide 18 (shapes `[7]–[16]` at `y = 11–18 in`).
- **Slide 20** has off-canvas elements for Slide 21 (`TextBox 5, 6`, `Rounded Rectangle 7–12`).
- **Slide 22** has off-canvas elements for Slide 23 (`Picture 1, 2, 4`, `Graphic 15`).

> **Rule:** Whenever you edit Slide 3, 9, 14, 18, 21, or 23, **zoom out to 25%** in PowerPoint on the *preceding* slide and either **update the off-canvas copy to match** or **delete the off-canvas copy** (if deleted, Morph simply cross-fades cleanly without flying old Vietnamese philosophy text across the screen!).

### D. 5-Minute vs. 10-Minute Pacing Tip
- **10-minute defense:** Present all 23 slides (Section Dividers take 2 seconds each via Morph).
- **5-minute booth pitch:** Right-click → **Hide Slide** on Section Dividers **Slides 1, 5, 7, 10, 15, 20** (keeping the key content slides and Demo/Data Story core).

---

## 1. GOLDEN RULES FOR STRICT ACADEMIC & SECURITY JURY (PGS.TS & DEPUTY MINISTER)

1. **Zero Exaggeration / Single Source of Truth:** Only state numbers present in [`02_SO_CHUAN_DUY_NHAT.md`](../02_SO_CHUAN_DUY_NHAT.md) and repo evidence files. **NEVER** cite `"84%"`, `"92%"`, `"0.812"`, `"PhoBERT v4"`, `"10,000 sentences"`, `"1,500 surveyed students"`, `"attention map"`, or `"SSIM > 0.999 in all cases"`.
2. **State the Model Boundary First:** Always clarify up front: *STEG-SHIELD is a **voluntary, student-initiated reporting channel** — NOT a surveillance, device-monitoring, or background tracking system.*
3. **Pre-empt the Hardest Technical Question (ZK vs. AI):** Explicitly explain the **Split-Pipeline** (`frontend/lib/preTriage.ts` runs locally on the student's browser *before* encryption to emit `pre_level` for `<15s` routing; the server stores zero plaintext; `vinai/phobert-base` refinement runs *only after* an authorized School Board member decrypts client-side, never downgrades severity, and logs every action).
4. **Own Your Weaknesses Proactively:** Disclose **Class 2 Recall = 63.77%**, **shared school-key trade-off**, **no 15 MB video inside PNG LSB (enforced client-side guard)**, and **laptop vs. low-RAM Android benchmark status**. Strict PhD judges respect scientific honesty far more than marketing polish.

---

## 2. SLIDE-BY-SLIDE EDITING & CONTENT GUIDE (SLIDES 1–23)

---

### SLIDE 1 — Intro Animation (Morph Entry)
- **Role:** Visual hook before title appears (0.5–1s click-through; hide if doing 5-min pitch).
- **Text Changes:** None (no text boxes on Slide 1).
- **Image/Shape Adjustments:**
  - Keep `bg1`, `Picture 20`, `Graphic 23`, and off-canvas `Picture 15`, `Picture 13` (all are clean futuristic blue graphics).

---

### SLIDE 2 — Title Cover
- **Text Replacements:**
  - **`TextBox 12`** *(replaces `BIỆN CHỨNG GIỮA VẬT CHẤT VÀ Ý THỨC...`)*:
    ```text
    STEG-SHIELD 2.0
    An Invisible, Zero-Knowledge Early-Warning & Reporting Platform Against School Bullying
    Data for Life 2026 (Season 4: "Build Together") · Top 30 International Finalist
    ```
  - **`TextBox 7`** *(replaces `Trình bày: Tuyetkypowerpoint`)*:
    ```text
    STEG-SHIELD Team · Duong Van Thi High School
    ```
- **Image/Shape Adjustments:**
  - Keep `bg1`, `Picture 15` (top wave banner), `Picture 13` (bottom-right wave), `Picture 6` (badge background), `Picture 20` & `Graphic 23`.
  - *(Optional)* Insert your STEG-SHIELD shield logo + Data for Life / TECHFEST logo cleanly in the top-left corner (`x=0.6", y=0.4"`).
  - **Off-canvas cleanup:** Update or delete off-canvas `Picture 2` and `Picture 3` (at `y=-3.96"`) to match whatever you put on Slide 3.
- **Speaker Notes (0:00–0:20):**
  > "Honorable Jury, Distinguished Professors, and Deputy Minister. We are three 12th-grade students from Duong Van Thi High School in Ho Chi Minh City presenting **STEG-SHIELD 2.0** — an invisible, zero-knowledge reporting and early-warning system designed to help students report school violence without fear of exposure or retaliation."

---

### SLIDE 3 — Executive Overview: The Silence Paradox & Defense Objectives
- **CRITICAL IMAGE CLEANUP:**
  - **DELETE** `Huân Chương Mờ©Tuyetkypowerpoint.com` (the faded Soviet emblem behind the center shield!).
  - **REPLACE** `Picture 26` (top-left robot arm) → Insert a clean dark-themed illustration/screenshot of the **Student Portal / School LMS screen** (e.g., `steg-shield/frontend/public/k12_banner.png` or a clean dark cyber-privacy photo without text).
  - **REPLACE** `Picture 27` (top-right touchscreen) → Insert a screenshot of the **School Board Dashboard** or **STEG-SHIELD 4-Layer badge**.
  - **Keep/Replace** `Group 25` (center shield crest) — or place the STEG-SHIELD logo inside it.
- **Text Replacements:**
  - **`TextBox 4`** *(replaces `Giới thiệu chủ đề`)*: `THE SILENCE PARADOX`
  - **`TextBox 7`** *(left body)*:
    ```text
    • Global: ~32% bullied monthly (UNESCO, 2019); 19.9% in VN (PISA, 2018); 75% VN cyberbullied youth unaware of helplines (UNICEF, 2019).
    • Our Field Audit (N = 344 teachers): 79.94% receive zero early signal before escalation; 66.86% see >1-week delay or unclear action.
    • Our Student Survey (N = 3,859): 82.15% witnessed bullying, yet 69.99% refuse Google Forms (fear retaliation 28.76%, futility 23.71%, leak 19.28%).
    ```
  - **`TextBox 8`** *(replaces `Mục tiêu thuyết trình`)*: `WHAT WE PROVE TODAY`
  - **`TextBox 10`** *(right body)*:
    ```text
    • Behavioral Leap (N = 3,859): Immediate willingness jumps 10.29% (Google Form) → 54.00% (STEG-SHIELD) (+43.71 pp, 5.25×); 79.99% rate <0.1s Panic Mode vital.
    • Mathematical Zero-Knowledge: Client AES-256-GCM + RGB LSB inside homework PNGs (PSNR 74.22 dB) + Instant L4 dispatch (<5s, multi-SMS/Email <60s).
    • Audited Vietnamese AI & Governance: PhoBERT-base Macro-F1 0.7453 (+59.1 pts vs. rules), Time-Lock SLA (24h/12h/2h/2h), ~$0/yr cost.
    ```
- **Speaker Notes (0:20–0:55):**
  > "Global UNESCO, PISA, and UNICEF baselines are confirmed by our own field surveys across 3,859 high school students and 344 educators. While 82.15% of students witnessed bullying, 79.94% of teachers receive no warning before incidents erupt, and 69.99% of students refuse standard anonymous Google Forms out of fear of exposure and retaliation. With STEG-SHIELD's disguised portal and zero-knowledge steganography, immediate reporting jumps 5.25-fold from 10.29% to 54.00%."

---

### SLIDE 4 — Why Conventional "Anonymous" Forms Fail (Forensic & Legal Critique)
- **CRITICAL IMAGE CLEANUP:**
  - **DELETE** `Picture 2` (`(0.00, 0.00, 13.33x7.50)` — Lenin speaking photo!). Once deleted, `bg2` (clean dark tech background) appears underneath.
  - **REPLACE** `Picture 9` (Col 1, `(0.92, 1.78)`), `Picture 10` (Col 2, `(4.96, 1.78)`), and **DELETE/REPLACE** `Picture 11` (Col 3, `(9.00, 1.78)` — Marx & Engels painting!):
    - `Picture 9` → Screenshot of a bright red Google Form vs. disguised homework portal (or lock/eye icon).
    - `Picture 10` (Col 2) → Database/Server view showing `reports` table with encrypted PNG filenames only.
    - `Picture 11` (Col 3) → Screenshot of SLA Countdown / Decree 80 4-Tier Matrix or Shield icon.
  - Keep `Picture 10` at `(2.48, 1.23)` (orange divider glow line).
- **Text Replacements:**
  - **`TextBox 4`** *(replaces `Vai trò của Triết học trong giáo dục`)*: `WHY ANONYMOUS GOOGLE FORMS FAIL IN REAL SCHOOLS`
  - **`TextBox 7`** *(Col 1)*:
    ```text
    1. Exposed at Point of Entry
    URLs (docs.google.com) appear in browser history and school DNS/firewall logs. A red "Bullying Report" title is readable from 2 meters away—with zero escape if a phone is snatched.
    ```
  - **`TextBox 3`** *(Col 2)*:
    ```text
    2. Plaintext Legal Liability
    Minors' injury photos and testimonies are sensitive personal data (Decree 13/2023/NĐ-CP). Google Forms store plaintext on external servers readable by IT/admins—principals cannot legally sign off.
    ```
  - **`TextBox 5`** *(Col 3)*:
    ```text
    3. Passive Inbox, Not a Protocol
    Raw spreadsheets provide no Decree 80/2017 severity triage, no SLA countdown, no repeat-pattern aggregation (defining bullying), no SHA-256 evidence chain, and no anti-retaliation workflow.
    ```
- **Speaker Notes (0:55–1:30):**
  > "Judges rightly ask: why not just use an anonymous Google Form? First, 'no email collected' is only application-layer anonymity—school DNS logs, browser history, and screens still expose the student. Second, storing minors' injury records in plaintext on third-party servers violates Vietnam's Decree 13/2023 on sensitive personal data, blocking School Board sign-off. Third, a form is a passive inbox; it cannot enforce Decree 80/2017 triage, SLA deadlines, or safe intervention."

---

### SLIDE 5 — Section Divider 1
- **Text Replacement:**
  - **`TextBox 3`** *(replaces `KHÁI NIỆM | VẬT CHẤT VÀ Ý THỨC`)*:
    ```text
    01 | MODEL BOUNDARY & TRUST BY COMPUTATION
    ```
- **Visuals:** Keep `vd bg1` and `earth` as-is (clean dark blue globe).

---

### SLIDE 6 — Model Boundary: What STEG-SHIELD IS vs. IS NOT
- **Text Replacements:**
  - **`TextBox 4`** *(left header)*: `WHAT STEG-SHIELD IS NOT (NO SURVEILLANCE)`
  - **`TextBox 7`** *(left body)*:
    ```text
    STEG-SHIELD strictly rejects student surveillance:
    • No device scanning or background monitoring agents
    • No student accounts, tokens, or keystroke logging
    • No raw IP storage (only daily salted SHA-256 hash)
    • No plaintext columns or decryption keys on server
    ```
  - **`TextBox 2`** *(right header)*: `WHAT STEG-SHIELD IS (VOLUNTARY & VERIFIABLE)`
  - **`TextBox 3`** *(right body)*:
    ```text
    100% student-initiated reporting inside daily school portals:
    • Disguised entry inside LMS / homework / grade portals
    • Client-side AES-256-GCM + RGB LSB PNG steganography
    • Tamper-evident SHA-256 receipt + /verify public audit
    • School acts on verified events—never knowing who spoke
    ```
  - **`TextBox 13`** *(bottom header)*: `DESIGN AXIOM`
  - **`TextBox 12`** *(bottom banner)*:
    ```text
    Anonymity must be a mathematical proof ("Trust by Computation"), not a policy promise ("Trust by Policy").
    ```
- **Visuals:** Keep `bg1`, `ele`, `Picture 4` divider bars, `Group 19/20` icons.
- **Speaker Notes (1:30–2:00):**
  > "Before showing the architecture, let us establish a clear ethical boundary for the Ministry of Public Security and the Jury: STEG-SHIELD is NOT a surveillance tool. It installs no agent, monitors no student chats, and stores no raw IP or user accounts. Every report is voluntarily initiated by the student, encrypted on their own device, so anonymity relies on mathematics—not trust in an administrator's promise."

---

### SLIDE 7 — Section Divider 2
- **Text Replacement:**
  - **`TextBox 3`** *(replaces `MỐI QUAN HỆ BIỆN CHỨNG: | VẬT CHẤT QUYẾT ĐỊNH Ý THỨC`)*:
    ```text
    02 | 4-LAYER SPLIT-PIPELINE ARCHITECTURE
    ```
- **Visuals:** Keep `vd bg1` and `earth` as-is.

---

### SLIDE 8 — 4-Layer Production Architecture (Fully Coded)
- **Image Adjustments:**
  - **REPLACE** `Picture 5` (`(4.33, 0.76, 8.25x2.99)` — dual blue heads) → Insert **`DFL_TOP30/poster/assets/hinh_6_so_do_kien_truc_ai.png`** (or an English redraw of the 4-layer diagram showing `L1 Stealth Portal -> L2 Edge Crypto & LSB -> L3 Blind Server & PhoBERT -> L4 Board Dispatch & Escrow`).
  - **REPLACE** `Picture 42, 43, 44, 45` (4 card thumbnails at `y=4.17"`) with 4 crisp visuals:
    - `Picture 42`: Screenshot of disguised math homework portal / Panic Mode.
    - `Picture 43`: `cover-baitap.png` (`steg-shield/frontend/public/covers/cover-baitap.png`) with AES-256 lock icon.
    - `Picture 44`: Blind server DB / School Heatmap screenshot (`dashboard/stats`).
    - `Picture 45`: Board Dashboard detail (`dashboard/reports/[id]`) with SLA chip & XAI red highlights.
  - **Off-canvas Morph cleanup:** Shapes `[24]–[29]` (at `x=15–27"`) mirror Slide 9 — update them to match Slide 9 or delete them.
- **Text Replacements:**
  - **`TextBox 2`** *(top-left header)*: `CORE ARCHITECTURE`
  - **`TextBox 3`** *(top-left body)*: `4-Layer Split-Pipeline: client-side encryption + blind routing + authorized AI refinement`
  - **`TextBox 36`** *(bottom-left header)*: `Implemented Production Stack`
  - **`TextBox 35`** *(bottom-left sub)*: `All 4 layers live in repo:`
  - **`TextBox 38`** *(Card 1)*: `L1: Stealth Portal — 3KB embed.js · 3s hold · Panic <0.1s`
  - **`TextBox 39`** *(Card 2)*: `L2: Edge Crypto & LSB — PBKDF2 150k · AES-GCM · SGSH PNG`
  - **`TextBox 40`** *(Card 3)*: `L3: Blind Server & AI — Zero plaintext · Trust-Score · Heatmap`
  - **`TextBox 41`** *(Card 4)*: `L4: Board & Escrow — <60s L3/L4 · SLA · Exposure Scale 0–3`
- **Speaker Notes (2:00–2:35):**
  > "Our architecture spans four fully implemented layers. Layer 1 embeds a 3-kilobyte script into everyday school portals, opening via a 3-second logo hold, with a sub-0.1-second 3-finger Panic Mode. Layer 2 encrypts text, photos, and 20-second audio in browser RAM and hides the ciphertext inside a normal homework PNG. Layer 3 routes metadata blindly while resisting spam via Trust-Score. Layer 4 alerts the School Board under 60 seconds and enforces safe intervention."

---

### SLIDE 9 — Resolving the ZK vs. AI Paradox (Split-Pipeline Flow)
- **Morph Off-Canvas Cleanup:** Shapes `[14]–[31]` (at `x=-19 to -3"`) are left over from Slide 8. Delete them or sync them with Slide 8 so old Vietnamese text never slides into view!
- **Text Replacements:**
  - **`TextBox 4`** *(replaces `Ví dụ minh hoạ`)*: `RESOLVING THE PARADOX: ZERO-KNOWLEDGE + PHOBERT AI`
  - **`TextBox 12`** *(bottom-left, Step 1)*:
    ```text
    1. Client Pre-Triage (Browser)
    preTriage.ts scores severity (L1–L4) locally BEFORE encryption → server dispatches <15s L4 alerts without reading text.
    ```
  - **`TextBox 11`** *(center, Step 2)*:
    ```text
    2. Sealed LSB Transport (Zero-Knowledge)
    PBKDF2 (150k) + AES-256-GCM → SGSH PNG (~3 KB). SecretGate checks bcrypt(SHA-256(key)); DB stores zero plaintext.
    ```
  - **`TextBox 13`** *(bottom-right, Step 3)*:
    ```text
    3. Authorized AI Refinement (Human-in-Loop)
    Only after BGH client-side decode, PhoBERT refines level (never downgrades), highlights XAI risk phrases, logs audit.
    ```
- **Image Adjustments:**
  - `1 ©...`, `2 ©...gif`, `3 ©...` are clean vector tech graphics (safe to keep, or replace with custom icons for Browser → Locked PNG → School Board).
- **Speaker Notes (2:35–3:10):**
  > "A sharp technical question from senior reviewers is: 'If the server is blind, how can PhoBERT classify urgency in under 60 seconds?' We use a strict **Split-Pipeline** verified in `preTriage.ts` and `main.py`: the browser runs lightweight rule-based pre-triage *before* encryption to emit only a routing level `1–4`. The server never sees plaintext. Full PhoBERT refinement runs *only after* an authorized Board member decrypts the PNG client-side—with every view logged in an immutable audit trail—and AI can only escalate severity, never downgrade it."

---

### SLIDE 10 — Section Divider 3
- **Text Replacement:**
  - **`TextBox 3`** *(replaces `Ý THỨC TÁC ĐỘNG | TRỞ LẠI VẬT CHẤT`)*:
    ```text
    03 | EMPIRICAL BENCHMARKS & AI VALIDATION
    ```
- **Visuals:** Keep `vd bg1` and `earth` as-is.

---

### SLIDE 11 — Cryptographic & Steganalysis Benchmarks (Hard Numbers)
- **CRITICAL IMAGE CLEANUP:**
  - **REPLACE** `Picture 38` (center classroom photo at `(5.47, 3.44, 3.50x3.16)`) → Insert a side-by-side image of **`cover-baitap.png`** (Original vs. Stego PNG) labeled: `PSNR 74.22 dB · SSIM 0.999991 · RGB ±1 LSB (Human-Imperceptible)`.
  - **REPLACE** `Picture 39` (left handshake photo at `(0.94, 4.22, 3.97x1.10)`) → Insert a clean terminal screenshot of `bench_zk.py` / `check_widget_zk.py 10/10 PASS`, or delete `Picture 39` so `TextBox 12` has room.
- **Text Replacements:**
  - **`TextBox 4`** *(header)*: `CRYPTOGRAPHIC & STEGANALYSIS BENCHMARKS`
  - **`TextBox 11`** *(top box)*:
    ```text
    Reproducible Verification (tools/bench_zk.py & bench_steganalysis.py)
    Measured on Windows Laptop (Python 3.13.7, 640×480 RGBA PNG). Matching client WebCrypto/Canvas LSB logic.
    ```
  - **`TextBox 9`** *(left sub-header)*: `EDGE LATENCY & PAYLOAD`
  - **`TextBox 12`** *(left body — expand height slightly if deleting Picture 39)*:
    ```text
    • PBKDF2-HMAC-SHA256 (150k rounds): 103.1 ms
    • AES-256-GCM (537B → 565B cipher): 2.00 ms
    • RGB LSB Embed (573B SGSH): 2.4 ms · Decode: 2.2 ms
    • Homework PNG size: ~3 KB (0.5% of 115,192B max cap)
    ```
  - **`TextBox 14`** *(right box)*:
    ```text
    Steganalysis (PSNR / SSIM):
    • Real 573B payload (homework canvas): 74.22 dB · SSIM 0.999991
    • Gradient UI screen: 74.16 dB · SSIM 0.999990
    • 100% full-capacity (115 KB worst-case): 51.15 dB · SSIM 0.996 (exceeds >40 dB academic & >45 dB jury thresholds).
    • Overflow guard in stego.ts rejects oversized payloads client-side.
    ```
- **Speaker Notes (3:10–3:45):**
  > "All performance claims are backed by reproducible benchmark scripts in our repository. On a standard laptop, key derivation, AES-256-GCM encryption, and LSB embedding complete in ~108 milliseconds total, producing a 3-kilobyte homework PNG—smaller than a chat thumbnail. Under steganalysis, real payloads achieve 74.22 dB PSNR and 0.999991 SSIM—visually and histogram-indistinguishable. Even at 100% worst-case capacity (115 KB), PSNR remains 51.15 dB with SSIM 0.996, and `stego.ts` enforces strict client-side overflow rejection."

---

### SLIDE 12 — AI Model Evidence: Dataset, 3-Run Journey & Controlled Baseline
- **CRITICAL IMAGE CLEANUP:**
  - **REPLACE** `Picture 9` (left vertical photo of woman waving at laptop, `(0.77, 1.83, 4.25x4.91)`) → Insert **`DFL_TOP30/poster/assets/hinh_1_tien_trinh_3run.png`** (3-Run Progress Chart)! Resize/adjust box proportionally (`width ~4.5"`, keep aspect ratio) so text on chart stays legible. *(Tip: If time permits, re-export `hinh_1` with English labels via `generate_bieu_do_kiem_dinh.py`.)*
- **Text Replacements:**
  - **`TextBox 4`** *(header)*: `AI VALIDATION: DATASET, 3-RUN JOURNEY & BASELINE`
  - **`Rounded Rectangle 1`** *(top-right card)*:
    ```text
    Audited Vietnamese Dataset (1,658 Real Sentences): Self-authored + audited ViHSD conversions (73 manual audit rows) + Gen Z school slang. Stratified 80/10/10 split (Seed 2026): 1,326 Train / 166 Val / 166 Test (scored ONCE).
    ```
  - **`Rounded Rectangle 14`** *(middle-right card)*:
    ```text
    3-Run Engineering Progression (vinai/phobert-base, Colab T4): Run 1: 0.3999 (409 rows, val bug) → Run 2: 0.5601 (1,360 rows, Class 1 collapsed to 0%) → Run 3: 0.7453 Macro-F1 (+86.4%), 0.7423 Weighted-F1, 0.7410 Accuracy.
    ```
  - **`Rounded Rectangle 15`** *(bottom-right card)*:
    ```text
    Controlled Baseline on Identical 166 Test Sentences (bench_ai_doi_chung.py): 106-keyword rule engine scored 0.1541 Macro-F1 (100% binary recall, 69.9% precision = ~30% false alarms). PhoBERT gains +59.1 Macro-F1 points.
    ```
- **Speaker Notes (3:45–4:25):**
  > "Data for Life is a data competition, so we built and audited a 1,658-sentence Vietnamese school-bullying dataset across 5 Decree 80 severity levels, with a strict one-shot 166-sentence test split (seed 2026). We transparently document all three training runs—from 0.3999 to 0.5601 to 0.7453 Macro-F1—solving validation bugs and class collapse via class-weighted loss. Tested on the exact same 166 sentences, a 106-keyword baseline scores only 0.1541 Macro-F1 with a ~30% false-alarm rate; PhoBERT adds +59.1 F1 points."

---

### SLIDE 13 — Recall-First Strategy & Honest Confusion Matrix Analysis
- **Role:** Show the 2×2 risk-safety logic AND the verified Confusion Matrix (`hinh_3_ma_tran_nham_lan.png`).
- **Morph Off-Canvas Cleanup:** Shapes `[13]–[17]` (`y=8.41–11.14"`) are off-canvas cards for Slide 14 — update them to match Slide 14 or delete them!
- **Text Replacements:**
  - **`TextBox 4`** *(header)*: `RECALL-FIRST PHILOSOPHY & HONEST ERROR ANALYSIS`
  - **2×2 Cycle Boxes** *(replaces `VẬT CHẤT`, `Ý THỨC`, `HOẠT ĐỘNG GIÁO DỤC SỐ`, `Tác động trở lại`)*:
    - **`Rounded Rectangle 21`** *(top-left)*: `L4 Physical Violence | Recall: 87.50% (14/16) · F1: 82.36% (Only 2 missed went to L3 → still <60s alert!)`
    - **`Rounded Rectangle 28`** *(top-right)*: `L3 Threats / Blackmail | Recall: 81.25% (13/16) · F1: 74.28% (Triggers urgent BGH dispatch)`
    - **`Rounded Rectangle 29`** *(bottom-right)*: `L1 Minor Conflict | Recall: 93.33% (14/15) · Rescued from 0% in Run 2 via class-weight`
    - **`Rounded Rectangle 27`** *(bottom-left)*: `L2 Exclusion (Disclosed Weakness) | Recall: 63.77% (P: 88.00%) · 14/69 slipped to L0 → mitigated by human review`
- **Image Adjustment:**
  - Shrink the 4 boxes slightly to the left OR add a small thumbnail of **`hinh_3_ma_tran_nham_lan.png`** / **`hinh_2_recall_an_toan.png`** in the center/right, or keep the clean 2×2 diagram and have `hinh_3_ma_tran_nham_lan.png` printed in the Evidence Pack + Slide 14/backup! *(If you shrink the 4 boxes to `x=0.6–6.2"` and place `hinh_3_ma_tran_nham_lan.png` at `x=6.6", y=1.8", w=6.2"`, judges see BOTH the numbers and the raw confusion matrix at once!)*
- **Speaker Notes (4:25–4:55):**
  > "In student safety, missing one physical fight is far worse than a false minor alert. Using class-weighted loss, we achieve 87.50% Recall on Level 4 and 81.25% on Level 3—and crucially, the only two missed Level 4 cases were classified as Level 3, which STILL triggers immediate <60-second Board dispatch. We also openly disclose our weakest class: Level 2 social exclusion at 63.77% Recall (with 88% Precision), mitigated by mandatory human review and multi-bystander heatmap aggregation."

---

### SLIDE 14 — Governance, Time-Lock Escrow & Legal Compliance (Morph from Slide 13)
- **Text Replacements:**
  - **`TextBox 4`** *(header)*: `GOVERNANCE, TIME-LOCK ESCROW & LEGAL COMPLIANCE`
  - **`TextBox 53`** *(center sub-header)*: `4 Institutional Safeguards (Code-Verified)`
  - **`Rounded Rectangle 54`** *(top-left)*:
    ```text
    Decree 80/2017 SLA Matrix & Instant L4 Dispatch
    L1: 24h · L2: 12h · L3: 2h · L4: 2h (L4 alert <15s designed, <5s actual; email/SMS <60s).
    ```
  - **`Rounded Rectangle 55`** *(top-right)*:
    ```text
    Time-Lock Escrow (Anti-Cover-Up)
    sla_sweep() auto-escalates overdue cases to DOET (SO_GDDT) read-only dashboard (/supervisor/stats)—zero plaintext exposed.
    ```
  - **`Rounded Rectangle 56`** *(bottom-left)*:
    ```text
    Vietnam Data & Child Protection Law
    Decree 13/2023 (source encryption + 90-day auto-purge after Resolved); Child Law 2016 Art. 43; Electronic Transactions Law 2023.
    ```
  - **`Rounded Rectangle 57`** *(bottom-right)*:
    ```text
    International Mapping (By Design)
    Mapped to GDPR (Art. 5, 17, 25, 32), COPPA non-collection route, UNCRC GC-25, and NIST SP 800-86 SHA-256 chain (independent audit queued).
    ```
- **Speaker Notes (4:55–5:25):**
  > "To satisfy strict legal and administrative scrutiny: first, our backend enforces Decree 80/2017 SLAs (24h/12h/2h/2h) with instant Level 4 dispatch. Second, to prevent schools from hiding incidents ('bệnh thành tích'), `sla_sweep()` implements Time-Lock Escrow—automatically escalating overdue tickets to the Department of Education's read-only metadata dashboard. Third, source encryption and 90-day auto-purge align with Vietnam Decree 13/2023, Child Law 2016, and GDPR/COPPA design principles."

---

### SLIDE 15 — Section Divider 4
- **Text Replacement:**
  - **`TextBox 3`** *(replaces `Vận dụng vào giáo dục đại học: VẬT CHẤT`)*:
    ```text
    04 | VICTIM SAFETY, PILOT & "BUILD TOGETHER"
    ```
- **Visuals:** Keep `vd bg1` and `earth` as-is.

---

### SLIDE 16 — Victim-Centric Safety: Exposure Scale 0–3, Observe Mode & Two-Way Bridge
- **Text Replacements:**
  - **`TextBox 4`** *(header)*: `VICTIM SAFETY AFTER REPORTING (ANTI-RETALIATION)`
  - **`TextBox 23`** *(Col 1)*:
    ```text
    Observe Mode & Victim Pacing
    • "Record-Only" logs uncorroborated tips silently without triggering noisy outreach.
    • Repeat signals aggregate on the Class Heatmap to trigger early-warning alerts.
    ```
  - **`TextBox 24`** *(Col 2)*:
    ```text
    Exposure Scale (0 → 3)
    • 0 Invisible: CCTV check / patrol shift
    • 1 Smokescreen: grade-wide routine check
    • 2 One-Way Outreach: disguised academic chat
    • 3 Direct Action: BGH sign-off + 3/7/30-day follow-up
    ```
  - **`TextBox 25`** *(Col 3)*:
    ```text
    Two-Way Anonymous Bridge
    • 6-char tracking code (e.g., K7R-4XZ, no 0/O/1/I/L) via GET /api/v1/track/{code}.
    • Student tracks neutral status & appends extra stego evidence using SHA-256 receipt.
    ```
- **Image Adjustments:**
  - Keep `Picture 6` (clean light-blue corridor/banner at bottom) and `4 ©...` graphic (or replace `4 ©...` with a clean flowchart icon / screenshot of `/verify` & `/track` screen).
- **Speaker Notes (5:25–5:55):**
  > "What happens *after* a student reports? Traditional confrontation in the discipline office gets victims beaten at the school gate. STEG-SHIELD enforces a 4-tier Exposure Scale from Level 0 (silent patrol or CCTV review) and Level 1 (grade-wide smokescreen check) up to Level 3 (controlled intervention with 3/7/30-day retaliation tracking). Meanwhile, a 6-character anonymous tracking code lets the student monitor progress and upload additional encrypted evidence safely."

---

### SLIDE 17 — Section Divider / Pilot Transition (Morphs to Slide 18)
- **Morph Off-Canvas Cleanup:** Shapes `[7]–[16]` (at `y=11–18"`) are off-canvas duplicates for Slide 18 — update them to match Slide 18 or delete them!
- **Text Replacement:**
  - **`TextBox 3`** *(replaces `Vận dụng vào giáo dục đại học: | Ý THỨC`)*:
    ```text
    SCHOOL PILOT & ZERO-COST SCALABILITY
    ```
- **Visuals:** Keep `vd bg1` and `earth` as-is.

---

### SLIDE 18 — School Pilot, Software Verification & ~$0/Year Deployment Kit
- **Image Adjustments:**
  - **REPLACE** `Picture 11` (bottom-left, `(1.13, 4.03)` — tech screen graphic) → Screenshot of **`/onboarding`** page (showing 1-click school slug, dynamic SVG QR code, and 3KB `embed.js` snippet) or `bo-cai/kiem_tra_bo_cai.py` 21 PASS terminal output.
  - Keep or replace `5 ©...` (center character at `(5.52, 3.05)` — clean student-with-laptop illustration) and `Picture 9` (right green wave/arrow at `(8.97, 4.13)`).
- **Text Replacements:**
  - **`TextBox 4`** *(header)*: `PILOT, EMPIRICAL SURVEY (N = 4,203) & ONE-AFTERNOON DEPLOYMENT`
  - **`TextBox 23`** *(top-left)*:
    ```text
    Empirical Validation & Verification
    • Surveys: N = 3,859 students (immediate report 10.29% → 54.00%, +43.71 pp) & N = 344 teachers (90.12% need; 91.57% trust Auto-SLA).
    • Piloted across Grades 10–12 at Duong Van Thi High School (Oct 20 – Nov 20, 2026); 59/59 pytest (73 repo tests), 40/40 vitest, 0 tsc errors.
    • ZK E2E checks: 10/10 widget + 11/11 teacher decode PASS.
    ```
  - **`TextBox 24`** *(top-right header)*: `PACKAGED KIT (bo-cai/)`
  - **`TextBox 1`** *(mid-right)*:
    ```text
    ~$0/Year Infrastructure:
    Free-tier cloud (Railway + Vercel + Supabase + Brevo) + 1-click offline hotspot kit for zero-Wi-Fi demos.
    ```
  - **`TextBox 2`** *(bottom-right)*:
    ```text
    30-Min School Onboarding:
    Preflight check (21 PASS, 0 FAIL), 30-item P0 checklist, dynamic QR, and 3KB embed.js.
    ```
- **Speaker Notes (5:55–6:25):**
  > "This is not a mockup. Empirically, across 3,859 students, immediate willingness surged from 10.29% on Google Forms to 54.00% on STEG-SHIELD (+43.71 percentage points), while 91.57% of 344 teachers trusted auto-triage plus SLA countdowns. Technically, we piloted at our own high school, passed 59/59 audited pytest (73 repo tests now), 40/40 vitest, plus 10/10 and 11/11 Zero-Knowledge checks—all deployable in one afternoon via `bo-cai/` at ~$0/year."

---

### SLIDE 19 — "Build Together": National GovTech & Education Ecosystem Alignment
- **CRITICAL IMAGE CLEANUP:**
  - **DELETE/REPLACE ALL 5 UNIVERSITY PHOTOS** (`Picture 24, 25` on the left; `Picture 7, 13, 14` on the right — FPT/VNU/HUST/Industry 4.0 photos)!
  - Replace `Picture 24, 25` (bottom-left) with: (1) **HCMC DOET Decision 3442 Happy School badge/heatmap** and (2) **FastAPI `/docs` OpenAPI Swagger screenshot** (proving interoperability readiness!).
  - Replace `Picture 7, 13, 14` (right column icons) with 3 clean icons/badges: (1) **School / DOET icon**, (2) **Ministry of Public Security / Ward Police badge**, (3) **Global ASEAN / AI Singapore plug-and-play badge**.
- **Text Replacements:**
  - **`TextBox 4`** *(header)*: `"BUILD TOGETHER": INTER-AGENCY & POLICY ALIGNMENT`
  - **`TextBox 5`** *(left pill)*: `Education Policy`
  - **`TextBox 23`** *(left sub-header)*: `Empirical "Happy School" Metric`
  - **`TextBox 3`** *(left body)*:
    ```text
    • HCMC DOET Decision 3442/QĐ-SGDĐT (16/10/2023): Streamlined from 18 to 9 criteria—safety is often scored subjectively on paper.
    • STEG-SHIELD provides real weekly counts, SLA %, 14-day trends & class heatmaps ("1 source — 2 exports").
    ```
  - **`TextBox 6`** *(right pill)*: `Inter-Agency Ecosystem`
  - **`TextBox 1`** *(right sub-header)*: `MPS C06 · Schools · Global Scale`
  - **`TextBox 2`** *(Row 1)*: `Schools & DOET: 3-tier RBAC + Time-Lock Escrow prevents cover-ups without exposing student plaintext.`
  - **`TextBox 8`** *(Row 2)*: `Public Security (C06 / Project 06): OpenAPI (/docs) + SHA-256 evidence chain ready for VNeID 2FA & 1-click L4 police handover (V3).`
  - **`TextBox 9`** *(Row 3)*: `ASEAN / Global Readiness: Modular NLP layer—swap PhoBERT for XLM-RoBERTa / mDeBERTa for multi-language deployment.`
- **Speaker Notes (6:25–6:55):**
  > "Aligned with Season 4's theme 'Build Together', STEG-SHIELD connects schools, the Department of Education, and Public Security without creating extra paperwork. For DOET's Happy School framework (Decision 3442), it replaces subjective safety surveys with real SLA and trend data. For the Ministry of Public Security, our FastAPI OpenAPI layer and SHA-256 forensic chain are ready to integrate VNeID authentication and standardized Level 4 police e-reporting in Version 3."

---

### SLIDE 20 — Section Divider: Honest Limitations & Roadmap (Morphs to Slide 21)
- **Morph Off-Canvas Cleanup:** Shapes `[6]–[13]` (`TextBox 5, 6`, `Rounded Rectangle 7–12`) are off-canvas duplicates for Slide 21 — update them to match Slide 21 or delete them!
- **Text Replacement:**
  - **`TextBox 3`** *(replaces `THÁCH THỨC & ĐỀ XUẤT`)*:
    ```text
    HONEST LIMITATIONS & V3 ROADMAP
    ```
- **Visuals:** Keep `Picture 14`, `vd bg1`, `earth`.

---

### SLIDE 21 — Threat Model Trade-offs, Honest Gaps & V3 Mitigations (Morph from Slide 20)
- **Text Replacements:**
  - **`TextBox 4`** *(left header, replaces `THÁCH THỨC`)*: `HONEST LIMITATIONS`
  - **`Rounded Rectangle 12`** *(Left 1)*: `Shared School Key (SCHOOL scope): Routine peer reports use per-school PBKDF2 key for pilot simplicity (rotated via key_version). Staff/principal misconduct is ALREADY isolated on the LIVE Hybrid RSA-OAEP DOET Escalation Channel (since 07/12/2026).`
  - **`Rounded Rectangle 13`** *(Left 2)*: `Class 2 Recall (63.77%) & Hardware Gap: Social exclusion sarcasm remains subtle; latency was benchmarked on laptop Python (3GB-RAM Android stress test & inter-annotator Kappa queued).`
  - **`Rounded Rectangle 14`** *(Left 3)*: `LSB Payload Ceiling (115 KB): Large 15 MB videos cannot fit in PNG LSB; stego.ts enforces strict rejection (currently supports text, compressed image, and 20s audio).`
  - **`TextBox 6`** *(right header, replaces `ĐỀ XUẤT`)*: `V3 MITIGATIONS`
  - **`Rounded Rectangle 8`** *(Right 1)*: `Full Hybrid RSA-OAEP + VNeID 2FA: Hybrid RSA-OAEP(SHA-256) is LIVE for the DOET whistleblower channel; V3 extends per-report RSA-OAEP to school-scope reports and integrates Project 06 / VNeID Level-2 auth for BGH decryption.`
  - **`Rounded Rectangle 9`** *(Right 2)*: `Field Validation & Real-Time Alerts (V3): Complete 200-sentence dual-annotator Kappa (≥0.7), low-RAM Android WebCrypto benchmark, WebAudio/WebSocket live siren, and Child Helpline 111 crisis routing.`
  - **`Rounded Rectangle 11`** *(Right 3)*: `Encrypted Object Storage (.enc) & 1-Click Police Ticket: Encrypt large video into .enc blobs, embed only URL + key in LSB; formalize 1-click ward-police e-filing.`
- **Speaker Notes (6:55–7:30):**
  > "In the spirit of scientific rigor, we never claim '100% unbreakable security.' We disclose three real engineering trade-offs: first, our pilot uses a shared per-school KDF key, which Version 3 upgrades to Hybrid RSA-OAEP plus VNeID 2FA. Second, Class 2 sarcasm recall is 63.77%, and our benchmarks were measured on laptop Python—we are completing low-RAM Android testing and formal Kappa scoring. Third, 15 MB videos exceed PNG LSB capacity and are strictly blocked today, moving to `.enc` object storage in V3."

---

### SLIDE 22 — Conclusion & Call to Build Together
- **CRITICAL IMAGE CLEANUP:**
  - **DELETE/REPLACE** `Picture 7` (left card image at `(1.02, 2.12)` — **GIANT RED MARX–ENGELS–LENIN PORTRAIT!!**). Replace with **`hinh_7_tong_hop_bao_cao.png`** or a clean photo of your team / TECHFEST booth / QR demo card.
  - Keep or replace `Picture 8` (right card image at `(7.18, 2.12)` — clean business/team collaboration photo).
  - **Off-canvas Morph cleanup:** Shapes `[13]–[16]` mirror Slide 23 — safe to keep (they are clean blue waves).
- **Text Replacements:**
  - **`TextBox 20`** *(header)*: `SUMMARY & CALL TO BUILD TOGETHER`
  - **`TextBox 5`** *(left body)*:
    ```text
    Verified Contributions
    • Behavioral & Invisible Impact (N = 4,203): 5.25× student reporting leap (10.29% → 54.00%), <0.1s Panic Mode, PSNR 74.22 dB.
    • Audited Vietnamese AI & Emergency SLA: PhoBERT Macro-F1 0.7453 (L4 Recall 87.50%, +59.1 pts vs. rules), L4 dispatch <5s / SMS <60s.
    • Legal & Operational Fit: Time-Lock Escrow, Exposure Scale 0–3, Two-Way Bridge, ~$0/yr cost.
    ```
  - **`TextBox 6`** *(right body)*:
    ```text
    Let's Build Together
    • Open-Source Repo & Evidence: github.com/nguyenbaophuc27129-web/DTF_BLHD
    • As a Grade 12 student wrote in our survey: "Water from afar cannot put out a nearby fire." Ready for 5–10 school pilot & C06 VNeID integration.
    • "A cry for help needs no name—only the promise of safety."
    ```

---

### SLIDE 23 — Thank You, Live 90-Second Demo & Q&A
- **Text Replacements:**
  - **`TextBox 12`** *(big title)*: `THANK YOU`
  - **`TextBox 1`** *(subtitle)*: `LIVE DEMO & JURY Q&A`
  - **`TextBox 3`** *(bottom-right badge, replaces `Trình bày: Tuyetkypowerpoint`)*:
    ```text
    STEG-SHIELD Team · Data for Life 2026
    ```
- **Visuals:** Keep `bg1`, `Picture 15`, `Picture 13`, `Picture 20`, `Graphic 23`, `Picture 2`. Optionally place a clean QR code on the left (`x=0.6", y=1.5"`) pointing to your live demo / GitHub repo (`github.com/nguyenbaophuc27129-web/DTF_BLHD`).
- **Speaker Notes (7:30–8:00):**
  > "Three 12th-grade students, zero budget, and an open-source codebase where every metric can be audited live on our laptop right now. A cry for help should never require courage—only safety. Thank you, and we welcome your toughest questions and a 90-second live demo."

---

## 3. STRICT JURY Q&A CHEAT SHEET (ENGLISH — 30s ANSWERS)

1. **Q (Tech/AI Prof): "How do you classify urgency in <60s if the server cannot decrypt?"**
   > "Split-Pipeline (`preTriage.ts` + `main.py`). The browser scores severity `1–4` locally *before* encryption and sends only the routing tag `pre_level`. The server stores zero plaintext. Full `vinai/phobert-base` inference runs *only after* an authorized Board member decrypts client-side, never downgrades severity, and records an audit log."
2. **Q (Cybersecurity Prof): "What if one student leaks the school security code?"**
   > "We transparently disclose that shared-key trade-off. Today, codes are distributed internally on paper, rotated via `key_version`, and viewing reports still requires authenticated RBAC + audit logging. In V3, we migrate to Hybrid RSA-OAEP (per-report session keys) plus VNeID 2FA."
3. **Q (AI Prof): "Macro-F1 0.7453 and Class 2 Recall 63.77%—is that reliable enough?"**
   > "We adopt a Recall-First design: physical violence (L4) reaches 87.50% Recall and threats (L3) reach 81.25%; the only 2 missed L4 test samples fell to L3, still triggering <60s alerts. On the exact same 166 test sentences, keyword rules score only 0.1541 Macro-F1 with ~30% false alarms. AI assists triage—humans always make the final decision."
4. **Q (Deputy Minister / C06): "How do you prevent false accusations/defamation AND school cover-ups?"**
   > "Against false accusations: (1) school-issued code + `SecretGate`, (2) salted Device Fingerprint + Trust-Score shadow-ban + rate limiting, (3) 'Observe-Only' mode for uncorroborated tips, and (4) mandatory human verification. Against cover-ups: `sla_sweep()` Time-Lock Escrow automatically escalates overdue cases to DOET's read-only metadata dashboard, while SHA-256 preserves forensic integrity under NIST SP 800-86 for police handover."
5. **Q (Legal/International): "What about GDPR, COPPA, and Decree 13/2023?"**
   > "Under COPPA's non-collection route and GDPR Articles 5, 17, 25, and 32, the server collects no student accounts, no raw IPs, and no plaintext. Sensitive evidence is encrypted at source (Decree 13/2023), auto-purged 90 days after resolution, and revoking a school's key renders stored PNGs cryptographically dead. Independent compliance audit is on our post-pilot roadmap."

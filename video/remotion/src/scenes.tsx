/**
 * STEG-SHIELD — 7 scene của phim dự thi quốc tế 150s.
 * Timing khớp video/KICHBAN_VIDEO_QUOC_TE_150S.md + 2 file .srt cùng thư mục video/.
 * Mọi số lấy từ theme.NUMBERS (khớp 02_SO_CHUAN_DUY_NHAT.md).
 */
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {COLORS, FONT, NUMBERS} from './theme';
import {
  BarCompare,
  Browser,
  CaptionTrack,
  DashReportRow,
  DecodedMessage,
  DispatchBadges,
  EncryptFlow,
  EscrowDiagram,
  GateRing,
  HomeworkImage,
  HiddenForm,
  Keypad,
  MathSolutionScreen,
  Phone,
  PortalScreen,
  SceneBg,
  StatCard,
  ThreeFingers,
  TrackingReceipt,
  TrackStatus,
  type Cue,
} from './components';

/** Độ mờ của 1 cửa sổ thời gian [a,b] với fade 8 frame 2 đầu.
 *  fout được ép tối thiểu 1 frame — input range của interpolate phải tăng ngặt. */
const win = (f: number, a: number, b: number, fin = 8, fout = 8) => {
  const foutSafe = Math.max(fout, 1);
  return interpolate(f, [a, a + fin, b - foutSafe, b], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
};

const Center: React.FC<{children: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
    {children}
  </AbsoluteFill>
);

// ================= C1 — HOOK (15s) =================
export const C1Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const beats = [
    {en: '1 in 3 students is bullied at school every month.', vn: 'Cứ 3 học sinh — có 1 em bị bắt nạt mỗi tháng.', src: 'UNESCO, 2019', at: 15},
    {en: '75% of Vietnamese victims don\u2019t know any hotline.', vn: '75% nạn nhân Việt Nam không biết đường dây trợ giúp.', src: 'UNICEF, 2019', at: 150},
    {en: 'Not because no one cares. Because they are afraid.', vn: 'Không phải vì không ai quan tâm. Mà vì các em SỢ.', src: '', at: 294},
  ];
  const cues: Cue[] = beats.map((b, i) => ({
    f0: b.at, f1: i === 2 ? 445 : beats[i + 1].at, en: b.en, vn: b.vn,
  }));
  const heart = 1 + 0.08 * Math.sin(frame / 3);
  return (
    <SceneBg tint="#050B18">
      <AbsoluteFill style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 44}}>
        <div
          style={{
            width: 30,
            height: 30,
            borderRadius: 15,
            background: COLORS.red,
            transform: `scale(${heart})`,
            boxShadow: `0 0 ${40 * heart}px ${COLORS.red}`,
          }}
        />
        {beats.map((b, i) => {
          const p = win(frame, b.at - 6, i === 2 ? 450 : beats[i + 1].at + 6, 12, 0);
          return (
            <div key={i} style={{textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
              <div style={{color: COLORS.white, fontSize: 54, fontWeight: 800, maxWidth: 1300}}>{b.en}</div>
              <div style={{color: COLORS.slate400, fontSize: 30, marginTop: 10}}>{b.vn}</div>
              {b.src && <div style={{color: COLORS.slate600, fontSize: 18, marginTop: 8}}>{b.src}</div>}
            </div>
          );
        })}
      </AbsoluteFill>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= C2 — CÂU HỎI (10s) =================
export const C2Question: React.FC = () => {
  const frame = useCurrentFrame();
  const MSG = 'Cô ơi, em cần giúp...';
  const typeN = Math.floor(interpolate(frame, [10, 110], [0, MSG.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const delN = Math.floor(interpolate(frame, [140, 210], [MSG.length, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const shown = frame < 140 ? MSG.slice(0, typeN) : MSG.slice(0, delN);
  const cues: Cue[] = [
    {f0: 0, f1: 210, en: 'Victims stay silent because every channel exposes them — to the bully watching,', vn: 'Nạn nhân im lặng vì mọi kênh đều lộ các em — với kẻ bắt nạt đứng sau lưng,'},
    {f0: 216, f1: 296, en: 'to the admin reading, to the record that never disappears.', vn: 'với quản trị viên đọc được, với hồ sơ không bao giờ biến mất.'},
  ];
  return (
    <SceneBg>
      <Center>
        <Phone scale={0.9}>
          <div style={{padding: 22, fontFamily: FONT}}>
            <div style={{color: COLORS.slate600, fontSize: 13, marginBottom: 10}}>GÓP Ý / BÁO CÁO</div>
            <div style={{background: '#EEF2F7', borderRadius: 12, minHeight: 120, padding: 14, color: COLORS.slate900, fontSize: 16}}>
              {shown}
              <span style={{color: COLORS.blue}}>|</span>
            </div>
          </div>
        </Phone>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= C3 — GỬI AN TOÀN (35s) =================
export const C3Send: React.FC = () => {
  const frame = useCurrentFrame();
  const MSG = 'Nhóm bạn hẹn nhau đánh em ngay sau giờ tan học ở cổng trường. Em sợ quá.';
  const ringP = interpolate(frame, [150, 240], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const typeN = Math.floor(interpolate(frame, [280, 540], [0, MSG.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const encT = interpolate(frame, [580, 730], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cues: Cue[] = [
    {f0: 0, f1: 100, en: 'So we built the opposite.', vn: 'Nên chúng em xây điều ngược lại.'},
    {f0: 108, f1: 232, en: 'This is a real school portal.', vn: 'Đây là cổng học tập thật của trường.'},
    {f0: 242, f1: 372, en: 'Three seconds on the logo opens a hidden gate.', vn: 'Giữ logo 3 giây mở cổng ẩn.'},
    {f0: 392, f1: 562, en: 'The student writes, attaches evidence, and sends.', vn: 'Học sinh viết, đính bằng chứng, và gửi.'},
    {f0: 586, f1: 732, en: 'The message is encrypted on the device with AES-256,', vn: 'Tin nhắn được mã hóa ngay trên máy bằng AES-256,'},
    {f0: 746, f1: 892, en: 'hidden inside a homework image. PSNR 74.22 dB — invisible to the eye.', vn: 'giấu vào ảnh bài tập. PSNR 74,22 dB — mắt thường không thấy khác biệt.'},
    {f0: 900, f1: 1002, en: 'The bully sees homework.', vn: 'Kẻ bắt nạt chỉ thấy bài tập.'},
    {f0: 1012, f1: 1046, en: 'The server sees an image it cannot read.', vn: 'Server giữ ảnh mà chính nó không đọc được.'},
  ];
  const logo = COLORS.navy;
  return (
    <SceneBg>
      {/* Phase A — logo + tagline */}
      <Center>
        <div style={{opacity: win(frame, 0, 110)}}>
          <div style={{textAlign: 'center'}}>
            <div style={{color: COLORS.white, fontSize: 92, fontWeight: 800, letterSpacing: 4}}>STEG-SHIELD</div>
            <div style={{color: COLORS.orange, fontSize: 30, fontWeight: 700, marginTop: 12}}>
              Ẩn danh bằng toán học — không bằng lời hứa
            </div>
          </div>
        </div>
      </Center>
      {/* Phase B — portal + giữ logo 3s */}
      <Center>
        <div style={{opacity: win(frame, 110, 280), position: 'relative'}}>
          <Browser>
            <PortalScreen />
          </Browser>
          <GateRing progress={ringP} />
        </div>
      </Center>
      {/* Phase C — form ẩn, gõ chữ */}
      <Center>
        <div style={{opacity: win(frame, 280, 575)}}>
          <Phone>
            <HiddenForm typed={MSG.slice(0, typeN)} level={4} />
          </Phone>
        </div>
      </Center>
      {/* Phase D — luồng mã hóa */}
      <Center>
        <div style={{opacity: win(frame, 578, 742), width: 800}}>
          <EncryptFlow t={encT} />
        </div>
      </Center>
      {/* Phase E — ảnh bài tập + kẻ nhìn + server khóa */}
      <Center>
        <div style={{opacity: win(frame, 746, 900)}}>
          <HomeworkImage stego />
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 900, 1008), textAlign: 'center', fontFamily: FONT}}>
          <div style={{fontSize: 84}}>👀</div>
          <div style={{color: COLORS.white, fontSize: 36, fontWeight: 800, marginTop: 10}}>
            KẺ BẮT NẠT LẬT MÁY — chỉ thấy bài tập
          </div>
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 1010, 1048), textAlign: 'center', fontFamily: FONT}}>
          <div style={{fontSize: 84}}>🖥️🔒</div>
          <div style={{color: COLORS.white, fontSize: 34, fontWeight: 800, marginTop: 10}}>
            SERVER — không có khóa, không đọc được
          </div>
        </div>
      </Center>
      <CaptionTrack cues={cues} />
      <div style={{position: 'absolute', bottom: 18, right: 24, color: 'rgba(255,255,255,0.25)', fontSize: 14, fontFamily: FONT}}>
        {logo === COLORS.navy ? 'DEMO — dữ liệu giả lập' : ''}
      </div>
    </SceneBg>
  );
};

// ================= C4 — PANIC + ĐIỀU PHỐI (25s) =================
export const C4Panic: React.FC = () => {
  const frame = useCurrentFrame();
  const flash = interpolate(frame, [92, 100, 108], [0, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cues: Cue[] = [
    {f0: 0, f1: 132, en: 'If the phone is snatched mid-report — three fingers, everything vanishes in 0.1s.', vn: 'Bị giật máy giữa chừng — ba ngón tay, mọi thứ biến mất trong 0,1 giây.'},
    {f0: 150, f1: 312, en: 'On the school board\u2019s side, a Level 4 alarm reaches them in seconds by email and SMS.', vn: 'Phía BGH, báo cáo Cấp 4 đến trong vài giây qua email và SMS.'},
    {f0: 376, f1: 522, en: 'Wrong key? Locked. Right key? The story appears —', vn: 'Sai mã? Khoá kín. Đúng mã? Câu chuyện hiện ra —'},
    {f0: 534, f1: 582, en: 'with AI highlighting the danger words.', vn: 'AI tô đỏ những từ ngữ nguy hiểm.'},
    {f0: 600, f1: 732, en: 'The student keeps a tracking code — they follow progress, still fully anonymous.', vn: 'Học sinh giữ một mã truy vết — theo dõi tiến độ mà vẫn ẩn danh hoàn toàn.'},
  ];
  return (
    <SceneBg>
      {/* Panic */}
      <Center>
        <div style={{opacity: win(frame, 0, 145)}}>
          <Phone>
            {frame < 98 ? <HiddenForm typed="Nhóm bạn hẹn nhau đánh em..." level={4} /> : <MathSolutionScreen />}
          </Phone>
          {frame >= 20 && frame < 92 && (
            <div style={{position: 'absolute', display: 'flex', justifyContent: 'center', width: '100%'}}>
              <ThreeFingers t={(frame - 20) / 72} />
            </div>
          )}
        </div>
      </Center>
      <AbsoluteFill style={{background: COLORS.white, opacity: flash, pointerEvents: 'none'}} />
      <Center>
        <div
          style={{
            opacity: frame >= 100 && frame < 140 ? 1 : 0,
            fontFamily: FONT,
            textAlign: 'center',
          }}
        >
          <div style={{color: COLORS.orange, fontSize: 110, fontWeight: 800}}>0,1 giây</div>
          <div style={{color: COLORS.slate400, fontSize: 26}}>Panic mode — bài giải Toán thay thế tức thì</div>
        </div>
      </Center>
      {/* Dashboard + dispatch */}
      <Center>
        <div style={{opacity: win(frame, 150, 370), fontFamily: FONT}}>
          <Browser url="dashboard.truong-hoc.vn/reports" width={1200} height={520}>
            <div style={{padding: 18}}>
              <div style={{color: COLORS.navy, fontWeight: 800, fontSize: 18, marginBottom: 14}}>
                BẢNG ĐIỀU PHỐI — CẤP 4
              </div>
              <DashReportRow appear={interpolate(frame, [160, 190], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} label="Báo cáo mới — ảnh bài tập (mã hóa)" level={4} />
              <div style={{marginTop: 24}}>
                <DispatchBadges t={interpolate(frame, [190, 300], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
              </div>
              <div style={{marginTop: 24, color: COLORS.slate600, fontSize: 20, fontWeight: 700}}>
                ⏱ ĐẾN CHỈ TRONG VÀI GIÂY (thiết kế: dưới 15 giây)
              </div>
            </div>
          </Browser>
        </div>
      </Center>
      {/* Key wrong/right */}
      <Center>
        <div style={{opacity: win(frame, 378, 528)}}>
          <Keypad state={frame < 448 ? 'wrong' : 'right'} dots={frame < 448 ? 4 : 4} />
        </div>
      </Center>
      {/* Decode + XAI */}
      <Center>
        <div style={{opacity: win(frame, 532, 596)}}>
          <DecodedMessage t={interpolate(frame, [532, 596], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
        </div>
      </Center>
      {/* Tracking receipt */}
      <Center>
        <div style={{opacity: win(frame, 602, 736)}}>
          <TrackingReceipt code="K7R-4XZ" t={frame - 602} />
        </div>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= C5 — CON SỐ (30s) =================
export const C5Numbers: React.FC = () => {
  const frame = useCurrentFrame();
  const cues: Cue[] = [
    {f0: 0, f1: 208, en: 'Our Vietnamese AI reached macro F1 0.7453 — trained by students on 1,658 real sentences.', vn: 'AI tiếng Việt đạt macro F1 0,7453 — tự huấn luyện trên 1.658 câu thật.'},
    {f0: 240, f1: 418, en: 'A rule-based baseline scores 0.1541. The gap is life-or-death classification.', vn: 'Cách tiếp cận quy tắc chỉ đạt 0,1541. Khoảng cách đó là ranh giới tính mạng.'},
    {f0: 450, f1: 598, en: '113 automated tests pass. Two independent zero-knowledge audits pass.', vn: '113 test tự động đều xanh. Hai chuỗi kiểm định zero-knowledge độc lập đều đạt.'},
    {f0: 630, f1: 798, en: 'We publish the numbers that aren\u2019t flattering — a missed emergency is worse than an imperfect score.', vn: 'Chúng em công khai cả con số chưa đẹp — bỏ sót một vụ khẩn cấp tệ hơn điểm số chưa hoàn hảo.'},
    {f0: 806, f1: 898, en: 'Miss the 2-hour deadline? The system escalates to the Department of Education by itself.', vn: 'Quá hạn 2 giờ? Hệ thống TỰ báo lên Sở GD&ĐT — không cần ai bấm nút.'},
  ];
  return (
    <SceneBg tint="#04101F">
      <Center>
        <div style={{opacity: win(frame, 0, 235), fontFamily: FONT, textAlign: 'center'}}>
          <StatCard label="MACRO F1 — PhoBERT tiếng Việt" value={NUMBERS.f1} sub={`1.658 câu thật · 3 lần huấn luyện: 0.3999 → 0.5601 → 0.7453`} />
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 240, 445), width: 900}}>
          <BarCompare t={interpolate(frame, [240, 445], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 452, 625), display: 'flex', gap: 36}}>
          <StatCard label="TEST TỰ ĐỘNG" value={NUMBERS.tests} sub="backend pytest + frontend vitest — 100% xanh" color={COLORS.navySoft} />
          <StatCard label="KIỂM ĐỊNH ZK ĐỘC LẬP" value={NUMBERS.zkChains} sub="widget end-to-end + dashboard giáo viên" />
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 632, 802), display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20}}>
          <div style={{color: COLORS.yellow, fontWeight: 800, fontSize: 26, fontFamily: FONT, letterSpacing: 2}}>
            HONEST METRIC — CÔNG KHAI CẢ SỐ CHƯA ĐẸP
          </div>
          <div style={{display: 'flex', gap: 36}}>
            <StatCard label="RECALL CẤP 4 (KHẨN)" value={NUMBERS.recallL4} sub="ưu tiên không bỏ sót tín hiệu khẩn" color={COLORS.green} />
            <StatCard label="LỚP 2 (CHƯA ĐẸP)" value={NUMBERS.lop2} sub="công khai thay vì giấu" color={COLORS.blueSoft} />
          </div>
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 806, 898)}}>
          <EscrowDiagram t={interpolate(frame, [806, 898], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
        </div>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= C6 — THÍ ĐIỂM THẬT + PHÁP LÝ (15s) =================
export const C6Pilot: React.FC = () => {
  const frame = useCurrentFrame();
  const cues: Cue[] = [
    {f0: 165, f1: 445, en: 'It has run at our own school for weeks, at nearly zero cost. Privacy design maps to GDPR Art. 5, 17, 32 and COPPA\u2019s no-collection route.', vn: 'Đã chạy thật ở chính trường chúng em nhiều tuần, chi phí gần bằng 0. Thiết kế riêng tư ánh xạ GDPR Điều 5, 17, 32 và lộ trình không thu thập của COPPA.'},
  ];
  const cards = [
    {label: 'POSTER A3 TRƯỜNG', at: 10},
    {label: 'BUỔI RA MẮT 20/10/2026', at: 60},
    {label: 'DASHBOARD PHIẾU THẬT (che tên)', at: 110},
  ];
  return (
    <SceneBg>
      <AbsoluteFill style={{display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 40}}>
        <div style={{display: 'flex', gap: 24}}>
          {cards.map((c) => {
            const p = win(frame, c.at, 460, 12, 0);
            return (
              <div
                key={c.label}
                style={{
                  width: 300,
                  height: 200,
                  borderRadius: 16,
                  background: COLORS.navySoft,
                  border: `2px dashed ${COLORS.slate400}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  opacity: p,
                  transform: `translateY(${(1 - p) * 24}px)`,
                  color: COLORS.slate200,
                  fontFamily: FONT,
                  fontWeight: 700,
                  fontSize: 18,
                  textAlign: 'center',
                  padding: 16,
                }}
              >
                {c.label}
                <div style={{fontSize: 12, color: COLORS.slate400, marginTop: 8}}>(thay bằng footage thật khi dựng)</div>
              </div>
            );
          })}
        </div>
        <div style={{display: 'flex', gap: 16, marginTop: 20, fontFamily: FONT}}>
          {['~0đ/năm', 'GDPR Art. 5 · 17 · 32', 'COPPA — no-collection', 'Pilot 20/10/2026'].map((t, i) => {
            const p = win(frame, 40 + i * 25, 460, 10, 0);
            return (
              <div
                key={t}
                style={{
                  background: COLORS.orange,
                  color: COLORS.white,
                  borderRadius: 24,
                  padding: '10px 22px',
                  fontWeight: 800,
                  fontSize: 18,
                  opacity: p,
                }}
              >
                {t}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= C7 — TẦM NHÌN (20s) =================
export const C7Vision: React.FC = () => {
  const frame = useCurrentFrame();
  const cues: Cue[] = [
    {f0: 0, f1: 208, en: 'Everything is open source. A one-click kit lets any school deploy in an afternoon.', vn: 'Toàn bộ mã nguồn mở. Bộ cài 1 cú click giúp mọi trường triển khai trong một buổi chiều.'},
    {f0: 225, f1: 388, en: 'We are not asking you to believe us — we are inviting you to build with us.', vn: 'Chúng em không xin bạn tin — chúng em mời bạn CÙNG XÂY.'},
    {f0: 405, f1: 592, en: 'A cry for help needs no name — only the promise of safety.', vn: 'Một lời khóc cầu không cần danh tính — chỉ cần được tin là an toàn.'},
  ];
  const dots = [
    {x: '22%', y: '55%', at: 30},
    {x: '45%', y: '35%', at: 60},
    {x: '68%', y: '60%', at: 90},
    {x: '82%', y: '42%', at: 120},
  ];
  return (
    <SceneBg>
      {/* Map dots */}
      <Center>
        <div style={{opacity: win(frame, 0, 225), fontFamily: FONT, textAlign: 'center', position: 'relative', width: 1100, height: 420}}>
          <div style={{color: COLORS.white, fontSize: 64, fontWeight: 800, marginTop: 40}}>OPEN SOURCE · 1-CLICK KIT</div>
          <div style={{color: COLORS.slate400, fontSize: 26, marginTop: 14}}>bo-cai/ — cài cho 1 trường mới, quy trình từng bước</div>
          {dots.map((d, i) => {
            const p = win(frame, d.at, 240, 12, 0);
            return (
              <div
                key={i}
                style={{
                  position: 'absolute',
                  left: d.x,
                  top: d.y,
                  width: 18,
                  height: 18,
                  borderRadius: 9,
                  background: COLORS.orange,
                  boxShadow: `0 0 24px ${COLORS.orange}`,
                  opacity: p,
                }}
              />
            );
          })}
        </div>
      </Center>
      {/* Build together */}
      <Center>
        <div style={{opacity: win(frame, 228, 398), textAlign: 'center', fontFamily: FONT}}>
          <div style={{color: COLORS.white, fontSize: 84, fontWeight: 800}}>BUILD WITH US</div>
          <div style={{color: COLORS.orange, fontSize: 34, fontWeight: 700, marginTop: 12}}>Cùng xây — cùng bảo vệ</div>
        </div>
      </Center>
      {/* Final quote */}
      <Center>
        <div style={{opacity: win(frame, 406, 598), textAlign: 'center', fontFamily: FONT}}>
          <div style={{color: COLORS.white, fontSize: 52, fontWeight: 800, maxWidth: 1300}}>
            “A cry for help needs no name — only the promise of safety.”
          </div>
          <div style={{color: COLORS.slate400, fontSize: 28, marginTop: 18}}>
            “Một lời khóc cầu không cần danh tính — chỉ cần được tin là an toàn.”
          </div>
          <div style={{color: COLORS.orange, fontSize: 22, fontWeight: 700, marginTop: 36, letterSpacing: 2}}>
            ĐỘI STEG-SHIELD · THPT DƯƠNG VĂN THÌ · DATA FOR LIFE 2026 · TOP 30
          </div>
        </div>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

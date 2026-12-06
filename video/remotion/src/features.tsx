/**
 * STEG-SHIELD — 7 clip tính năng độc lập (dùng gian hàng, Q&A, nhúng slide).
 * Mỗi clip kể 1 tính năng trong 8–30 giây; có caption EN + VN.
 */
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {COLORS, FONT} from './theme';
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
import {C5Numbers} from './scenes';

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

const Title: React.FC<{text: string}> = ({text}) => (
  <div
    style={{
      position: 'absolute',
      top: 60,
      left: 0,
      right: 0,
      textAlign: 'center',
      color: COLORS.orange,
      fontSize: 30,
      fontWeight: 800,
      letterSpacing: 2,
      fontFamily: FONT,
    }}
  >
    {text}
  </div>
);

// ================= Cổng ẩn (12s) =================
export const FeatureHiddenGate: React.FC = () => {
  const frame = useCurrentFrame();
  const ringP = interpolate(frame, [40, 130], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cues: Cue[] = [
    {f0: 10, f1: 120, en: 'Just a normal school portal…', vn: 'Chỉ là cổng học tập bình thường…'},
    {f0: 130, f1: 350, en: 'Hold the logo for 3 seconds — a hidden gate opens. No app to install.', vn: 'Giữ logo 3 giây — cổng ẩn mở. Không cần cài app.'},
  ];
  return (
    <SceneBg>
      <Title text="TÍNH NĂNG 1 — CỔNG ẨN TRONG CỔNG HỌC TẬP" />
      <Center>
        <div style={{position: 'relative', opacity: frame < 180 ? 1 : 0, transition: 'opacity 0.3s'}}>
          <Browser>
            <PortalScreen />
          </Browser>
          <GateRing progress={ringP} />
        </div>
        <div
          style={{
            opacity: win(frame, 180, 360),
            textAlign: 'center',
            fontFamily: FONT,
          }}
        >
          <div style={{fontSize: 90}}>🚪✨</div>
          <div style={{color: COLORS.white, fontSize: 40, fontWeight: 800, marginTop: 16}}>
            CỔNG AN TOÀN — web-based, 3KB script, 5 phút nhúng
          </div>
        </div>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= Gửi tin stego (15s) =================
export const FeatureStegoSend: React.FC = () => {
  const frame = useCurrentFrame();
  const typeN = Math.floor(interpolate(frame, [10, 130], [0, 46], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const MSG = 'Nhóm bạn hẹn nhau đánh em ngay sau giờ tan học.';
  const encT = interpolate(frame, [150, 270], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cues: Cue[] = [
    {f0: 5, f1: 140, en: 'The student writes the report on a disguised portal.', vn: 'Học sinh viết báo cáo trên cổng ngụy trang.'},
    {f0: 150, f1: 268, en: 'Encrypted on the device: PBKDF2 150,000 rounds · AES-256-GCM · 2.0 ms.', vn: 'Mã hóa trên máy: PBKDF2 150.000 vòng · AES-256-GCM · 2,0 ms.'},
    {f0: 275, f1: 445, en: 'Hidden inside a homework image — PSNR 74.22 dB, the eye sees zero difference.', vn: 'Giấu vào ảnh bài tập — PSNR 74,22 dB, mắt thấy 0 khác biệt.'},
  ];
  return (
    <SceneBg>
      <Title text="TÍNH NĂNG 2 — MÃ HÓA & GIẤU VÀO ẢNH BÀI TẬP" />
      <Center>
        <div style={{opacity: win(frame, 0, 145)}}>
          <Phone>
            <HiddenForm typed={MSG.slice(0, typeN)} level={4} />
          </Phone>
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 148, 272), width: 800}}>
          <EncryptFlow t={encT} />
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 275, 450)}}>
          <HomeworkImage stego />
        </div>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= Panic mode (8s) =================
export const FeaturePanicMode: React.FC = () => {
  const frame = useCurrentFrame();
  const flash = interpolate(frame, [140, 150, 160], [0, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cues: Cue[] = [
    {f0: 5, f1: 118, en: 'Phone snatched mid-report? Three fingers.', vn: 'Bị giật máy giữa chừng? Ba ngón tay.'},
    {f0: 122, f1: 235, en: 'Homework replaces everything in 0.1 second — session wiped.', vn: 'Bài tập thay thế mọi thứ trong 0,1 giây — xóa sạch phiên.'},
  ];
  return (
    <SceneBg>
      <Title text="TÍNH NĂNG 3 — PANIC MODE" />
      <Center>
        <Phone>
          {frame < 148 ? <HiddenForm typed="Nhóm bạn hẹn nhau đánh em..." level={4} /> : <MathSolutionScreen />}
        </Phone>
        {frame >= 30 && frame < 138 && (
          <div style={{position: 'absolute', display: 'flex', justifyContent: 'center', width: '100%'}}>
            <ThreeFingers t={(frame - 30) / 100} />
          </div>
        )}
      </Center>
      <AbsoluteFill style={{background: COLORS.white, opacity: flash}} />
      <Center>
        <div style={{opacity: frame >= 160 ? 1 : 0, textAlign: 'center', fontFamily: FONT}}>
          <div style={{color: COLORS.orange, fontSize: 120, fontWeight: 800}}>0,1s</div>
        </div>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= Điều phối + Escrow SLA (12s) =================
export const FeatureDispatchEscrow: React.FC = () => {
  const frame = useCurrentFrame();
  const cues: Cue[] = [
    {f0: 8, f1: 170, en: 'Level 4 alarm reaches the school board in seconds — email + SMS + super admin.', vn: 'Báo động Cấp 4 đến BGH trong vài giây — email + SMS + super admin.'},
    {f0: 180, f1: 355, en: 'Missed the SLA? The report escalates to the Department of Education automatically.', vn: 'Quá hạn SLA? Phiếu TỰ ĐỘNG được báo lên Sở GD&ĐT.'},
  ];
  return (
    <SceneBg>
      <Title text="TÍNH NĂNG 4 — ĐIỀU PHỐI ĐA ĐIỂM + SLA ESCROW" />
      <Center>
        <div style={{opacity: win(frame, 0, 185), fontFamily: FONT}}>
          <Browser url="dashboard.truong-hoc.vn/reports" width={1200} height={480}>
            <div style={{padding: 18}}>
              <DashReportRow appear={interpolate(frame, [10, 40], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} label="Báo cáo mới — ảnh bài tập (mã hóa)" level={4} />
              <div style={{marginTop: 24}}>
                <DispatchBadges t={interpolate(frame, [40, 150], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
              </div>
            </div>
          </Browser>
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 190, 360)}}>
          <EscrowDiagram t={interpolate(frame, [190, 355], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
        </div>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= Dashboard giải mã (15s) =================
export const FeatureDashboardDecode: React.FC = () => {
  const frame = useCurrentFrame();
  const cues: Cue[] = [
    {f0: 5, f1: 150, en: 'Wrong key? Locked — the server itself never holds content.', vn: 'Sai mã? Khoá kín — bản thân server không bao giờ giữ nội dung.'},
    {f0: 158, f1: 300, en: 'Right key? The story appears with AI-highlighted danger words + 20s voice note.', vn: 'Đúng mã? Câu chuyện hiện ra với AI tô đỏ từ khóa nguy hiểm + ghi âm 20s.'},
    {f0: 306, f1: 445, en: 'Every unlock is written to the audit log — power with a trail.', vn: 'Mỗi lần mở đều ghi audit log — quyền đi kèm dấu vết.'},
  ];
  return (
    <SceneBg>
      <Title text="TÍNH NĂNG 5 — DASHBOARD BGH GIẢI MÃ (ZERO-KNOWLEDGE)" />
      <Center>
        <div style={{opacity: win(frame, 0, 158)}}>
          <Keypad state={frame < 80 ? 'wrong' : 'right'} dots={4} />
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 160, 300)}}>
          <DecodedMessage t={interpolate(frame, [160, 300], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 306, 450), fontFamily: FONT, textAlign: 'center'}}>
          <div style={{fontSize: 80}}>📋✅</div>
          <div style={{color: COLORS.white, fontSize: 34, fontWeight: 800, marginTop: 12}}>
            AUDIT LOG — login · view · decode · mỗi thao tác đều có dấu vết
          </div>
        </div>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= Mã truy vết (10s) =================
export const FeatureTrackingCode: React.FC = () => {
  const frame = useCurrentFrame();
  const cues: Cue[] = [
    {f0: 5, f1: 140, en: 'The student keeps a 6-character code — like a parcel tracking number.', vn: 'Học sinh giữ mã 6 ký tự — như mã vận đơn bưu kiện.'},
    {f0: 148, f1: 295, en: 'Follow progress anytime, from any device — fully anonymous.', vn: 'Theo dõi tiến độ bất cứ lúc nào, từ bất cứ thiết bị nào — ẩn danh hoàn toàn.'},
  ];
  return (
    <SceneBg>
      <Title text="TÍNH NĂNG 6 — MÃ TRUY VẾT 2 CHIỀU" />
      <Center>
        <div style={{opacity: win(frame, 0, 145)}}>
          <TrackingReceipt code="K7R-4XZ" t={frame} />
        </div>
      </Center>
      <Center>
        <div style={{opacity: win(frame, 150, 300)}}>
          <TrackStatus t={interpolate(frame, [150, 300], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
        </div>
      </Center>
      <CaptionTrack cues={cues} />
    </SceneBg>
  );
};

// ================= Con số kiểm định (30s) =================
export const FeatureNumbers: React.FC = C5Numbers;

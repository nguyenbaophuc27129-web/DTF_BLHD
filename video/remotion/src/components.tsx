/**
 * STEG-SHIELD — components dùng chung cho các scene Remotion.
 * Mockup UI thuần React/CSS (không ảnh thật) — footage quay thật ghép sau bằng editor.
 */
import React from 'react';
import {
  AbsoluteFill,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {COLORS, FONT} from './theme';

// ---------- Nền scene ----------
export const SceneBg: React.FC<{tint?: string; children?: React.ReactNode}> = ({tint = COLORS.navy, children}) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(1200px 800px at 70% 20%, ${COLORS.navySoft}22, transparent 60%), linear-gradient(160deg, ${tint} 0%, ${COLORS.navyDeep} 100%)`,
      fontFamily: FONT,
    }}
  >
    {children}
  </AbsoluteFill>
);

// ---------- Caption song ngữ (EN chính + VN dưới) ----------
export interface Cue {
  f0: number; // frame bắt đầu (local trong Sequence)
  f1: number; // frame kết thúc
  en: string;
  vn: string;
}

export const CaptionTrack: React.FC<{cues: Cue[]}> = ({cues}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const cue = cues.find((c) => frame >= c.f0 && frame < c.f1);
  if (!cue) return null;
  const fade = 6; // frames fade in/out
  const opacity = interpolate(
    frame,
    [cue.f0, cue.f0 + fade, cue.f1 - fade, cue.f1],
    [0, 1, 1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}
  );
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        bottom: 46,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 8,
        opacity,
      }}
    >
      <div
        style={{
          color: COLORS.white,
          fontSize: 44,
          fontWeight: 700,
          textShadow: '0 2px 12px rgba(0,0,0,0.6)',
          maxWidth: 1500,
          textAlign: 'center',
          lineHeight: 1.25,
        }}
      >
        {cue.en}
      </div>
      <div
        style={{
          color: COLORS.slate400,
          fontSize: 28,
          fontWeight: 500,
          textShadow: '0 2px 10px rgba(0,0,0,0.6)',
          maxWidth: 1400,
          textAlign: 'center',
          lineHeight: 1.3,
        }}
      >
        {cue.vn}
      </div>
    </div>
  );
};

// ---------- Khung điện thoại ----------
export const Phone: React.FC<{
  children: React.ReactNode;
  scale?: number;
}> = ({children, scale = 1}) => (
  <div
    style={{
      width: 380 * scale,
      height: 780 * scale,
      borderRadius: 44 * scale,
      border: `10px solid ${COLORS.slate900}`,
      background: COLORS.white,
      overflow: 'hidden',
      boxShadow: '0 30px 80px rgba(0,0,0,0.5)',
      position: 'relative',
    }}
  >
    <div
      style={{
        position: 'absolute',
        top: 10 * scale,
        left: '50%',
        transform: 'translateX(-50%)',
        width: 120 * scale,
        height: 16 * scale,
        borderRadius: 10 * scale,
        background: COLORS.slate900,
        zIndex: 5,
      }}
    />
    <div style={{width: '100%', height: '100%'}}>{children}</div>
  </div>
);

// ---------- Khung trình duyệt / laptop ----------
export const Browser: React.FC<{
  children: React.ReactNode;
  url?: string;
  width?: number;
  height?: number;
}> = ({children, url = 'truong-hoc.vn/cong-hoc-tap', width = 1100, height = 700}) => (
  <div
    style={{
      width,
      height,
      borderRadius: 16,
      overflow: 'hidden',
      border: `2px solid ${COLORS.slate600}`,
      background: COLORS.white,
      boxShadow: '0 30px 80px rgba(0,0,0,0.5)',
    }}
  >
    <div
      style={{
        height: 40,
        background: COLORS.slate900,
        display: 'flex',
        alignItems: 'center',
        gap: 8,
        padding: '0 14px',
      }}
    >
      {[COLORS.red, COLORS.yellow, COLORS.green].map((c) => (
        <div key={c} style={{width: 12, height: 12, borderRadius: 6, background: c}} />
      ))}
      <div
        style={{
          marginLeft: 12,
          flex: 1,
          background: COLORS.slate600,
          borderRadius: 8,
          color: COLORS.slate200,
          fontSize: 14,
          padding: '3px 12px',
          fontFamily: 'monospace',
        }}
      >
        {url}
      </div>
    </div>
    <div style={{height: height - 40}}>{children}</div>
  </div>
);

// ---------- Cổng học tập bình thường ----------
export const PortalScreen: React.FC = () => (
  <div style={{width: '100%', height: '100%', background: '#F8FAFC', fontFamily: FONT}}>
    <div
      style={{
        height: 56,
        background: COLORS.navy,
        color: COLORS.white,
        display: 'flex',
        alignItems: 'center',
        padding: '0 18px',
        fontSize: 16,
        fontWeight: 700,
      }}
    >
      CỔNG HỌC TẬP — THPT DƯƠNG VĂN THÌ
    </div>
    <div style={{padding: 18}}>
      <div style={{background: COLORS.white, border: `1px solid ${COLORS.slate200}`, borderRadius: 12, padding: 16}}>
        <div style={{color: COLORS.navy, fontWeight: 700, fontSize: 15}}>
          BÀI TẬP TOÁN — ĐẠI SỐ 11
        </div>
        <div style={{color: COLORS.slate600, fontSize: 13, marginTop: 8, lineHeight: 1.6}}>
          Bài 1: Giải phương trình x² − 5x + 6 = 0<br />
          Bài 2: Rút gọn biểu thức (a + b)² − (a − b)²<br />
          Bài 3: Cho hàm số y = ax² + bx + c…
        </div>
      </div>
      <div style={{display: 'flex', gap: 10, marginTop: 14}}>
        {['THỜI KHÓA BIỂU', 'ĐIỂM', 'KHẢO SÁT'].map((t) => (
          <div
            key={t}
            style={{
              flex: 1,
              background: COLORS.white,
              border: `1px solid ${COLORS.slate200}`,
              borderRadius: 10,
              padding: '10px 8px',
              textAlign: 'center',
              color: COLORS.navySoft,
              fontSize: 11,
              fontWeight: 700,
            }}
          >
            {t}
          </div>
        ))}
      </div>
    </div>
  </div>
);

// ---------- Vòng giữ logo 3 giây ----------
export const GateRing: React.FC<{progress: number}> = ({progress}) => {
  const size = 64;
  const r = (size - 10) / 2;
  const c = 2 * Math.PI * r;
  return (
    <div
      style={{
        position: 'absolute',
        bottom: 18,
        left: 18,
        width: size,
        height: size,
        borderRadius: 16,
        background: COLORS.navy,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div style={{color: COLORS.white, fontWeight: 800, fontSize: 22}}>S</div>
      <svg
        width={size}
        height={size}
        style={{position: 'absolute', transform: 'rotate(-90deg)'}}
      >
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          stroke={COLORS.orange}
          strokeWidth={5}
          fill="none"
          strokeDasharray={c}
          strokeDashoffset={c * (1 - progress)}
          strokeLinecap="round"
        />
      </svg>
    </div>
  );
};

// ---------- Form cổng ẩn ----------
export const HiddenForm: React.FC<{typed: string; level: number}> = ({typed, level}) => {
  const frame = useCurrentFrame();
  const glow = 18 + 8 * Math.sin(frame / 6);
  return (
    <div style={{width: '100%', height: '100%', background: '#F8FAFC', fontFamily: FONT}}>
      <div
        style={{
          height: 56,
          background: COLORS.navy,
          color: COLORS.white,
          display: 'flex',
          alignItems: 'center',
          padding: '0 18px',
          fontSize: 16,
          fontWeight: 700,
        }}
      >
        CỔNG AN TOÀN — ẨN DANH 100%
      </div>
      <div style={{padding: 16}}>
        <div
          style={{
            background: COLORS.white,
            border: `2px solid ${COLORS.blue}`,
            borderRadius: 12,
            padding: 14,
            minHeight: 150,
            color: COLORS.slate900,
            fontSize: 14,
            lineHeight: 1.6,
          }}
        >
          {typed}
          <span style={{color: COLORS.blue}}>|</span>
        </div>
        <div style={{display: 'flex', gap: 8, marginTop: 12}}>
          {[1, 2, 3, 4].map((l) => (
            <div
              key={l}
              style={{
                flex: 1,
                textAlign: 'center',
                padding: '8px 0',
                borderRadius: 8,
                fontSize: 11,
                fontWeight: 700,
                background: l === level ? COLORS.red : COLORS.slate200,
                color: l === level ? COLORS.white : COLORS.slate600,
              }}
            >
              Cấp {l}
            </div>
          ))}
        </div>
        <div
          style={{
            marginTop: 14,
            background: COLORS.blue,
            color: COLORS.white,
            borderRadius: 10,
            textAlign: 'center',
            padding: '12px 0',
            fontWeight: 700,
            fontSize: 14,
            boxShadow: `0 0 ${glow}px ${COLORS.blue}`,
          }}
        >
          MÃ HÓA & GỬI AN TOÀN
        </div>
      </div>
    </div>
  );
};

// ---------- Luồng mã hóa ----------
export const EncryptFlow: React.FC<{t: number}> = ({t}) => {
  const stages = [
    {name: 'PBKDF2 — 150.000 vòng', ms: '103 ms', color: COLORS.navySoft},
    {name: 'AES-256-GCM', ms: '2,0 ms', color: COLORS.blue},
    {name: 'LSB → ảnh bài tập', ms: '2,4 ms', color: COLORS.orange},
  ];
  return (
    <div style={{display: 'flex', flexDirection: 'column', gap: 18, fontFamily: FONT}}>
      {stages.map((s, i) => {
        const p = interpolate(t, [i / 3, (i + 0.7) / 3], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });
        return (
          <div key={s.name}>
            <div style={{color: COLORS.white, fontSize: 20, fontWeight: 700, marginBottom: 8}}>
              {s.name} <span style={{color: COLORS.slate400, fontWeight: 500}}>· {s.ms}</span>
            </div>
            <div style={{height: 14, background: 'rgba(255,255,255,0.08)', borderRadius: 7}}>
              <div
                style={{
                  width: `${p * 100}%`,
                  height: '100%',
                  borderRadius: 7,
                  background: s.color,
                }}
              />
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ---------- Ảnh bài tập có tin giấu ----------
export const HomeworkImage: React.FC<{stego: boolean}> = ({stego}) => (
  <div
    style={{
      width: 460,
      background: COLORS.white,
      borderRadius: 12,
      padding: 18,
      fontFamily: FONT,
      boxShadow: '0 20px 50px rgba(0,0,0,0.4)',
      position: 'relative',
    }}
  >
    <div style={{color: COLORS.slate900, fontWeight: 700, fontSize: 16}}>
      BÀI TẬP TOÁN — ĐẠI SỐ 11
    </div>
    <div style={{color: COLORS.slate600, fontSize: 14, marginTop: 10, lineHeight: 1.7}}>
      Bài 1: Giải phương trình x² − 5x + 6 = 0<br />
      Bài 2: Rút gọn (a + b)² − (a − b)²<br />
      Bài 3: Cho hàm số y = ax² + bx + c…
    </div>
    {stego && (
      <>
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundImage:
              'radial-gradient(rgba(59,130,246,0.35) 1px, transparent 1px)',
            backgroundSize: '14px 14px',
            opacity: 0.5,
            borderRadius: 12,
          }}
        />
        <div
          style={{
            position: 'absolute',
            top: -14,
            right: -14,
            background: COLORS.orange,
            color: COLORS.white,
            borderRadius: 20,
            padding: '6px 14px',
            fontSize: 14,
            fontWeight: 800,
          }}
        >
          PSNR 74,22 dB · mắt thường: 0 khác biệt
        </div>
      </>
    )}
  </div>
);

// ---------- Màn hình bài giải Toán (panic) ----------
export const MathSolutionScreen: React.FC = () => (
  <div style={{width: '100%', height: '100%', background: '#FDFDFB', fontFamily: FONT}}>
    <div style={{padding: 18}}>
      <div style={{color: COLORS.slate900, fontWeight: 700, fontSize: 15}}>
        GIẢI BÀI TẬP — ĐẠI SỐ 11
      </div>
      <div style={{color: COLORS.slate600, fontSize: 14, marginTop: 12, lineHeight: 1.8}}>
        Bài 1: x² − 5x + 6 = 0<br />
        Δ = 25 − 24 = 1 → x₁ = 2, x₂ = 3<br /><br />
        Bài 2: (a + b)² − (a − b)² = 4ab<br /><br />
        Bài 3: Đồ thị hàm số cắt Ox tại…
      </div>
    </div>
  </div>
);

// ---------- Ba ngón tay ----------
export const ThreeFingers: React.FC<{t: number}> = ({t}) => {
  const p = interpolate(t, [0, 0.6], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <div style={{display: 'flex', gap: 14, alignItems: 'center'}}>
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          style={{
            width: 54,
            height: 54,
            borderRadius: 27,
            border: `4px solid ${COLORS.white}`,
            background: `rgba(249,115,22,${0.4 + 0.2 * i})`,
            transform: `scale(${0.5 + 0.5 * p})`,
            opacity: p,
          }}
        />
      ))}
    </div>
  );
};

// ---------- Dashboard BGH — hàng báo cáo ----------
export const DashReportRow: React.FC<{appear: number; label: string; level: number}> = ({
  appear,
  label,
  level,
}) => (
  <div
    style={{
      display: 'flex',
      alignItems: 'center',
      gap: 14,
      background: COLORS.white,
      borderRadius: 12,
      padding: '12px 16px',
      fontFamily: FONT,
      opacity: appear,
      transform: `translateY(${(1 - appear) * 24}px)`,
    }}
  >
    <div
      style={{
        width: 54,
        height: 54,
        borderRadius: 8,
        background: '#EEF2F7',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontSize: 24,
      }}
    >
      🖼
    </div>
    <div style={{flex: 1}}>
      <div style={{color: COLORS.slate900, fontWeight: 700, fontSize: 16}}>{label}</div>
      <div style={{color: COLORS.slate600, fontSize: 13}}>Ảnh mã hóa · SHA-256 · không plaintext</div>
    </div>
    <div
      style={{
        background: level === 4 ? COLORS.red : COLORS.orange,
        color: COLORS.white,
        borderRadius: 16,
        padding: '6px 14px',
        fontWeight: 800,
        fontSize: 14,
      }}
    >
      Cấp {level}
    </div>
  </div>
);

// ---------- Điều phối đa điểm ----------
export const DispatchBadges: React.FC<{t: number}> = ({t}) => {
  const items = [
    {icon: '✉️', label: 'EMAIL BGH', at: 0.25},
    {icon: '📱', label: 'SMS BGH', at: 0.45},
    {icon: '🔔', label: 'SUPER_ADMIN', at: 0.65},
  ];
  return (
    <div style={{display: 'flex', gap: 18, fontFamily: FONT}}>
      {items.map((it) => {
        const p = interpolate(t, [it.at, it.at + 0.2], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });
        return (
          <div
            key={it.label}
            style={{
              background: COLORS.white,
              borderRadius: 14,
              padding: '16px 22px',
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              opacity: p,
              transform: `translateY(${(1 - p) * 30}px) scale(${0.9 + 0.1 * p})`,
              boxShadow: '0 16px 40px rgba(0,0,0,0.4)',
            }}
          >
            <span style={{fontSize: 30}}>{it.icon}</span>
            <div>
              <div style={{color: COLORS.slate900, fontWeight: 800, fontSize: 18}}>{it.label}</div>
              <div style={{color: COLORS.green, fontWeight: 700, fontSize: 14}}>ĐÃ GIAO ✓</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ---------- Sơ đồ Escrow tự báo Sở ----------
export const EscrowDiagram: React.FC<{t: number}> = ({t}) => {
  const arrowP = interpolate(t, [0.15, 0.45], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const boxP = interpolate(t, [0.45, 0.65], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 0, fontFamily: FONT}}>
      <div
        style={{
          background: COLORS.white,
          borderRadius: 16,
          padding: '20px 26px',
          boxShadow: '0 16px 40px rgba(0,0,0,0.4)',
        }}
      >
        <div style={{fontSize: 40}}>⏰</div>
        <div style={{color: COLORS.red, fontWeight: 800, fontSize: 20, marginTop: 6}}>
          BGH quá hạn SLA
        </div>
        <div style={{color: COLORS.slate600, fontSize: 14}}>Cấp 4 · SLA 2 giờ</div>
      </div>
      <div
        style={{
          width: 140 * arrowP,
          height: 6,
          background: COLORS.red,
          borderRadius: 3,
        }}
      />
      <div
        style={{
          background: COLORS.white,
          borderRadius: 16,
          padding: '20px 26px',
          opacity: boxP,
          boxShadow: '0 16px 40px rgba(0,0,0,0.4)',
        }}
      >
        <div style={{fontSize: 40}}>🛡️</div>
        <div style={{color: COLORS.navy, fontWeight: 800, fontSize: 20, marginTop: 6}}>
          SỞ GD&ĐT
        </div>
        <div style={{color: COLORS.red, fontWeight: 700, fontSize: 14}}>
          TỰ ĐỘNG nhận cảnh báo — không cần ai bấm
        </div>
      </div>
    </div>
  );
};

// ---------- Bàn phím mã bảo mật ----------
export const Keypad: React.FC<{state: 'wrong' | 'right'; dots: number}> = ({state, dots}) => (
  <div style={{fontFamily: FONT, textAlign: 'center'}}>
    <div
      style={{
        background: COLORS.white,
        borderRadius: 12,
        padding: '14px 20px',
        display: 'inline-block',
        minWidth: 320,
        border: `3px solid ${state === 'wrong' ? COLORS.red : state === 'right' ? COLORS.green : COLORS.slate400}`,
        color: COLORS.slate900,
        fontSize: 22,
        letterSpacing: 8,
        fontFamily: 'monospace',
        fontWeight: 800,
        textAlign: 'center',
      }}
    >
      {'•'.repeat(dots)}
    </div>
    <div
      style={{
        marginTop: 14,
        fontSize: 20,
        fontWeight: 800,
        color: state === 'wrong' ? COLORS.red : COLORS.green,
      }}
    >
      {state === 'wrong' ? '✕ SAI MÃ — KHOÁ KÍN' : '✓ ĐÚNG MÃ — ĐANG GIẢI MÃ'}
    </div>
  </div>
);

// ---------- Nội dung giải mã + XAI tô đỏ ----------
export const DecodedMessage: React.FC<{t: number}> = ({t}) => {
  const parts: Array<{text: string; hot?: boolean}> = [
    {text: 'Nhóm bạn hẹn nhau '},
    {text: 'đánh', hot: true},
    {text: ' em ngay sau giờ tan học ở '},
    {text: 'cổng trường', hot: true},
    {text: '. Em sợ quá, các cô giúp em với.'},
  ];
  const reveal = Math.min(1, t * 1.6);
  const visible = Math.ceil(parts.length * reveal);
  return (
    <div style={{fontFamily: FONT}}>
      <div
        style={{
          background: COLORS.white,
          borderRadius: 14,
          padding: '22px 26px',
          color: COLORS.slate900,
          fontSize: 22,
          lineHeight: 1.8,
          boxShadow: '0 16px 40px rgba(0,0,0,0.4)',
          maxWidth: 860,
        }}
      >
        {parts.slice(0, visible).map((p, i) => (
          <span
            key={i}
            style={
              p.hot
                ? {
                    background: 'rgba(220,38,38,0.15)',
                    color: COLORS.red,
                    fontWeight: 800,
                    borderBottom: `3px solid ${COLORS.red}`,
                  }
                : undefined
            }
          >
            {p.text}
          </span>
        ))}
      </div>
      <div style={{display: 'flex', alignItems: 'flex-end', gap: 5, marginTop: 18, height: 44}}>
        {Array.from({length: 28}).map((_, i) => {
          const h = 8 + Math.abs(Math.sin(i * 0.9 + t * 10)) * 34;
          return (
            <div
              key={i}
              style={{
                width: 7,
                height: h,
                borderRadius: 3,
                background: COLORS.orange,
                opacity: 0.5 + 0.5 * Math.abs(Math.sin(i + t * 6)),
              }}
            />
          );
        })}
        <span style={{color: COLORS.slate400, marginLeft: 12, fontSize: 16}}>
          🔊 Ghi âm 20s đã đính kèm
        </span>
      </div>
    </div>
  );
};

// ---------- Biên nhận mã truy vết ----------
export const TrackingReceipt: React.FC<{code: string; t: number}> = ({code, t}) => {
  const p = interpolate(t, [0, 0.4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div
      style={{
        background: COLORS.white,
        borderRadius: 18,
        padding: '30px 44px',
        textAlign: 'center',
        fontFamily: FONT,
        opacity: p,
        transform: `scale(${0.9 + 0.1 * p})`,
        boxShadow: '0 24px 60px rgba(0,0,0,0.5)',
      }}
    >
      <div style={{color: COLORS.slate600, fontSize: 16, fontWeight: 700}}>
        BIÊN NHẬN — GHI LẠI ĐỂ THEO DÕI, VẪN ẨN DANH
      </div>
      <div
        style={{
          fontSize: 64,
          fontWeight: 800,
          fontFamily: 'monospace',
          color: COLORS.navy,
          letterSpacing: 6,
          marginTop: 10,
        }}
      >
        {code}
      </div>
      <div style={{color: COLORS.slate400, fontSize: 14, marginTop: 10}}>
        SHA-256 biên nhận = chìa bổ sung bằng chứng, không ai giả mạo được
      </div>
    </div>
  );
};

// ---------- Trang tra cứu mã ----------
export const TrackStatus: React.FC<{t: number}> = ({t}) => {
  const steps = [
    {label: 'ĐÃ NHẬN', done: 0.2},
    {label: 'ĐÃ ĐIỀU PHỐI — BGH', done: 0.45},
    {label: 'TRONG XỬ LÝ — SLA còn 1h 12m', done: 0.7},
  ];
  return (
    <div style={{fontFamily: FONT}}>
      <div style={{color: COLORS.slate400, fontSize: 16, marginBottom: 16, textAlign: 'center'}}>
        Tra cứu mã K7R-4XZ · không lộ nội dung, không lộ danh tính
      </div>
      <div style={{display: 'flex', flexDirection: 'column', gap: 12, alignItems: 'center'}}>
        {steps.map((s) => {
          const p = interpolate(t, [s.done, s.done + 0.15], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          });
          return (
            <div
              key={s.label}
              style={{
                background: COLORS.white,
                borderRadius: 12,
                padding: '12px 22px',
                display: 'flex',
                gap: 12,
                alignItems: 'center',
                opacity: p,
                transform: `translateX(${(1 - p) * 40}px)`,
              }}
            >
              <div
                style={{
                  width: 14,
                  height: 14,
                  borderRadius: 7,
                  background: COLORS.green,
                }}
              />
              <span style={{color: COLORS.slate900, fontWeight: 700, fontSize: 18}}>{s.label}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ---------- Card số liệu ----------
export const StatCard: React.FC<{
  label: string;
  value: string;
  sub?: string;
  color?: string;
}> = ({label, value, sub, color = COLORS.orange}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, 14], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <div
      style={{
        background: COLORS.white,
        borderRadius: 20,
        padding: '26px 32px',
        fontFamily: FONT,
        opacity: p,
        transform: `translateY(${(1 - p) * 30}px)`,
        boxShadow: '0 20px 50px rgba(0,0,0,0.4)',
        minWidth: 320,
      }}
    >
      <div style={{color: COLORS.slate600, fontSize: 16, fontWeight: 700}}>{label}</div>
      <div style={{color, fontSize: 56, fontWeight: 800, marginTop: 6}}>{value}</div>
      {sub && <div style={{color: COLORS.slate400, fontSize: 14, marginTop: 6}}>{sub}</div>}
    </div>
  );
};

// ---------- So sánh 2 cột F1 ----------
export const BarCompare: React.FC<{t: number}> = ({t}) => {
  const max = 760;
  const ruleW = interpolate(t, [0.1, 0.4], [0, max * 0.21], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const aiW = interpolate(t, [0.35, 0.75], [0, max * 0.97], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{fontFamily: FONT, display: 'flex', flexDirection: 'column', gap: 26}}>
      <div>
        <div style={{color: COLORS.slate400, fontSize: 18, marginBottom: 8}}>Rule-based baseline</div>
        <div style={{height: 46, background: 'rgba(255,255,255,0.08)', borderRadius: 10, position: 'relative'}}>
          <div style={{width: ruleW, height: '100%', borderRadius: 10, background: COLORS.blueSoft}} />
          <span
            style={{
              position: 'absolute',
              left: ruleW + 14,
              top: 8,
              color: COLORS.slate200,
              fontWeight: 800,
              fontSize: 26,
            }}
          >
            0.1541
          </span>
        </div>
      </div>
      <div>
        <div style={{color: COLORS.orange, fontSize: 18, fontWeight: 700, marginBottom: 8}}>
          STEG-SHIELD (PhoBERT, 1.658 câu thật)
        </div>
        <div style={{height: 46, background: 'rgba(255,255,255,0.08)', borderRadius: 10, position: 'relative'}}>
          <div style={{width: aiW, height: '100%', borderRadius: 10, background: COLORS.orange}} />
          <span
            style={{
              position: 'absolute',
              left: aiW + 14,
              top: 8,
              color: COLORS.orange,
              fontWeight: 800,
              fontSize: 26,
            }}
          >
            0.7453
          </span>
        </div>
      </div>
    </div>
  );
};

// ---------- fade helper ----------
export const useFade = (inFrames = 10, outFrames = 10) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return interpolate(
    frame,
    [0, inFrames, durationInFrames - outFrames, durationInFrames],
    [0, 1, 1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}
  );
};

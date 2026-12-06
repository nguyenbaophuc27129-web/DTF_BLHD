/**
 * STEG-SHIELD — theme dùng chung cho mọi scene Remotion.
 * Màu khớp design system slide/navy-cam của repo.
 * QUY TẮC: mọi CON SỐ hard-code ở đây phải khớp 02_SO_CHUAN_DUY_NHAT.md.
 */
export const COLORS = {
  navy: '#0B2447',
  navyDeep: '#061429',
  navySoft: '#19376D',
  blue: '#3B82F6',
  blueSoft: '#94A3B8',
  orange: '#F97316',
  orangeSoft: '#FB923C',
  red: '#DC2626',
  green: '#16A34A',
  white: '#FFFFFF',
  slate200: '#E2E8F0',
  slate400: '#94A3B8',
  slate600: '#475569',
  slate900: '#0F172A',
  yellow: '#FACC15',
} as const;

export const FONT =
  '"Be Vietnam Pro", "Segoe UI", Roboto, Arial, sans-serif';

export const FPS = 30;

// ---- Số chuẩn (02_SO_CHUAN_DUY_NHAT.md) — sửa ở 1 chỗ duy nhất ----
export const NUMBERS = {
  f1: '0,7453',
  f1En: '0.7453',
  f1Rule: '0,1541',
  f1RuleEn: '0.1541',
  psnr: '74,22 dB',
  psnrEn: '74.22 dB',
  ssim: '0,99999',
  psnrFull: '51,15 dB',
  tests: '73 + 40',
  zkChains: '10/10 + 11/11',
  pbkdf2: '150.000',
  pbkdf2Ms: '103 ms',
  aesMs: '2,0 ms',
  dispatch: 'dưới 15 giây',
  panic: '0,1 giây',
  recallL4: '87,5%',
  lop2: '64%',
  dataset: '1.658',
  sla: 'L1 24h · L2 12h · L3 2h · L4 2h',
} as const;

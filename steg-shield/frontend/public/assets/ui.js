/* STEG-SHIELD — UI Toast & Modal thay thế toàn bộ alert/confirm/prompt thô */
(function () {
  if (window.StegToast && window.StegModal) return;

  function injectStyles() {
    if (document.getElementById('steg-ui-styles')) return;
    const style = document.createElement('style');
    style.id = 'steg-ui-styles';
    style.textContent = `
      .steg-toast-stack{position:fixed;top:18px;right:18px;z-index:2147483640;display:flex;flex-direction:column;gap:10px;max-width:400px;width:calc(100vw - 36px);pointer-events:none}
      .steg-toast{pointer-events:auto;display:flex;align-items:flex-start;gap:10px;padding:13px 16px;border-radius:12px;background:#0f172a;color:#f8fafc;border:1px solid rgba(148,163,184,0.28);box-shadow:0 14px 36px rgba(2,6,23,0.35);font:13.5px/1.5 "Be Vietnam Pro",system-ui,-apple-system,sans-serif;opacity:0;transform:translateY(-8px);transition:opacity .18s ease,transform .18s ease}
      .steg-toast.show{opacity:1;transform:translateY(0)}
      .steg-toast.ok{border-left:4px solid #16a34a}
      .steg-toast.err{border-left:4px solid #dc2626}
      .steg-toast.warn{border-left:4px solid #f59e0b}
      .steg-toast.info{border-left:4px solid #2563eb}
      .steg-toast-msg{flex:1;white-space:pre-line;word-break:break-word}
      .steg-toast-x{background:none;border:0;color:#94a3b8;cursor:pointer;font-size:15px;line-height:1;padding:0 2px}
      .steg-toast-x:hover{color:#fff}
      .steg-modal-bg{position:fixed;inset:0;z-index:2147483645;background:rgba(15,23,42,0.72);backdrop-filter:blur(5px);display:flex;align-items:center;justify-content:center;padding:16px;font:14px/1.55 "Be Vietnam Pro",system-ui,-apple-system,sans-serif}
      .steg-modal-box{background:#ffffff;color:#0f172a;width:100%;max-width:460px;border-radius:16px;border:1px solid #e2e8f0;box-shadow:0 24px 60px rgba(2,6,23,0.4);overflow:hidden}
      .steg-modal-hd{padding:16px 20px 12px;border-bottom:1px solid #e2e8f0;display:flex;align-items:center;justify-content:space-between;gap:10px}
      .steg-modal-hd b{font-size:15.5px;color:#0f172a}
      .steg-modal-bd{padding:16px 20px;color:#334155;white-space:pre-line;word-break:break-word}
      .steg-modal-ft{padding:12px 20px 16px;display:flex;justify-content:flex-end;gap:10px;background:#f8fafc;border-top:1px solid #e2e8f0}
      .steg-mbtn{border:0;border-radius:10px;padding:9px 16px;font:600 13.5px/1.2 inherit;cursor:pointer;transition:opacity .15s}
      .steg-mbtn:hover{opacity:.92}
      .steg-mbtn.pri{background:#0369a1;color:#fff}
      .steg-mbtn.bad{background:#dc2626;color:#fff}
      .steg-mbtn.gho{background:#e2e8f0;color:#0f172a}
      @media(prefers-color-scheme:dark){
        .steg-modal-box{background:#121b30;color:#e8edf8;border-color:#233250}
        .steg-modal-hd{border-color:#233250}.steg-modal-hd b{color:#f8fafc}
        .steg-modal-bd{color:#cbd5e1}
        .steg-modal-ft{background:#0c1322;border-color:#233250}
        .steg-mbtn.gho{background:#1e293b;color:#e2e8f0}
      }
    `;
    document.head.appendChild(style);
  }

  function ensureStack() {
    injectStyles();
    let st = document.getElementById('steg-toast-stack');
    if (!st) {
      st = document.createElement('div');
      st.id = 'steg-toast-stack';
      st.className = 'steg-toast-stack';
      st.setAttribute('aria-live', 'polite');
      document.body.appendChild(st);
    }
    return st;
  }

  function escHtml(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  }

  const ICONS = { ok: '✅', err: '⚠️', warn: '🔔', info: 'ℹ️' };

  const StegToast = {
    show(msg, type = 'info', duration = 4200) {
      const stack = ensureStack();
      const t = document.createElement('div');
      const kind = ICONS[type] ? type : 'info';
      t.className = 'steg-toast ' + kind;
      t.innerHTML = `<span>${ICONS[kind]}</span><div class="steg-toast-msg">${escHtml(msg)}</div><button type="button" class="steg-toast-x" aria-label="Đóng">✕</button>`;
      const close = () => {
        t.classList.remove('show');
        setTimeout(() => t.remove(), 200);
      };
      t.querySelector('.steg-toast-x').onclick = close;
      stack.appendChild(t);
      requestAnimationFrame(() => t.classList.add('show'));
      if (duration > 0) setTimeout(close, duration);
      return close;
    },
  };

  function openDialog(mode, msg, opts) {
    injectStyles();
    const o = typeof opts === 'string' ? { title: opts } : (opts || {});
    const title = o.title || (mode === 'confirm' ? 'Xác nhận thao tác' : 'Thông báo hệ thống');
    const okLabel = o.okText || (mode === 'confirm' ? 'Xác nhận' : 'Đã hiểu');
    const cancelLabel = o.cancelText || 'Hủy';
    const danger = !!o.danger;

    return new Promise((resolve) => {
      const prevFocus = document.activeElement;
      const bg = document.createElement('div');
      bg.className = 'steg-modal-bg';
      bg.setAttribute('role', 'dialog');
      bg.setAttribute('aria-modal', 'true');
      bg.innerHTML = `
        <div class="steg-modal-box">
          <div class="steg-modal-hd"><b>${escHtml(title)}</b></div>
          <div class="steg-modal-bd">${escHtml(msg)}</div>
          <div class="steg-modal-ft">
            ${mode === 'confirm' ? `<button type="button" class="steg-mbtn gho" data-act="cancel">${escHtml(cancelLabel)}</button>` : ''}
            <button type="button" class="steg-mbtn ${danger ? 'bad' : 'pri'}" data-act="ok">${escHtml(okLabel)}</button>
          </div>
        </div>
      `;
      const finish = (val) => {
        document.removeEventListener('keydown', onKey);
        bg.remove();
        if (prevFocus && typeof prevFocus.focus === 'function') prevFocus.focus();
        resolve(val);
      };
      const onKey = (e) => {
        if (e.key === 'Escape') {
          e.preventDefault();
          finish(mode === 'confirm' ? false : undefined);
        }
      };
      bg.onclick = (e) => {
        if (e.target === bg) finish(mode === 'confirm' ? false : undefined);
      };
      const cancelBtn = bg.querySelector('[data-act="cancel"]');
      const okBtn = bg.querySelector('[data-act="ok"]');
      if (cancelBtn) cancelBtn.onclick = () => finish(false);
      okBtn.onclick = () => finish(mode === 'confirm' ? true : undefined);
      document.addEventListener('keydown', onKey);
      document.body.appendChild(bg);
      okBtn.focus();
    });
  }

  const StegModal = {
    alert(msg, opts) {
      return openDialog('alert', msg, opts);
    },
    confirm(msg, opts) {
      return openDialog('confirm', msg, opts);
    },
  };

  window.StegToast = StegToast;
  window.StegModal = StegModal;
})();

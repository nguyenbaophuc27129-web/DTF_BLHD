/**
 * STEG-SHIELD — embed.js
 * Chèn trigger vô hình vào website trường (không phụ thuộc webmaster code nhiều):
 *
 *   <script src="https://<domain>/embed.js" data-portal="/secure-portal" defer></script>
 *
 * Cách vào portal: giữ chuột/touch 3 giây vào góc dưới bên phải màn hình.
 * Trigger trong suốt, không ảnh hưởng giao diện; có vòng tiến trình mờ
 * chỉ hiện trong lúc đang giữ.
 */
(function () {
  'use strict'

  var script =
    document.currentScript ||
    (function () {
      var all = document.getElementsByTagName('script')
      for (var i = 0; i < all.length; i++) {
        if (/embed\.js$/.test(all[i].src)) return all[i]
      }
      return null
    })()

  var portal =
    (script && script.getAttribute('data-portal')) || '/secure-portal'
  var HOLD_MS = 3000

  function init() {
    if (document.getElementById('stegshield-trigger')) return

    var trigger = document.createElement('div')
    trigger.id = 'stegshield-trigger'
    trigger.style.cssText =
      'position:fixed;right:0;bottom:0;width:72px;height:72px;z-index:2147483000;' +
      'cursor:default;-webkit-tap-highlight-color:transparent;'

    var ring = document.createElement('div')
    ring.style.cssText =
      'position:absolute;inset:10px;border-radius:50%;opacity:0;' +
      'transition:opacity .2s;pointer-events:none;'
    trigger.appendChild(ring)

    var timer = null
    var start = 0

    function frame() {
      var p = Math.min(1, (Date.now() - start) / HOLD_MS)
      ring.style.background =
        'conic-gradient(rgba(96,165,250,.55) ' +
        p * 360 +
        'deg, rgba(96,165,250,.12) 0deg)'
      if (p >= 1) {
        cancel()
        window.location.href = portal
      } else {
        timer = requestAnimationFrame(frame)
      }
    }

    function begin(e) {
      if (timer) return
      e.preventDefault()
      start = Date.now()
      ring.style.opacity = '1'
      timer = requestAnimationFrame(frame)
    }

    function cancel() {
      if (timer) {
        cancelAnimationFrame(timer)
        timer = null
      }
      ring.style.opacity = '0'
    }

    trigger.addEventListener('mousedown', begin)
    trigger.addEventListener('touchstart', begin, { passive: false })
    ;['mouseup', 'mouseleave', 'touchend', 'touchcancel'].forEach(function (ev) {
      trigger.addEventListener(ev, cancel)
    })

    document.body.appendChild(trigger)
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init)
  } else {
    init()
  }
})()

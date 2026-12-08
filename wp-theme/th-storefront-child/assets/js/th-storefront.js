/**
 * Trầm Hương Thanh Hằng Storefront v3.0 — Minimal Progressive Enhancement
 * Zero third-party JS dependencies. Preserves 100% native WooCommerce AJAX & COD checkout.
 */
(() => {
  'use strict';

  // 1. Progressive category chip filter (supports instant client-side filter + accessible aria-pressed)
  document.querySelectorAll('[data-th-filter-scope]').forEach((scope) => {
    const chips = scope.querySelectorAll('[data-th-chip]');
    const cards = scope.querySelectorAll('[data-th-cats]');
    const emptyMsg = scope.querySelector('[data-th-empty]');
    if (!chips.length || !cards.length) return;

    const applyFilter = (slug) => {
      let visibleCount = 0;
      cards.forEach((card) => {
        const catList = (card.getAttribute('data-th-cats') || '').split(',').filter(Boolean);
        const match = slug === 'all' || catList.includes(slug);
        card.hidden = !match;
        if (match) visibleCount += 1;
      });
      if (emptyMsg) {
        emptyMsg.hidden = visibleCount > 0;
      }
      chips.forEach((chip) => {
        const active = chip.getAttribute('data-th-chip') === slug;
        chip.classList.toggle('is-active', active);
        if (chip.tagName === 'BUTTON') {
          chip.setAttribute('aria-pressed', active ? 'true' : 'false');
        }
      });
    };

    chips.forEach((chip) => {
      chip.addEventListener('click', (ev) => {
        const slug = chip.getAttribute('data-th-chip');
        if (!slug) return;
        ev.preventDefault();
        applyFilter(slug);
        if (window.history && chip.tagName === 'A' && chip.href) {
          window.history.replaceState(null, '', chip.href);
        }
      });
    });
  });

  // 2. Auto-fit iframe height for srcdoc preview & Issue 03 postMessage resize
  const syncIframeHeight = (iframe) => {
    try {
      if (iframe.contentDocument && iframe.contentDocument.body) {
        const h = iframe.contentDocument.documentElement.scrollHeight;
        if (h > 200) iframe.style.height = `${h + 4}px`;
      }
    } catch (_) {
      // Cross-origin Odoo iframe in Issue 03 uses postMessage below
    }
  };

  document.querySelectorAll('iframe.th-lead-iframe').forEach((iframe) => {
    iframe.addEventListener('load', () => syncIframeHeight(iframe));
  });

  window.addEventListener('resize', () => {
    document.querySelectorAll('iframe.th-lead-iframe').forEach(syncIframeHeight);
  });

  window.addEventListener('message', (ev) => {
    if (ev.data && ev.data.type === 'th-lead-form-height' && typeof ev.data.height === 'number') {
      document.querySelectorAll('iframe.th-lead-iframe').forEach((iframe) => {
        iframe.style.height = `${Math.max(360, ev.data.height)}px`;
      });
    }
  });
})();

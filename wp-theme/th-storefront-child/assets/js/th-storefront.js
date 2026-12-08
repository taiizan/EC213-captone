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

  // 2. Auto-fit iframe height with strict Origin validation (Modern Web Guidance)
  const TRUSTED_IFRAME_ORIGINS = [
    'https://odoo.tramhuongthanhhang.me',
    window.location.origin,
  ];

  const isTrustedIframeOrigin = (event) => {
    try {
      if ('Origin' in globalThis) {
        let senderOrigin;
        try {
          senderOrigin = Origin.from(event);
        } catch (_) {
          senderOrigin = Origin.from(event.origin);
        }
        return TRUSTED_IFRAME_ORIGINS.some((u) => senderOrigin.isSameOrigin(Origin.from(u)));
      }
      const candidateUrl = new URL(event.origin);
      if (candidateUrl.origin === 'null') return false;
      return TRUSTED_IFRAME_ORIGINS.some((u) => new URL(u).origin === candidateUrl.origin);
    } catch (_) {
      return false;
    }
  };

  const syncIframeHeight = (iframe) => {
    try {
      if (iframe.contentDocument && iframe.contentDocument.body) {
        const h = iframe.contentDocument.documentElement.scrollHeight;
        if (h > 200) iframe.style.height = `${h + 4}px`;
      }
    } catch (_) {
      // Cross-origin Odoo iframe uses postMessage below
    }
  };

  document.querySelectorAll('iframe.th-lead-iframe').forEach((iframe) => {
    iframe.addEventListener('load', () => syncIframeHeight(iframe));
  });

  window.addEventListener('resize', () => {
    document.querySelectorAll('iframe.th-lead-iframe').forEach(syncIframeHeight);
  });

  window.addEventListener('message', (ev) => {
    if (!isTrustedIframeOrigin(ev)) return;
    if (ev.data && ev.data.type === 'th-lead-form-height' && typeof ev.data.height === 'number') {
      const nextHeight = `${Math.max(410, Math.ceil(ev.data.height) + 4)}px`;
      document.querySelectorAll('iframe.th-lead-iframe').forEach((iframe) => {
        if (!ev.source || ev.source === iframe.contentWindow) {
          iframe.style.height = nextHeight;
        }
      });
    }
  });
})();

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

  // 3. Modern Web Guidance fallbacks for Scroll Progress & View Reveal
  const prefersMotion = window.matchMedia('(prefers-reduced-motion: no-preference)').matches;

  if (prefersMotion && !CSS.supports('animation-timeline', 'scroll()')) {
    const progressEl = document.querySelector('.th-scroll-progress');
    if (progressEl) {
      const updateProgress = () => {
        const scrollable = document.documentElement.scrollHeight - window.innerHeight;
        const pct = scrollable > 0 ? Math.min(1, Math.max(0, window.scrollY / scrollable)) : 0;
        progressEl.style.transform = `scaleX(${pct})`;
      };
      window.addEventListener('scroll', updateProgress, { passive: true });
      updateProgress();
    }
  }

  if (prefersMotion && !CSS.supports('(animation-timeline: view()) and (animation-range: entry)')) {
    const revealEls = document.querySelectorAll('.th-reveal, .th-stagger-grid > .th-product-card');
    if (revealEls.length && 'IntersectionObserver' in window) {
      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-visible');
              io.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.12 }
      );
      revealEls.forEach((el, idx) => {
        el.classList.add('th-js-reveal');
        if (el.classList.contains('th-product-card')) {
          el.style.transitionDelay = `${(idx % 3) * 70}ms`;
        }
        io.observe(el);
      });
    }
  }

  // 4. Hero Showcase Slider (Auto-play 4.5s continuous, dots, prev/next, touch swipe)
  document.querySelectorAll('[data-th-hero-slider]').forEach((slider) => {
    const slides = Array.from(slider.querySelectorAll('[data-th-slide]'));
    const dots = Array.from(slider.querySelectorAll('[data-th-dot]'));
    if (slides.length < 2) return;

    let current = 0;
    let timer = null;
    const INTERVAL = 4500;

    const restartDotFill = (dot) => {
      const fill = dot ? dot.querySelector('.th-hero-dot__fill') : null;
      if (!fill) return;
      fill.style.animation = 'none';
      void fill.offsetWidth;
      fill.style.animation = '';
    };

    const goTo = (index) => {
      current = (index + slides.length) % slides.length;
      slides.forEach((s, i) => {
        const active = i === current;
        s.classList.toggle('is-active', active);
        s.setAttribute('aria-hidden', active ? 'false' : 'true');
      });
      dots.forEach((d, i) => {
        const active = i === current;
        d.classList.toggle('is-active', active);
        d.setAttribute('aria-selected', active ? 'true' : 'false');
        if (active) restartDotFill(d);
      });
    };

    const stop = () => {
      if (timer) window.clearInterval(timer);
      timer = null;
    };

    const start = () => {
      stop();
      if (!prefersMotion) return;
      timer = window.setInterval(() => {
        if (!document.hidden) goTo(current + 1);
      }, INTERVAL);
    };

    slider.addEventListener('mouseenter', stop);
    slider.addEventListener('mouseleave', start);
    slider.addEventListener('focusin', stop);
    slider.addEventListener('focusout', start);

    dots.forEach((dot, idx) => {
      dot.addEventListener('click', () => {
        goTo(idx);
        start();
      });
    });

    const prevBtn = slider.querySelector('[data-th-prev]');
    const nextBtn = slider.querySelector('[data-th-next]');
    if (prevBtn) prevBtn.addEventListener('click', () => { goTo(current - 1); start(); });
    if (nextBtn) nextBtn.addEventListener('click', () => { goTo(current + 1); start(); });

    // Touch swipe on mobile
    let touchStartX = 0;
    slider.addEventListener('touchstart', (e) => { touchStartX = e.changedTouches[0].clientX; }, { passive: true });
    slider.addEventListener('touchend', (e) => {
      const dx = e.changedTouches[0].clientX - touchStartX;
      if (Math.abs(dx) > 45) {
        goTo(dx < 0 ? current + 1 : current - 1);
        start();
      }
    }, { passive: true });

    restartDotFill(dots[0]);
    start();
  });

  // 5. Calm Cursor Spotlight on Cards (no 3D skew distortion so grid edges stay crisp)
  if (prefersMotion && window.matchMedia('(pointer: fine)').matches) {
    document.querySelectorAll('.th-card, .th-product-card').forEach((card) => {
      card.addEventListener('mousemove', (ev) => {
        const r = card.getBoundingClientRect();
        card.style.setProperty('--mx', `${ev.clientX - r.left}px`);
        card.style.setProperty('--my', `${ev.clientY - r.top}px`);
      });
    });

    // Subtle tactile magnetic pull on primary hero CTA
    document.querySelectorAll('.th-magnetic').forEach((btn) => {
      btn.addEventListener('mousemove', (ev) => {
        const r = btn.getBoundingClientRect();
        const dx = (ev.clientX - (r.left + r.width / 2)) * 0.08;
        const dy = (ev.clientY - (r.top + r.height / 2)) * 0.1;
        btn.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`;
      });
      btn.addEventListener('mouseleave', () => {
        btn.style.transform = '';
      });
    });
  }

  // 6. Animated Counters in About Section
  const counterEls = document.querySelectorAll('[data-th-counter]');
  if (counterEls.length && 'IntersectionObserver' in window) {
    const animateCounter = (el) => {
      const target = parseInt(el.getAttribute('data-th-counter') || '0', 10);
      const suffix = el.getAttribute('data-th-suffix') || '';
      if (!prefersMotion) {
        el.textContent = `${target}${suffix}`;
        return;
      }
      const duration = 1100;
      const startTime = performance.now();
      const step = (now) => {
        const t = Math.min(1, (now - startTime) / duration);
        const eased = 1 - Math.pow(1 - t, 3);
        el.textContent = `${Math.round(eased * target)}${suffix}`;
        if (t < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    const counterIO = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            animateCounter(entry.target);
            counterIO.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.4 }
    );
    counterEls.forEach((el) => counterIO.observe(el));
  }

  // 7. Shrinking Glass Header + Circular Scroll-Progress Back-to-Top
  const headerEl = document.querySelector('.th-header');
  const backTopBtn = document.getElementById('th-back-top');
  const ringFill = backTopBtn ? backTopBtn.querySelector('.th-back-top__fill') : null;
  const CIRCUMFERENCE = 2 * Math.PI * 19; // ~119.38

  const onScrollUI = () => {
    const y = window.scrollY || 0;
    if (headerEl) {
      headerEl.classList.toggle('is-scrolled', y > 36);
    }
    if (backTopBtn) {
      const show = y > 320;
      if (show) {
        backTopBtn.hidden = false;
        requestAnimationFrame(() => backTopBtn.classList.add('is-visible'));
      } else {
        backTopBtn.classList.remove('is-visible');
      }
      if (ringFill) {
        const scrollable = document.documentElement.scrollHeight - window.innerHeight;
        const pct = scrollable > 0 ? Math.min(1, Math.max(0, y / scrollable)) : 0;
        ringFill.style.strokeDashoffset = `${CIRCUMFERENCE * (1 - pct)}`;
      }
    }
  };
  window.addEventListener('scroll', onScrollUI, { passive: true });
  onScrollUI();

  if (backTopBtn) {
    backTopBtn.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: prefersMotion ? 'smooth' : 'auto' });
    });
  }

  // 8. Cart Pop & Toast Notification on WooCommerce AJAX Add-to-Cart
  const toastEl = document.getElementById('th-cart-toast');
  let toastTimer = null;
  const showCartToast = () => {
    const badge = document.querySelector('.th-cart-btn__badge');
    if (badge) {
      badge.classList.remove('is-popping');
      void badge.offsetWidth;
      badge.classList.add('is-popping');
    }
    if (toastEl) {
      toastEl.hidden = false;
      requestAnimationFrame(() => toastEl.classList.add('is-open'));
      if (toastTimer) window.clearTimeout(toastTimer);
      toastTimer = window.setTimeout(() => {
        toastEl.classList.remove('is-open');
        window.setTimeout(() => { toastEl.hidden = true; }, 340);
      }, 3200);
    }
  };

  if (window.jQuery) {
    window.jQuery(document.body).on('added_to_cart', showCartToast);
  }
})();

/* ==========================================================================
   TRẦM HƯƠNG THANH HẰNG — ATELIER INTERACTIVE RUNTIME
   Kết nối TH_CATALOG (36 SKU thật) · GSAP 3 + ScrollTrigger · WCAG Dialogs
   ========================================================================== */
(() => {
  'use strict';

  const catalog = window.TH_CATALOG || { categories: [], products: [] };
  const formatVND = (val) => `${Number(val || 0).toLocaleString('vi-VN')} ₫`;

  // 0. Fallback cho ảnh inline hero
  const inlineThumb = document.querySelector('.hero-inline-thumb img');
  if (inlineThumb) {
    inlineThumb.addEventListener('error', () => {
      if (inlineThumb.dataset.fallback) {
        inlineThumb.src = inlineThumb.dataset.fallback;
      }
    });
  }

  // 1. Sticky Header Elevation & Mobile Nav
  const headerEl = document.getElementById('site-header');
  const mobileMenuBtn = document.getElementById('mobile-menu-btn');
  const mobileDrawer = document.getElementById('mobile-nav-drawer');

  window.addEventListener('scroll', () => {
    if (headerEl) {
      headerEl.classList.toggle('is-scrolled', window.scrollY > 24);
    }
  }, { passive: true });

  if (mobileMenuBtn && mobileDrawer) {
    mobileMenuBtn.addEventListener('click', () => {
      const nextOpen = mobileDrawer.hidden;
      mobileDrawer.hidden = !nextOpen;
      mobileMenuBtn.setAttribute('aria-expanded', String(nextOpen));
    });
    mobileDrawer.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => {
        mobileDrawer.hidden = true;
        mobileMenuBtn.setAttribute('aria-expanded', 'false');
      });
    });
  }

  // 2. Hero Lookbook Image Switcher (3 góc nhìn)
  const HERO_VIEWS = [
    {
      src: 'assets/images/hero-showroom.jpg',
      alt: 'Kệ trưng bày trầm cảnh và vòng trầm tại Trầm Hương Thanh Hằng, 64 Cộng Hòa',
      caption: 'Tác phẩm trầm cảnh tự nhiên và tủ trưng bày chuỗi hạt tại 64 Cộng Hòa, Tân Bình.',
    },
    {
      src: 'assets/images/hero-vong-tram.jpg',
      alt: 'Vòng tay trầm hương nam bọc vàng tuyển chọn tại Trầm Hương Thanh Hằng',
      caption: 'Chuỗi vòng trầm hương tự nhiên mix vàng được chọn vân gỗ kỹ lưỡng từng hạt.',
    },
    {
      src: 'assets/images/hero-nhang-tram.jpg',
      alt: 'Nhang trầm hương không tăm hộp gỗ và phụ kiện thưởng trầm',
      caption: 'Nhang trầm không tăm, nhang nụ tháp mộc giữ hương dịu nhẹ cho phòng khách và bàn trà.',
    },
  ];

  const heroImg = document.getElementById('hero-stage-img');
  const heroCaption = document.getElementById('hero-stage-caption');
  const lookPills = Array.from(document.querySelectorAll('[data-hero-index]'));

  lookPills.forEach((pill) => {
    pill.addEventListener('click', () => {
      const idx = Number(pill.dataset.heroIndex || 0);
      const view = HERO_VIEWS[idx];
      if (!view || !heroImg) return;
      lookPills.forEach((b) => b.classList.toggle('is-active', b === pill));
      heroImg.classList.add('is-switching');
      window.setTimeout(() => {
        heroImg.src = view.src;
        heroImg.alt = view.alt;
        if (heroCaption) heroCaption.textContent = view.caption;
        heroImg.classList.remove('is-switching');
      }, 150);
    });
  });

  // 3. Interactive 7-Category Lookbook
  const catListEl = document.getElementById('lookbook-cat-list');
  const lbImg = document.getElementById('lookbook-img');
  const lbTitle = document.getElementById('lookbook-title');
  const lbCount = document.getElementById('lookbook-count');
  const lbDesc = document.getElementById('lookbook-desc');

  let activeCatSlug = 'all';
  let searchQuery = '';
  let sortMode = 'featured';

  const setLookbookCategory = (cat) => {
    if (!cat) return;
    if (lbImg) {
      lbImg.src = cat.img;
      lbImg.alt = `${cat.name} tại Trầm Hương Thanh Hằng`;
    }
    if (lbTitle) lbTitle.textContent = cat.name;
    if (lbCount) lbCount.textContent = `${cat.count} sản phẩm`;
    if (lbDesc) lbDesc.textContent = cat.desc;

    if (catListEl) {
      catListEl.querySelectorAll('.cat-row').forEach((row) => {
        row.classList.toggle('is-active', row.dataset.catSlug === cat.slug);
      });
    }
  };

  if (catListEl && catalog.categories.length) {
    catListEl.innerHTML = catalog.categories
      .map(
        (cat, idx) => `
      <button type="button" class="cat-row${idx === 0 ? ' is-active' : ''}" data-cat-slug="${cat.slug}" role="listitem">
        <span>
          <span class="cat-row__name">${cat.name}</span>
          <span class="cat-row__desc">${cat.desc}</span>
        </span>
        <span class="cat-row__badge">${cat.count} sản phẩm</span>
      </button>`
      )
      .join('');

    catListEl.querySelectorAll('.cat-row').forEach((btn) => {
      const cat = catalog.categories.find((c) => c.slug === btn.dataset.catSlug);
      btn.addEventListener('mouseenter', () => setLookbookCategory(cat));
      btn.addEventListener('focus', () => setLookbookCategory(cat));
      btn.addEventListener('click', () => {
        setLookbookCategory(cat);
        activeCatSlug = cat.slug;
        renderFilterPills();
        renderCatalog();
        const section = document.getElementById('bo-suu-tap');
        if (section) section.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });
    setLookbookCategory(catalog.categories[0]);
  }

  // 4. Bộ Sưu Tập 36 Sản Phẩm (Lọc, Tìm Kiếm, Sắp Xếp)
  const filterPillsEl = document.getElementById('catalog-filter-pills');
  const gridEl = document.getElementById('catalog-grid');
  const counterEl = document.getElementById('catalog-counter');
  const emptyEl = document.getElementById('catalog-empty');
  const searchInput = document.getElementById('catalog-search');
  const sortSelect = document.getElementById('catalog-sort');
  const resetFilterBtn = document.getElementById('reset-filter-btn');

  const renderFilterPills = () => {
    if (!filterPillsEl) return;
    const total = catalog.products.length;
    const html = [
      `<button type="button" class="filter-pill${activeCatSlug === 'all' ? ' is-active' : ''}" data-filter-slug="all">Tất cả (${total})</button>`,
      ...catalog.categories.map(
        (c) =>
          `<button type="button" class="filter-pill${activeCatSlug === c.slug ? ' is-active' : ''}" data-filter-slug="${c.slug}">${c.name} (${c.count})</button>`
      ),
    ].join('');
    filterPillsEl.innerHTML = html;

    filterPillsEl.querySelectorAll('[data-filter-slug]').forEach((btn) => {
      btn.addEventListener('click', () => {
        activeCatSlug = btn.dataset.filterSlug || 'all';
        renderFilterPills();
        renderCatalog();
      });
    });
  };

  const getFilteredProducts = () => {
    const q = searchQuery.trim().toLowerCase();
    let list = catalog.products.filter((p) => {
      const catOk = activeCatSlug === 'all' || p.catSlug === activeCatSlug;
      const textOk =
        !q || p.name.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q) || p.catName.toLowerCase().includes(q);
      return catOk && textOk;
    });
    if (sortMode === 'price-asc') {
      list = [...list].sort((a, b) => a.price - b.price);
    } else if (sortMode === 'price-desc') {
      list = [...list].sort((a, b) => b.price - a.price);
    }
    return list;
  };

  const renderCatalog = () => {
    if (!gridEl) return;
    const list = getFilteredProducts();
    if (counterEl) {
      counterEl.textContent = `Hiển thị ${list.length} / ${catalog.products.length} sản phẩm`;
    }
    if (!list.length) {
      gridEl.innerHTML = '';
      if (emptyEl) emptyEl.hidden = false;
      return;
    }
    if (emptyEl) emptyEl.hidden = true;

    gridEl.innerHTML = list
      .map(
        (p) => `
      <article class="product-card" data-sku="${p.sku}">
        <button type="button" class="product-card__media-btn" data-quick-id="${p.id}" aria-label="Xem nhanh ${p.name}">
          <img src="${p.img}" alt="${p.name}" width="600" height="600" loading="lazy">
          <span class="product-card__sku">${p.sku}</span>
        </button>
        <div class="product-card__body">
          <p class="product-card__cat">${p.catName}</p>
          <h3 class="product-card__title">
            <button type="button" data-quick-id="${p.id}">${p.name}</button>
          </h3>
          <div class="product-card__foot">
            <p class="product-card__price">${formatVND(p.price)}</p>
            <button type="button" class="product-card__add" data-add-id="${p.id}">Thêm vào giỏ</button>
          </div>
        </div>
      </article>`
      )
      .join('');

    gridEl.querySelectorAll('[data-quick-id]').forEach((btn) => {
      btn.addEventListener('click', () => openProductModal(Number(btn.dataset.quickId), btn));
    });
    gridEl.querySelectorAll('[data-add-id]').forEach((btn) => {
      btn.addEventListener('click', () => addToCart(Number(btn.dataset.addId)));
    });
  };

  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      searchQuery = e.target.value;
      renderCatalog();
    });
  }
  if (sortSelect) {
    sortSelect.addEventListener('change', (e) => {
      sortMode = e.target.value;
      renderCatalog();
    });
  }
  if (resetFilterBtn) {
    resetFilterBtn.addEventListener('click', () => {
      activeCatSlug = 'all';
      searchQuery = '';
      sortMode = 'featured';
      if (searchInput) searchInput.value = '';
      if (sortSelect) sortSelect.value = 'featured';
      renderFilterPills();
      renderCatalog();
    });
  }

  renderFilterPills();
  renderCatalog();

  // 5. Toast Helper
  const toastEl = document.getElementById('toast-bar');
  let toastTimer = null;
  const showToast = (msg) => {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.hidden = false;
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => {
      toastEl.hidden = true;
    }, 2800);
  };

  // 6. Quick-View Modal
  const modalBackdrop = document.getElementById('product-modal');
  const modalCloseBtn = document.getElementById('modal-close-btn');
  const modalImg = document.getElementById('modal-img');
  const modalCat = document.getElementById('modal-cat');
  const modalTitle = document.getElementById('modal-title');
  const modalSku = document.getElementById('modal-sku');
  const modalPrice = document.getElementById('modal-price');
  const modalDesc = document.getElementById('modal-desc');
  const modalAddBtn = document.getElementById('modal-add-btn');
  let lastTriggerEl = null;
  let currentModalProdId = null;

  const openProductModal = (prodId, triggerEl) => {
    const prod = catalog.products.find((p) => p.id === prodId);
    if (!prod || !modalBackdrop) return;
    lastTriggerEl = triggerEl || document.activeElement;
    currentModalProdId = prod.id;
    if (modalImg) {
      modalImg.src = prod.img;
      modalImg.alt = prod.name;
    }
    if (modalCat) modalCat.textContent = prod.catName;
    if (modalTitle) modalTitle.textContent = prod.name;
    if (modalSku) modalSku.textContent = `Mã SKU: ${prod.sku}`;
    if (modalPrice) modalPrice.textContent = formatVND(prod.price);
    if (modalDesc) modalDesc.textContent = prod.desc;
    modalBackdrop.hidden = false;
    if (modalCloseBtn) modalCloseBtn.focus();
  };

  const closeProductModal = () => {
    if (!modalBackdrop || modalBackdrop.hidden) return;
    modalBackdrop.hidden = true;
    if (lastTriggerEl && typeof lastTriggerEl.focus === 'function') {
      lastTriggerEl.focus();
    }
  };

  if (modalCloseBtn) modalCloseBtn.addEventListener('click', closeProductModal);
  if (modalBackdrop) {
    modalBackdrop.addEventListener('click', (e) => {
      if (e.target === modalBackdrop) closeProductModal();
    });
  }
  if (modalAddBtn) {
    modalAddBtn.addEventListener('click', () => {
      if (currentModalProdId) {
        addToCart(currentModalProdId);
        closeProductModal();
      }
    });
  }

  // 7. Slide-Over Cart Drawer
  const cart = new Map();
  const cartDrawerWrap = document.getElementById('cart-drawer');
  const openCartBtn = document.getElementById('open-cart-btn');
  const closeCartBtn = document.getElementById('close-cart-btn');
  const headerCartCount = document.getElementById('header-cart-count');
  const cartItemsWrap = document.getElementById('cart-items-wrap');
  const cartSubtotalEl = document.getElementById('cart-subtotal');
  const checkoutBtn = document.getElementById('cart-checkout-btn');
  const checkoutFeedback = document.getElementById('cart-checkout-feedback');

  const syncCartUI = () => {
    let count = 0;
    let subtotal = 0;
    const rows = [];
    cart.forEach((qty, prodId) => {
      const p = catalog.products.find((x) => x.id === prodId);
      if (!p) return;
      count += qty;
      subtotal += p.price * qty;
      rows.push(`
        <li class="cart-item">
          <img src="${p.img}" alt="${p.name}" width="72" height="72">
          <div>
            <p class="cart-item__name">${p.name}</p>
            <p class="cart-item__price">${formatVND(p.price)} · ${p.sku}</p>
            <div class="cart-item__controls">
              <button type="button" class="qty-btn" data-qty-delta="-1" data-prod-id="${p.id}" aria-label="Giảm số lượng">-</button>
              <span>${qty}</span>
              <button type="button" class="qty-btn" data-qty-delta="1" data-prod-id="${p.id}" aria-label="Tăng số lượng">+</button>
              <button type="button" class="cart-item__remove" data-remove-id="${p.id}">Xóa</button>
            </div>
          </div>
        </li>
      `);
    });

    if (headerCartCount) headerCartCount.textContent = String(count);
    if (cartSubtotalEl) cartSubtotalEl.textContent = formatVND(subtotal);
    if (cartItemsWrap) {
      cartItemsWrap.innerHTML = rows.length
        ? `<ul class="cart-list">${rows.join('')}</ul>`
        : '<p class="cart-empty">Chưa có sản phẩm trong giỏ. Chọn "Thêm vào giỏ" để xem tạm tính đơn hàng.</p>';

      cartItemsWrap.querySelectorAll('[data-qty-delta]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const id = Number(btn.dataset.prodId);
          const delta = Number(btn.dataset.qtyDelta);
          const next = (cart.get(id) || 0) + delta;
          if (next <= 0) cart.delete(id);
          else cart.set(id, next);
          syncCartUI();
        });
      });
      cartItemsWrap.querySelectorAll('[data-remove-id]').forEach((btn) => {
        btn.addEventListener('click', () => {
          cart.delete(Number(btn.dataset.removeId));
          syncCartUI();
        });
      });
    }
  };

  const addToCart = (prodId) => {
    const p = catalog.products.find((x) => x.id === prodId);
    if (!p) return;
    cart.set(prodId, (cart.get(prodId) || 0) + 1);
    if (checkoutFeedback) checkoutFeedback.hidden = true;
    syncCartUI();
    showToast(`Đã thêm "${p.name}" vào giỏ hàng.`);
  };

  const openCartDrawer = () => {
    if (!cartDrawerWrap) return;
    cartDrawerWrap.hidden = false;
    if (closeCartBtn) closeCartBtn.focus();
  };

  const closeCartDrawer = () => {
    if (!cartDrawerWrap || cartDrawerWrap.hidden) return;
    cartDrawerWrap.hidden = true;
    if (openCartBtn) openCartBtn.focus();
  };

  if (openCartBtn) openCartBtn.addEventListener('click', openCartDrawer);
  if (closeCartBtn) closeCartBtn.addEventListener('click', closeCartDrawer);
  if (cartDrawerWrap) {
    cartDrawerWrap.addEventListener('click', (e) => {
      if (e.target === cartDrawerWrap) closeCartDrawer();
    });
  }
  if (checkoutBtn) {
    checkoutBtn.addEventListener('click', () => {
      if (!cart.size) {
        showToast('Giỏ hàng đang trống. Hãy chọn ít nhất 1 sản phẩm.');
        return;
      }
      if (checkoutFeedback) {
        checkoutFeedback.textContent = 'Đơn hàng mẫu sẵn sàng đồng bộ sang Odoo CRM qua Webhook WooCommerce khi gắn lên WordPress.';
        checkoutFeedback.hidden = false;
      }
    });
  }
  syncCartUI();

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeProductModal();
      closeCartDrawer();
    }
  });

  // 8. Copy STK MB Bank + Consultation Form Validation
  const copyBtn = document.getElementById('copy-stk-btn');
  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      const stk = copyBtn.dataset.stk || '0824656747';
      try {
        await navigator.clipboard.writeText(stk);
        showToast(`Đã sao chép số tài khoản ${stk} (MB Bank - LA VI NHAN TAI).`);
      } catch (_) {
        showToast(`Số tài khoản MB Bank: ${stk} (LA VI NHAN TAI).`);
      }
    });
  }

  const consultForm = document.getElementById('concept-consult-form');
  const feedbackEl = document.getElementById('form-feedback');
  if (consultForm && feedbackEl) {
    consultForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const name = consultForm.querySelector('#cf-name').value.trim();
      const phone = consultForm.querySelector('#cf-phone').value.trim();
      const email = consultForm.querySelector('#cf-email').value.trim();

      feedbackEl.classList.remove('is-error', 'is-success');
      if (!name || phone.length < 9 || !email.includes('@')) {
        feedbackEl.classList.add('is-error');
        feedbackEl.textContent = 'Vui lòng nhập đầy đủ họ tên, số điện thoại hợp lệ (>= 9 số) và địa chỉ email.';
        feedbackEl.hidden = false;
        return;
      }
      feedbackEl.classList.add('is-success');
      feedbackEl.textContent = `Đã ghi nhận yêu cầu tư vấn của ${name}. Khi triển khai lên WordPress, biểu mẫu này nối trực tiếp tới Odoo /lead-form-wp.`;
      feedbackEl.hidden = false;
      consultForm.reset();
    });
  }

  // 9. GSAP 3 + ScrollTrigger Choreography (1 Hero Timeline + Subtle Catalog Reveal)
  window.addEventListener('DOMContentLoaded', () => {
    if (typeof window.gsap === 'undefined') return;
    const { gsap } = window;
    if (typeof window.ScrollTrigger !== 'undefined') {
      gsap.registerPlugin(window.ScrollTrigger);
    }

    const mm = gsap.matchMedia();
    mm.add('(prefers-reduced-motion: no-preference)', () => {
      // Single orchestrated Hero entrance
      const tl = gsap.timeline({ defaults: { ease: 'power3.out', duration: 0.72 } });
      tl.from('.hero-kicker', { y: 14, opacity: 0 })
        .from('.hero-title', { y: 20, opacity: 0 }, '-=0.45')
        .from('.hero-lead', { y: 16, opacity: 0 }, '-=0.48')
        .from('.hero-cta-row', { y: 14, opacity: 0 }, '-=0.5')
        .from('.hero-gallery', { y: 22, opacity: 0, duration: 0.85 }, '-=0.6');

      if (typeof window.ScrollTrigger !== 'undefined') {
        gsap.from('.atelier-media, .atelier-content', {
          y: 24,
          opacity: 0,
          duration: 0.7,
          stagger: 0.14,
          ease: 'power2.out',
          scrollTrigger: {
            trigger: '.atelier-dark',
            start: 'top 78%',
            once: true,
          },
        });
      }
    });
  });
})();

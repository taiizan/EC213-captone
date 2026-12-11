/**
 * Trầm Hương Thanh Hằng — Tư Vấn Ngũ Hành Tương Sinh (GSAP 3 + Lục Thập Hoa Giáp + 36 SKU WooCommerce)
 */
(() => {
  'use strict';

  const config = window.thNguHanhData || {};
  const products = Array.isArray(config.products) ? config.products : [];

  // Dữ liệu 5 hành theo đúng vị trí góc trên ngu-hanh-mandala.png (clockwise từ đỉnh 12h)
  const ELEMENTS = {
    hoa: {
      key: 'hoa',
      label: 'Hỏa',
      han: '火',
      angle: 0,
      accent: '#E05334',
      glow: 'rgba(224, 83, 52, 0.36)',
      bornFrom: 'Mộc sinh Hỏa',
      title: 'Mệnh Hỏa — Năng lượng ấm áp & khai thông vận khí',
      desc: 'Mộc sinh Hỏa: người mệnh Hỏa rất hợp trầm gỗ tự nhiên, gỗ sưa đỏ, tử đàn và nhang nụ xông giúp giữ tâm tĩnh tại, tăng sinh khí cho không gian.',
      keywords: ['sưa', 'tử đàn', 'nhang', 'nụ', 'lư điện', 'xông', 'vòng', '108'],
      reason: 'Chất gỗ trầm ấm và sắc gỗ sưa/tử đàn thuộc Mộc tương sinh giúp vượng năng lượng Hỏa.',
    },
    tho: {
      key: 'tho',
      label: 'Thổ',
      han: '土',
      angle: 72,
      accent: '#D4A847',
      glow: 'rgba(212, 168, 71, 0.36)',
      bornFrom: 'Hỏa sinh Thổ',
      title: 'Mệnh Thổ — Vững chãi, chiêu tài & tụ phúc bền lâu',
      desc: 'Người mệnh Thổ phù hợp lư gốm xông trầm, tượng gỗ trầm nguyên khối và cảnh gỗ trưng bày bàn làm việc nhằm tụ khí cát lành và gia tăng sự điềm tĩnh.',
      keywords: ['gốm', 'tượng', 'cảnh', 'trưng bày', 'lư', 'vàng'],
      reason: 'Chất liệu gốm nung và tượng trầm nguyên khối tượng trưng sự vững bền của hành Thổ.',
    },
    kim: {
      key: 'kim',
      label: 'Kim',
      han: '金',
      angle: 144,
      accent: '#DCE2EC',
      glow: 'rgba(220, 226, 236, 0.30)',
      bornFrom: 'Thổ sinh Kim',
      title: 'Mệnh Kim — Thanh khiết, quyết đoán & sang trọng',
      desc: 'Thổ sinh Kim: người mệnh Kim hợp vòng tay trầm bọc vàng, lư xông đồng thủ công và các mẫu chuỗi hạt trầm tự nhiên sắc sáng giúp cân bằng tâm trí.',
      keywords: ['vàng', 'bọc vàng', 'đồng', 'vòng', 'chuỗi', 'lư'],
      reason: 'Ánh kim sang trọng kết hợp trầm tự nhiên mang lại vẻ điềm đạm và khí chất hành Kim.',
    },
    thuy: {
      key: 'thuy',
      label: 'Thủy',
      han: '水',
      angle: 216,
      accent: '#5CA4EA',
      glow: 'rgba(92, 164, 234, 0.34)',
      bornFrom: 'Kim sinh Thủy',
      title: 'Mệnh Thủy — Linh hoạt, trí tuệ & an yên sâu lắng',
      desc: 'Người mệnh Thủy hợp trầm nụ xông khói chảy nhẹ, lư gốm men trầm và chuỗi trầm 108 hạt trầm mùi dịu nhẹ hỗ trợ thư giãn sâu và sáng suốt khi quyết định.',
      keywords: ['nụ', 'gốm', 'xông', 'tốc', 'chuỗi', '108', 'thác'],
      reason: 'Làn khói trầm chảy dịu hòa cùng trầm nụ tạo dòng khí an nhiên rất hợp bản mệnh Thủy.',
    },
    moc: {
      key: 'moc',
      label: 'Mộc',
      han: '木',
      angle: 288,
      accent: '#3C9D6D',
      glow: 'rgba(60, 157, 109, 0.36)',
      bornFrom: 'Thủy sinh Mộc',
      title: 'Mệnh Mộc — Sinh sôi tự nhiên & hài hòa phong thủy',
      desc: 'Trầm hương là tinh hoa gỗ quý mang mộc khí thuần khiết. Người mệnh Mộc ưu tiên chuỗi trầm tốc mộc 6mm–8mm, cảnh gỗ trưng bày và nhang sạch không hóa chất.',
      keywords: ['trầm', 'cảnh', 'chuỗi', '108', 'nhang', 'gỗ'],
      reason: 'Tinh dầu trầm tự nhiên thuộc Mộc nguyên bản giúp bồi đắp sinh khí và sự tập trung.',
    },
  };

  // Bảng Lục Thập Hoa Giáp (30 cặp 2 năm -> Tên Nạp Âm & Ngũ Hành chính xác)
  const CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý'];
  const CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'];
  const NAP_AM_30 = [
    ['Hải Trung Kim', 'kim'], ['Lư Trung Hỏa', 'hoa'], ['Đại Lâm Mộc', 'moc'], ['Lộ Bàng Thổ', 'tho'], ['Kiếm Phong Kim', 'kim'],
    ['Sơn Đầu Hỏa', 'hoa'], ['Giản Hạ Thủy', 'thuy'], ['Thành Đầu Thổ', 'tho'], ['Bạch Lạp Kim', 'kim'], ['Dương Liễu Mộc', 'moc'],
    ['Tuyền Trung Thủy', 'thuy'], ['Ốc Thượng Thổ', 'tho'], ['Tích Lịch Hỏa', 'hoa'], ['Tùng Bách Mộc', 'moc'], ['Trường Lưu Thủy', 'thuy'],
    ['Sa Trung Kim', 'kim'], ['Sơn Hạ Hỏa', 'hoa'], ['Bình Địa Mộc', 'moc'], ['Bích Thượng Thổ', 'tho'], ['Kim Bạch Kim', 'kim'],
    ['Phúc Đăng Hỏa', 'hoa'], ['Thiên Hà Thủy', 'thuy'], ['Đại Trạch Thổ', 'tho'], ['Thoa Xuyến Kim', 'kim'], ['Tang Đố Mộc', 'moc'],
    ['Đại Khê Thủy', 'thuy'], ['Sa Trung Thổ', 'tho'], ['Thiên Thượng Hỏa', 'hoa'], ['Thạch Lựu Mộc', 'moc'], ['Đại Hải Thủy', 'thuy'],
  ];

  const PURPOSE_KWS = {
    'tat-ca': [],
    'qua-bieu': ['quà', 'hộp', 'tượng', 'cảnh', 'lư', 'sưa', 'tử đàn', 'vàng'],
    'phong-thuy': ['vòng', 'chuỗi', '108', 'sưa', 'tử đàn', 'bọc vàng'],
    'thuong-tram': ['nhang', 'nụ', 'lư', 'xông', 'trầm hút', 'phụ kiện'],
  };

  function calcNapAm(year) {
    const idx60 = (((year - 4) % 60) + 60) % 60;
    const can = CAN[idx60 % 10];
    const chi = CHI[idx60 % 12];
    const [napAmName, elKey] = NAP_AM_30[Math.floor(idx60 / 2)];
    return { canChi: `${can} ${chi}`, napAmName, elKey };
  }

  function formatVnd(n) {
    return `${Math.round(Number(n) || 0).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.')} đ`;
  }

  // DOM References
  const pageRoot = document.getElementById('th-nguhanh-root');
  if (!pageRoot) return;

  const rotatorEl = document.getElementById('th-nh-rotator');
  const nodeBtns = Array.from(document.querySelectorAll('.th-nh-node'));
  const nodeInners = Array.from(document.querySelectorAll('.th-nh-node__inner'));
  const centerEl = document.getElementById('th-nh-center-el');
  const centerSheng = document.getElementById('th-nh-center-sheng');
  const insightTitle = document.getElementById('th-nh-insight-title');
  const insightDesc = document.getElementById('th-nh-insight-desc');
  const birthInput = document.getElementById('th-nh-birth-year');
  const birthBtn = document.getElementById('th-nh-birth-btn');
  const birthOut = document.getElementById('th-nh-birth-out');
  const budgetChips = Array.from(document.querySelectorAll('[data-nh-budget]'));
  const purposeChips = Array.from(document.querySelectorAll('[data-nh-purpose]'));
  const resultsGrid = document.getElementById('th-nh-results-grid');
  const resultsTitle = document.getElementById('th-nh-results-title');
  const resultsSub = document.getElementById('th-nh-results-sub');
  const consultSummary = document.getElementById('th-nh-consult-summary');
  const leadForm = document.getElementById('th-nh-lead-form');
  const leadFeedback = document.getElementById('th-nh-lead-feedback');
  const shengPath = document.getElementById('th-nh-sheng-path');

  const state = {
    element: 'moc',
    budget: 'all',
    purpose: 'tat-ca',
    birthText: '',
    currentRot: -ELEMENTS.moc.angle,
    lastSkus: [],
  };

  // Kiểm tra match ngân sách
  function inBudgetRange(price, budgetKey) {
    if (budgetKey === 'all') return true;
    if (budgetKey === 'under1') return price > 0 && price < 1000000;
    if (budgetKey === '1to3') return price >= 1000000 && price <= 3200000;
    if (budgetKey === '3to8') return price > 3200000 && price <= 8000000;
    if (budgetKey === 'over8') return price > 8000000;
    return true;
  }

  function pickTop3Products() {
    const elInfo = ELEMENTS[state.element];
    const pKws = PURPOSE_KWS[state.purpose] || [];

    const scored = products.map((prod) => {
      const hay = `${prod.name} ${prod.cats_text} ${prod.sku}`.toLowerCase();
      let score = 10;
      elInfo.keywords.forEach((kw, idx) => {
        if (hay.includes(kw)) score += 26 - idx * 2;
      });
      pKws.forEach((kw) => {
        if (hay.includes(kw)) score += 18;
      });
      const price = Number(prod.price) || 0;
      if (inBudgetRange(price, state.budget)) {
        score += 40;
      } else if (state.budget !== 'all') {
        score -= 22;
      }
      if (prod.has_image) score += 8;
      return { prod, score };
    });

    scored.sort((a, b) => b.score - a.score || (b.prod.price - a.prod.price));
    return scored.slice(0, 3).map((x) => x.prod);
  }

  function renderProducts() {
    if (!resultsGrid) return;
    const elInfo = ELEMENTS[state.element];
    const top3 = pickTop3Products();
    state.lastSkus = top3.map((p) => `${p.sku || p.id} (${p.name})`);

    if (resultsTitle) {
      resultsTitle.textContent = `3 Gợi Ý Hợp Mệnh ${elInfo.label} Từ Kho Thanh Hằng`;
    }
    if (resultsSub) {
      resultsSub.textContent = `Chọn lọc từ ${products.length} sản phẩm đang bán dựa trên tương sinh ${elInfo.bornFrom}.`;
    }

    if (!top3.length) {
      resultsGrid.innerHTML = '<p>Chưa tìm thấy sản phẩm phù hợp bộ lọc, vui lòng chọn mức ngân sách khác.</p>';
      return;
    }

    resultsGrid.innerHTML = top3.map((p, idx) => {
      const pct = Math.max(88, 98 - idx * 3);
      return `
        <article class="th-nh-card">
          <a class="th-nh-card__media" href="${p.permalink}">
            <img src="${p.image}" alt="${p.name.replace(/"/g, '&quot;')}" loading="lazy">
            <span class="th-nh-card__match">Hợp Mệnh ${elInfo.label} · ${pct}%</span>
            ${p.sku ? `<span class="th-nh-card__sku">${p.sku}</span>` : ''}
          </a>
          <div class="th-nh-card__body">
            <p class="th-nh-card__cat">${p.cats_text || 'Trầm Hương Thanh Hằng'}</p>
            <h3 class="th-nh-card__name"><a href="${p.permalink}">${p.name}</a></h3>
            <p class="th-nh-card__reason">${elInfo.reason}</p>
            <div class="th-nh-card__footer">
              <p class="th-nh-card__price">${formatVnd(p.price)}</p>
              <div class="th-nh-card__btns">
                <button
                  type="button"
                  class="th-nh-card__add js-nh-add-cart"
                  data-product-id="${p.id}"
                  data-sku="${p.sku || ''}"
                >Thêm vào giỏ</button>
                <a class="th-nh-card__view" href="${p.permalink}">Chi tiết</a>
              </div>
            </div>
          </div>
        </article>
      `;
    }).join('');

    if (consultSummary) {
      const budgetLabel = (budgetChips.find((c) => c.classList.contains('is-active')) || {}).textContent || 'Tất cả';
      const purposeLabel = (purposeChips.find((c) => c.classList.contains('is-active')) || {}).textContent || 'Tư vấn';
      consultSummary.innerHTML =
        `<strong>Hồ sơ gợi ý gửi tư vấn viên:</strong><br/>` +
        `• Bản mệnh: <strong>Mệnh ${elInfo.label}</strong> (${elInfo.bornFrom})${state.birthText ? ` — ${state.birthText}` : ''}<br/>` +
        `• Ngân sách: ${budgetLabel.trim()} · Nhu cầu: ${purposeLabel.trim()}<br/>` +
        `• 3 mã gợi ý: ${top3.map((p) => p.sku || p.name).join(', ')}`;
    }

    const cards = resultsGrid.querySelectorAll('.th-nh-card');
    if (window.gsap && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      window.gsap.fromTo(
        cards,
        { y: 18, autoAlpha: 0 },
        { y: 0, autoAlpha: 1, duration: 0.48, stagger: 0.08, ease: 'power2.out', clearProps: 'transform,opacity,visibility' }
      );
    }
  }

  function setActiveElement(elKey, shouldRender = true) {
    if (!ELEMENTS[elKey]) return;
    state.element = elKey;
    const info = ELEMENTS[elKey];

    pageRoot.style.setProperty('--el-accent', info.accent);
    pageRoot.style.setProperty('--el-glow', info.glow);

    nodeBtns.forEach((btn) => {
      const isAct = btn.dataset.nhElement === elKey;
      btn.classList.toggle('is-active', isAct);
      btn.setAttribute('aria-pressed', isAct ? 'true' : 'false');
    });

    if (centerEl) centerEl.textContent = `Mệnh ${info.label}`;
    if (centerSheng) centerSheng.textContent = info.bornFrom;
    if (insightTitle) insightTitle.textContent = info.title;
    if (insightDesc) insightDesc.textContent = info.desc;

    // Tính góc xoay ngắn nhất đưa đỉnh hành được chọn lên 12h, giữ nhãn đứng thẳng 0°
    const desiredRot = -info.angle;
    const delta = ((desiredRot - state.currentRot + 540) % 360) - 180;
    const nextRot = state.currentRot + delta;
    state.currentRot = nextRot;

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (window.gsap && !reduceMotion && rotatorEl) {
      window.gsap.to(rotatorEl, {
        rotation: nextRot,
        duration: 0.9,
        ease: 'power3.inOut',
      });
      window.gsap.to(nodeInners, {
        rotation: -nextRot,
        duration: 0.9,
        ease: 'power3.inOut',
      });
      if (centerEl) {
        window.gsap.fromTo(centerEl, { scale: 0.88, autoAlpha: 0.5 }, { scale: 1, autoAlpha: 1, duration: 0.4, ease: 'back.out(1.7)' });
      }
    } else if (rotatorEl) {
      rotatorEl.style.transform = `rotate(${nextRot}deg)`;
      nodeInners.forEach((el) => {
        el.style.transform = `rotate(${-nextRot}deg)`;
      });
    }

    if (shouldRender) {
      renderProducts();
    }
  }

  // Khởi tạo vị trí 5 nút quanh vòng tròn ngũ giác + SVG vòng tương sinh
  function initWheelGeometry() {
    const rPct = 51.5; // nằm ngay sát vành ngoài đĩa mandala
    nodeBtns.forEach((btn) => {
      const info = ELEMENTS[btn.dataset.nhElement];
      if (!info) return;
      const rad = (info.angle * Math.PI) / 180;
      const x = 50 + rPct * Math.sin(rad);
      const y = 50 - rPct * Math.cos(rad);
      btn.style.left = `${x.toFixed(2)}%`;
      btn.style.top = `${y.toFixed(2)}%`;
    });

    // Flow animation trên đường SVG Tương Sinh bằng GSAP
    if (shengPath && window.gsap && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      window.gsap.to(shengPath, {
        strokeDashoffset: -24,
        duration: 4.5,
        repeat: -1,
        ease: 'none',
      });
    }
  }

  // Hiệu ứng hạt khói trầm nhẹ trên <canvas> (<= 26 hạt, tự tắt khi reduced-motion)
  function initSmokeParticles() {
    const canvas = document.getElementById('th-nh-smoke-canvas');
    if (!canvas || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let w = 0;
    let h = 0;
    const resize = () => {
      w = canvas.width = canvas.offsetWidth || 1200;
      h = canvas.height = canvas.offsetHeight || 620;
    };
    resize();
    window.addEventListener('resize', resize, { passive: true });

    const particles = Array.from({ length: 24 }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      r: 1 + Math.random() * 2.2,
      vy: 0.18 + Math.random() * 0.35,
      vx: (Math.random() - 0.5) * 0.25,
      a: 0.14 + Math.random() * 0.32,
    }));

    const tick = () => {
      ctx.clearRect(0, 0, w, h);
      particles.forEach((pt) => {
        pt.y -= pt.vy;
        pt.x += pt.vx + Math.sin(pt.y * 0.015) * 0.15;
        if (pt.y < -10) {
          pt.y = h + 10;
          pt.x = Math.random() * w;
        }
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, pt.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(244, 216, 145, ${pt.a})`;
        ctx.fill();
      });
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  // Gắn sự kiện 5 nút hành
  nodeBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      state.birthText = '';
      if (birthOut) birthOut.textContent = '';
      setActiveElement(btn.dataset.nhElement, true);
    });
  });

  // Sự kiện Tra năm sinh
  const handleBirthLookup = () => {
    const yr = parseInt((birthInput && birthInput.value) || '', 10);
    if (!yr || yr < 1930 || yr > 2026) {
      if (birthOut) {
        birthOut.textContent = 'Vui lòng nhập năm sinh dương lịch từ 1930 đến 2026.';
      }
      return;
    }
    const res = calcNapAm(yr);
    const elInfo = ELEMENTS[res.elKey];
    state.birthText = `Sinh năm ${yr} (${res.canChi} · ${res.napAmName})`;
    if (birthOut) {
      birthOut.innerHTML = `Năm <strong>${yr} (${res.canChi})</strong> · Nạp âm <strong>${res.napAmName}</strong> → Thuộc <strong>Mệnh ${elInfo.label}</strong>`;
    }
    setActiveElement(res.elKey, true);
  };

  if (birthBtn) birthBtn.addEventListener('click', handleBirthLookup);
  if (birthInput) {
    birthInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        handleBirthLookup();
      }
    });
  }

  // Chip ngân sách & mục đích
  budgetChips.forEach((chip) => {
    chip.addEventListener('click', () => {
      budgetChips.forEach((c) => c.classList.toggle('is-active', c === chip));
      state.budget = chip.dataset.nhBudget || 'all';
      renderProducts();
    });
  });

  purposeChips.forEach((chip) => {
    chip.addEventListener('click', () => {
      purposeChips.forEach((c) => c.classList.toggle('is-active', c === chip));
      state.purpose = chip.dataset.nhPurpose || 'tat-ca';
      renderProducts();
    });
  });

  // AJAX Thêm vào giỏ WooCommerce thật + cập nhật badge header
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.js-nh-add-cart');
    if (!btn) return;
    e.preventDefault();
    const pid = btn.getAttribute('data-product-id');
    if (!pid) return;
    const origText = btn.textContent;
    btn.textContent = 'Đang thêm...';
    btn.disabled = true;

    const body = new URLSearchParams({ product_id: pid, quantity: '1' });
    fetch(config.wcAddToCartUrl || '/?wc-ajax=add_to_cart', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8' },
      body: body.toString(),
      credentials: 'same-origin',
    })
      .then((r) => r.json())
      .then((data) => {
        if (data && data.fragments) {
          Object.entries(data.fragments).forEach(([sel, htmlStr]) => {
            document.querySelectorAll(sel).forEach((el) => {
              el.outerHTML = htmlStr;
            });
          });
        }
        btn.classList.add('is-added');
        btn.textContent = 'Đã thêm vào giỏ ✓';
        setTimeout(() => {
          btn.classList.remove('is-added');
          btn.textContent = origText;
          btn.disabled = false;
        }, 1600);
      })
      .catch(() => {
        btn.textContent = origText;
        btn.disabled = false;
      });
  });

  // Gửi tư vấn về Odoo CRM qua WordPress AJAX proxy
  if (leadForm) {
    leadForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const submitBtn = leadForm.querySelector('button[type="submit"]');
      if (submitBtn) submitBtn.disabled = true;
      if (leadFeedback) {
        leadFeedback.className = 'th-nh-feedback';
        leadFeedback.textContent = '';
      }

      const fd = new FormData(leadForm);
      fd.append('action', 'th_nguhanh_lead');
      fd.append('nonce', config.nonce || '');
      const elInfo = ELEMENTS[state.element];
      fd.append('element', `Mệnh ${elInfo.label}`);
      fd.append('birth_info', state.birthText || '');
      fd.append('recommended_skus', state.lastSkus.join(' | '));

      fetch(config.ajaxUrl || '/wp-admin/admin-ajax.php', {
        method: 'POST',
        body: fd,
        credentials: 'same-origin',
      })
        .then((r) => r.json())
        .then((res) => {
          if (res && res.success) {
            if (leadFeedback) {
              leadFeedback.className = 'th-nh-feedback is-ok';
              leadFeedback.textContent = (res.data && res.data.message) || 'Đã ghi nhận yêu cầu tư vấn theo Ngũ Hành. Chuyên viên Trầm Hương Thanh Hằng sẽ liên hệ trong ngày.';
            }
            leadForm.reset();
          } else {
            if (leadFeedback) {
              leadFeedback.className = 'th-nh-feedback is-err';
              leadFeedback.textContent = (res && res.data && res.data.message) || 'Không thể gửi yêu cầu lúc này. Vui lòng thử lại hoặc gọi 0824.656.747.';
            }
          }
        })
        .catch(() => {
          if (leadFeedback) {
            leadFeedback.className = 'th-nh-feedback is-err';
            leadFeedback.textContent = 'Lỗi kết nối mạng. Vui lòng thử lại sau ít phút.';
          }
        })
        .finally(() => {
          if (submitBtn) submitBtn.disabled = false;
        });
    });
  }

  // Khởi chạy ban đầu
  initWheelGeometry();
  initSmokeParticles();
  setActiveElement('moc', true);
})();

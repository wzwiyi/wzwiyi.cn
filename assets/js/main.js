/* Wiyi Sanitary Ware — site interactions (vanilla JS, no dependencies) */
(function () {
  'use strict';

  /* ---------- Mobile navigation ---------- */
  var header = document.querySelector('.site-header');
  var toggle = document.querySelector('.nav-toggle');

  if (header && toggle) {
    toggle.addEventListener('click', function () {
      var open = header.classList.toggle('nav-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      document.body.style.overflow = open ? 'hidden' : '';
    });

    // Mobile: tap "Products" to expand its sub-menu instead of navigating away
    document.querySelectorAll('.nav-item.has-menu > .nav-link').forEach(function (link) {
      link.addEventListener('click', function (e) {
        if (window.matchMedia('(max-width: 920px)').matches) {
          e.preventDefault();
          link.parentElement.classList.toggle('open');
        }
      });
    });
  }

  /* ---------- Products filter + load more ---------- */
  var grid = document.querySelector('[data-product-grid]');
  if (grid) {
    var cards = Array.prototype.slice.call(grid.querySelectorAll('.product-card'));
    var chips = Array.prototype.slice.call(document.querySelectorAll('[data-filter]'));
    var countEl = document.querySelector('[data-product-count]');
    var moreBtn = document.querySelector('[data-load-more]');
    var batch = 24;
    var shown = 0;
    var current = 'all';

    function label(cat) {
      var map = {
        all: 'products',
        'hand-dryer': 'hand dryers',
        'hair-dryer': 'hair dryers',
        'soap-dispenser': 'soap dispensers',
        'air-freshener-dispenser': 'air fresheners',
        faucet: 'sensor faucets',
        'paper-dispenser': 'paper dispensers',
        'skin-dryer': 'skin dryers',
        uncategorized: 'other products'
      };
      return map[cat] || cat;
    }

    function render(reset) {
      if (reset) {
        shown = 0;
        cards.forEach(function (c) {
          c.classList.add('is-hidden');
        });
      }
      var pool = cards.filter(function (c) {
        return current === 'all' || c.getAttribute('data-cat') === current;
      });
      var next = pool.slice(shown, shown + batch);
      next.forEach(function (c) {
        c.classList.remove('is-hidden');
      });
      shown += next.length;
      if (countEl) {
        countEl.textContent = 'Showing ' + shown + ' of ' + pool.length + ' ' + label(current);
      }
      if (moreBtn) {
        moreBtn.parentElement.style.display = shown < pool.length ? 'flex' : 'none';
        moreBtn.textContent = 'Load more (' + (pool.length - shown) + ' remaining)';
      }
    }


    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        chips.forEach(function (c) {
          c.classList.remove('is-active');
          c.setAttribute('aria-pressed', 'false');
        });
        chip.classList.add('is-active');
        chip.setAttribute('aria-pressed', 'true');
        current = chip.getAttribute('data-filter');
        render(true);
        // keep the grid in view when switching categories
        var top = grid.getBoundingClientRect().top + window.pageYOffset - 150;
        if (window.pageYOffset > top) window.scrollTo({ top: top, behavior: 'smooth' });
      });
    });

    if (moreBtn) {
      moreBtn.addEventListener('click', function () {
        render(false);
      });
    }

    // Deep link: products.html#hand-dryer etc.
    var hash = (location.hash || '').replace('#', '');
    if (hash) {
      var target = chips.filter(function (c) {
        return c.getAttribute('data-filter') === hash;
      })[0];
      if (target) target.click();
      else render(true);
    } else {
      render(true);
    }
  }

  /* ---------- Homepage product strip arrows ---------- */
  var strip = document.querySelector('[data-tpl-strip]');
  if (strip) {
    var step = 226;
    var left = document.querySelector('.tpl-arrow-l');
    var right = document.querySelector('.tpl-arrow-r');
    if (left) left.addEventListener('click', function () { strip.scrollBy({ left: -step, behavior: 'smooth' }); });
    if (right) right.addEventListener('click', function () { strip.scrollBy({ left: step, behavior: 'smooth' }); });
  }

  /* ---------- Reveal on scroll ---------- */
  var reveals = document.querySelectorAll('.reveal');
  if (reveals.length && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.add('in');
            io.unobserve(en.target);
          }
        });
      },
      { threshold: 0.08, rootMargin: '0px 0px -40px 0px' }
    );
    reveals.forEach(function (el) {
      io.observe(el);
    });
  } else {
    reveals.forEach(function (el) {
      el.classList.add('in');
    });
  }

  /* ---------- Contact form ---------- */
  var form = document.querySelector('[data-inquiry-form]');
  if (form) {
    // Pre-select product interest from ?product=... or ?interest=...
    var params = new URLSearchParams(location.search);
    var interest = params.get('interest');
    if (interest) {
      var sel = form.querySelector('select[name="interest"]');
      if (sel) sel.value = interest;
    }
    var product = params.get('product');
    if (product) {
      var msg = form.querySelector('textarea[name="message"]');
      if (msg && !msg.value) msg.value = 'I would like a quotation for: ' + product + '\n\nQuantity: ';
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var status = form.querySelector('.tpl-form-status, .form-status');
      var endpoint = form.getAttribute('action') || '';
      if (!endpoint || endpoint.indexOf('YOUR_') !== -1) {
        status.textContent =
          'Demo mode: this form is ready to submit. Connect a form endpoint in contact.html (see README) to receive inquiries by email.';
        status.classList.add('show');
        return;
      }
      var btn = form.querySelector('button[type="submit"]');
      if (btn) { btn.disabled = true; btn.textContent = 'Sending…'; }
      fetch(endpoint, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json().then(function (data) {
          if (!r.ok || (data.success !== undefined && String(data.success) !== 'true')) {
            throw new Error(data.message || 'bad status');
          }
          status.textContent = 'Thank you — your inquiry has been sent. Our team replies within one business day.';
          status.classList.add('show');
          form.reset();
        }); })
        .catch(function () {
          var contact = form.getAttribute('data-email') || 'info@wzwiyi.cn';
          status.textContent = 'Something went wrong. Please email ' + contact + ' or message us on WhatsApp.';
          status.classList.add('show');
        })
        .finally(function () {
          if (btn) { btn.disabled = false; btn.textContent = 'Send Inquiry'; }
        });
    });
  }

  /* ---------- Footer year ---------- */
  document.querySelectorAll('[data-year]').forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });
})();

/**
 * Google Analytics 4 (G-5KGJM6FGDR) & WhatsApp Click Conversion Tracking
 * - Preserves all existing WhatsApp links and JS form actions
 * - Deduplicates events so each user action fires at most once
 */
(function () {
  'use strict';

  var GA_ID = 'G-5KGJM6FGDR';

  if (window.__ergGaInitialized) return;
  window.__ergGaInitialized = true;

  window.dataLayer = window.dataLayer || [];
  if (typeof window.gtag !== 'function') {
    window.gtag = function () {
      window.dataLayer.push(arguments);
    };
  }

  window.gtag('js', new Date());
  window.gtag('config', GA_ID, {
    send_page_view: true
  });

  var lastTrackTime = 0;
  var lastTrackUrl = '';

  function getWhatsAppSource(el) {
    if (!el) return 'js_action';
    if (el.id === 'whatsapp-float' || el.classList.contains('whatsapp-float')) return 'floating_icon';
    if (el.classList.contains('header-cta')) return 'header_cta';
    if (el.closest && el.closest('footer')) return 'footer_link';
    if (el.closest && (el.closest('#article-modal') || el.closest('#tour-modal'))) return 'modal_cta';
    if (el.closest && el.closest('.hero-content')) return 'hero_cta';
    var text = (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 60);
    return text || 'whatsapp_link';
  }

  function trackWhatsAppClick(source, url) {
    var now = Date.now();
    // Deduplicate rapid double-triggers (e.g. click + window.open within 800ms)
    if (now - lastTrackTime < 800 && lastTrackUrl === (url || '')) {
      return;
    }
    lastTrackTime = now;
    lastTrackUrl = url || '';

    try {
      window.gtag('event', 'whatsapp_click', {
        event_category: 'engagement',
        event_label: source || 'whatsapp_link',
        link_url: url || '',
        page_path: window.location.pathname || '/',
        transport_type: 'beacon'
      });
    } catch (e) {
      // Never break WhatsApp navigation if analytics fails
    }
  }

  window.trackWhatsAppClick = trackWhatsAppClick;

  // Track all static and dynamically rendered WhatsApp links/buttons
  document.addEventListener('click', function (e) {
    var target = e.target && e.target.closest ? e.target.closest('a[href*="wa.me"], a[href*="whatsapp.com"]') : null;
    if (!target) return;
    trackWhatsAppClick(getWhatsAppSource(target), target.getAttribute('href') || '');
  }, true);

  // Track JavaScript-based window.open('https://wa.me/...') actions (e.g., contact forms)
  if (typeof window.open === 'function') {
    var originalOpen = window.open;
    window.open = function (url) {
      if (typeof url === 'string' && (url.indexOf('wa.me') !== -1 || url.indexOf('whatsapp.com') !== -1)) {
        trackWhatsAppClick('js_form_submit', url);
      }
      return originalOpen.apply(window, arguments);
    };
  }
})();

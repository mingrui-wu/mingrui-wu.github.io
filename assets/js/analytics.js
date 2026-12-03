/* Shared GA4 entry point for every document published by build-site.py. */
(() => {
  'use strict';

  // The embedded Hero belongs to its parent page; direct visits still count.
  if (window.self !== window.top || window.__academicAnalyticsInitialized) return;
  window.__academicAnalyticsInitialized = true;

  const measurementId = 'G-XWS6YPYC4Y';
  const events = new Set(['paper_click', 'pdf_download', 'github_click', 'demo_click', 'video_click']);
  const section = location.pathname.split('/').filter(Boolean)[0] || 'home';
  const project = section === 'worldtm' ? 'wtm' : section === 'index.html' ? 'home' : section.replace(/\.html?$/i, '');

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  window.gtag('js', new Date());
  // One config call supplies the automatic page_view. Do not send another one.
  window.gtag('config', measurementId);

  const tag = document.createElement('script');
  tag.async = true;
  tag.src = `https://www.googletagmanager.com/gtag/js?id=${measurementId}`;
  document.head.appendChild(tag);

  function classify(url) {
    const host = url.hostname.replace(/^www\./, '');
    // A PDF is one download event, including extensionless arXiv/OpenReview PDFs.
    if (/\.pdf$/i.test(url.pathname) || /^(arxiv\.org|export\.arxiv\.org|openreview\.net)$/.test(host) && url.pathname.startsWith('/pdf')) return 'pdf_download';
    if (host === 'github.com' && url.pathname.split('/').filter(Boolean).length >= 2) return 'github_click';
    if (/^(youtube\.com|youtu\.be|vimeo\.com|player\.vimeo\.com|bilibili\.com)$/.test(host) || /\.(mp4|webm|mov|m4v)$/i.test(url.pathname)) return 'video_click';
    if (/^(arxiv\.org|export\.arxiv\.org|openreview\.net|doi\.org|dx\.doi\.org|openaccess\.thecvf\.com|aclanthology\.org)$/.test(host)) return 'paper_click';
  }

  function trackLink(event) {
    if (event.defaultPrevented || event.type === 'auxclick' && event.button !== 1 || event.type === 'click' && event.button !== 0) return;
    const link = event.target instanceof Element ? event.target.closest('a[href]') : null;
    if (!link || link.getAttribute('aria-disabled') === 'true') return;
    const url = new URL(link.href, location.href);
    if (url.protocol !== 'https:' && url.protocol !== 'http:') return;
    const name = link.dataset.gaEvent || classify(url);
    if (!events.has(name)) return;
    window.gtag('event', name, {
      send_to: measurementId,
      project: link.closest('[data-project]')?.dataset.project || project,
      destination: url.href,
      link_text: (link.innerText || link.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 100)
    });
  }

  // Delegation also covers links added later, keyboard activation and new tabs.
  // Never cancel navigation or wait for an analytics response.
  document.addEventListener('click', trackLink);
  document.addEventListener('auxclick', trackLink);
})();

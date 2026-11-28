/* ============================================================
   TholNalam – faq.js
   Interactive FAQ accordion
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  const faqList = document.querySelector('.faq-list');
  if (!faqList) return;

  /* ── Open/close accordion items ── */
  faqList.addEventListener('click', e => {
    const btn = e.target.closest('.faq-question');
    if (!btn) return;
    const item = btn.closest('.faq-item');
    if (!item) return;

    const isOpen = item.classList.contains('open');

    // Close all
    faqList.querySelectorAll('.faq-item.open').forEach(el => {
      el.classList.remove('open');
      el.querySelector('.faq-question')?.setAttribute('aria-expanded','false');
    });

    // Toggle clicked
    if (!isOpen) {
      item.classList.add('open');
      btn.setAttribute('aria-expanded','true');
      // Smooth scroll into view if clipped
      setTimeout(() => {
        const rect = item.getBoundingClientRect();
        const navH = document.querySelector('.navbar')?.offsetHeight || 0;
        if (rect.top < navH + 10) {
          window.scrollTo({ top: window.scrollY + rect.top - navH - 20, behavior: 'smooth' });
        }
      }, 350);
    }
  });

  /* ── Keyboard navigation ── */
  faqList.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') {
      const btn = e.target.closest('.faq-question');
      if (btn) { e.preventDefault(); btn.click(); }
    }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      const items = [...faqList.querySelectorAll('.faq-question')];
      const idx   = items.indexOf(document.activeElement);
      const next  = e.key === 'ArrowDown' ? items[idx+1] : items[idx-1];
      next?.focus();
    }
  });

  /* ── Set ARIA attributes on load ── */
  faqList.querySelectorAll('.faq-question').forEach((btn, i) => {
    const answerId = `faq-answer-${i}`;
    const answer   = btn.closest('.faq-item')?.querySelector('.faq-answer');
    if (answer) { answer.id = answerId; }
    btn.setAttribute('aria-expanded', 'false');
    btn.setAttribute('aria-controls', answerId);
    btn.setAttribute('tabindex', '0');
  });

  /* ── Open first item by default ── */
  faqList.querySelector('.faq-item')?.querySelector('.faq-question')?.click();
});

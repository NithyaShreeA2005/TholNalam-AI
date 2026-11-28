/* ============================================================
   TholNalam – navigation.js
   Shared navigation behaviour: active links, scroll, mobile drawer
   ============================================================ */

const Navigation = (() => {

  function init() {
    highlightActive();
    bindHamburger();
    bindScrollShadow();
    bindSmoothScroll();
  }

  /* Mark current page link as active */
  function highlightActive() {
    const page = location.pathname.split('/').pop() || 'index.html';
    document.querySelectorAll('.navbar__link, .mobile-nav__link').forEach(link => {
      const href = link.getAttribute('href') || '';
      if (href === page || (page === '' && href === 'index.html')) {
        link.classList.add('active');
        link.setAttribute('aria-current', 'page');
      }
    });
  }

  /* Hamburger ↔ mobile drawer */
  function bindHamburger() {
    const hamburger  = document.querySelector('.hamburger');
    const mobileNav  = document.querySelector('.mobile-nav');
    if (!hamburger || !mobileNav) return;

    hamburger.addEventListener('click', () => {
      const isOpen = mobileNav.classList.contains('open');
      mobileNav.classList.toggle('open', !isOpen);
      hamburger.classList.toggle('open', !isOpen);
      hamburger.setAttribute('aria-expanded', String(!isOpen));
      document.body.style.overflow = isOpen ? '' : 'hidden';
    });

    // Close on outside click
    document.addEventListener('click', e => {
      if (!hamburger.contains(e.target) && !mobileNav.contains(e.target)) {
        mobileNav.classList.remove('open');
        hamburger.classList.remove('open');
        hamburger.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      }
    });

    // Close on nav link click
    mobileNav.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        mobileNav.classList.remove('open');
        hamburger.classList.remove('open');
        hamburger.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      });
    });
  }

  /* Add shadow when scrolled */
  function bindScrollShadow() {
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;
    const update = () => navbar.classList.toggle('navbar--scrolled', window.scrollY > 10);
    window.addEventListener('scroll', update, { passive: true });
    update();
  }

  /* Smooth scroll for hash links */
  function bindSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', e => {
        const target = document.querySelector(anchor.getAttribute('href'));
        if (target) {
          e.preventDefault();
          const offset = document.querySelector('.navbar')?.offsetHeight || 0;
          window.scrollTo({ top: target.offsetTop - offset - 16, behavior: 'smooth' });
        }
      });
    });
  }

  return { init };
})();

window.Navigation = Navigation;

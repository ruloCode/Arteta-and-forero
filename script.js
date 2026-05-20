/* =================================================================
   ARTETA & FORERO — interactions
   - Sticky topbar state on scroll
   - Reveal-on-scroll for major sections
   - Animated number counters
   ================================================================= */

(() => {
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const loaderStartedAt = performance.now();

  /* ------- preloader ------- */
  const preloader = $("#preloader");
  if (preloader) {
    let loaderDone = false;

    const hidePreloader = () => {
      if (loaderDone) return;
      loaderDone = true;

      const elapsed = performance.now() - loaderStartedAt;
      const delay = Math.max(0, 900 - elapsed);

      window.setTimeout(() => {
        document.body.classList.add("is-loaded");
        preloader.classList.add("is-leaving");
        window.setTimeout(() => {
          preloader.remove();
        }, 760);
      }, delay);
    };

    if (document.readyState === "complete") {
      hidePreloader();
    } else {
      window.addEventListener("load", hidePreloader, { once: true });
    }

    window.setTimeout(hidePreloader, 1800);
  } else {
    document.body.classList.add("is-loaded");
  }

  /* ------- sticky topbar ------- */
  const topbar = $("#topbar");
  if (topbar) {
    const onScroll = () => {
      topbar.classList.toggle("is-scrolled", window.scrollY > 8);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ------- reveal on scroll ------- */
  const revealSelectors = [
    ".hero__title",
    ".hero__lede",
    ".hero__cta",
    ".hero__visual",
    ".hero__aside",
    ".manifesto__quote",
    ".manifesto__sub",
    ".enfoque__intro",
    ".editorial-image",
    ".pillars",
    ".servicios__title",
    ".servicios__image",
    ".services-list li",
    ".method__title",
    ".method__steps article",
    ".team__title",
    ".team__final-copy",
    ".team__principles article",
    ".insight__title",
    ".insight__inner p:last-child",
    ".contact__title",
    ".contact__lede",
    ".contact__cta",
    ".contact__details > div",
  ];

  const candidates = revealSelectors.flatMap((sel) => $$(sel));
  candidates.forEach((el, i) => {
    el.classList.add("reveal");
    // gentle stagger for siblings
    if (el.parentElement) {
      const siblings = Array.from(el.parentElement.children).filter((c) =>
        c.classList.contains("reveal")
      );
      const idx = siblings.indexOf(el);
      if (idx >= 0) {
        el.style.transitionDelay = `${Math.min(idx * 60, 360)}ms`;
      }
    }
  });

  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          io.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: "0px 0px -8% 0px" }
  );
  candidates.forEach((el) => io.observe(el));

  /* ------- counters ------- */
  const easeOut = (t) => 1 - Math.pow(1 - t, 3);

  const animateCounter = (el) => {
    const target = Number(el.dataset.to || 0);
    if (target === 0) {
      el.textContent = "0";
      return;
    }
    const duration = 1600;
    const start = performance.now();
    const tick = (now) => {
      const p = Math.min((now - start) / duration, 1);
      const v = Math.floor(easeOut(p) * target);
      el.textContent = v.toString();
      if (p < 1) requestAnimationFrame(tick);
      else el.textContent = target.toString();
    };
    requestAnimationFrame(tick);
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
  $$(".counter").forEach((el) => counterIO.observe(el));

  /* ------- smooth scroll offset for sticky topbar ------- */
  $$('a[href^="#"]').forEach((a) => {
    a.addEventListener("click", (e) => {
      const id = a.getAttribute("href");
      if (!id || id === "#") return;
      const target = $(id);
      if (!target) return;
      e.preventDefault();
      const offset = (topbar?.offsetHeight || 0) + 8;
      const top = target.getBoundingClientRect().top + window.scrollY - offset;
      window.scrollTo({ top, behavior: "smooth" });
      history.pushState(null, "", id);
    });
  });
})();

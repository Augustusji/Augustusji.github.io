(() => {
  const key = 'portfolio.language';
  const current = document.documentElement.lang;
  const alt = document.querySelector('link[rel="alternate"]');
  const target = new URL(alt.href);
  const url = new URL(location.href);
  const requested = url.searchParams.get('lang');
  function remember(lang) {
    try { localStorage.setItem(key, lang); } catch {}
  }
  if (requested === current || requested === alt.hreflang) {
    remember(requested);
    url.searchParams.delete('lang');
    if (requested !== current) {
      location.replace(target.pathname + url.search + url.hash);
      return;
    }
    history.replaceState(null, '', url.pathname + url.search + url.hash);
  } else if (current === 'en') {
    try {
      if (localStorage.getItem(key) === alt.hreflang) {
        location.replace(target.pathname + url.search + url.hash);
        return;
      }
    } catch {}
  } else {
    remember(current);
  }
  addEventListener('DOMContentLoaded', () => {
    const link = document.querySelector('.language a');
    function update() {
      target.hash = location.hash;
      target.searchParams.set('lang', alt.hreflang);
      link.href = target.href;
    }
    update();
    addEventListener('hashchange', update);
    // Preserve the selected analysis when switching on the portfolio page.
    const rmse = document.querySelector('[data-metric="rmse"]');
    try {
      if (rmse && sessionStorage.getItem('portfolio.metric') === 'rmse') rmse.click();
    } catch {}
    document.querySelectorAll('[data-metric]').forEach(button =>
      button.addEventListener('click', () => {
        try { sessionStorage.setItem('portfolio.metric', button.dataset.metric); } catch {}
      }));
    link.addEventListener('click', () => remember(alt.hreflang));
  });
  addEventListener('pageshow', e => {
    if (e.persisted) {
      try {
        if (localStorage.getItem(key) === alt.hreflang)
          location.replace(target.pathname + location.search + location.hash);
      } catch {}
    }
  });
})();

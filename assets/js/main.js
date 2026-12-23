document.addEventListener('DOMContentLoaded', () => {
  const links = document.querySelectorAll('.main-navigation a[href*="#"]');
  const navigationLinks = document.querySelectorAll('.main-navigation a[href]');
  const menuButton = document.querySelector('.menu-toggle');
  const navigation = document.querySelector('.main-navigation');

  const AUDIENCE_KEY = 'zhakin_audience_events_v1';
  const MAX_EVENTS = 50;

  const recordAudienceEvent = (type, data = {}) => {
    try {
      const events = JSON.parse(sessionStorage.getItem(AUDIENCE_KEY) || '[]');
      events.push({ type, path: window.location.pathname, timestamp: new Date().toISOString(), ...data });
      sessionStorage.setItem(AUDIENCE_KEY, JSON.stringify(events.slice(-MAX_EVENTS)));
    } catch (_) {}
  };

  recordAudienceEvent('page_view', { title: document.title });

  const setMenuState = (isOpen) => {
    if (!navigation || !menuButton) return;
    navigation.classList.toggle('active', isOpen);
    menuButton.classList.toggle('active', isOpen);
    menuButton.setAttribute('aria-expanded', String(isOpen));
    menuButton.setAttribute('aria-label', isOpen ? 'Закрыть меню' : 'Открыть меню');
  };

  if (menuButton && navigation) {
    menuButton.addEventListener('click', () => {
      const isOpen = navigation.classList.contains('active');
      setMenuState(!isOpen);
      recordAudienceEvent('menu_toggle', { state: !isOpen ? 'open' : 'close' });
    });
  }

  navigationLinks.forEach(link => {
    link.addEventListener('click', () => {
      if (navigation?.classList.contains('active')) setMenuState(false);
    });
  });

  links.forEach(link => {
    link.addEventListener('click', event => {
      const url = new URL(link.href, window.location.href);
      const isSamePage = url.pathname === window.location.pathname;
      const target = document.querySelector(url.hash);
      recordAudienceEvent('navigation_click', { target: url.pathname + url.hash, label: link.textContent.trim().slice(0, 120) });
      if (url.hash === '#contacts') recordAudienceEvent('contact_interest', { source: 'navigation' });
      if (isSamePage && target) {
        event.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        setMenuState(false);
      }
    });
  });

  document.addEventListener('click', event => {
    if (!navigation || !menuButton) return;
    const clickedLink = event.target.closest('a[href]');
    if (clickedLink) {
      const url = new URL(clickedLink.href, window.location.href);
      if (url.origin !== window.location.origin) recordAudienceEvent('outbound_click', { host: url.host, path: url.pathname });
      if (clickedLink.closest('#contacts')) {
        recordAudienceEvent('contact_action', {
          channel: url.protocol === 'mailto:' ? 'email' : url.host || url.protocol.replace(':', '')
        });
      }
    }
    const clickedInsideMenu = navigation.contains(event.target);
    const clickedButton = menuButton.contains(event.target);
    if (!clickedInsideMenu && !clickedButton) setMenuState(false);
  });

  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && navigation?.classList.contains('active')) {
      setMenuState(false);
      menuButton?.focus();
    }
  });

  const geography = [
    { name: 'Канада', x: 18, y: 31, note: 'международные деловые направления' },
    { name: 'Турция', x: 49, y: 43, note: 'торговое взаимодействие' },
    { name: 'Египет', x: 53, y: 55, note: 'экспортное направление · БРИКС' },
    { name: 'Израиль / Палестина', x: 56, y: 47, note: 'деловые контакты' },
    { name: 'Джибути', x: 60, y: 65, note: 'международная логистика' },
    { name: 'Эфиопия', x: 61, y: 70, note: 'международное сотрудничество · БРИКС' },
    { name: 'Индия', x: 69, y: 57, note: 'экспортное направление · БРИКС' },
    { name: 'Бангладеш', x: 73, y: 55, note: 'торговое взаимодействие' },
    { name: 'Беларусь', x: 48, y: 32, note: 'СНГ · международное взаимодействие' },
    { name: 'Казахстан', x: 58, y: 34, note: 'СНГ · торгово-экономическое взаимодействие' },
    { name: 'Кыргызстан', x: 63, y: 40, note: 'СНГ · международное сотрудничество' },
    { name: 'Узбекистан', x: 61, y: 46, note: 'СНГ · торгово-экономическое взаимодействие' },
    { name: 'Таджикистан', x: 64, y: 48, note: 'СНГ · международное сотрудничество' },
    { name: 'Армения', x: 52, y: 39, note: 'СНГ · международное сотрудничество' },
    { name: 'Азербайджан', x: 54, y: 38, note: 'СНГ · торгово-экономическое взаимодействие' },
    { name: 'Молдова', x: 47, y: 38, note: 'СНГ · международное взаимодействие' },
    { name: 'Туркменистан', x: 58, y: 47, note: 'СНГ · международное взаимодействие' },
    { name: 'Китай', x: 78, y: 39, note: 'БРИКС · стратегическое торговое направление' },
    { name: 'Бразилия', x: 32, y: 68, note: 'БРИКС · международное сотрудничество' },
    { name: 'ЮАР', x: 51, y: 79, note: 'БРИКС · международное сотрудничество' },
    { name: 'ОАЭ', x: 57, y: 58, note: 'БРИКС · международная торговля' },
    { name: 'Индонезия', x: 82, y: 68, note: 'БРИКС · международная торговля' }
  ];

  const hero = document.querySelector('.hero');
  if (hero && !document.querySelector('#geography')) {
    const section = document.createElement('section');
    section.id = 'geography';
    section.className = 'geography-section';
    section.setAttribute('aria-labelledby', 'geography-title');
    const markers = geography.map((place, index) => `
      <button class="geo-marker" type="button" style="--x:${place.x}%;--y:${place.y}%" aria-label="${place.name}: ${place.note}" data-geo-index="${index}">
        <span class="geo-dot" aria-hidden="true"></span><span class="geo-label">${place.name}</span>
      </button>`).join('');
    section.innerHTML = `
      <div class="geography-inner">
        <div class="geography-heading">
          <span class="eyebrow">GLOBAL BUSINESS NETWORK</span>
          <h2 id="geography-title">География международного взаимодействия</h2>
          <p>Карта-схема публично показывает ключевые международные направления, страны СНГ и рынки БРИКС. Персональные данные и закрытые контакты не публикуются.</p>
          <p><a href="/international-geography.html">Открыть структурированный обзор международной географии →</a></p>
        </div>
        <div class="geo-map" role="group" aria-label="Интерактивная схема международных деловых направлений, стран СНГ и рынков БРИКС">
          <div class="geo-grid" aria-hidden="true"></div><div class="geo-orbit geo-orbit-a" aria-hidden="true"></div>
          <div class="geo-orbit geo-orbit-b" aria-hidden="true"></div><div class="geo-route geo-route-a" aria-hidden="true"></div>
          <div class="geo-route geo-route-b" aria-hidden="true"></div>${markers}
        </div>
        <div class="geo-legend"><span><i></i> международные деловые направления</span><span><i></i> СНГ · торговля и сотрудничество</span><span><i></i> БРИКС · торгово-экономические связи</span></div>
      </div>`;
    hero.insertAdjacentElement('afterend', section);
    section.querySelectorAll('.geo-marker').forEach(marker => {
      marker.addEventListener('click', () => {
        const place = geography[Number(marker.dataset.geoIndex)];
        recordAudienceEvent('geography_interest', { country: place.name });
        section.querySelectorAll('.geo-marker').forEach(item => item.classList.remove('is-active'));
        marker.classList.add('is-active');
      });
    });
  }

  // Премиальный блок глобальных котировок: интерактивная карта/список мировых рынков.
  if (!document.getElementById('zhakin-global-markets')) {
    const markets = document.createElement('section');
    markets.id = 'zhakin-global-markets';
    markets.className = 'markets-section';
    markets.setAttribute('aria-labelledby', 'markets-title');
    markets.innerHTML = `
      <div class="markets-inner">
        <div class="markets-heading">
          <span class="eyebrow">GLOBAL MARKETS • LIVE QUOTES</span>
          <h2 id="markets-title">Мировые рынки</h2>
          <p>Глобальный рыночный контур платформы: мировые индексы, криптовалюты, золото, нефть, газ, валюты и другие ключевые финансовые инструменты. Можно переключаться между картой и подробным списком.</p>
        </div>
        <div class="markets-panel">
          <div class="markets-widget" id="zhakin-markets-widget"></div>
          <div class="markets-data">
            <div class="markets-data-label">Индексы · Крипто · Сырьё · Валюты · Облигации</div>
            <div class="markets-data-widget" id="zhakin-markets-data"></div>
          </div>
        </div>
        <div class="markets-note">
          <span>Данные и котировки предоставляются внешним поставщиком рыночных данных.</span>
          <span><a href="https://www.tradingview.com/" target="_blank" rel="noopener nofollow">Источник данных: TradingView</a></span>
        </div>
      </div>`;
    const geographySection = document.getElementById('geography');
    if (geographySection) geographySection.insertAdjacentElement('afterend', markets);
    else if (hero) hero.insertAdjacentElement('afterend', markets);

    const mountMarketsWidget = () => {
      const host = document.getElementById('zhakin-markets-widget');
      if (!host || customElements.get('tv-world-market-summary')) return;
      const script = document.createElement('script');
      script.type = 'module';
      script.src = 'https://widgets.tradingview-widget.com/w/en/tv-world-market-summary.js';
      script.async = true;
      document.head.appendChild(script);
      const widget = document.createElement('tv-world-market-summary');
      widget.setAttribute('theme', 'dark');
      widget.setAttribute('transparent-background', '');
      host.appendChild(widget);
    };
    mountMarketsWidget();

    const mountMarketData = () => {
      const host = document.getElementById('zhakin-markets-data');
      if (!host || customElements.get('tv-market-data')) return;
      const script = document.createElement('script');
      script.type = 'module';
      script.src = 'https://widgets.tradingview-widget.com/w/en/tv-market-data.js';
      script.async = true;
      document.head.appendChild(script);
      const widget = document.createElement('tv-market-data');
      widget.setAttribute('theme', 'dark');
      widget.setAttribute('transparent-background', '');
      widget.setAttribute('symbol-sectors', JSON.stringify([
        { sectionName: 'Индексы', symbols: ['FOREXCOM:SPXUSD','FOREXCOM:NSXUSD','FOREXCOM:DJI','INDEX:NKY','INDEX:DEU40','FOREXCOM:UKXGBP'] },
        { sectionName: 'Криптовалюты', symbols: ['BINANCE:BTCUSDT','BINANCE:ETHUSDT','COINBASE:SOLUSD','BINANCE:BNBUSDT','BINANCE:XRPUSDT'] },
        { sectionName: 'Сырьё', symbols: ['TVC:GOLD','TVC:SILVER','TVC:USOIL','TVC:UKOIL','NYMEX:NG1!'] },
        { sectionName: 'Валюты', symbols: ['FX:EURUSD','FX:GBPUSD','FX:USDJPY','FX:USDCHF','FX:USDCNY','FX:USDTRY'] },
        { sectionName: 'Облигации', symbols: ['TVC:US10Y','TVC:DE10Y','TVC:JP10Y'] },
        { sectionName: 'Облигации РФ', symbols: ['RUS:RGBI','RUS:RGBITR','RUS:RUGBITR10Y'] }
      ]));
      host.appendChild(widget);
    };
    mountMarketData();
  }

  if (!document.getElementById('zhakin-accessibility')) {
    const accessibility = document.createElement('div');
    accessibility.id = 'zhakin-accessibility';
    accessibility.setAttribute('aria-label', 'Настройки отображения');
    accessibility.innerHTML = `
      <button type="button" data-a11y="decrease" aria-label="Уменьшить размер текста" title="Уменьшить текст">A−</button>
      <button type="button" data-a11y="reset" aria-label="Сбросить размер текста" title="Сбросить размер текста">A</button>
      <button type="button" data-a11y="increase" aria-label="Увеличить размер текста" title="Увеличить текст">A+</button>
    `;
    if (menuButton && menuButton.parentElement) {
      menuButton.parentElement.insertBefore(accessibility, menuButton);
    } else {
      document.body.appendChild(accessibility);
    }

    const A11Y_KEY = 'zhakin_text_scale_v1';
    const clampScale = value => Math.min(1.18, Math.max(0.92, Number(value) || 1));
    const applyScale = value => {
      const scale = clampScale(value);
      document.documentElement.style.setProperty('--zhakin-text-scale', String(scale));
      try { localStorage.setItem(A11Y_KEY, String(scale)); } catch (_) {}
    };

    let initialScale = 1;
    try { initialScale = clampScale(localStorage.getItem(A11Y_KEY)); } catch (_) {}
    applyScale(initialScale);

    accessibility.addEventListener('click', event => {
      const button = event.target.closest('button[data-a11y]');
      if (!button) return;
      const current = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--zhakin-text-scale')) || 1;
      const action = button.dataset.a11y;
      applyScale(action === 'increase' ? current + 0.06 : action === 'decrease' ? current - 0.06 : 1);
      recordAudienceEvent('accessibility_text_scale', { scale: getComputedStyle(document.documentElement).getPropertyValue('--zhakin-text-scale') });
    });
  }

});
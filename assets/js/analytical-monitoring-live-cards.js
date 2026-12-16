(function () {
  'use strict';

  const FX_SERIES = ['RUB/USD', 'RUB/EUR', 'RUB/CNY'];
  const COUNTRY_NAMES = { USA: 'США' };

  function validatedRows(snapshot) {
    if (!snapshot || snapshot.schema_version !== '1.0.0' ||
        snapshot.status !== 'source_fetched_validated' ||
        !Array.isArray(snapshot.observations)) return [];
    return snapshot.observations.filter(row =>
      row && row.validation_status === 'validated' &&
      Number.isFinite(row.value) && row.value >= 0 &&
      typeof row.reference_period === 'string' &&
      row.source && typeof row.source.name === 'string' &&
      typeof row.source.url === 'string' && /^https:\/\//.test(row.source.url) &&
      typeof row.retrieved_at === 'string'
    );
  }

  function latestBy(rows, key) {
    const latest = new Map();
    rows.forEach(row => {
      const id = key(row);
      const current = latest.get(id);
      if (!current || row.reference_period > current.reference_period ||
          (row.reference_period === current.reference_period &&
           row.retrieved_at > current.retrieved_at)) latest.set(id, row);
    });
    return [...latest.values()];
  }

  function selectCards(snapshot) {
    const rows = validatedRows(snapshot);
    const fx = latestBy(rows.filter(row =>
      row.indicator_id === 'macro.fx_official' && FX_SERIES.includes(row.series_key)
    ), row => row.series_key);
    const research = latestBy(rows.filter(row =>
      row.indicator_id === 'tech.rd_gdp' && row.geography === 'USA' &&
      row.unit === 'percent_GDP' && row.source.indicator_code === 'GB.XPD.RSDV.GD.ZS'
    ), row => row.geography);
    return [
      ...FX_SERIES.map(series => fx.find(row => row.series_key === series) || null),
      research[0] || null
    ];
  }

  function formatValue(row) {
    if (!row) return 'Нет данных';
    return new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 5 }).format(row.value) +
      (row.unit === 'percent_GDP' ? '%' : '');
  }

  function formatDate(value) {
    const date = new Date(value + 'T00:00:00Z');
    return Number.isFinite(date.getTime())
      ? new Intl.DateTimeFormat('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC' }).format(date)
      : value;
  }

  function render(snapshot, documentRef) {
    const host = documentRef.getElementById('mn-live-observations');
    const status = documentRef.getElementById('mn-snapshot-status');
    const note = documentRef.getElementById('mn-observations-note');
    if (!host || !status || !note) return;
    const cards = selectCards(snapshot);
    const labels = ['USD / RUB', 'EUR / RUB', 'CNY / RUB', 'R&D / GDP · USA'];
    const nodes = cards.map((row, index) => {
      const article = documentRef.createElement('article');
      article.className = 'mn-observation';
      const label = documentRef.createElement('span');
      label.className = 'mn-observation-label';
      label.textContent = labels[index];
      const value = documentRef.createElement('strong');
      value.className = 'mn-observation-value';
      value.textContent = formatValue(row);
      const meta = documentRef.createElement('span');
      meta.className = 'mn-observation-meta';
      meta.textContent = row
        ? (index < 3 ? 'руб. за 1 ' + row.series_key.split('/')[1] : 'доля расходов на R&D в ВВП') +
          ' · ' + row.source.name + ' · период ' + row.reference_period
        : 'Нет записи, прошедшей проверку · значение не подставляется';
      article.append(label, value, meta);
      return article;
    });
    host.replaceChildren(...nodes);
    const generated = snapshot.generated_at ? new Date(snapshot.generated_at) : null;
    status.textContent = generated && Number.isFinite(generated.getTime())
      ? 'СНИМОК ПОЛУЧЕН · ' + new Intl.DateTimeFormat('ru-RU', {
          dateStyle: 'short', timeStyle: 'short', timeZone: 'UTC'
        }).format(generated) + ' UTC'
      : 'ДАТА СНИМКА НЕ УКАЗАНА';
    const periods = cards.filter(Boolean).map(row => row.reference_period);
    note.firstChild.textContent = 'Каждая карточка использует последнее подтверждённое наблюдение по своему ряду; периоды могут различаться. ' +
      'Дата формирования снимка: ' + (snapshot.generated_at || 'не указана') +
      '. Отсутствующие или непроверенные значения не заменяются оценками. ';
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { validatedRows, latestBy, selectCards, formatValue };
    return;
  }
  if (typeof document === 'undefined') return;
  fetch('/data/analytical-monitoring/observations.json', { cache: 'no-store' })
    .then(response => {
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return response.json();
    })
    .then(snapshot => render(snapshot, document))
    .catch(() => {
      const status = document.getElementById('mn-snapshot-status');
      const note = document.getElementById('mn-observations-note');
      if (status) status.textContent = 'СНИМОК ВРЕМЕННО НЕДОСТУПЕН';
      if (note) note.firstChild.textContent = 'Не удалось получить подтверждённый снимок. Числовые значения намеренно не отображаются; повторите проверку позже. ';
    });
})();

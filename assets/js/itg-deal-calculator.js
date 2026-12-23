(() => {
  const root = document.querySelector('[data-itg-calculator]');
  if (!root) return;
  const fields = [...root.querySelectorAll('[data-calc-input]')];
  const output = {
    purchase: root.querySelector('[data-calc-purchase]'),
    extras: root.querySelector('[data-calc-extras]'),
    total: root.querySelector('[data-calc-total]'),
    unit: root.querySelector('[data-calc-unit]')
  };
  const currency = () => root.querySelector('[data-calc-currency]').value;
  const number = (key) => {
    const el = root.querySelector('[data-calc-input="' + key + '"]');
    const value = Number(el?.value || 0);
    return Number.isFinite(value) && value >= 0 ? value : 0;
  };
  const format = (value) => new Intl.NumberFormat('ru-RU', {
    minimumFractionDigits: 2, maximumFractionDigits: 2
  }).format(value) + ' ' + currency();
  const calculate = () => {
    const qty = number('quantity');
    const price = number('price');
    const logistics = number('logistics');
    const port = number('port');
    const freight = number('freight');
    const insurance = number('insurance');
    const other = number('other');
    const financingRate = number('financing');
    const purchase = qty * price;
    const fixedExtras = logistics + port + freight + insurance + other;
    const financing = (purchase + fixedExtras) * financingRate / 100;
    const extras = fixedExtras + financing;
    const total = purchase + extras;
    output.purchase.textContent = format(purchase);
    output.extras.textContent = format(extras);
    output.total.textContent = format(total);
    output.unit.textContent = qty > 0 ? format(total / qty) : '—';
  };
  fields.forEach(el => el.addEventListener('input', calculate));
  root.querySelector('[data-calc-currency]').addEventListener('change', calculate);
  root.querySelector('[data-calc-reset]').addEventListener('click', () => {
    fields.forEach(el => { el.value = el.dataset.defaultValue || '0'; });
    root.querySelector('[data-calc-currency]').value = 'USD';
    calculate();
  });
  calculate();
})();

// Mobile menu
(function () {
  var btn = document.querySelector('.menu-toggle');
  var nav = document.getElementById('nav');
  if (!btn || !nav) return;
  btn.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.textContent = open ? 'Close' : 'Menu';
  });
})();

// Mortgage payment calculator
(function () {
  var form = document.getElementById('calc');
  if (!form) return;
  var $ = function (id) { return document.getElementById(id); };
  var num = function (id) { var v = parseFloat($(id).value); return isNaN(v) || v < 0 ? 0 : v; };
  var fmt = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 });
  function calc() {
    var price = num('price');
    var downPct = Math.min(num('down'), 100);
    var loan = price * (1 - downPct / 100);
    var r = num('rate') / 100 / 12;
    var n = parseInt($('term').value, 10) * 12;
    var pi = r === 0 ? loan / n : loan * r / (1 - Math.pow(1 + r, -n));
    var tax = price * num('tax') / 100 / 12;
    var ins = num('ins') / 12;
    var hoa = num('hoa');
    $('r-pi').textContent = fmt.format(pi);
    $('r-tax').textContent = fmt.format(tax);
    $('r-ins').textContent = fmt.format(ins);
    $('r-hoa').textContent = fmt.format(hoa);
    $('r-loan').textContent = fmt.format(loan);
    $('r-total').textContent = fmt.format(pi + tax + ins + hoa);
  }
  form.addEventListener('input', calc);
  form.addEventListener('change', calc);
  calc();
})();

// Contact form: posts to data-endpoint when configured, otherwise opens an email draft.
(function () {
  var form = document.getElementById('contact-form');
  if (!form) return;
  var status = document.getElementById('form-status');
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var data = new FormData(form);
    var endpoint = form.getAttribute('data-endpoint');
    if (endpoint) {
      status.textContent = 'Sending…';
      fetch(endpoint, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
        .then(function (res) {
          if (!res.ok) throw new Error();
          form.reset();
          status.textContent = 'Thanks! We’ll be in touch shortly.';
        })
        .catch(function () {
          status.textContent = 'Something went wrong. Please call us at 541-323-7000.';
        });
      return;
    }
    var name = (data.get('first_name') + ' ' + data.get('last_name')).trim();
    var body = 'Name: ' + name + '\nEmail: ' + data.get('email') + '\nPhone: ' + (data.get('phone') || '') +
      '\nInterested in: ' + data.get('topic') + '\n\n' + data.get('message');
    window.location.href = 'mailto:' + form.getAttribute('data-email') +
      '?subject=' + encodeURIComponent('Website inquiry from ' + name) + '&body=' + encodeURIComponent(body);
    status.textContent = 'Opening your email app…';
  });
})();

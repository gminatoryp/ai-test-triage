const form = document.querySelector('#checkout-form');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const details = Object.fromEntries(new FormData(form));
  const { ok, data } = await callApi('/api/checkout', 'POST', details);
  if (!ok) {
    const problems = data.errors ? Object.values(data.errors) : [data.error];
    return showMessage(problems.join('. '));
  }
  form.hidden = true;
  showMessage(`Order ${data.orderNumber} confirmed. Total: ${money(data.totalCents)}`);
  await updateCartCount();
});

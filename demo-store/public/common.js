// Small helpers shared by every page.

function money(cents) {
  return `$${(cents / 100).toFixed(2)}`;
}

function showMessage(text) {
  document.querySelector('#message').textContent = text;
}

async function callApi(path, method = 'GET', body = undefined) {
  const response = await fetch(path, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json();
  if (!response.ok) {
    console.error(`${method} ${path} failed with status ${response.status}: ${data.error}`);
  }
  return { ok: response.ok, data };
}

async function updateCartCount() {
  const { ok, data } = await callApi('/api/cart');
  if (ok) document.querySelector('[data-testid="cart-count"]').textContent = data.itemCount;
}

updateCartCount();

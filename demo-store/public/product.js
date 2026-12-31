const productId = location.pathname.split('/').pop();
const addButton = document.querySelector('#add');

async function loadProduct() {
  const { ok, data } = await callApi(`/api/products/${productId}`);
  if (!ok) {
    addButton.hidden = true;
    return showMessage('Product not found.');
  }
  document.querySelector('#name').textContent = data.name;
  document.querySelector('#description').textContent = data.description;
  document.querySelector('[data-testid="price"]').textContent = money(data.priceCents);
  if (!data.inStock) {
    addButton.disabled = true;
    showMessage('Out of stock');
  }
}

addButton.addEventListener('click', async () => {
  const { ok, data } = await callApi('/api/cart/items', 'POST', { productId, quantity: 1 });
  showMessage(ok ? 'Added to cart' : data.error);
  await updateCartCount();
});

loadProduct();

async function loadProducts(query) {
  const { ok, data } = await callApi(`/api/products?q=${encodeURIComponent(query)}`);
  if (!ok) return showMessage('Products could not be loaded.');

  const items = data.map((product) => {
    const item = document.createElement('li');
    const link = document.createElement('a');
    link.href = `/product/${product.id}`;
    link.textContent = product.name;
    const price = document.createElement('p');
    price.textContent = product.inStock ? money(product.priceCents) : `${money(product.priceCents)} (out of stock)`;
    item.append(link, price);
    return item;
  });
  document.querySelector('#product-list').replaceChildren(...items);
  showMessage(items.length === 0 ? 'No products found.' : `${items.length} products`);
}

document.querySelector('#search-form').addEventListener('submit', (event) => {
  event.preventDefault();
  loadProducts(document.querySelector('#search').value);
});

loadProducts('');

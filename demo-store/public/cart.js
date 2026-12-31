function cartLine(item) {
  const line = document.createElement('li');
  const text = document.createElement('span');
  text.textContent = `${item.quantity} x ${item.name}: ${money(item.lineTotalCents)}`;
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.textContent = `Remove ${item.name}`;
  remove.addEventListener('click', async () => {
    const { ok, data } = await callApi(`/api/cart/items/${item.productId}`, 'DELETE');
    if (ok) showCart(data);
    await updateCartCount();
  });
  line.append(text, remove);
  return line;
}

function showCart(cart) {
  document.querySelector('#cart-items').replaceChildren(...cart.items.map(cartLine));
  document.querySelector('[data-testid="cart-total"]').textContent = money(cart.totalCents);
  document.querySelector('#checkout-link').hidden = cart.itemCount === 0;
  showMessage(cart.itemCount === 0 ? 'Your cart is empty.' : '');
}

callApi('/api/cart').then(({ ok, data }) => {
  if (ok) showCart(data);
  else showMessage('Your cart could not be loaded.');
});

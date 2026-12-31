import { mug, outOfStock } from '../support/data.ts';
import { expect, test } from '../support/fixtures.ts';

test.describe('Cart API', () => {
  test('adds an item', async ({ api }) => {
    const response = await api.post('/api/cart/items', { productId: mug.id, quantity: 1 });
    expect(response.status()).toBe(201);
    expect(await response.json()).toMatchObject({ itemCount: 1, totalCents: mug.priceCents });
  });

  test('total uses the quantity', async ({ api }) => {
    await api.post('/api/cart/items', { productId: mug.id, quantity: 3 });
    const cart = await (await api.get('/api/cart')).json();
    expect(cart.totalCents).toBe(mug.priceCents * 3);
  });

  test('removes an item', async ({ api }) => {
    await api.post('/api/cart/items', { productId: mug.id, quantity: 1 });
    await api.delete(`/api/cart/items/${mug.id}`);
    const cart = await (await api.get('/api/cart')).json();
    expect(cart.items).toEqual([]);
  });

  test('rejects an out-of-stock product', async ({ api }) => {
    const response = await api.post('/api/cart/items', { productId: outOfStock.id, quantity: 1 });
    expect(response.status()).toBe(409);
  });

  test('rejects a quantity of zero', async ({ api }) => {
    const response = await api.post('/api/cart/items', { productId: mug.id, quantity: 0 });
    expect(response.status()).toBe(400);
  });
});

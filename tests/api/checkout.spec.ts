import { adminHeaders, customer, mug } from '../support/data.ts';
import { expect, test } from '../support/fixtures.ts';

test.describe('Checkout API', () => {
  test('creates an order', async ({ api }) => {
    await api.post('/api/cart/items', { productId: mug.id, quantity: 2 });
    const response = await api.post('/api/checkout', customer);
    expect(response.status()).toBe(201);
    expect(await response.json()).toMatchObject({ email: customer.email, totalCents: mug.priceCents * 2 });
  });

  test('rejects an empty cart', async ({ api }) => {
    const response = await api.post('/api/checkout', customer);
    expect(response.status()).toBe(400);
    expect((await response.json()).error).toBe('Your cart is empty');
  });

  test('rejects a missing email', async ({ api }) => {
    await api.post('/api/cart/items', { productId: mug.id, quantity: 1 });
    const response = await api.post('/api/checkout', { ...customer, email: '' });
    expect(response.status()).toBe(400);
    expect((await response.json()).errors).toHaveProperty('email');
  });

  test('new order appears in the order list', async ({ api }) => {
    await api.post('/api/cart/items', { productId: mug.id, quantity: 1 });
    const order = await (await api.post('/api/checkout', customer)).json();
    const response = await api.get('/api/orders', adminHeaders);
    await expect(response).toBeOK();
    expect(await response.json()).toContainEqual(order);
  });

  test('order list needs a token', async ({ api }) => {
    const response = await api.get('/api/orders');
    expect(response.status()).toBe(401);
  });
});

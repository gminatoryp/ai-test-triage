import { adminHeaders, customer, lantern, mug } from '../support/data.ts';
import { expect, test } from '../support/fixtures.ts';
import { StorePage } from '../support/store-page.ts';

test.describe('Checkout page', () => {
  test('completes an order', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
    await store.placeOrder();
    await expect(store.message).toHaveText(/Order \d+ confirmed/);
  });

  test('confirmation shows the total', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(lantern.id);
    await store.addToCart(lantern.id);
    await store.placeOrder();
    await expect(store.message).toContainText('Total: $68.00');
  });

  test('cart is empty after an order', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
    await store.placeOrder();
    await expect(store.message).toContainText('confirmed');
    await expect(store.cartCount).toHaveText('0');
  });

  test('missing email shows an error', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
    await store.placeOrder({ ...customer, email: '' });
    await expect(store.message).toHaveText('Enter a valid email address');
  });

  test('order reaches the admin list', async ({ page, api }) => {
    const store = new StorePage(page);
    const email = `shopper-${Date.now()}@example.com`;
    await store.addToCart(mug.id);
    await store.placeOrder({ ...customer, email });
    await expect(store.message).toContainText('confirmed');

    const response = await api.get('/api/orders', adminHeaders);
    await expect(response).toBeOK();
    expect(await response.json()).toContainEqual(expect.objectContaining({ email, totalCents: mug.priceCents }));
  });
});

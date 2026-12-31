import { lantern, mug } from '../support/data.ts';
import { expect, test } from '../support/fixtures.ts';
import { StorePage } from '../support/store-page.ts';

test.describe('Cart page', () => {
  test('adding a product updates the cart count', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
    await expect(store.cartCount).toHaveText('1');
  });

  test('two of the same product doubles the total', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
    await store.addToCart(mug.id);
    await page.goto('/cart');
    await expect(store.cartTotal).toHaveText('$25.00');
  });

  test('total adds up different products', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
    await store.addToCart(lantern.id);
    await page.goto('/cart');
    await expect(store.cartTotal).toHaveText('$46.50');
  });

  test('removing the only item empties the cart', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
    await page.goto('/cart');
    await page.getByRole('button', { name: `Remove ${mug.name}` }).click();
    await expect(store.message).toHaveText('Your cart is empty.');
    await expect(store.cartTotal).toHaveText('$0.00');
  });

  test('removing one item keeps the other', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
    await store.addToCart(lantern.id);
    await page.goto('/cart');
    await page.getByRole('button', { name: `Remove ${mug.name}` }).click();
    await expect(page.getByRole('list', { name: 'Cart items' }).getByRole('listitem')).toHaveCount(1);
    await expect(store.cartTotal).toHaveText(lantern.price);
  });
});

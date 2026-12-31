import { lantern, mug, outOfStock } from '../support/data.ts';
import { expect, test } from '../support/fixtures.ts';
import { StorePage } from '../support/store-page.ts';

test.describe('Products page', () => {
  test('lists every product', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByRole('list', { name: 'Product list' }).getByRole('listitem')).toHaveCount(6);
  });

  test('search shows only matching products', async ({ page }) => {
    await page.goto('/');
    await page.getByLabel('Search products').fill('lantern');
    await page.getByRole('button', { name: 'Search' }).click();
    await expect(page.getByRole('list', { name: 'Product list' }).getByRole('listitem')).toHaveText([/Camp Lantern/]);
  });

  test('search with no match shows a message', async ({ page }) => {
    await page.goto('/');
    await page.getByLabel('Search products').fill('piano');
    await page.getByRole('button', { name: 'Search' }).click();
    await expect(new StorePage(page).message).toHaveText('No products found.');
  });

  test('opens a product from the list', async ({ page }) => {
    await page.goto('/');
    await page.getByRole('link', { name: lantern.name }).click();
    await expect(page.getByRole('heading', { level: 1 })).toHaveText(lantern.name);
  });

  test('product page shows the price', async ({ page }) => {
    await page.goto(`/product/${mug.id}`);
    await expect(page.getByTestId('price')).toHaveText(mug.price);
  });

  test('out-of-stock product cannot be added', async ({ page }) => {
    await page.goto(`/product/${outOfStock.id}`);
    await expect(new StorePage(page).message).toHaveText('Out of stock');
    await expect(page.getByRole('button', { name: 'Add to cart' })).toBeDisabled();
  });
});

import AxeBuilder from '@axe-core/playwright';
import type { Page } from '@playwright/test';
import { mug } from '../support/data.ts';
import { expect, test } from '../support/fixtures.ts';
import { StorePage } from '../support/store-page.ts';

async function expectNoViolations(page: Page) {
  const { violations } = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa']).analyze();
  // Keep only the useful fields so a failure is easy to read.
  const problems = violations.map(({ id, help, nodes }) => ({ id, help, elements: nodes.map((node) => node.html) }));
  expect(problems).toEqual([]);
}

test.describe('Accessibility', () => {
  test('products page', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByRole('link', { name: mug.name })).toBeVisible();
    await expectNoViolations(page);
  });

  test('product page', async ({ page }) => {
    await page.goto(`/product/${mug.id}`);
    await expect(page.getByRole('heading', { level: 1 })).toHaveText(mug.name);
    await expectNoViolations(page);
  });

  test('cart page with an item', async ({ page }) => {
    await new StorePage(page).addToCart(mug.id);
    await page.goto('/cart');
    await expect(page.getByRole('button', { name: `Remove ${mug.name}` })).toBeVisible();
    await expectNoViolations(page);
  });

  test('checkout page', async ({ page }) => {
    await page.goto('/checkout');
    await expect(page.getByRole('button', { name: 'Place order' })).toBeVisible();
    await expectNoViolations(page);
  });
});

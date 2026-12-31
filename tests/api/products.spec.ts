import { mug } from '../support/data.ts';
import { expect, test } from '../support/fixtures.ts';

test.describe('Products API', () => {
  test('returns all products', async ({ api }) => {
    const response = await api.get('/api/products');
    await expect(response).toBeOK();
    expect(await response.json()).toHaveLength(6);
  });

  test('filters by search text', async ({ api }) => {
    const response = await api.get('/api/products?q=mug');
    const names = (await response.json()).map((product: { name: string }) => product.name);
    expect(names).toEqual([mug.name]);
  });

  test('returns one product', async ({ api }) => {
    const response = await api.get(`/api/products/${mug.id}`);
    await expect(response).toBeOK();
    expect(await response.json()).toMatchObject({ name: mug.name, priceCents: mug.priceCents });
  });

  test('unknown product returns 404', async ({ api }) => {
    const response = await api.get('/api/products/does-not-exist');
    expect(response.status()).toBe(404);
  });
});

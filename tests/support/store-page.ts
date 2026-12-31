import type { Page } from '@playwright/test';
import { customer } from './data.ts';
import { expect } from './fixtures.ts';

// Actions and locators shared by the UI tests.
export class StorePage {
  readonly page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  get message() {
    return this.page.getByRole('status');
  }

  get cartCount() {
    return this.page.getByTestId('cart-count');
  }

  get cartTotal() {
    return this.page.getByTestId('cart-total');
  }

  async addToCart(productId: string) {
    await this.page.goto(`/product/${productId}`);
    await this.page.getByRole('button', { name: 'Add to cart' }).click();
    await expect(this.message).toHaveText('Added to cart');
  }

  async placeOrder(details = customer) {
    await this.page.goto('/checkout');
    await this.page.getByLabel('Name').fill(details.name);
    await this.page.getByLabel('Email').fill(details.email);
    await this.page.getByLabel('ZIP code').fill(details.zip);
    await this.page.getByRole('button', { name: 'Place order' }).click();
  }
}

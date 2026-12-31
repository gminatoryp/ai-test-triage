import { isOn } from './faults.ts';
import { products } from './products.ts';

export type CartLine = { productId: string; name: string; quantity: number; lineTotalCents: number };
export type CartView = { items: CartLine[]; itemCount: number; totalCents: number };

// One cart per session: session id -> (product id -> quantity)
const carts = new Map<string, Map<string, number>>();

function cartFor(sessionId: string): Map<string, number> {
  const cart = carts.get(sessionId) ?? new Map<string, number>();
  carts.set(sessionId, cart);
  return cart;
}

export function addItem(sessionId: string, productId: string, quantity: number): void {
  const cart = cartFor(sessionId);
  cart.set(productId, (cart.get(productId) ?? 0) + quantity);
}

export function removeItem(sessionId: string, productId: string): void {
  if (isOn('remove_item_does_nothing')) return;
  cartFor(sessionId).delete(productId);
}

export function clearCart(sessionId: string): void {
  carts.delete(sessionId);
}

export function viewCart(sessionId: string): CartView {
  const items = [...cartFor(sessionId)].map(([productId, quantity]) => {
    const product = products.find((p) => p.id === productId)!;
    const counted = isOn('cart_total_ignores_quantity') ? 1 : quantity;
    return { productId, name: product.name, quantity, lineTotalCents: product.priceCents * counted };
  });
  return {
    items,
    itemCount: items.reduce((sum, item) => sum + item.quantity, 0),
    totalCents: items.reduce((sum, item) => sum + item.lineTotalCents, 0),
  };
}

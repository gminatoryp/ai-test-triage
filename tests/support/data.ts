export const mug = { id: 'trail-mug', name: 'Trail Mug', price: '$12.50', priceCents: 1250 };
export const lantern = { id: 'camp-lantern', name: 'Camp Lantern', price: '$34.00', priceCents: 3400 };
export const outOfStock = { id: 'trail-stove', name: 'Trail Stove' };

export const customer = { name: 'Test Shopper', email: 'shopper@example.com', zip: '12345' };

export const adminHeaders = { Authorization: `Bearer ${process.env.STORE_ADMIN_TOKEN ?? 'demo-admin-token'}` };

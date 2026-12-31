import { randomUUID } from 'node:crypto';
import express, { type NextFunction, type Request, type Response } from 'express';
import { addItem, clearCart, removeItem, viewCart } from './cart.ts';
import { isOn } from './faults.ts';
import { readPublicFile } from './pages.ts';
import { products } from './products.ts';

type Order = { orderNumber: number; email: string; totalCents: number };

const port = Number(process.env.PORT ?? 4300);
// Made-up token for a made-up store. It gives the tests a protected endpoint to call.
const adminToken = process.env.STORE_ADMIN_TOKEN ?? 'demo-admin-token';

const orders: Order[] = [];
let addRequests = 0;

const app = express();
app.disable('x-powered-by');
app.use(express.json());

// ---------- Session ----------

app.use((req, res, next) => {
  const cookie = isOn('shopper_session_is_forgotten') ? undefined : req.headers.cookie?.match(/(?:^|; )session=([\w-]+)/)?.[1];
  const sessionId = cookie ?? randomUUID();
  if (!cookie) res.cookie('session', sessionId, { httpOnly: true, sameSite: 'lax' });
  res.locals.sessionId = sessionId;
  next();
});

// ---------- Pages ----------

const pages: Record<string, string> = {
  '/': 'index.html',
  '/product/:id': 'product.html',
  '/cart': 'cart.html',
  '/checkout': 'checkout.html',
};
for (const [path, file] of Object.entries(pages)) {
  app.get(path, (_req, res) => void res.type('html').send(readPublicFile(file)));
}
for (const file of ['style.css', 'common.js', 'index.js', 'product.js', 'cart.js', 'checkout.js']) {
  app.get(`/${file}`, (_req, res) => void res.type(file.split('.')[1]).send(readPublicFile(file)));
}
app.get('/favicon.ico', (_req, res) => void res.status(204).end());

// ---------- Products ----------

app.get('/api/products', (req, res) => {
  if (isOn('product_list_is_empty')) return void res.json([]);
  const query = String(req.query.q ?? '').trim().toLowerCase();
  if (!query || isOn('search_ignores_query')) return void res.json(products);
  res.json(products.filter((p) => p.name.toLowerCase().startsWith(query)));
});

app.get('/api/products/:id', (req, res) => {
  const product = products.find((p) => p.id === req.params.id);
  if (!product) return void res.status(404).json({ error: 'Product not found' });
  const extra = isOn('product_page_shows_wrong_price') ? 100 : 0;
  res.json({ ...product, priceCents: product.priceCents + extra });
});

// ---------- Cart ----------

app.get('/api/cart', (_req, res) => void res.json(viewCart(res.locals.sessionId)));

app.post('/api/cart/items', (req, res) => {
  addRequests += 1;
  if (isOn('cart_add_fails_sometimes') && addRequests % 4 === 0) {
    return void res.status(500).json({ error: 'Could not update cart' });
  }

  const { productId, quantity } = req.body ?? {};
  const product = products.find((p) => p.id === productId);
  if (!product) return void res.status(404).json({ error: 'Product not found' });
  if (!Number.isInteger(quantity) || quantity < 1 || quantity > 20) {
    return void res.status(400).json({ error: 'Quantity must be a whole number from 1 to 20' });
  }
  if (!product.inStock && !isOn('out_of_stock_can_be_added')) {
    return void res.status(409).json({ error: 'Product is out of stock' });
  }
  addItem(res.locals.sessionId, product.id, quantity);
  res.status(201).json(viewCart(res.locals.sessionId));
});

app.delete('/api/cart/items/:productId', (req, res) => {
  removeItem(res.locals.sessionId, req.params.productId);
  res.json(viewCart(res.locals.sessionId));
});

// ---------- Checkout and orders ----------

function checkoutErrors(body: Record<string, unknown>): Record<string, string> {
  const errors: Record<string, string> = {};
  const text = (field: string) => String(body[field] ?? '').trim();
  if (!text('name')) errors.name = 'Enter your name';
  if (!/^\S+@\S+\.\S+$/.test(text('email')) && !isOn('checkout_accepts_missing_email')) {
    errors.email = 'Enter a valid email address';
  }
  if (!/^\d{5}$/.test(text('zip'))) errors.zip = 'Enter a 5-digit ZIP code';
  return errors;
}

app.post('/api/checkout', (req, res) => {
  if (isOn('checkout_returns_server_error')) {
    return void res.status(500).json({ error: 'Internal server error' });
  }
  const cart = viewCart(res.locals.sessionId);
  if (cart.itemCount === 0) return void res.status(400).json({ error: 'Your cart is empty' });

  const errors = checkoutErrors(req.body ?? {});
  if (Object.keys(errors).length > 0) return void res.status(400).json({ error: 'Check the form', errors });

  const order = { orderNumber: 1001 + orders.length, email: String(req.body.email), totalCents: cart.totalCents };
  orders.push(order);
  clearCart(res.locals.sessionId);
  res.status(201).json(order);
});

app.get('/api/orders', (req, res) => {
  if (req.headers.authorization !== `Bearer ${adminToken}` && !isOn('order_list_needs_no_token')) {
    return void res.status(401).json({ error: 'A valid admin token is required' });
  }
  res.json(orders);
});

// ---------- Errors ----------

app.use((_req, res) => void res.status(404).json({ error: 'Not found' }));

app.use((error: Error & { status?: number }, _req: Request, res: Response, _next: NextFunction) => {
  console.error(error);
  res.status(error.status ?? 500).json({ error: 'Request failed' });
});

app.listen(port, () => console.log(`Store running at http://localhost:${port}`));

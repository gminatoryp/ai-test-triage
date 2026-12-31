# Label review

For each fault, check two things:

1. Is the proposed label the true cause, knowing what was broken?
2. Does each failure look like a result of that fault, and not of something else?

The logs alone may not prove the cause. That is fine: the label records the truth, not what is easy to guess.

## 1. product_links_open_wrong_item: `product_bug`

What was broken: Every product link opens the first product.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-116 | ui/products.spec.ts > Products page > opens a product from the list | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Camp Lantern"`<br>`Received: "Trail Mug"`<br>`- Expect "toHaveText" getByRole('heading', { level: 1 }) with timeout 3000ms`<br>`- waiting for getByRole('heading', { level: 1 })`<br>`- unexpected value "Trail Mug"` |

## 2. order_list_needs_no_token: `product_bug`

What was broken: Anyone can read the list of orders.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-099 | api/checkout.spec.ts > Checkout API > order list needs a token | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 401`<br>`Received: 200`<br>`GET /api/orders returned 200: [{"orderNumber":1001,"email":"[REMOVED]","totalCents":2500},{"orderNumber":1002,"email":"[REMOVED]","totalCent` |

## 3. shopper_session_is_forgotten: `product_bug`

What was broken: The store forgets the shopper after each request.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-103 | api/checkout.spec.ts > Checkout API > creates an order | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 201`<br>`Received: 400`<br>`POST /api/checkout returned 400: {"error":"Your cart is empty"}` |
| case-104 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "1"`<br>`Received: "0"`<br>`- Expect "toHaveText" getByTestId('cart-count') with timeout 3000ms`<br>`- waiting for getByTestId('cart-count')`<br>`- unexpected value "0"` |
| case-113 | api/cart.spec.ts > Cart API > total uses the quantity | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 3750`<br>`Received: 0`<br>`GET /api/cart returned 200: {"items":[],"itemCount":0,"totalCents":0}` |
| case-114 | a11y/pages.spec.ts > Accessibility > cart page with an item | failed, then failed | `Error: expect(locator).toBeVisible() failed`<br>`Expected: visible`<br>`Error: element(s) not found`<br>`- Expect "toBeVisible" getByRole('button', { name: 'Remove Trail Mug' }) with timeout 3000ms`<br>`- waiting for getByRole('button', { name: 'Remove Trail Mug' })` |

## 4. message_box_covers_page: `product_bug`

What was broken: An invisible box covers the page and blocks clicks.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-100 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`- locator resolved to <button id="add" type="button">Add to cart</button>`<br>`- attempting click action`<br>`- element is visible, enabled and stable`<br>`- scrolling into view if needed`<br>`- done scrolling` |
| case-112 | ui/cart.spec.ts > Cart page > total adds up different products | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`- locator resolved to <button id="add" type="button">Add to cart</button>`<br>`- attempting click action`<br>`- element is visible, enabled and stable`<br>`- scrolling into view if needed`<br>`- done scrolling` |
| case-125 | a11y/pages.spec.ts > Accessibility > cart page with an item | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`- locator resolved to <button id="add" type="button">Add to cart</button>`<br>`- attempting click action`<br>`- element is visible, enabled and stable`<br>`- scrolling into view if needed`<br>`- done scrolling` |
| case-129 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`- locator resolved to <button id="add" type="button">Add to cart</button>`<br>`- attempting click action`<br>`- element is visible, enabled and stable`<br>`- scrolling into view if needed`<br>`- done scrolling` |

## 5. cart_count_never_updates: `product_bug`

What was broken: The cart count in the header always shows 0.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-107 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "1"`<br>`Received: "0"`<br>`- Expect "toHaveText" getByTestId('cart-count') with timeout 3000ms`<br>`- waiting for getByTestId('cart-count')`<br>`- unexpected value "0"` |

## 6. skips_a_setup_step: `test_bug`

What was broken: Tests forget to put anything in the cart first.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-096 | ui/checkout.spec.ts > Checkout page > completes an order | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected pattern: /Order \d+ confirmed/`<br>`Received string:  "Your cart is empty"`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "Your cart is empty"`<br>`POST http://127.0.0.1:4315/api/checkout returned 400` |
| case-098 | api/checkout.spec.ts > Checkout API > creates an order | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 201`<br>`Received: 400`<br>`POST /api/checkout returned 400: {"error":"Your cart is empty"}` |
| case-102 | ui/cart.spec.ts > Cart page > removing the only item empties the cart | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Remove Trail Mug' })` |

## 7. checks_too_strictly: `test_bug`

What was broken: Tests demand an exact match and fail on extra fields.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-091 | api/products.spec.ts > Products API > returns one product | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 0`<br>`+ Received  + 3`<br>`+   "description": "Enamel mug, 350 ml.",`<br>`+   "id": "trail-mug",`<br>`+   "inStock": true,`<br>`GET /api/products/trail-mug returned 200: {"id":"trail-mug","name":"Trail Mug","description":"Enamel mug, 350 ml.","priceCents":1250,"inStoc` |
| case-108 | api/checkout.spec.ts > Checkout API > creates an order | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 0`<br>`+ Received  + 1`<br>`+   "orderNumber": 1001,`<br>`POST /api/checkout returned 201: {"orderNumber":1001,"email":"[REMOVED]","totalCents":2500}` |
| case-124 | api/cart.spec.ts > Cart API > adds an item | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 0`<br>`+ Received  + 8`<br>`+   "items": Array [`<br>`+     Object {`<br>`+       "lineTotalCents": 1250,`<br>`+       "name": "Trail Mug",`<br>`POST /api/cart/items returned 201: {"items":[{"productId":"trail-mug","name":"Trail Mug","quantity":1,"lineTotalCents":1250}],"itemCount":1,` |

## 8. expects_another_money_format: `test_bug`

What was broken: Tests expect USD after the amount.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-105 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "25.00 USD"`<br>`Received: "$25.00"`<br>`- Expect "toHaveText" getByTestId('cart-total') with timeout 3000ms`<br>`- waiting for getByTestId('cart-total')`<br>`- unexpected value "$25.00"` |
| case-115 | ui/checkout.spec.ts > Checkout page > confirmation shows the total | failed, then failed | `Error: expect(locator).toContainText(expected) failed`<br>`Expected substring: "Total: 68.00 USD"`<br>`Received string:    "Order 1005 confirmed. Total: $68.00"`<br>`- Expect "toContainText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "Order 1005 confirmed. Total: $68.00"` |
| case-119 | ui/cart.spec.ts > Cart page > total adds up different products | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "46.50 USD"`<br>`Received: "$46.50"`<br>`- Expect "toHaveText" getByTestId('cart-total') with timeout 3000ms`<br>`- waiting for getByTestId('cart-total')`<br>`- unexpected value "$46.50"` |

## 9. uses_an_unsuitable_product: `test_bug`

What was broken: Tests try to buy the out-of-stock product.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-093 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`- locator resolved to <button id="add" disabled type="button">Add to cart</button>`<br>`- attempting click action`<br>`- element is not enabled`<br>`- retrying click action`<br>`- waiting 20ms` |
| case-111 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`- locator resolved to <button id="add" disabled type="button">Add to cart</button>`<br>`- attempting click action`<br>`- element is not enabled`<br>`- retrying click action`<br>`- waiting 20ms` |
| case-128 | api/cart.spec.ts > Cart API > total uses the quantity | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 3750`<br>`Received: 0`<br>`GET /api/cart returned 200: {"items":[],"itemCount":0,"totalCents":0}` |

## 10. site_under_maintenance: `environment`

What was broken: The gateway shows a maintenance page.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-094 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: expect(locator).toBeVisible() failed`<br>`Expected: visible`<br>`Error: element(s) not found`<br>`- Expect "toBeVisible" getByRole('link', { name: 'Trail Mug' }) with timeout 3000ms`<br>`- waiting for getByRole('link', { name: 'Trail Mug' })`<br>`GET http://127.0.0.1:4313/ returned 503` |
| case-109 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`GET http://127.0.0.1:4313/product/trail-mug returned 503` |
| case-121 | api/cart.spec.ts > Cart API > adds an item | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 201`<br>`Received: 503`<br>`POST /api/cart/items returned 503: We are doing scheduled maintenance. Please come back soon.` |
| case-123 | a11y/pages.spec.ts > Accessibility > product page | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Trail Mug"`<br>`Error: element(s) not found`<br>`- Expect "toHaveText" getByRole('heading', { level: 1 }) with timeout 3000ms`<br>`- waiting for getByRole('heading', { level: 1 })`<br>`GET http://127.0.0.1:4313/product/trail-mug returned 503` |

## 11. too_many_requests: `environment`

What was broken: The gateway limits how many requests the tests can make.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-097 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Added to cart"`<br>`Received: ""`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`GET http://127.0.0.1:4315/api/cart returned 429` |
| case-101 | ui/cart.spec.ts > Cart page > total adds up different products | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Added to cart"`<br>`Received: ""`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`GET http://127.0.0.1:4315/api/cart returned 429` |
| case-110 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`GET http://127.0.0.1:4315/product/trail-mug returned 429` |
| case-120 | ui/cart.spec.ts > Cart page > removing the only item empties the cart | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`GET http://127.0.0.1:4315/product/trail-mug returned 429` |

## 12. firewall_blocks_scripts: `environment`

What was broken: A firewall blocks the store's script files.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-106 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Added to cart"`<br>`Received: ""`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`GET http://127.0.0.1:4313/common.js returned 403` |
| case-118 | a11y/pages.spec.ts > Accessibility > product page | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Trail Mug"`<br>`Received: "Product"`<br>`- Expect "toHaveText" getByRole('heading', { level: 1 }) with timeout 3000ms`<br>`- waiting for getByRole('heading', { level: 1 })`<br>`- unexpected value "Product"`<br>`GET http://127.0.0.1:4313/common.js returned 403` |
| case-122 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: expect(locator).toBeVisible() failed`<br>`Expected: visible`<br>`Error: element(s) not found`<br>`- Expect "toBeVisible" getByRole('link', { name: 'Trail Mug' }) with timeout 3000ms`<br>`- waiting for getByRole('link', { name: 'Trail Mug' })`<br>`GET http://127.0.0.1:4313/index.js returned 403` |
| case-127 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Added to cart"`<br>`Received: ""`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`GET http://127.0.0.1:4313/common.js returned 403` |

## 13. wrong_protocol: `environment`

What was broken: Tests use https but the site only offers http.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-092 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `Error: page.goto: net::ERR_SSL_PROTOCOL_ERROR at https://127.0.0.1:4315/product/trail-mug`<br>`- navigating to "https://127.0.0.1:4315/product/trail-mug", waiting until "load"`<br>`GET https://127.0.0.1:4315/product/trail-mug failed: net::ERR_SSL_PROTOCOL_ERROR` |
| case-095 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: page.goto: net::ERR_SSL_PROTOCOL_ERROR at https://127.0.0.1:4315/`<br>`- navigating to "https://127.0.0.1:4315/", waiting until "load"`<br>`GET https://127.0.0.1:4315/ failed: net::ERR_SSL_PROTOCOL_ERROR` |
| case-117 | a11y/pages.spec.ts > Accessibility > product page | failed, then failed | `Error: page.goto: net::ERR_SSL_PROTOCOL_ERROR at https://127.0.0.1:4315/product/trail-mug`<br>`- navigating to "https://127.0.0.1:4315/product/trail-mug", waiting until "load"`<br>`GET https://127.0.0.1:4315/product/trail-mug failed: net::ERR_SSL_PROTOCOL_ERROR` |
| case-126 | api/cart.spec.ts > Cart API > adds an item | failed, then failed | `Error: apiRequestContext.fetch: write EPROTO 802817E1967F0000:error:0A00010B:SSL routines:tls_validate_record_header:wrong version number:..`<br>`- → POST https://127.0.0.1:4315/api/cart/items`<br>`- user-agent: Playwright/1.63.0 (x64; ubuntu 24.04) node/22.24`<br>`- accept: */*`<br>`- accept-encoding: gzip,deflate,br`<br>`- content-type: application/json`<br>`- content-length: 38` |

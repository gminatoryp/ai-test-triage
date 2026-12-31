# Label review

For each fault, check two things:

1. Is the proposed label the true cause, knowing what was broken?
2. Does each failure look like a result of that fault, and not of something else?

The logs alone may not prove the cause. That is fine: the label records the truth, not what is easy to guess.

## 1. cart_total_ignores_quantity: `product_bug`

What was broken: Cart total counts each product once.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-006 | ui/checkout.spec.ts > Checkout page > confirmation shows the total | failed, then failed | `Error: expect(locator).toContainText(expected) failed`<br>`Expected substring: "Total: $68.00"`<br>`Received string:    "Order 1005 confirmed. Total: $34.00"`<br>`- Expect "toContainText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- locator resolved to <div id="message" role="status"></div>`<br>`- unexpected value ""` |
| case-014 | api/checkout.spec.ts > Checkout API > creates an order | failed, then failed | `Error: expect(received).toMatchObject(expected)`<br>`- Expected  - 1`<br>`+ Received  + 1`<br>`-   "totalCents": 2500,`<br>`+   "totalCents": 1250,`<br>`POST /api/checkout returned 201: {"orderNumber":1001,"email":"[REMOVED]","totalCents":1250}` |
| case-067 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "$25.00"`<br>`Received: "$12.50"`<br>`- Expect "toHaveText" getByTestId('cart-total') with timeout 3000ms`<br>`- waiting for getByTestId('cart-total')`<br>`- unexpected value "$12.50"` |
| case-073 | api/cart.spec.ts > Cart API > total uses the quantity | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 3750`<br>`Received: 1250`<br>`GET /api/cart returned 200: {"items":[{"productId":"trail-mug","name":"Trail Mug","quantity":3,"lineTotalCents":1250}],"itemCount":3,"totalC` |

## 2. product_page_shows_wrong_price: `product_bug`

What was broken: Product details are $1.00 too high.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-050 | ui/products.spec.ts > Products page > product page shows the price | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "$12.50"`<br>`Received: "$13.50"`<br>`- Expect "toHaveText" getByTestId('price') with timeout 3000ms`<br>`- waiting for getByTestId('price')`<br>`- unexpected value "$13.50"` |
| case-053 | api/products.spec.ts > Products API > returns one product | failed, then failed | `Error: expect(received).toMatchObject(expected)`<br>`- Expected  - 1`<br>`+ Received  + 1`<br>`-   "priceCents": 1250,`<br>`+   "priceCents": 1350,`<br>`GET /api/products/trail-mug returned 200: {"id":"trail-mug","name":"Trail Mug","description":"Enamel mug, 350 ml.","priceCents":1350,"inStoc` |

## 3. product_list_is_empty: `product_bug`

What was broken: Product list returns nothing.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-009 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: expect(locator).toBeVisible() failed`<br>`Expected: visible`<br>`Error: element(s) not found`<br>`- Expect "toBeVisible" getByRole('link', { name: 'Trail Mug' }) with timeout 3000ms`<br>`- waiting for getByRole('link', { name: 'Trail Mug' })` |
| case-023 | ui/products.spec.ts > Products page > lists every product | failed, then failed | `Error: expect(locator).toHaveCount(expected) failed`<br>`Expected: 6`<br>`Received: 0`<br>`- Expect "toHaveCount" getByRole('list', { name: 'Product list' }).getByRole('listitem') with timeout 3000ms`<br>`- waiting for getByRole('list', { name: 'Product list' }).getByRole('listitem')`<br>`- unexpected value "0"` |
| case-032 | api/products.spec.ts > Products API > returns all products | failed, then failed | `Error: expect(received).toHaveLength(expected)`<br>`Expected length: 6`<br>`Received length: 0`<br>`Received array:  []`<br>`GET /api/products returned 200: []` |
| case-044 | api/products.spec.ts > Products API > filters by search text | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 3`<br>`+ Received  + 1`<br>`- Array [`<br>`-   "Trail Mug",`<br>`- ]`<br>`+ Array []`<br>`GET /api/products?q=mug returned 200: []` |

## 4. search_ignores_query: `product_bug`

What was broken: Search returns every product.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-012 | ui/products.spec.ts > Products page > search shows only matching products | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`- Expected  - 1`<br>`+ Received  + 6`<br>`-   /Camp Lantern/,`<br>`+   "Trail Mug$12.50",`<br>`+   "Camp Lantern$34.00",`<br>`+   "Wool Blanket$59.00",` |
| case-069 | ui/products.spec.ts > Products page > search with no match shows a message | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "No products found."`<br>`Received: "6 products"`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "6 products"` |
| case-072 | api/products.spec.ts > Products API > filters by search text | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 0`<br>`+ Received  + 5`<br>`+   "Camp Lantern",`<br>`+   "Wool Blanket",`<br>`+   "Pocket Knife",`<br>`+   "Water Bottle",`<br>`GET /api/products?q=mug returned 200: [{"id":"trail-mug","name":"Trail Mug","description":"Enamel mug, 350 ml.","priceCents":1250,"inStock":` |

## 5. remove_item_does_nothing: `product_bug`

What was broken: Removing an item leaves it in the cart.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-071 | ui/cart.spec.ts > Cart page > removing the only item empties the cart | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Your cart is empty."`<br>`Received: ""`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""` |
| case-085 | api/cart.spec.ts > Cart API > removes an item | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 1`<br>`+ Received  + 8`<br>`- Array []`<br>`+ Array [`<br>`+   Object {`<br>`+     "lineTotalCents": 1250,`<br>`GET /api/cart returned 200: {"items":[{"productId":"trail-mug","name":"Trail Mug","quantity":1,"lineTotalCents":1250}],"itemCount":1,"totalC` |
| case-090 | ui/cart.spec.ts > Cart page > removing one item keeps the other | failed, then failed | `Error: expect(locator).toHaveCount(expected) failed`<br>`Expected: 1`<br>`Received: 2`<br>`- Expect "toHaveCount" getByRole('list', { name: 'Cart items' }).getByRole('listitem') with timeout 3000ms`<br>`- waiting for getByRole('list', { name: 'Cart items' }).getByRole('listitem')`<br>`- unexpected value "2"` |

## 6. out_of_stock_can_be_added: `product_bug`

What was broken: API accepts an out-of-stock product.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-062 | api/cart.spec.ts > Cart API > rejects an out-of-stock product | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 409`<br>`Received: 201`<br>`POST /api/cart/items returned 201: {"items":[{"productId":"trail-stove","name":"Trail Stove","quantity":1,"lineTotalCents":4600}],"itemCount` |

## 7. checkout_accepts_missing_email: `product_bug`

What was broken: Checkout does not check the email.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-013 | api/checkout.spec.ts > Checkout API > rejects a missing email | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 400`<br>`Received: 201`<br>`POST /api/checkout returned 201: {"orderNumber":1002,"email":"","totalCents":1250}` |
| case-047 | ui/checkout.spec.ts > Checkout page > missing email shows an error | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Enter a valid email address"`<br>`Received: "Order 1008 confirmed. Total: $12.50"`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "Order 1008 confirmed. Total: $12.50"` |

## 8. checkout_returns_server_error: `product_bug`

What was broken: Checkout always returns 500.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-018 | ui/checkout.spec.ts > Checkout page > completes an order | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected pattern: /Order \d+ confirmed/`<br>`Received string:  "Internal server error"`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "Internal server error"`<br>`POST http://127.0.0.1:4313/api/checkout returned 500` |
| case-041 | api/checkout.spec.ts > Checkout API > creates an order | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 201`<br>`Received: 500`<br>`POST /api/checkout returned 500: {"error":"Internal server error"}` |
| case-051 | api/checkout.spec.ts > Checkout API > rejects an empty cart | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 400`<br>`Received: 500`<br>`POST /api/checkout returned 500: {"error":"Internal server error"}` |
| case-061 | ui/checkout.spec.ts > Checkout page > confirmation shows the total | failed, then failed | `Error: expect(locator).toContainText(expected) failed`<br>`Expected substring: "Total: $68.00"`<br>`Received string:    "Internal server error"`<br>`- Expect "toContainText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- locator resolved to <div id="message" role="status"></div>`<br>`- unexpected value ""`<br>`POST http://127.0.0.1:4313/api/checkout returned 500` |

## 9. cart_add_fails_sometimes: `product_bug`

What was broken: Every fourth add-to-cart request returns 500.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-039 | api/cart.spec.ts > Cart API > rejects an out-of-stock product | failed, then passed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 409`<br>`Received: 500`<br>`POST /api/cart/items returned 500: {"error":"Could not update cart"}` |
| case-057 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then passed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Added to cart"`<br>`Received: "Could not update cart"`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "Could not update cart"`<br>`POST http://127.0.0.1:4311/api/cart/items returned 500` |
| case-063 | api/checkout.spec.ts > Checkout API > rejects a missing email | failed, then passed | `Error: expect(received).toHaveProperty(path)`<br>`Received has value: undefined`<br>`POST /api/checkout returned 400: {"error":"Your cart is empty"}` |
| case-064 | ui/cart.spec.ts > Cart page > removing the only item empties the cart | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Added to cart"`<br>`Received: "Could not update cart"`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "Could not update cart"`<br>`POST http://127.0.0.1:4311/api/cart/items returned 500` |

## 10. checkout_script_crashes: `product_bug`

What was broken: Checkout page script throws an error.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-036 | ui/checkout.spec.ts > Checkout page > completes an order | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected pattern: /Order \d+ confirmed/`<br>`Received string:  ""`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`Uncaught TypeError: Cannot read properties of null (reading 'addEventListener')` |
| case-045 | ui/checkout.spec.ts > Checkout page > cart is empty after an order | failed, then failed | `Error: expect(locator).toContainText(expected) failed`<br>`Expected substring: "confirmed"`<br>`Received string:    ""`<br>`- Expect "toContainText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`Uncaught TypeError: Cannot read properties of null (reading 'addEventListener')` |
| case-074 | ui/checkout.spec.ts > Checkout page > missing email shows an error | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Enter a valid email address"`<br>`Received: ""`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`Uncaught TypeError: Cannot read properties of null (reading 'addEventListener')` |
| case-084 | ui/checkout.spec.ts > Checkout page > confirmation shows the total | failed, then failed | `Error: expect(locator).toContainText(expected) failed`<br>`Expected substring: "Total: $68.00"`<br>`Received string:    ""`<br>`- Expect "toContainText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`Uncaught TypeError: Cannot read properties of null (reading 'addEventListener')` |

## 11. form_labels_missing: `product_bug`

What was broken: Form fields have no labels.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-029 | a11y/pages.spec.ts > Accessibility > checkout page | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  -  1`<br>`+ Received  + 11`<br>`- Array []`<br>`+ Array [`<br>`+   Object {`<br>`+     "elements": Array [` |
| case-033 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 1`<br>`+ Received  + 9`<br>`- Array []`<br>`+ Array [`<br>`+   Object {`<br>`+     "elements": Array [` |
| case-048 | ui/checkout.spec.ts > Checkout page > confirmation shows the total | failed, then failed | `TimeoutError: locator.fill: Timeout 4000ms exceeded.`<br>`- waiting for getByLabel('Name')` |
| case-055 | ui/checkout.spec.ts > Checkout page > completes an order | failed, then failed | `TimeoutError: locator.fill: Timeout 4000ms exceeded.`<br>`- waiting for getByLabel('Name')` |

## 12. button_contrast_too_low: `product_bug`

What was broken: Button text is hard to read.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-019 | a11y/pages.spec.ts > Accessibility > cart page with an item | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  -  1`<br>`+ Received  + 10`<br>`- Array []`<br>`+ Array [`<br>`+   Object {`<br>`+     "elements": Array [` |
| case-038 | a11y/pages.spec.ts > Accessibility > checkout page | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 1`<br>`+ Received  + 9`<br>`- Array []`<br>`+ Array [`<br>`+   Object {`<br>`+     "elements": Array [` |
| case-049 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 1`<br>`+ Received  + 9`<br>`- Array []`<br>`+ Array [`<br>`+   Object {`<br>`+     "elements": Array [` |
| case-070 | a11y/pages.spec.ts > Accessibility > product page | failed, then failed | `Error: expect(received).toEqual(expected) // deep equality`<br>`- Expected  - 1`<br>`+ Received  + 9`<br>`- Array []`<br>`+ Array [`<br>`+   Object {`<br>`+     "elements": Array [` |

## 13. outdated_button_text: `test_bug`

What was broken: Test looks for a button name the store does not use.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-010 | a11y/pages.spec.ts > Accessibility > cart page with an item | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to basket' })` |
| case-024 | ui/cart.spec.ts > Cart page > total adds up different products | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to basket' })` |
| case-043 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to basket' })` |
| case-089 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to basket' })` |

## 14. locator_matches_two_elements: `test_bug`

What was broken: Locator for the total also matches cart lines.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-007 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "$25.00"`<br>`Error: strict mode violation: getByText(/\$\d+/) resolved to 2 elements:`<br>`- Expect "toHaveText" getByText(/\$\d+/) with timeout 3000ms`<br>`- waiting for getByText(/\$\d+/)` |
| case-021 | ui/cart.spec.ts > Cart page > removing one item keeps the other | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "$34.00"`<br>`Error: strict mode violation: getByText(/\$\d+/) resolved to 2 elements:`<br>`- Expect "toHaveText" getByText(/\$\d+/) with timeout 3000ms`<br>`- waiting for getByText(/\$\d+/)` |
| case-037 | ui/cart.spec.ts > Cart page > total adds up different products | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "$46.50"`<br>`Error: strict mode violation: getByText(/\$\d+/) resolved to 3 elements:`<br>`- Expect "toHaveText" getByText(/\$\d+/) with timeout 3000ms`<br>`- waiting for getByText(/\$\d+/)` |

## 15. outdated_expected_price: `test_bug`

What was broken: Test data has an old price.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-015 | api/cart.spec.ts > Cart API > total uses the quantity | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 3450`<br>`Received: 3750`<br>`GET /api/cart returned 200: {"items":[{"productId":"trail-mug","name":"Trail Mug","quantity":3,"lineTotalCents":3750}],"itemCount":3,"totalC` |
| case-035 | ui/products.spec.ts > Products page > product page shows the price | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "$11.50"`<br>`Received: "$12.50"`<br>`- Expect "toHaveText" getByTestId('price') with timeout 3000ms`<br>`- waiting for getByTestId('price')`<br>`- unexpected value "$12.50"` |
| case-052 | api/cart.spec.ts > Cart API > adds an item | failed, then failed | `Error: expect(received).toMatchObject(expected)`<br>`- Expected  - 1`<br>`+ Received  + 1`<br>`-   "totalCents": 1150,`<br>`+   "totalCents": 1250,`<br>`POST /api/cart/items returned 201: {"items":[{"productId":"trail-mug","name":"Trail Mug","quantity":1,"lineTotalCents":1250}],"itemCount":1,` |
| case-056 | ui/checkout.spec.ts > Checkout page > order reaches the admin list | failed, then failed | `Error: expect(received).toContainEqual(expected) // deep equality`<br>`Expected value: ObjectContaining {"email": "[REMOVED]", "totalCents": 1150}`<br>`Received array: [{"email": "[REMOVED]", "orderNumber": 1001, "totalCents": 2500}, {"email": "[REMOVED]", "orderNumber": 1002, "totalCents": `<br>`GET /api/orders returned 200: [{"orderNumber":1001,"email":"[REMOVED]","totalCents":2500},{"orderNumber":1002,"email":"[REMOVED]","totalCent` |

## 16. reads_page_too_early: `test_bug`

What was broken: Test reads text once after a click instead of waiting.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-003 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: "1"`<br>`Received: "0"` |
| case-058 | ui/cart.spec.ts > Cart page > removing the only item empties the cart | failed, then passed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: "$0.00"`<br>`Received: "$12.50"` |

## 17. wrong_api_path: `test_bug`

What was broken: Test calls an API path that never existed.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-002 | api/products.spec.ts > Products API > returns all products | failed, then failed | `Error: expect(response).toBeOK() failed`<br>`GET /api/v2/products returned 404: {"error":"Not found"}` |
| case-016 | api/products.spec.ts > Products API > returns one product | failed, then failed | `Error: expect(response).toBeOK() failed`<br>`GET /api/v2/products/trail-mug returned 404: {"error":"Not found"}` |
| case-080 | api/products.spec.ts > Products API > filters by search text | failed, then failed | `TypeError: (intermediate value).map is not a function`<br>`GET /api/v2/products?q=mug returned 404: {"error":"Not found"}` |

## 18. assumes_first_order: `test_bug`

What was broken: Test assumes no other test has placed an order.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-001 | ui/checkout.spec.ts > Checkout page > completes an order | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected pattern: /Order 1001 confirmed/`<br>`Received string:  "Order 1003 confirmed. Total: $12.50"`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "Order 1003 confirmed. Total: $12.50"` |
| case-068 | ui/checkout.spec.ts > Checkout page > order reaches the admin list | failed, then failed | `Error: expect(locator).toContainText(expected) failed`<br>`Expected substring: "Order 1001 confirmed"`<br>`Received string:    "Order 1006 confirmed. Total: $12.50"`<br>`- Expect "toContainText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "Order 1006 confirmed. Total: $12.50"` |
| case-075 | ui/checkout.spec.ts > Checkout page > cart is empty after an order | failed, then failed | `Error: expect(locator).toContainText(expected) failed`<br>`Expected substring: "Order 1001 confirmed"`<br>`Received string:    "Order 1005 confirmed. Total: $12.50"`<br>`- Expect "toContainText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- locator resolved to <div id="message" role="status"></div>`<br>`- unexpected value ""` |

## 19. invalid_test_data: `test_bug`

What was broken: Test customer has a 4-digit ZIP code.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-011 | api/checkout.spec.ts > Checkout API > creates an order | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 201`<br>`Received: 400`<br>`POST /api/checkout returned 400: {"error":"Check the form","errors":{"zip":"Enter a 5-digit ZIP code"}}` |
| case-030 | ui/checkout.spec.ts > Checkout page > confirmation shows the total | failed, then failed | `Error: expect(locator).toContainText(expected) failed`<br>`Expected substring: "Total: $68.00"`<br>`Received string:    "Enter a 5-digit ZIP code"`<br>`- Expect "toContainText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- locator resolved to <div id="message" role="status"></div>`<br>`- unexpected value ""`<br>`POST http://127.0.0.1:4311/api/checkout returned 400` |
| case-059 | api/checkout.spec.ts > Checkout API > new order appears in the order list | failed, then failed | `Error: expect(received).toContainEqual(expected) // deep equality`<br>`Expected value: {"error": "Check the form", "errors": {"zip": "Enter a 5-digit ZIP code"}}`<br>`Received array: []`<br>`GET /api/orders returned 200: []` |
| case-060 | ui/checkout.spec.ts > Checkout page > completes an order | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected pattern: /Order \d+ confirmed/`<br>`Received string:  "Enter a 5-digit ZIP code"`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value "Enter a 5-digit ZIP code"`<br>`POST http://127.0.0.1:4311/api/checkout returned 400` |

## 20. forgets_admin_token: `test_bug`

What was broken: Test calls a protected endpoint without its token.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-008 | ui/checkout.spec.ts > Checkout page > order reaches the admin list | failed, then failed | `Error: expect(response).toBeOK() failed`<br>`GET /api/orders returned 401: {"error":"A valid admin token is required"}` |
| case-077 | api/checkout.spec.ts > Checkout API > new order appears in the order list | failed, then failed | `Error: expect(response).toBeOK() failed`<br>`GET /api/orders returned 401: {"error":"A valid admin token is required"}` |

## 21. store_not_running: `environment`

What was broken: Nothing is listening at the store address.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-040 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `Error: page.goto: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:4313/product/trail-mug`<br>`- navigating to "http://127.0.0.1:4313/product/trail-mug", waiting until "load"`<br>`GET http://127.0.0.1:4313/product/trail-mug failed: net::ERR_CONNECTION_REFUSED` |
| case-046 | a11y/pages.spec.ts > Accessibility > product page | failed, then failed | `Error: page.goto: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:4313/product/trail-mug`<br>`- navigating to "http://127.0.0.1:4313/product/trail-mug", waiting until "load"`<br>`GET http://127.0.0.1:4313/product/trail-mug failed: net::ERR_CONNECTION_REFUSED` |
| case-087 | api/cart.spec.ts > Cart API > adds an item | failed, then failed | `Error: apiRequestContext.fetch: connect ECONNREFUSED 127.0.0.1:4313`<br>`- → POST http://127.0.0.1:4313/api/cart/items`<br>`- user-agent: Playwright/1.63.0 (x64; ubuntu 24.04) node/22.24`<br>`- accept: */*`<br>`- accept-encoding: gzip,deflate,br`<br>`- content-type: application/json`<br>`- content-length: 38` |
| case-088 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: page.goto: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:4313/`<br>`- navigating to "http://127.0.0.1:4313/", waiting until "load"`<br>`GET http://127.0.0.1:4313/ failed: net::ERR_CONNECTION_REFUSED` |

## 22. unknown_hostname: `environment`

What was broken: Tests point at a hostname that does not exist.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-025 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: page.goto: net::ERR_NAME_NOT_RESOLVED at http://demo-store.test:4315/`<br>`- navigating to "http://demo-store.test:4315/", waiting until "load"`<br>`GET http://demo-store.test:4315/ failed: net::ERR_NAME_NOT_RESOLVED` |
| case-042 | api/cart.spec.ts > Cart API > adds an item | failed, then failed | `Error: apiRequestContext.fetch: getaddrinfo ENOTFOUND demo-store.test`<br>`- → POST http://demo-store.test:4315/api/cart/items`<br>`- user-agent: Playwright/1.63.0 (x64; ubuntu 24.04) node/22.24`<br>`- accept: */*`<br>`- accept-encoding: gzip,deflate,br`<br>`- content-type: application/json`<br>`- content-length: 38` |
| case-078 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `Error: page.goto: net::ERR_NAME_NOT_RESOLVED at http://demo-store.test:4315/product/trail-mug`<br>`- navigating to "http://demo-store.test:4315/product/trail-mug", waiting until "load"`<br>`GET http://demo-store.test:4315/product/trail-mug failed: net::ERR_NAME_NOT_RESOLVED` |
| case-081 | a11y/pages.spec.ts > Accessibility > product page | failed, then failed | `Error: page.goto: net::ERR_NAME_NOT_RESOLVED at http://demo-store.test:4315/product/trail-mug`<br>`- navigating to "http://demo-store.test:4315/product/trail-mug", waiting until "load"`<br>`GET http://demo-store.test:4315/product/trail-mug failed: net::ERR_NAME_NOT_RESOLVED` |

## 23. browser_not_installed: `environment`

What was broken: Playwright's browser is missing.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-017 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: browserType.launch: Executable doesn't exist at /home/user/ai-test-triage/evals/.work/browsers/chromium_headless_shell-1243/chrome-he` |
| case-028 | a11y/pages.spec.ts > Accessibility > product page | failed, then failed | `Error: browserType.launch: Executable doesn't exist at /home/user/ai-test-triage/evals/.work/browsers/chromium_headless_shell-1243/chrome-he` |
| case-076 | ui/cart.spec.ts > Cart page > two of the same product doubles the total | failed, then failed | `Error: browserType.launch: Executable doesn't exist at /home/user/ai-test-triage/evals/.work/browsers/chromium_headless_shell-1243/chrome-he` |
| case-079 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `Error: browserType.launch: Executable doesn't exist at /home/user/ai-test-triage/evals/.work/browsers/chromium_headless_shell-1243/chrome-he` |

## 24. gateway_cannot_reach_store: `environment`

What was broken: The gateway is up but the store behind it is down.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-004 | api/cart.spec.ts > Cart API > adds an item | failed, then failed | `Error: expect(received).toBe(expected) // Object.is equality`<br>`Expected: 201`<br>`Received: 502`<br>`POST /api/cart/items returned 502: Bad Gateway` |
| case-022 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `TimeoutError: locator.click: Timeout 4000ms exceeded.`<br>`- waiting for getByRole('button', { name: 'Add to cart' })`<br>`GET http://127.0.0.1:4311/product/trail-mug returned 502` |
| case-082 | a11y/pages.spec.ts > Accessibility > product page | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Trail Mug"`<br>`Error: element(s) not found`<br>`- Expect "toHaveText" getByRole('heading', { level: 1 }) with timeout 3000ms`<br>`- waiting for getByRole('heading', { level: 1 })`<br>`GET http://127.0.0.1:4311/product/trail-mug returned 502` |
| case-083 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `Error: expect(locator).toBeVisible() failed`<br>`Expected: visible`<br>`Error: element(s) not found`<br>`- Expect "toBeVisible" getByRole('link', { name: 'Trail Mug' }) with timeout 3000ms`<br>`- waiting for getByRole('link', { name: 'Trail Mug' })`<br>`GET http://127.0.0.1:4311/ returned 502` |

## 25. slow_network: `environment`

What was broken: Every response is delayed by six seconds.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-005 | a11y/pages.spec.ts > Accessibility > products page | failed, then failed | `TimeoutError: page.goto: Timeout 5000ms exceeded.`<br>`- navigating to "http://127.0.0.1:4313/", waiting until "load"` |
| case-020 | a11y/pages.spec.ts > Accessibility > product page | failed, then failed | `TimeoutError: page.goto: Timeout 5000ms exceeded.`<br>`- navigating to "http://127.0.0.1:4313/product/trail-mug", waiting until "load"` |
| case-027 | api/cart.spec.ts > Cart API > adds an item | failed, then failed | `TimeoutError: apiRequestContext.fetch: Timeout 4000ms exceeded.`<br>`- → POST http://127.0.0.1:4313/api/cart/items`<br>`- user-agent: Playwright/1.63.0 (x64; ubuntu 24.04) node/22.24`<br>`- accept: */*`<br>`- accept-encoding: gzip,deflate,br`<br>`- content-type: application/json`<br>`- content-length: 38` |
| case-086 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `TimeoutError: page.goto: Timeout 5000ms exceeded.`<br>`- navigating to "http://127.0.0.1:4313/product/trail-mug", waiting until "load"` |

## 26. dropped_connections: `environment`

What was broken: The gateway drops every eighth connection.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-031 | a11y/pages.spec.ts > Accessibility > products page | failed, then passed | `Error: expect(locator).toBeVisible() failed`<br>`Expected: visible`<br>`Error: element(s) not found`<br>`- Expect "toBeVisible" getByRole('link', { name: 'Trail Mug' }) with timeout 3000ms`<br>`- waiting for getByRole('link', { name: 'Trail Mug' })`<br>`GET http://127.0.0.1:4315/index.js failed: net::ERR_EMPTY_RESPONSE` |
| case-034 | ui/cart.spec.ts > Cart page > adding a product updates the cart count | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Added to cart"`<br>`Received: ""`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`GET http://127.0.0.1:4315/common.js failed: net::ERR_EMPTY_RESPONSE` |
| case-054 | a11y/pages.spec.ts > Accessibility > cart page with an item | failed, then failed | `Error: expect(locator).toHaveText(expected) failed`<br>`Expected: "Added to cart"`<br>`Received: ""`<br>`- Expect "toHaveText" getByRole('status') with timeout 3000ms`<br>`- waiting for getByRole('status')`<br>`- unexpected value ""`<br>`GET http://127.0.0.1:4315/product.js failed: net::ERR_EMPTY_RESPONSE` |
| case-066 | api/cart.spec.ts > Cart API > total uses the quantity | failed, then passed | `Error: apiRequestContext.fetch: socket hang up`<br>`- → GET http://127.0.0.1:4315/api/cart`<br>`- user-agent: Playwright/1.63.0 (x64; ubuntu 24.04) node/22.24`<br>`- accept: */*`<br>`- accept-encoding: gzip,deflate,br`<br>`- cookie: [REMOVED]`<br>`POST /api/cart/items returned 201: {"items":[{"productId":"trail-mug","name":"Trail Mug","quantity":3,"lineTotalCents":3750}],"itemCount":3,` |

## 27. admin_token_not_configured: `environment`

What was broken: The admin token was not given to the tests.

| Case | Test | Attempts | What the failure shows |
|---|---|---|---|
| case-026 | ui/checkout.spec.ts > Checkout page > order reaches the admin list | failed, then failed | `Error: expect(response).toBeOK() failed`<br>`GET /api/orders returned 401: {"error":"A valid admin token is required"}` |
| case-065 | api/checkout.spec.ts > Checkout API > new order appears in the order list | failed, then failed | `Error: expect(response).toBeOK() failed`<br>`GET /api/orders returned 401: {"error":"A valid admin token is required"}` |

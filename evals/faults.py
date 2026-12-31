"""The fault catalog: every deliberate break, its true cause and how it is made.

cause   the correct triage answer (proposed; a person reviews every captured case)
family  faults that look alike share a family. No family is in both sets.

Round 1 used 27 faults and is finished. All of them are now development faults. The round 2
faults are new kinds of failure, held back for the final test.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Edit:
    """Replace text in a temporary copy of the tests."""

    file: str
    find: str
    replace_with: str


@dataclass(frozen=True)
class Fault:
    name: str
    cause: str
    family: str
    description: str
    edits: list[Edit] = field(default_factory=list)


# Switched on inside the store. Names match demo-store/src/faults.ts.
PRODUCT_FAULTS = [
    Fault("cart_total_ignores_quantity", "product_bug", "wrong_amount", "Cart total counts each product once"),
    Fault("product_page_shows_wrong_price", "product_bug", "wrong_amount", "Product details are $1.00 too high"),
    Fault("product_list_is_empty", "product_bug", "wrong_list", "Product list returns nothing"),
    Fault("search_ignores_query", "product_bug", "wrong_list", "Search returns every product"),
    Fault("remove_item_does_nothing", "product_bug", "ignored_action", "Removing an item leaves it in the cart"),
    Fault("out_of_stock_can_be_added", "product_bug", "missing_validation", "API accepts an out-of-stock product"),
    Fault("checkout_accepts_missing_email", "product_bug", "missing_validation", "Checkout does not check the email"),
    Fault("checkout_returns_server_error", "product_bug", "server_error", "Checkout always returns 500"),
    Fault("cart_add_fails_sometimes", "product_bug", "server_error", "Every fourth add-to-cart request returns 500"),
    Fault("checkout_script_crashes", "product_bug", "script_crash", "Checkout page script throws an error"),
    Fault("form_labels_missing", "product_bug", "accessibility", "Form fields have no labels"),
    Fault("button_contrast_too_low", "product_bug", "accessibility", "Button text is hard to read"),
    # Round 2
    Fault("product_links_open_wrong_item", "product_bug", "wrong_link", "Every product link opens the first product"),
    Fault("order_list_needs_no_token", "product_bug", "missing_protection", "Anyone can read the list of orders"),
    Fault("shopper_session_is_forgotten", "product_bug", "lost_session", "The store forgets the shopper after each request"),
    Fault("message_box_covers_page", "product_bug", "blocked_click", "An invisible box covers the page and blocks clicks"),
    Fault("cart_count_never_updates", "product_bug", "stale_display", "The cart count in the header always shows 0"),
]

# Made by editing a temporary copy of the tests. The store is healthy.
TEST_FAULTS = [
    Fault("outdated_button_text", "test_bug", "bad_locator", "Test looks for a button name the store does not use", [
        Edit("support/store-page.ts", "name: 'Add to cart'", "name: 'Add to basket'"),
    ]),
    Fault("locator_matches_two_elements", "test_bug", "bad_locator", "Locator for the total also matches cart lines", [
        Edit("support/store-page.ts", "this.page.getByTestId('cart-total')", r"this.page.getByText(/\$\d+/)"),
    ]),
    Fault("outdated_expected_price", "test_bug", "old_expectation", "Test data has an old price", [
        Edit("support/data.ts", "price: '$12.50', priceCents: 1250", "price: '$11.50', priceCents: 1150"),
    ]),
    Fault("reads_page_too_early", "test_bug", "timing", "Test reads text once after a click instead of waiting", [
        Edit("support/store-page.ts", "    await expect(this.message).toHaveText('Added to cart');\n", ""),
        Edit("ui/cart.spec.ts", "await expect(store.cartCount).toHaveText('1')",
             "expect(await store.cartCount.textContent()).toBe('1')"),
        Edit("ui/cart.spec.ts", "    await expect(store.message).toHaveText('Your cart is empty.');\n", ""),
        Edit("ui/cart.spec.ts", "await expect(store.cartTotal).toHaveText('$0.00')",
             "expect(await store.cartTotal.textContent()).toBe('$0.00')"),
        Edit("ui/products.spec.ts", "await expect(new StorePage(page).message).toHaveText('No products found.')",
             "expect(await new StorePage(page).message.textContent()).toBe('No products found.')"),
    ]),
    Fault("wrong_api_path", "test_bug", "wrong_request", "Test calls an API path that never existed", [
        Edit("api/products.spec.ts", "/api/products", "/api/v2/products"),
    ]),
    Fault("assumes_first_order", "test_bug", "shared_state", "Test assumes no other test has placed an order", [
        Edit("ui/checkout.spec.ts", r"/Order \d+ confirmed/", "/Order 1001 confirmed/"),
        Edit("ui/checkout.spec.ts", "toContainText('confirmed')", "toContainText('Order 1001 confirmed')"),
        Edit("api/checkout.spec.ts", "email: customer.email, totalCents", "orderNumber: 1001, totalCents"),
    ]),
    Fault("invalid_test_data", "test_bug", "bad_data", "Test customer has a 4-digit ZIP code", [
        Edit("support/data.ts", "zip: '12345'", "zip: '1234'"),
    ]),
    Fault("forgets_admin_token", "test_bug", "missing_auth", "Test calls a protected endpoint without its token", [
        Edit("ui/checkout.spec.ts", "api.get('/api/orders', adminHeaders)", "api.get('/api/orders')"),
        Edit("api/checkout.spec.ts", "api.get('/api/orders', adminHeaders)", "api.get('/api/orders')"),
    ]),
    # Round 2
    Fault("skips_a_setup_step", "test_bug", "missing_setup", "Tests forget to put anything in the cart first", [
        Edit("ui/cart.spec.ts", """empties the cart', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
""", """empties the cart', async ({ page }) => {
    const store = new StorePage(page);
"""),
        Edit("ui/checkout.spec.ts", """completes an order', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);
""", """completes an order', async ({ page }) => {
    const store = new StorePage(page);
"""),
        Edit("api/checkout.spec.ts", "    await api.post('/api/cart/items', { productId: mug.id, quantity: 2 });\n", ""),
    ]),
    Fault("checks_too_strictly", "test_bug", "strict_match", "Tests demand an exact match and fail on extra fields", [
        Edit("api/cart.spec.ts", "toMatchObject({ itemCount: 1", "toEqual({ itemCount: 1"),
        Edit("api/products.spec.ts", "toMatchObject({ name: mug.name", "toEqual({ name: mug.name"),
        Edit("api/checkout.spec.ts", "toMatchObject({ email: customer.email", "toEqual({ email: customer.email"),
    ]),
    Fault("expects_another_money_format", "test_bug", "wrong_format", "Tests expect USD after the amount", [
        Edit("ui/cart.spec.ts", "'$25.00'", "'25.00 USD'"),
        Edit("ui/cart.spec.ts", "'$46.50'", "'46.50 USD'"),
        Edit("ui/checkout.spec.ts", "'Total: $68.00'", "'Total: 68.00 USD'"),
    ]),
    Fault("uses_an_unsuitable_product", "test_bug", "wrong_item", "Tests try to buy the out-of-stock product", [
        Edit("ui/cart.spec.ts", "import { lantern, mug }", "import { lantern, mug, outOfStock }"),
        Edit("ui/cart.spec.ts", """updates the cart count', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);""", """updates the cart count', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(outOfStock.id);"""),
        Edit("ui/cart.spec.ts", """doubles the total', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(mug.id);""", """doubles the total', async ({ page }) => {
    const store = new StorePage(page);
    await store.addToCart(outOfStock.id);"""),
        Edit("api/cart.spec.ts", "{ productId: mug.id, quantity: 3 }", "{ productId: outOfStock.id, quantity: 3 }"),
    ]),
]

# Made by breaking the setup around a healthy store and healthy tests. See run_fault.py.
ENVIRONMENT_FAULTS = [
    Fault("store_not_running", "environment", "unreachable", "Nothing is listening at the store address"),
    Fault("unknown_hostname", "environment", "unreachable", "Tests point at a hostname that does not exist"),
    Fault("browser_not_installed", "environment", "browser", "Playwright's browser is missing"),
    Fault("gateway_cannot_reach_store", "environment", "gateway", "The gateway is up but the store behind it is down"),
    Fault("slow_network", "environment", "slow", "Every response is delayed by six seconds"),
    Fault("dropped_connections", "environment", "dropped", "The gateway drops every eighth connection"),
    Fault("admin_token_not_configured", "environment", "missing_auth", "The admin token was not given to the tests"),
    # Round 2
    Fault("site_under_maintenance", "environment", "maintenance", "The gateway shows a maintenance page"),
    Fault("too_many_requests", "environment", "rate_limit", "The gateway limits how many requests the tests can make"),
    Fault("firewall_blocks_scripts", "environment", "blocked_files", "A firewall blocks the store's script files"),
    Fault("wrong_protocol", "environment", "https_mismatch", "Tests use https but the site only offers http"),
]

FAULTS = {fault.name: fault for fault in PRODUCT_FAULTS + TEST_FAULTS + ENVIRONMENT_FAULTS}

"""The fault catalog: every deliberate break, its true cause and how it is made.

cause   the correct triage answer (proposed; a person reviews every captured case)
family  faults that look alike share a family, so the split keeps them together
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
]

FAULTS = {fault.name: fault for fault in PRODUCT_FAULTS + TEST_FAULTS + ENVIRONMENT_FAULTS}

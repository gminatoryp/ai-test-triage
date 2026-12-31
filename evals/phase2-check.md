# Phase 2 check: rules on 20 real failures

Written by `python evals/check_rules.py`. Development faults only. The true causes are proposed, not yet reviewed.

| Fault | Test | True cause | Rules say | Decided by |
|---|---|---|---|---|
| assumes_first_order | ui/checkout.spec.ts > Checkout page > completes an order | test_bug | unsure | fallback:no_rule_matched |
| browser_not_installed | a11y/pages.spec.ts > Accessibility > products page | environment | environment | rule:browser_missing |
| cart_add_fails_sometimes | api/checkout.spec.ts > Checkout API > rejects a missing email | product_bug | product_bug | rule:server_error |
| checkout_accepts_missing_email | api/checkout.spec.ts > Checkout API > rejects a missing email | product_bug | unsure | fallback:no_rule_matched |
| checkout_returns_server_error | api/checkout.spec.ts > Checkout API > creates an order | product_bug | product_bug | rule:server_error |
| checkout_script_crashes | ui/checkout.spec.ts > Checkout page > completes an order | product_bug | product_bug | rule:page_script_error |
| dropped_connections | a11y/pages.spec.ts > Accessibility > products page | environment | environment | rule:connection_dropped |
| locator_matches_two_elements | ui/cart.spec.ts > Cart page > two of the same product doubles the total | test_bug | test_bug | rule:ambiguous_locator |
| out_of_stock_can_be_added | api/cart.spec.ts > Cart API > rejects an out-of-stock product | product_bug | unsure | fallback:no_rule_matched |
| outdated_button_text | a11y/pages.spec.ts > Accessibility > cart page with an item | test_bug | unsure | fallback:no_rule_matched |
| outdated_expected_price | api/cart.spec.ts > Cart API > adds an item | test_bug | unsure | fallback:no_rule_matched |
| product_list_is_empty | a11y/pages.spec.ts > Accessibility > products page | product_bug | unsure | fallback:no_rule_matched |
| reads_page_too_early | ui/cart.spec.ts > Cart page > adding a product updates the cart count | test_bug | unsure | fallback:no_rule_matched |
| remove_item_does_nothing | api/cart.spec.ts > Cart API > removes an item | product_bug | unsure | fallback:no_rule_matched |
| search_ignores_query | api/products.spec.ts > Products API > filters by search text | product_bug | unsure | fallback:no_rule_matched |
| slow_network | a11y/pages.spec.ts > Accessibility > products page | environment | unsure | fallback:no_rule_matched |
| store_not_running | a11y/pages.spec.ts > Accessibility > products page | environment | environment | rule:site_unreachable |
| unknown_hostname | a11y/pages.spec.ts > Accessibility > products page | environment | environment | rule:site_unreachable |
| assumes_first_order | ui/checkout.spec.ts > Checkout page > cart is empty after an order | test_bug | unsure | fallback:no_rule_matched |
| browser_not_installed | a11y/pages.spec.ts > Accessibility > product page | environment | environment | rule:browser_missing |

9 right, 11 unsure, 0 wrong

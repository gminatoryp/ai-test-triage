# Fault check

Written by `python evals/capture.py`. Counts come from real runs.
The healthy run had no failures. Capture stops if it has any.

| Fault | True cause | Failed tests | Flaky tests |
|---|---|---|---|
| cart_total_ignores_quantity | product_bug | 4 | 0 |
| product_page_shows_wrong_price | product_bug | 2 | 0 |
| product_list_is_empty | product_bug | 6 | 0 |
| search_ignores_query | product_bug | 3 | 0 |
| remove_item_does_nothing | product_bug | 3 | 0 |
| out_of_stock_can_be_added | product_bug | 1 | 0 |
| checkout_accepts_missing_email | product_bug | 2 | 0 |
| checkout_returns_server_error | product_bug | 9 | 0 |
| cart_add_fails_sometimes | product_bug | 1 | 5 |
| checkout_script_crashes | product_bug | 5 | 0 |
| form_labels_missing | product_bug | 9 | 0 |
| button_contrast_too_low | product_bug | 4 | 0 |
| outdated_button_text | test_bug | 11 | 0 |
| locator_matches_two_elements | test_bug | 3 | 0 |
| outdated_expected_price | test_bug | 6 | 0 |
| reads_page_too_early | test_bug | 1 | 1 |
| wrong_api_path | test_bug | 3 | 0 |
| assumes_first_order | test_bug | 3 | 0 |
| invalid_test_data | test_bug | 7 | 0 |
| forgets_admin_token | test_bug | 2 | 0 |
| store_not_running | environment | 34 | 0 |
| unknown_hostname | environment | 34 | 0 |
| browser_not_installed | environment | 20 | 0 |
| gateway_cannot_reach_store | environment | 34 | 0 |
| slow_network | environment | 34 | 0 |
| dropped_connections | environment | 5 | 9 |
| admin_token_not_configured | environment | 2 | 0 |

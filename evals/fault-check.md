# Fault check

Written by `python evals/run_fault.py --check-all`. Counts come from real runs.

| Fault | True cause | Failed tests | Flaky tests | As expected |
|---|---|---|---|---|
| none | healthy | 0 | 0 | yes |
| cart_total_ignores_quantity | product_bug | 4 | 0 | yes |
| product_page_shows_wrong_price | product_bug | 2 | 0 | yes |
| product_list_is_empty | product_bug | 6 | 0 | yes |
| search_ignores_query | product_bug | 3 | 0 | yes |
| remove_item_does_nothing | product_bug | 3 | 0 | yes |
| out_of_stock_can_be_added | product_bug | 1 | 0 | yes |
| checkout_accepts_missing_email | product_bug | 2 | 0 | yes |
| checkout_returns_server_error | product_bug | 9 | 0 | yes |
| cart_add_fails_sometimes | product_bug | 1 | 3 | yes |
| checkout_script_crashes | product_bug | 5 | 0 | yes |
| form_labels_missing | product_bug | 9 | 0 | yes |
| button_contrast_too_low | product_bug | 4 | 0 | yes |
| outdated_button_text | test_bug | 11 | 0 | yes |
| locator_matches_two_elements | test_bug | 3 | 0 | yes |
| outdated_expected_price | test_bug | 6 | 0 | yes |
| reads_page_too_early | test_bug | 2 | 1 | yes |
| wrong_api_path | test_bug | 3 | 0 | yes |
| assumes_first_order | test_bug | 3 | 0 | yes |
| invalid_test_data | test_bug | 7 | 0 | yes |
| forgets_admin_token | test_bug | 2 | 0 | yes |
| store_not_running | environment | 34 | 0 | yes |
| unknown_hostname | environment | 34 | 0 | yes |
| browser_not_installed | environment | 20 | 0 | yes |
| gateway_cannot_reach_store | environment | 34 | 0 | yes |
| slow_network | environment | 34 | 0 | yes |
| dropped_connections | environment | 4 | 15 | yes |
| admin_token_not_configured | environment | 2 | 0 | yes |

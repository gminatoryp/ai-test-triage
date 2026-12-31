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
| cart_add_fails_sometimes | product_bug | 2 | 3 |
| checkout_script_crashes | product_bug | 5 | 0 |
| form_labels_missing | product_bug | 9 | 0 |
| button_contrast_too_low | product_bug | 4 | 0 |
| product_links_open_wrong_item | product_bug | 1 | 0 |
| order_list_needs_no_token | product_bug | 1 | 0 |
| shopper_session_is_forgotten | product_bug | 15 | 0 |
| message_box_covers_page | product_bug | 14 | 0 |
| cart_count_never_updates | product_bug | 1 | 0 |
| outdated_button_text | test_bug | 11 | 0 |
| locator_matches_two_elements | test_bug | 3 | 0 |
| outdated_expected_price | test_bug | 6 | 0 |
| reads_page_too_early | test_bug | 2 | 1 |
| wrong_api_path | test_bug | 3 | 0 |
| assumes_first_order | test_bug | 3 | 0 |
| invalid_test_data | test_bug | 7 | 0 |
| forgets_admin_token | test_bug | 2 | 0 |
| skips_a_setup_step | test_bug | 3 | 0 |
| checks_too_strictly | test_bug | 3 | 0 |
| expects_another_money_format | test_bug | 3 | 0 |
| uses_an_unsuitable_product | test_bug | 3 | 0 |
| store_not_running | environment | 34 | 0 |
| unknown_hostname | environment | 34 | 0 |
| browser_not_installed | environment | 20 | 0 |
| gateway_cannot_reach_store | environment | 34 | 0 |
| slow_network | environment | 34 | 0 |
| dropped_connections | environment | 5 | 6 |
| admin_token_not_configured | environment | 2 | 0 |
| site_under_maintenance | environment | 34 | 0 |
| too_many_requests | environment | 16 | 0 |
| firewall_blocks_scripts | environment | 19 | 0 |
| wrong_protocol | environment | 34 | 0 |

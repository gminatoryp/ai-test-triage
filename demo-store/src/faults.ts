// Deliberate bugs, switched on by name when the server starts:
//   STORE_FAULTS=cart_total_ignores_quantity npm run store
// Names are only read here. They are never sent to the browser or the API caller,
// because the triage tool must not be able to see the answer.

export const faultNames = [
  'cart_total_ignores_quantity',
  'product_page_shows_wrong_price',
  'product_list_is_empty',
  'search_ignores_query',
  'remove_item_does_nothing',
  'out_of_stock_can_be_added',
  'checkout_accepts_missing_email',
  'checkout_returns_server_error',
  'cart_add_fails_sometimes',
  'checkout_script_crashes',
  'form_labels_missing',
  'button_contrast_too_low',
  'product_links_open_wrong_item',
  'order_list_needs_no_token',
  'shopper_session_is_forgotten',
  'message_box_covers_page',
  'cart_count_never_updates',
] as const;

export type FaultName = (typeof faultNames)[number];

const requested = (process.env.STORE_FAULTS ?? '').split(',').filter(Boolean);

for (const name of requested) {
  if (!faultNames.includes(name as FaultName)) {
    throw new Error(`Unknown fault "${name}". Known faults: ${faultNames.join(', ')}`);
  }
}

export function isOn(name: FaultName): boolean {
  return requested.includes(name);
}

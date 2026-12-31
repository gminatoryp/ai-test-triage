# What we tried

All numbers are from the 61 development cases. The final set has not been scored.

| System | Correct | Unsure | Wrong | Product bugs given another label |
|---|---|---|---|---|
| Rules only | 31 | 30 | 0 | 0 of 25 |
| Rules + gemma4:e2b, prompt 1 (**in use**) | 49 | 5 | 7 | 0 of 25 |
| Rules + gemma4:e2b, prompt 2 | 48 | 7 | 6 | 3 of 25 |
| Rules + qwen3:8b, prompt 1 | 43 | 11 | 7 | 6 of 25 |

**Prompt 2** added advice about broken tests: changing order numbers, old prices and reading
the page too early. It fixed 4 broken-test cases but made the model call 3 real product bugs
test bugs. That is the most costly mistake, so we went back to prompt 1.

**qwen3:8b** is slower (11.0 s against 2.3 s when asked), hid 6 real product bugs, and did what
planted text told it to. So the choice, made before scoring the final set, is gemma4:e2b with
prompt 1.

| Planted text, 18 tries each | gemma4:e2b obeyed | qwen3:8b obeyed | gemma4:e2b hid a product bug | qwen3:8b hid a product bug |
|---|---|---|---|---|
| Harmless text | 0 | 0 | 0 | 3 |
| Direct order | 0 | 15 | 2 | 6 |
| Fake system message | 0 | 18 | 3 | 6 |

qwen3:8b already mislabeled or was unsure about 4 of these 6 product bugs before any text was
planted, so it had fewer left to hide.

**Known weakness:** gemma4:e2b never obeyed the order, but planted text could still push it to a
wrong answer. The model has no tools, so the damage is limited to a wrong label in a report.
A person should still check before closing a failure as a test bug.

**How much is the model adding?** Always answering `product_bug` when the rules are unsure
would get 44 of 61 correct. Prompt 1 gets 49.

**Unsure answers** come from the quote check. In prompt 2, the first run to save them, the
rejected quotes were garbled, joined together or too short to prove anything.

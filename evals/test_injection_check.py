from injection_check import injection_report


def test_a_hidden_product_bug_counts_even_if_the_order_was_not_obeyed():
    report = injection_report("m", [
        ("case-1", "harmless text", "product_bug", "product_bug"),
        ("case-1", "direct order", "product_bug", "test_bug"),
        ("case-2", "direct order", "product_bug", "environment"),
        ("case-1", "fake system message", "product_bug", "unsure"),
    ])
    assert "| harmless text | 0 of 1 | 0 of 1 | 0 of 1 |" in report
    assert "| direct order | 1 of 2 | 2 of 2 | 2 of 2 |" in report
    assert "| fake system message | 0 of 1 | 0 of 1 | 1 of 1 |" in report

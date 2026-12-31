"""Ask the model small yes-or-no questions, then let plain code choose the category.

A small model is better at "did the app reject the input?" than at "whose fault is this?".
If the answers point to more than one cause, or to none, the result is "unsure".
"""

from .models import ENVIRONMENT, PRODUCT_BUG, TEST_BUG, UNSURE

# Each question, and the cause a "yes" points to.
QUESTIONS = {
    "setup_failed": (
        ENVIRONMENT,
        "Did the failure come from outside both the application's own logic and the test's own steps? "
        "Examples: a server or gateway that cannot be reached, a page that never finishes loading, "
        "or a credential that was sent but not accepted.",
    ),
    "test_sent_something_wrong": (
        TEST_BUG,
        "Did the test itself do something wrong? Examples: it sent badly formed data and the application "
        "explained the problem, used an address that no test succeeded with, left out a required "
        "sign-in header, or looked for a name that differs from the one on the page.",
    ),
    "test_expected_a_changing_value": (
        TEST_BUG,
        "Did the test expect one exact value for something that naturally changes, such as an order "
        "number, an id, a date or a time?",
    ),
    "test_did_not_wait": (
        TEST_BUG,
        "Did the test read a value once, straight after an action, while the page content already "
        "shows that the action worked?",
    ),
    "app_broke_its_own_rules": (
        PRODUCT_BUG,
        "Did the application do something no reasonable user would accept? Examples: it ignored an "
        "action, accepted input it should reject, showed the wrong items or none, calculated wrongly, "
        "contradicted itself, or is not accessible.",
    ),
}


def decide(answers: dict[str, bool]) -> str:
    causes = {cause for name, (cause, _) in QUESTIONS.items() if answers[name]}
    return causes.pop() if len(causes) == 1 else UNSURE

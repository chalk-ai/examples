from src.resolvers import get_vendor_risk_score


def test_gift_cards_score_higher_than_groceries():
    email = "ada.lovelace1@example.com"
    assert get_vendor_risk_score(email, "gift_cards") > get_vendor_risk_score(email, "grocery")


def test_score_is_between_0_and_1():
    score = get_vendor_risk_score("grace.hopper2@example.com", "crypto")
    assert 0 <= score <= 1

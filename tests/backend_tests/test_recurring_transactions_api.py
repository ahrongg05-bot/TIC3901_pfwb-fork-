# tests/backend_tests/test_recurring_transactions_api.py
# How POST and PATCH /recurring-transactions/ set anchor_day.
#
# Uses the `client` fixture from tests/backend_tests/conftest.py, which runs the
# real router against an in-memory SQLite database.
import pytest

URL = "/recurring-transactions/"


@pytest.fixture
def create(client, user):
    """POST a recurring transaction and return the JSON body.
    Pass only the fields a test cares about; the rest get sensible defaults."""

    def _create(**fields):
        body = {
            "user_id": user.id,
            "amount": "10.00",
            "transaction_type": "expense",
            "frequency": "monthly",
            **fields,
        }
        res = client.post(URL, json=body)
        assert res.status_code == 201, res.text
        return res.json()

    return _create


@pytest.fixture
def patch(client):
    """PATCH a recurring transaction and return the JSON body."""

    def _patch(recurring_id, **fields):
        res = client.patch(f"{URL}{recurring_id}", json=fields)
        assert res.status_code == 200, res.text
        return res.json()

    return _patch


# ---------- POST ----------


def test_post_monthly_without_anchor_uses_day_of_next_date(create):
    assert create(next_date="2027-01-31")["anchor_day"] == 31


def test_post_yearly_without_anchor_uses_day_of_next_date(create):
    assert create(frequency="yearly", next_date="2028-02-29")["anchor_day"] == 29


def test_post_monthly_keeps_anchor_sent(create):
    assert create(next_date="2027-02-28", anchor_day=31)["anchor_day"] == 31


def test_post_monthly_with_null_anchor_uses_day_of_next_date(create):
    assert create(next_date="2027-01-05", anchor_day=None)["anchor_day"] == 5


@pytest.mark.parametrize("frequency", ["daily", "weekly"])
def test_post_daily_or_weekly_drops_anchor(create, frequency):
    assert create(frequency=frequency, next_date="2027-01-05", anchor_day=10)["anchor_day"] is None


@pytest.mark.parametrize("bad_anchor", [0, 32, 99])
def test_post_rejects_anchor_out_of_range(client, user, bad_anchor):
    res = client.post(
        URL,
        json={
            "user_id": user.id,
            "amount": "10.00",
            "transaction_type": "expense",
            "frequency": "monthly",
            "next_date": "2027-01-05",
            "anchor_day": bad_anchor,
        },
    )
    assert res.status_code == 422


# ---------- PATCH ----------


def test_patch_weekly_to_monthly_sets_anchor(create, patch):
    r = create(frequency="weekly", next_date="2027-01-05")
    assert patch(r["id"], frequency="monthly")["anchor_day"] == 5


def test_patch_monthly_to_weekly_clears_anchor(create, patch):
    r = create(next_date="2027-01-31")
    assert patch(r["id"], frequency="weekly")["anchor_day"] is None


def test_patch_next_date_only_moves_anchor(create, patch):
    r = create(next_date="2027-01-05")
    assert patch(r["id"], next_date="2027-03-20")["anchor_day"] == 20


def test_patch_next_date_and_anchor_keeps_anchor_sent(create, patch):
    r = create(next_date="2027-01-31")
    assert patch(r["id"], next_date="2027-02-28", anchor_day=31)["anchor_day"] == 31


def test_patch_anchor_only_is_kept_when_it_matches(create, patch):
    # Bill on 28 Feb anchored on the 28th; moving the anchor to 31 still fits 28 Feb.
    r = create(next_date="2027-02-28")
    assert patch(r["id"], anchor_day=31)["anchor_day"] == 31


def test_patch_anchor_and_next_date_together_moves_bill(create, patch):
    r = create(next_date="2027-01-05")
    res = patch(r["id"], next_date="2027-01-25", anchor_day=25)
    assert (res["next_date"], res["anchor_day"]) == ("2027-01-25", 25)


# ---------- anchor_day must match next_date ----------


@pytest.mark.parametrize(
    "next_date, anchor",
    [
        ("2027-01-05", 25),  # would pay 5 Jan, then 25 Feb
        ("2027-01-25", 5),  # would pay 25 Jan, then 5 Feb
        ("2027-01-31", 30),  # January has 31 days, so 30 must be the 30th
    ],
)
def test_post_rejects_anchor_not_matching_next_date(client, user, next_date, anchor):
    res = client.post(
        URL,
        json={
            "user_id": user.id,
            "amount": "10.00",
            "transaction_type": "expense",
            "frequency": "monthly",
            "next_date": next_date,
            "anchor_day": anchor,
        },
    )
    assert res.status_code == 422
    assert "anchor_day" in res.json()["detail"]


def test_post_allows_anchor_past_month_end(create):
    assert create(next_date="2028-02-29", frequency="yearly", anchor_day=31)["anchor_day"] == 31


def test_post_mismatch_ignored_for_weekly(create):
    # Weekly bills drop the anchor, so there's nothing to mismatch.
    assert create(frequency="weekly", next_date="2027-01-05", anchor_day=25)["anchor_day"] is None


def test_patch_rejects_anchor_only_not_matching_next_date(client, create):
    r = create(next_date="2027-01-05")
    res = client.patch(f"{URL}{r['id']}", json={"anchor_day": 25})
    assert res.status_code == 422
    # Nothing was saved.
    assert client.get(f"{URL}{r['id']}").json()["anchor_day"] == 5


def test_patch_rejects_next_date_not_matching_sent_anchor(client, create):
    r = create(next_date="2027-01-05")
    res = client.patch(f"{URL}{r['id']}", json={"next_date": "2027-01-20", "anchor_day": 5})
    assert res.status_code == 422


def test_patch_weekly_to_monthly_with_mismatched_anchor_is_rejected(client, create):
    r = create(frequency="weekly", next_date="2027-01-05")
    res = client.patch(f"{URL}{r['id']}", json={"frequency": "monthly", "anchor_day": 25})
    assert res.status_code == 422


def test_patch_unrelated_field_leaves_anchor_alone(create, patch):
    r = create(next_date="2027-02-28", anchor_day=31)
    assert patch(r["id"], amount="12.00")["anchor_day"] == 31


@pytest.mark.parametrize(
    "resent",
    [
        {"frequency": "monthly"},
        {"next_date": "2027-02-28"},
        {"frequency": "monthly", "next_date": "2027-02-28"},
    ],
)
def test_patch_resending_unchanged_values_keeps_clamped_anchor(create, patch, resent):
    # A bill due on the 31st, currently on 28 Feb. An edit form that sends the whole
    # object back (without anchor_day) must not reset the anchor to 28.
    r = create(next_date="2027-02-28", anchor_day=31)
    assert patch(r["id"], description="Rent", **resent)["anchor_day"] == 31


def test_patch_rejects_anchor_out_of_range(client, create):
    r = create(next_date="2027-01-05")
    res = client.patch(f"{URL}{r['id']}", json={"anchor_day": 99})
    assert res.status_code == 422


def test_patch_saves_anchor_to_database(client, create):
    # The response could be right while the row isn't; read it back to be sure.
    r = create(frequency="weekly", next_date="2027-01-05")
    client.patch(f"{URL}{r['id']}", json={"frequency": "monthly"})
    assert client.get(f"{URL}{r['id']}").json()["anchor_day"] == 5

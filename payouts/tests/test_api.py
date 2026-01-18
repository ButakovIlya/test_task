import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db(transaction=True)


def test_create_payout_success(mocker):
    mocked = mocker.patch("payouts.infrastructure.celery.tasks.process_payout.delay")

    client = APIClient()
    payload = {
        "amount": "100.50",
        "currency": "EUR",
        "recipient_details": {"iban": "EE123", "name": "John Doe"},
        "description": "test",
    }

    resp = client.post("/api/payouts/", payload, format="json")
    assert resp.status_code == 201
    assert resp.data["status"] == "NEW"
    assert resp.data["currency"] == "EUR"
    assert resp.data["amount"] == "100.50"
    assert "id" in resp.data

    assert mocked.call_count == 1


def test_create_payout_triggers_celery_task(mocker):
    mocked = mocker.patch("payouts.infrastructure.celery.tasks.process_payout.delay")

    client = APIClient()
    resp = client.post(
        "/api/payouts/",
        {"amount": "10.00", "currency": "USD", "recipient_details": {"iban": "X", "name": "A"}},
        format="json",
    )
    assert resp.status_code == 201
    mocked.assert_called_once()

"""Client of the card gateway."""
import os

import requests


def charge(card_token, amount):
    answer = requests.post(
        "https://gateway.example/v1/charges",
        json={"source": card_token, "amount": str(amount)},
        headers={"Authorization": f"Bearer {os.environ['GATEWAY_TOKEN']}"},
        timeout=10,
    )
    answer.raise_for_status()
    return answer.json()["id"]

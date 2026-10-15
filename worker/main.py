"""Order worker: takes each order off the queue and asks the payment service to collect for it."""
import json
import os

import httpx
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from azure.servicebus import ServiceBusClient

identity = DefaultAzureCredential()
vault = SecretClient(os.environ["KEY_VAULT_URI"], identity)


def collect(order: dict) -> None:
    key = vault.get_secret("payments-api-key").value
    answer = httpx.post(
        os.environ["PAYMENTS_URL"] + "/charges",
        headers={"Authorization": f"Bearer {key}", "Idempotency-Key": f"order-{order['number']}"},
        json={"reference": str(order["number"]), "sku": order["sku"], "qty": order["qty"]},
    )
    answer.raise_for_status()


with ServiceBusClient(os.environ["SERVICEBUS_NAMESPACE_FQDN"], identity) as bus:
    with bus.get_queue_receiver(os.environ["SERVICEBUS_QUEUE"]) as queue:
        for message in queue:
            collect(json.loads(str(message)))
            queue.complete_message(message)

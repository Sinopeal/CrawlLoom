import json
import os
import uuid

from locust import HttpUser, between, task

ENDPOINT = os.getenv("LOCUST_ENDPOINT", "/")
METHOD = os.getenv("LOCUST_METHOD", "GET").upper()
HEADERS = json.loads(os.getenv("LOCUST_HEADERS") or "{}")
BODY = json.loads(os.getenv("LOCUST_BODY") or "null")


class ApiUser(HttpUser):
    wait_time = between(0, 0)

    @task
    def call_api(self):
        headers = {"X-Request-ID": str(uuid.uuid4()), **HEADERS}
        self.client.request(METHOD, ENDPOINT, headers=headers, json=BODY, timeout=10)

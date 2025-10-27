import os
import random
import logging
from locust import HttpUser, task, between, events

# === CONFIG ===
TARGET_URL = os.getenv("TARGET_URL", "http://localhost:8001")

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("locustfile")

# Example payloads
PROMPTS = [
    {"prompt": "NUMBER IS 9898989898"},
    {"prompt": "Hello, can you check my account?"},
    {"prompt": "Tell me something about scalability testing."},
    {"prompt": "This is a dummy load test prompt."}
]

# Counters
COUNTERS = {
    "total_requests": 0,
    "success": 0,
    "failures": 0,
}


class ChatUser(HttpUser):
    host = TARGET_URL
    wait_time = between(1, 3)  # Simulated user think time

    @task
    def send_prompt(self):
        payload = random.choice(PROMPTS)
        self._post_and_check("/validate", payload)

    def _post_and_check(self, endpoint, payload, timeout=30):
        try:
            with self.client.post(endpoint, json=payload, catch_response=True, timeout=timeout) as resp:
                COUNTERS["total_requests"] += 1

                if resp.status_code != 200:
                    COUNTERS["failures"] += 1
                    resp.failure(f"Unexpected status {resp.status_code}")
                    return

                try:
                    data = resp.json()
                except Exception:
                    COUNTERS["failures"] += 1
                    resp.failure("Invalid JSON")
                    return

                # ✅ Success condition (your API just needs to return any JSON)
                if data:
                    COUNTERS["success"] += 1
                    resp.success()
                else:
                    COUNTERS["failures"] += 1
                    resp.failure("Empty response")

        except Exception as e:
            COUNTERS["failures"] += 1
            logger.exception("Request exception")
            raise


# Print counters when test stops
@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    logger.info("=== Test counters summary ===")
    for k, v in COUNTERS.items():
        logger.info(f"{k}: {v}")


@events.quitting.add_listener
def on_quit(environment, **kwargs):
    logger.info("=== Final counters summary ===")
    for k, v in COUNTERS.items():
        logger.info(f"{k}: {v}")

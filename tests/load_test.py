import time
import random
import httpx

API_URL = "http://localhost:8080/predict"
TOTAL_REQUESTS = 100

VALID_PAYLOADS = [
    {
        "tenure": 12, "MonthlyCharges": 70.35, "TotalCharges": 844.20,
        "Contract": "Month-to-month", "InternetService": "Fiber optic",
        "PaymentMethod": "Electronic check"
    },
    {
        "tenure": 48, "MonthlyCharges": 45.20, "TotalCharges": 2169.60,
        "Contract": "Two year", "InternetService": "DSL",
        "PaymentMethod": "Credit card (automatic)"
    },
    {
        "tenure": 3, "MonthlyCharges": 89.90, "TotalCharges": 269.70,
        "Contract": "Month-to-month", "InternetService": "Fiber optic",
        "PaymentMethod": "Electronic check"
    }
]

INVALID_PAYLOAD = {
    "tenure": "invalid", "MonthlyCharges": 70.35, "TotalCharges": 844.20,
    "Contract": "Month-to-month", "InternetService": "Fiber optic",
    "PaymentMethod": "Electronic check"
}


def run_load_test():
    print(f"Starting load test: sending {TOTAL_REQUESTS} requests...")

    ok_count = 0
    validation_error_count = 0
    server_error_count = 0
    latencies = []

    start_total = time.time()

    for i in range(TOTAL_REQUESTS):
        # Every 10th request is invalid (422) 
        if i % 10 == 0:
            payload = INVALID_PAYLOAD
        else:
            payload = random.choice(VALID_PAYLOADS)

        start_req = time.time()
        response = httpx.post(API_URL, json=payload, timeout=10)
        elapsed_ms = (time.time() - start_req) * 1000
        latencies.append(elapsed_ms)

        if response.status_code == 200:
            ok_count += 1
        elif response.status_code == 422:
            validation_error_count += 1
        else:
            server_error_count += 1

        time.sleep(0.01)  # Small pause so Grafana draws smooth graphs

    total_time = time.time() - start_total
    rps = TOTAL_REQUESTS / total_time
    avg_latency = sum(latencies) / len(latencies)

    # Sort latencies to get P95 (95% of requests were faster than this)
    latencies.sort()
    p95_latency = latencies[int(len(latencies) * 0.95)]

    print("\n" + "=" * 45)
    print("LOAD TEST SUMMARY")
    print("=" * 45)
    print(f"Total requests:    {TOTAL_REQUESTS}")
    print(f"Total duration:    {total_time:.2f} s")
    print(f"Throughput (RPS):  {rps:.2f} req/s")
    print(f"HTTP 200 (OK):     {ok_count}")
    print(f"HTTP 422 (Valid.): {validation_error_count}")
    print(f"HTTP 5xx (Error):  {server_error_count}")
    print("-" * 45)
    print(f"Latency Min:       {min(latencies):.2f} ms")
    print(f"Latency Avg:       {avg_latency:.2f} ms")
    print(f"Latency P95:       {p95_latency:.2f} ms")
    print(f"Latency Max:       {max(latencies):.2f} ms")
    print("=" * 45)


if __name__ == "__main__":
    run_load_test()
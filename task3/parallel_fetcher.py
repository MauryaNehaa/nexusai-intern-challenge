import asyncio
import random
import time
from dataclasses import dataclass


@dataclass
class CustomerContext:
    crm: dict | None
    billing: dict | None
    tickets: dict | None
    data_complete: bool
    fetch_time_ms: float


# Simulated CRM API
async def fetch_crm(phone: str):
    await asyncio.sleep(random.uniform(0.2, 0.4))
    return {
        "phone": phone,
        "name": "John Doe",
        "vip": random.choice([True, False])
    }


# Simulated Billing API
async def fetch_billing(phone: str):
    await asyncio.sleep(random.uniform(0.15, 0.35))

    # 10% chance of timeout
    if random.random() < 0.1:
        raise TimeoutError("Billing service timeout")

    return {
        "payment_status": random.choice(["paid", "overdue"])
    }


# Simulated Ticket System
async def fetch_tickets(phone: str):
    await asyncio.sleep(random.uniform(0.1, 0.3))

    return {
        "last_complaints": [
            "slow internet",
            "network drop",
            "billing issue"
        ]
    }


# Sequential fetching
async def fetch_sequential(phone: str):

    start = time.perf_counter()

    crm = await fetch_crm(phone)
    billing = await fetch_billing(phone)
    tickets = await fetch_tickets(phone)

    end = time.perf_counter()

    print("Sequential time:", (end - start) * 1000, "ms")

    return crm, billing, tickets


# Parallel fetching
async def fetch_parallel(phone: str):

    start = time.perf_counter()

    results = await asyncio.gather(
        fetch_crm(phone),
        fetch_billing(phone),
        fetch_tickets(phone),
        return_exceptions=True
    )

    crm, billing, tickets = results

    if isinstance(billing, Exception):
        print("⚠ Billing fetch failed")
        billing = None

    end = time.perf_counter()

    context = CustomerContext(
        crm=crm,
        billing=billing,
        tickets=tickets,
        data_complete=(billing is not None),
        fetch_time_ms=(end - start) * 1000
    )

    print("Parallel time:", context.fetch_time_ms, "ms")

    return context


# Run demo
async def main():

    phone = "9999999999"

    print("\n--- Sequential ---")
    await fetch_sequential(phone)

    print("\n--- Parallel ---")
    context = await fetch_parallel(phone)

    print("\nCustomer Context:")
    print(context)


if __name__ == "__main__":
    asyncio.run(main())
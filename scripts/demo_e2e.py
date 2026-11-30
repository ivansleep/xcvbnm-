# End-to-end scenario: gateway -> storage.
import httpx

GATEWAY = "http://localhost:8000"


def main() -> None:
    with httpx.Client(base_url=GATEWAY, timeout=5.0) as client:
        created = client.post("/items", json={"title": "demo", "body": "e2e"})
        print("POST /items ->", created.status_code, created.json())
        item_id = created.json()["id"]

        fetched = client.get(f"/items/{item_id}")
        print(f"GET /items/{item_id} ->", fetched.status_code, fetched.json())


if __name__ == "__main__":
    main()

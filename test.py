import requests
import time
from pprint import pprint

BASE_URL = "http://127.0.0.1:8080"
TOKEN = "supersecret007"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def create_agent():
    print("\n[*] Creating agent...")
    data = {
        "name": "Agent#99",
        "type": "retriever",
        "status": "running"
    }

    res = requests.post(f"{BASE_URL}/agents", json=data, headers=HEADERS)
    pprint(res.json())
    return res.json()["id"]

def update_status(agent_id, status):
    print(f"\n[*] Updating status → {status}")
    res = requests.patch(
        f"{BASE_URL}/agents/{agent_id}/status",
        json={"status": status},
        headers=HEADERS
    )
    pprint(res.json())

def get_agent(agent_id):
    print("\n[*] Fetching agent...")
    res = requests.get(
        f"{BASE_URL}/agents/{agent_id}",
        headers=HEADERS
    )
    pprint(res.json())


def get_all_agents():
    print("\n[*] Fetching all agents...")
    res = requests.get(
        f"{BASE_URL}/agents",
        headers=HEADERS
    )
    pprint(res.json())

def delete_agent(agent_id):
    print("\n[*] Deleting agent...")
    res = requests.delete(
        f"{BASE_URL}/agents/{agent_id}",
        headers=HEADERS
    )
    print(res.json())

if __name__ == "__main__":
    agent_id = create_agent()

    time.sleep(1)
    update_status(agent_id, "running")

    time.sleep(1)
    update_status(agent_id, "error")

    time.sleep(1)
    update_status(agent_id, "running")

    get_agent(agent_id)
    get_all_agents()

    time.sleep(1)
    delete_agent(agent_id)

    print("\n🔍 Verifying deletion...")

    res = requests.get(
        f"{BASE_URL}/agents/{agent_id}",
        headers=HEADERS
    )
    print(res.status_code, res.text)
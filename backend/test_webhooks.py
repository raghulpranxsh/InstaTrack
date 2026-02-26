import requests
import time

BASE_URL = "http://127.0.0.1:8000"

def test_whatsapp_webhook():
    print("Sending WhatsApp Webhook Payload...")
    payload = {
        "object": "whatsapp_business_account",
        "entry": [{
            "id": "123456789",
            "changes": [{
                "value": {
                    "messaging_product": "whatsapp",
                    "metadata": {
                        "display_phone_number": "1234567890",
                        "phone_number_id": "987654321"
                    },
                    "contacts": [{
                        "profile": {"name": "Test User"},
                        "wa_id": "919876543210"
                    }],
                    "messages": [{
                        "from": "919876543210",
                        "id": "wamid.ID",
                        "timestamp": str(int(time.time())),
                        "text": {"body": "I'd like to order 1 casual hoodie in size XL. Name is Rohit. Deliver to 101, Main Street, Delhi. Total Rs 699."},
                        "type": "text"
                    }]
                },
                "field": "messages"
            }]
        }]
    }

    try:
        response = requests.post(f"{BASE_URL}/api/webhooks/meta", json=payload)
        print(f"Response ({response.status_code}): {response.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_instagram_webhook():
    print("\nSending Instagram Webhook Payload...")
    payload = {
        "object": "instagram",
        "entry": [
            {
                "time": int(time.time() * 1000),
                "id": "12345",
                "messaging": [
                    {
                        "sender": {
                            "id": "ig_user_7890123"
                        },
                        "recipient": {
                            "id": "12345"
                        },
                        "timestamp": int(time.time() * 1000),
                        "message": {
                            "mid": "mid.123",
                            "text": "Hi! Can I order 2 pairs of sneakers, size 9? My name is Arun. Address is 55 Park Ave, Mumbai. Will pay 1500."
                        }
                    }
                ]
            }
        ]
    }

    try:
        response = requests.post(f"{BASE_URL}/api/webhooks/meta", json=payload)
        print(f"Response ({response.status_code}): {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("NOTE: Make sure the FastAPI application is running locally before executing this script.\n")
    test_whatsapp_webhook()
    test_instagram_webhook()

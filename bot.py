import os
import requests
import time
import json

# ---------------------------------
# SETTINGS
# ---------------------------------
BOT_TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{BOT_TOKEN}/"

MINI_APP_URL = "https://t.me/AudiosFM2_bot/audiosfm2"

DELETE_AFTER = 60

WELCOME_MESSAGE = """
🎧 Welcome to Free Story!

❤️ Please Join Our Channels

हमारे Audio Stories और Updates पाने के लिए नीचे दिए गए तीनों Channels Join करें।

धन्यवाद! ❤️
"""

# ---------------------------------
# CHANNEL BUTTONS
# ---------------------------------

def get_keyboard():

    return {
        "inline_keyboard": [
            [
                {
                    "text": "🎧 Bagger Husband Free",
                    "url": "https://t.me/Bagger_insaan"
                }
            ],
            [
                {
                    "text": "📢 Main Channel",
                    "url": "https://t.me/all_free_pocket"
                }
            ],
            [
                {
                    "text": "💬 Discussion",
                    "url": "https://t.me/free_meansfree"
                }
            ],
            [
                {
                    "text": "📖 Open Story",
                    "url": MINI_APP_URL
                }
            ]
        ]
    }


# ---------------------------------
# TELEGRAM API
# ---------------------------------

def api(method, data=None):

    try:
        response = requests.post(
            API + method,
            data=data,
            timeout=30
        )

        return response.json()

    except Exception as e:
        print("API Error:", e)
        return {}


# ---------------------------------
# SEND MESSAGE
# ---------------------------------

def send_join_message(chat_id):

    result = api("sendMessage", {
        "chat_id": chat_id,
        "text": WELCOME_MESSAGE,
        "reply_markup": json.dumps(
            get_keyboard(),
            ensure_ascii=False
        )
    })

    if result.get("ok"):
        message_id = result["result"]["message_id"]

        # Delete after 60 seconds
        pending_deletions.append(
            (time.time() + DELETE_AFTER, chat_id, message_id)
        )

        print("Message sent:", message_id)


# ---------------------------------
# DELETE EXPIRED MESSAGES
# ---------------------------------

pending_deletions = []


def process_deletions():

    now = time.time()

    remaining = []

    for delete_time, chat_id, message_id in pending_deletions:

        if now >= delete_time:

            result = api("deleteMessage", {
                "chat_id": chat_id,
                "message_id": message_id
            })

            print("Deleted:", message_id, result.get("ok"))

        else:
            remaining.append(
                (delete_time, chat_id, message_id)
            )

    pending_deletions[:] = remaining


# ---------------------------------
# HANDLE ALL MESSAGES
# ---------------------------------

def process_update(update):

    message = update.get("message")

    if not message:
        return

    chat_id = message["chat"]["id"]

    # Respond to every incoming message
    send_join_message(chat_id)


# ---------------------------------
# MAIN POLLING
# ---------------------------------

def main():

    print("AUDIOS FM Bot Started...")

    api("deleteWebhook", {
        "drop_pending_updates": "true"
    })

    offset = None

    while True:

        try:

            params = {"timeout": 5}

            if offset is not None:
                params["offset"] = offset

            response = requests.get(
                API + "getUpdates",
                params=params,
                timeout=10
            ).json()

            if response.get("ok"):

                for update in response.get("result", []):

                    offset = update["update_id"] + 1

                    process_update(update)

            process_deletions()

        except Exception as e:

            print("Error:", e)
            time.sleep(2)


if __name__ == "__main__":
    main()

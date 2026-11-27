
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

VIDEO_FILE = "video.mp4"

WELCOME_DELETE_AFTER = 60
VIDEO_DELETE_AFTER = 3600

pending_deletions = []


# ---------------------------------
# CHANNEL BUTTONS
# ---------------------------------

def get_keyboard():

    return {
        "inline_keyboard": [
            [{
                "text": "🎧 Bagger Husband Free",
                "url": "https://t.me/Bagger_insaan"
            }],
            [{
                "text": "📢 Main Channel",
                "url": "https://t.me/all_free_pocket"
            }],
            [{
                "text": "💬 Discussion",
                "url": "https://t.me/free_meansfree"
            }],
            [{
                "text": "📖 Open Story",
                "url": MINI_APP_URL
            }]
        ]
    }


# ---------------------------------
# TELEGRAM API
# ---------------------------------

def api(method, data=None, files=None):

    try:
        response = requests.post(
            API + method,
            data=data,
            files=files,
            timeout=120
        )

        return response.json()

    except Exception as e:
        print("API Error:", e)
        return {}


# ---------------------------------
# SEND WELCOME MESSAGE
# ---------------------------------

WELCOME_MESSAGE = """
🎧 Welcome to Audios FM!

❤️ Please Join Our Channels

हमारे Audio Stories और Updates पाने के लिए नीचे दिए गए तीनों Channels Join करें।

धन्यवाद! ❤️
"""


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

        pending_deletions.append(
            (time.time() + WELCOME_DELETE_AFTER,
             chat_id, message_id)
        )

        print("Welcome sent:", message_id)

        return True

    print("Welcome failed:", result)

    return False


# ---------------------------------
# SEND VIDEO
# ---------------------------------

def send_video(chat_id):

    if not os.path.isfile(VIDEO_FILE):
        print("VIDEO FILE NOT FOUND:", VIDEO_FILE)
        return

    try:

        with open(VIDEO_FILE, "rb") as video:

            result = api("sendVideo", {
                "chat_id": chat_id,
                "caption": "🎬 Welcome to Audios FM! ❤️"
            }, files={
                "video": video
            })

        if result.get("ok"):

            message_id = result["result"]["message_id"]

            pending_deletions.append(
                (time.time() + VIDEO_DELETE_AFTER,
                 chat_id, message_id)
            )

            print("Video sent:", message_id)
            print("Video will delete after 1 hour.")

        else:
            print("Video sending failed:", result)

    except Exception as e:

        print("Video Error:", e)


# ---------------------------------
# DELETE EXPIRED MESSAGES
# ---------------------------------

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

    # Send welcome message first
    send_join_message(chat_id)

    # Then send video
    send_video(chat_id)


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

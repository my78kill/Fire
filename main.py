from telethon import TelegramClient, events
from telethon.tl.functions.channels import EditAdminRequest
from telethon.tl.types import ChatBannedRights, ChatAdminRights
from flask import Flask
import threading

# ===== CONFIG =====
api_id = 24436065
api_hash = "b92a9520a4f399b4f5a8a8686aa54264"
owner_id = 7354323920  # Updated
group_id = -1002061772136  # Updated
session_name = "protect_gc.session"
# ==================

# Flask app taaki Render service active rahe
app = Flask(__name__)

@app.route('/')
def home():
    return "🚀 Userbot is running!"

def run_flask():
    app.run(host="0.0.0.0", port=10000)

# Telethon Client
client = TelegramClient(session_name, api_id, api_hash)

ban_rights = ChatBannedRights(
    until_date=None,
    view_messages=True
)

no_rights = ChatAdminRights(
    change_info=False,
    post_messages=False,
    edit_messages=False,
    delete_messages=False,
    ban_users=False,
    invite_users=False,
    pin_messages=False,
    add_admins=False,
    manage_call=False,
)

# Protection toggle
protection_enabled = False

@client.on(events.NewMessage(from_users=owner_id, pattern="(?i)^/on$"))
async def enable_protection(event):
    global protection_enabled
    protection_enabled = True
    await event.reply("✅ Protection ON kar diya.")

@client.on(events.NewMessage(from_users=owner_id, pattern="(?i)^/off$"))
async def disable_protection(event):
    global protection_enabled
    protection_enabled = False
    await event.reply("❌ Protection OFF kar diya.")

@client.on(events.ChatAction)
async def handler(event):
    global protection_enabled

    if not protection_enabled:
        return

    if event.chat_id != group_id:
        return

    if event.user_added:
        added_user = await event.get_user()
        adder_user = await event.get_added_by()

        if adder_user is None:
            return

        if adder_user.id == owner_id:
            return

        try:
            await client.kick_participant(group_id, added_user.id)
            await client(EditAdminRequest(
                channel=group_id,
                user_id=adder_user.id,
                admin_rights=no_rights,
                rank=""
            ))
            await client.send_message(owner_id, f"⚠️ {adder_user.first_name} ne bot add kiya, demote + bot removed.")

        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    print("🚀 GC Protector Started...")
    client.start()
    client.run_until_disconnected()
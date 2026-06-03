from telethon import TelegramClient, events
import asyncio

# =========================
# TELEGRAM API
# =========================

API_ID = 34677568
API_HASH = "0de3806491c437abc91fe0cc3b4def02"

# =========================
# ACCOUNTS
# =========================

SESSIONS = [
    "account1",
    "account2",
]

# Your Telegram user ID
AUTHORIZED_IDS = [
    8138199802
]

# =========================
# ANNOUNCEMENTS
# =========================

ANNOUNCEMENTS = [
    "📢 Welcome to the community!",
    "📜 Please read the rules.",
    "⭐ Check the pinned message.",
    "💬 Keep discussions respectful."
]

# Example: 3600 = 1 hour
INTERVAL = 3

clients = []
running_tasks = {}


async def announcement_loop(client, chat_id):
    index = 0

    while True:
        await client.send_message(
            chat_id,
            ANNOUNCEMENTS[index]
        )

        index = (index + 1) % len(ANNOUNCEMENTS)

        await asyncio.sleep(INTERVAL)


for session in SESSIONS:
    client = TelegramClient(
        session,
        API_ID,
        API_HASH
    )

    clients.append(client)

    @client.on(events.NewMessage(pattern=r"\.start$"))
    async def start(event):
        if event.sender_id not in AUTHORIZED_IDS:
            return

        key = (event.client.session.filename, event.chat_id)

        if key in running_tasks:
            await event.reply("Already running.")
            return

        task = asyncio.create_task(
            announcement_loop(
                event.client,
                event.chat_id
            )
        )

        running_tasks[key] = task

        await event.reply("Announcements started.")

    @client.on(events.NewMessage(pattern=r"\.stop$"))
    async def stop(event):
        if event.sender_id not in AUTHORIZED_IDS:
            return

        key = (event.client.session.filename, event.chat_id)

        if key not in running_tasks:
            await event.reply("Not running.")
            return

        running_tasks[key].cancel()
        del running_tasks[key]

        await event.reply("Announcements stopped.")

    @client.on(events.NewMessage(pattern=r"\.id$"))
    async def myid(event):
        await event.reply(
            f"Your ID: {event.sender_id}"
        )


async def main():
    for client in clients:
        await client.start()

        me = await client.get_me()

        print(
            f"Logged in as: {me.first_name} ({me.id})"
        )

    await asyncio.gather(
        *[
            client.run_until_disconnected()
            for client in clients
        ]
    )


asyncio.run(main())


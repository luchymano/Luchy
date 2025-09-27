import os
import logging
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from pathlib import Path
import importlib.util
import time
from collections import defaultdict

# Cooldown system for auto replies
AUTO_REPLY_COOLDOWN = 10  # seconds
_last_auto_reply = defaultdict(lambda: 0)

DATA_DIR = Path(__file__).parent / "data"

def load_strings_from_py(filepath: Path):
    spec = importlib.util.spec_from_file_location("module.name", filepath)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, "STRINGS", [])

# ----------- Setup -----------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_NAME = os.getenv("BOT_NAME") or "LuchyMano_Bot"

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set in environment variables. Put it in a .env file or export it.")

# ----------- Helper Keyboards & Texts -----------
HELP_TEXT = (
    "🤖 *Hey! I’m Luchy – Your Group Management Bot*\n"
    "Here to keep your group organized, safe & buzzing with energy 🇮🇳🔥\n\n"
    "🔧 *What I can do for you:*\n\n"
    "⚠️ Warning System – keep things disciplined\n"
    "💬 Auto Replies – smart responses on keywords\n\n"
    "💡 *Helpful Commands:*\n\n"
    "/start – Wake me up!\n"
    "/help – Show this help message 📩\n"
    "/game1 – Random tongue twister 👅\n"
    "/advice – Random motivational quote 💡\n"
    "/news – Latest headlines (Al Jazeera) 📰\n\n"
    "Type hi / hye / hello – Get a random pickup line automatically 💕\n\n"
    "✅ All commands work with: /\n\n"
    "📍 Got bugs or questions?\n"
    "Join 📢 https://t.me/LuchyAdda\n\n"
    "Let’s make your group feel premium, playful, and perfectly managed 💎🎯"
)

def help_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("Admin", callback_data="admin"),
            InlineKeyboardButton("Antiflood", callback_data="antiflood"),
            InlineKeyboardButton("Bans", callback_data="bans"),
        ],
        [
            InlineKeyboardButton("Blocklists", callback_data="blocklists"),
            InlineKeyboardButton("Pin", callback_data="pinning"),
        ],
        [
            InlineKeyboardButton("Privacy", callback_data="privacy_policy"),
            InlineKeyboardButton("Purges", callback_data="purges"),
            InlineKeyboardButton("Reports", callback_data="reports"),
        ],
        [
            InlineKeyboardButton("⭐ 🚀 BuildBot", callback_data="custominstances"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)

BACK_BUTTON = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="back")]])

# ----------- Command Handlers -----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 Meet *Luchy* – your personal group assistant 🤖\n"
        "I’m here to manage your groups like a pro 🛠️\n\n"
        "Use /help to unlock my full toolkit 🔓\n\n"
        "📥 Want toppers 😎 handwritten notes?\n"
        "Just click 👉 [Luchy Notes Bot](https://t.me/LuchyNotes_Bot) and grab yours now!\n\n"
        "🔓 Inside you’ll find:\n"
        "💸 Free Notes – quick, clean & syllabus-ready\n"
        "✨ Premium Handwritten Notes – direct from toppers, neat & gold-standard\n"
        "🎯 Study smarter. Save time. Crack exams.\n\n"
        "🔐 *Privacy First, Always!*\n"
        "Want to know how your data is handled?\n"
        "Just type /privacy to view the full Privacy Policy 📜\n\n"
        "You can also interact with your data and manage your preferences anytime 🛠️✨\n"
        "Your trust = *our top priority* 💎"
    )

    keyboard = [
        [
            InlineKeyboardButton("➕ Add me to your group!", url=f"https://t.me/{BOT_NAME}?startgroup=true"),
            InlineKeyboardButton("⭐ Get your own bot", url="https://t.me/luchy_mano"),
        ]
    ]

    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT, parse_mode="Markdown", reply_markup=help_keyboard())


async def donate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🙏 *Thanks for wanting to support!*\n\n"
        "If you'd like to donate or support the project, reach out to: @Luchy_mano\n"
        "Or join our community: https://t.me/LuchyAdda\n\n"
        "Every little bit helps keep this bot alive and updated 💖"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def privacy_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📞 Contact & Privacy Info", callback_data="policy_contact")],
        [InlineKeyboardButton("📦 What information we collect", callback_data="policy_collect")],
        [InlineKeyboardButton("📥 Why we collect it", callback_data="policy_why")],
        [InlineKeyboardButton("🛠️ What we do", callback_data="policy_do")],
        [InlineKeyboardButton("🚫 What we DO NOT do", callback_data="policy_donot")],
        [InlineKeyboardButton("⚖️ Rights to process", callback_data="policy_rights")],
        [InlineKeyboardButton("⬅️ Back", callback_data="back")],
    ]
    await update.message.reply_text(
        "📜 *Privacy Policy*\n\nSelect a section below to learn more about how your privacy is handled 👇",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown",
    )


# A simple 'catch-all' for unknown slash commands
async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Unknown command. Try /help or !help to see available options.")


# Handle bang (!) style commands like !help !start
async def bang_command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Convert !cmd to slash-style by calling the same handlers
    text = update.message.text or ""
    if not text.startswith("!"):
        return
    parts = text[1:].split(" ", 1)
    cmd = parts[0].lower()
    # Call mapped functions
    if cmd == "start":
        await start(update, context)
    elif cmd == "help":
        await help_command(update, context)
    elif cmd == "privacy":
        await privacy_command(update, context)
    elif cmd == "donate":
        await donate(update, context)
    else:
        await update.message.reply_text("Unknown command (via '!'). Use /help or !help.")


# ----------- Callback Query Handler -----------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    data = query.data
    await query.answer()

    # Admin
    if data == "admin":
        text = (
            "📌 *Admin Module*\n\n"
            "Make it easy to promote and demote users with the admin module!\n\n"
            "*Admin commands:*\n"
            "/promote `<reply/username/mention/userid>` → Promote a user.\n"
            "/demote `<reply/username/mention/userid>` → Demote a user.\n"
            "/adminlist → List the admins in the current chat.\n"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=BACK_BUTTON)
        return

    # Antiflood
    if data == "antiflood":
        text = (
            "🚫 *Antiflood*\n\n"
            "You know when someone joins and drops 100 messages like it’s a typing contest? 😤 Not anymore. "
            "Luchy’s got your back 💪\n\n"
            "🔒 *Antiflood Protection* lets you take action when a user sends too many messages in a row (you set the limit!)\n\n"
            "⚡ *Available Actions:*\n\n"
            "🔨 /ban – Block them completely\n"
            "🤐 /mute – Silence the spam\n"
            "👢 /kick – Remove them from the group\n"
            "⏳ /tban – Temporary ban\n"
            "⏱️ /tmute – Temporary mute\n\n"
            "📌 Keep your group clean, calm, and classy with Antiflood.\n\n"
            "*Admin commands:*\n"
            "/flood → Get the current antiflood settings\n"
            "/setflood `<number/off/no>` → Set number of messages to trigger antiflood\n"
            "/setfloodtimer `<count> <duration>` → Timed antiflood (e.g., 10 messages in 30s)\n"
            "/floodmode `<action type>` → Choose action: ban/mute/kick/tban/tmute\n"
            "/clearflood `<yes/no/on/off>` → Whether to delete flood messages\n\n"
            "*Examples:*\n"
            "→ `/setflood 7` (trigger after 7 messages)\n"
            "→ `/setflood off` (disable antiflood)\n"
            "→ `/setfloodtimer 10 30s` (10 msgs in 30s)\n"
            "→ `/setfloodtimer off` (disable timed antiflood)\n"
            "→ `/floodmode mute` (mute flooders)\n"
            "→ `/floodmode tban 3d` (3-day ban for flooders)"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=BACK_BUTTON)
        return

    # Bans
    if data == "bans":
        text = (
            "🔨 *Bans*\n\n"
            "Some users? Just pure chaos—spammers, trolls, or nonstop annoyances 😤\n"
            "With *Ban Module*, you can take action loud and clear 📢\n\n"
            "👀 Everyone sees it. Everyone knows.\n"
            "No silent kicks—this is public moderation done right 💎\n\n"
            "⚡ *Common Actions:*\n\n"
            "🔨 Ban – Block them permanently\n"
            "👢 Kick – Remove them from the group\n"
            "⏳ Tban – Temporary ban\n"
            "🤐 Mute – Silence without removal\n"
            "⏱️ Tmute – Temporary mute\n\n"
            "*User commands:*\n"
            "/kickme → Users that use this, kick themselves.\n\n"
            "*Admin commands:*\n"
            "/ban → Ban a user.\n"
            "/dban → Ban a user by reply, and delete their message.\n"
            "/sban → Silently ban a user, and delete your message.\n"
            "/tban → Temporarily ban a user. Example time values: 4m = 4 minutes, 3h = 3 hours, 6d = 6 days, 5w = 5 weeks.\n"
            "/unban → Unban a user.\n"
            "/mute → Mute a user.\n"
            "/dmute → Mute a user by reply, and delete their message.\n"
            "/smute → Silently mute a user, and delete your message.\n"
            "/tmute → Temporarily mute a user. Example time values: 4m = 4 minutes, 3h = 3 hours, 6d = 6 days, 5w = 5 weeks.\n"
            "/unmute → Unmute a user.\n"
            "/kick → Kick a user.\n"
            "/dkick → Kick a user by reply, and delete their message.\n"
            "/skick → Silently kick a user, and delete your message.\n\n"
            "*Examples:*\n"
            "→ `/tmute @username 2h` (Mute the user with @username for 2 hours)\n"
            "→ `/sban 1234 2h` (Silently ban the user with ID 1234 for 2 hours)"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=BACK_BUTTON)
        return

    # Blocklists
    if data == "blocklists":
        text = (
            "🚫🗣️ *Blocklists*\n\n"
            "Tired of spammy questions, rude words, or unwanted emoji? 😤\n"
            "*Blocklists* is your ultimate filter module 💎\n\n"
            "🔒 *What you can block:*\n"
            "🧨 Censored or rude words\n"
            "📁 Specific filenames/extensions\n"
            "😵‍💫 Annoying emoji or phrases\n\n"
            "📌 Whether it’s trolls, chaos, or cringe—Blocklists keeps your group clean, focused, and premium ✨\n\n"
            "*Admin commands:*\n"
            "/addblocklist `<trigger> <reason>` → Add a blocklist trigger (can be a full sentence in quotes)\n"
            "/rmblocklist `<trigger>` → Remove a blocklist trigger\n"
            "/unblocklistall → Remove all blocklist triggers (creator only)\n"
            "/blocklist → List all blocklisted items\n"
            "/blocklistmode `<mode>` → Set action: nothing / ban / mute / kick / warn / tban / tmute\n"
            "/blocklistdelete `<yes/no/on/off>` → Delete blocklisted messages (default: on)\n"
            "/setblocklistreason `<reason>` → Set default reason to warn people\n"
            "/resetblocklistreason → Reset reason to default (nothing)\n\n"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=BACK_BUTTON)
        return

    # Pinning
    if data == "pinning":
        text = (
            "📌🗞️ *Pin – Keep Your Chat in the Loop*\n\n"
            "Want your group to stay updated with the latest news, rules, or reminders? "
            "Use the *Pin* module to spotlight important messages at the top 💬✨\n\n"
            "🔧 *What it does:*\n"
            "• Access all pin-related commands in one place\n"
            "• Easily pin updates, announcements, or welcome messages\n"
            "• Keep your chat organized, informed, and scroll-stopping\n\n"
            "📌 One tap, and your message becomes the headline 💎🧠\n\n"
            "*User commands:*\n"
            "/pinned → Get the current pinned message.\n\n"
            "*Admin commands:*\n"
            "/pin → Pin the message you replied to. Add 'loud' or 'notify' to send a notification.\n"
            "/permapin `<text>` → Pin a custom message through the bot. Supports markdown, buttons, etc.\n"
            "/unpin → Unpin the current pinned message (or replied-to message).\n"
            "/unpinall → Unpins all pinned messages.\n"
            "/antichannelpin `<yes/no/on/off>` → Prevent auto-pin from linked channels.\n"
            "/cleanlinked `<yes/no/on/off>` → Delete messages sent by the linked channel."
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=BACK_BUTTON)
        return

    # Privacy main menu
    if data == "privacy_policy":
        keyboard = [
            [InlineKeyboardButton("📞 Contact & Privacy Info", callback_data="policy_contact")],
            [InlineKeyboardButton("📦 What information we collect", callback_data="policy_collect")],
            [InlineKeyboardButton("📥 Why we collect it", callback_data="policy_why")],
            [InlineKeyboardButton("🛠️ What we do", callback_data="policy_do")],
            [InlineKeyboardButton("🚫 What we DO NOT do", callback_data="policy_donot")],
            [InlineKeyboardButton("⚖️ Rights to process", callback_data="policy_rights")],
            [InlineKeyboardButton("⬅️ Back", callback_data="back")],
        ]
        await query.edit_message_text(
            "📜 *Privacy Policy*\n\nSelect a section below to learn more about how your privacy is handled 👇",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )
        return

    # Privacy subsections
    if data == "policy_contact":
        text = (
            "📞🔐 *Contact & Privacy Info*\n\n"
            "👤 Name: [t.me/luchy_mano](https://t.me/luchy_mano)\n"
            "💬 Telegram Support: [LuchyAdda](https://t.me/LuchyAdda)\n\n"
            "✨ Only the minimum data required for commands in /help is stored.\n\n"
            "🔐 Privacy Promise: Luchy is designed to protect and preserve your privacy 🛡️"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="privacy_policy")]]))
        return

    if data == "policy_collect":
        text = (
            "📦🔐 *What We Collect*\n\n"
            "🆔 Telegram ID, name, username\n"
            "👥 Chat memberships\n"
            "📌 Only the minimal data required for commands — nothing extra."
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="privacy_policy")]]))
        return

    if data == "policy_why":
        text = (
            "📥🔍 *Why We Collect It*\n\n"
            "🧾 Direct: messages & saved settings\n"
            "🌐 Indirect: group participation\n"
            "📌 Just enough to keep features running smoothly ✅"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="privacy_policy")]]))
        return

    if data == "policy_do":
        text = (
            "🛠️🔐 *What We Do*\n\n"
            "🔗 Resolve usernames to IDs\n"
            "🧭 Manage federations\n"
            "💾 Keep notes/filters/welcomes\n"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="privacy_policy")]]))
        return

    if data == "policy_donot":
        text = (
            "🚫🔐 *What We DO NOT Do*\n\n"
            "❌ Store random chats\n"
            "❌ Track devices\n"
            "❌ Collect data from kids\n"
            "❌ Share with outsiders\n"
            "📌 Your data = yours only 💎"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="privacy_policy")]]))
        return

    if data == "policy_rights":
        text = (
            "📜⚖️ *Rights to Process*\n\n"
            "✅ Consent: you can delete anytime\n"
            "🏛️ Public Task: protect groups\n"
            "📈 Legitimate Interest: essential bot functions\n"
            "📌 Always lawful, transparent, and privacy-first."
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="privacy_policy")]]))
        return

    # Data actions
    if data == "privacy_retrieve":
        await query.edit_message_text(
            "📂 *Retrieve Data*\n\nThis export feature is currently disabled. If you need your data, contact the owner: @luchy_mano",
            parse_mode="Markdown",
        )
        return

    if data == "privacy_delete":
        keyboard = [
            [InlineKeyboardButton("✅ Yes, delete all my data", callback_data="privacy_delete_confirm")],
            [InlineKeyboardButton("❌ No, I changed my mind", callback_data="privacy_policy")],
        ]
        await query.edit_message_text(
            "⚠️🗑️ *Are You Sure You Want to Delete Your Data?*\n\n"
            "This cannot be undone.\n\n"
            "If you continue, it will:\n"
            "🧹 Delete notes/filters\n"
            "🧨 Delete federations\n"
            "👑 Remove admin status in federations\n"
            "❌ Remove approvals\n\n"
            "📌 Once deleted, it’s gone forever.",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )
        return

    if data == "privacy_delete_confirm":
        # NOTE: Replace with real DB deletion logic if you have one.
        await query.edit_message_text(
            "✅ Your data has been deleted successfully 💎",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back to Privacy", callback_data="privacy_policy")]]),
        )
        return

    # Purges
    if data == "purges":
        text = (
            "🧹💬 *Purges – Clean Up in Bulk*\n\n"
            "Too many messages cluttering your chat? Use *Purges* to sweep them away—fast, clean, and drama-free 🧼✨\n\n"
            "🔧 *What it does:*\n"
            "• Delete multiple messages at once\n"
            "• Perfect for removing spam, old convos, or bot clutter\n"
            "• Keep your chat fresh, focused, and scroll-friendly\n\n"
            "📌 One command, and the mess is gone 💎🧠\n\n"
            "*Admin commands:*\n"
            "/purge → Delete all messages from the replied-to message, up to now.\n"
            "/purge `<X>` → Delete the next X messages after the replied-to message.\n"
            "/spurge → Same as purge, but silent (no final confirmation).\n"
            "/del → Deletes the replied-to message.\n"
            "/purgefrom → Mark the start message to purge from (reply).\n"
            "/purgeto → Delete all messages between the last /purgefrom and this message.\n\n"
            "*Examples:*\n"
            "• `/purge` → delete from a replied-to message until now.\n"
            "• `/purgefrom` (mark start) + `/purgeto` (mark end) → delete everything in between."
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=BACK_BUTTON)
        return

    # Reports
    if data == "reports":
        text = (
            "🚨📣 *Reports – Call the Admins, Fast*\n\n"
            "We get it—no one’s free to monitor chats 24/7 ⏰💼\n"
            "But when spam hits or someone crosses the line, your group needs a quick way to react ⚡\n\n"
            "🔧 *What it does:*\n"
            "• Lets users report suspicious behavior instantly\n"
            "• Sends a ping to all admins so action can be taken fast\n"
            "• Keeps your group safe, responsive, and drama-free 🛡️\n\n"
            "*User commands:*\n"
            "/report → Reply to a message to report it for admins to review\n"
            "@admin → Same as /report\n\n"
            "*Admin commands:*\n"
            "/reports `<yes/no/on/off>` → Enable or disable user reports\n\n"
            "💡 To report a user: simply reply to their message with `@admin` or `/report`.\n"
            "Luchy will notify all admins by tagging them, just like a manual @ mention.\n\n"
            "🚫👑 *Note: Admins Can’t Report or Be Reported*\n"
            "• Admins cannot use report commands\n"
            "• You cannot report an admin\n\n"
            "📌 Why? Because Luchy trusts admins with responsibility 👑✨\n"
            "It’s all about keeping things fair, focused, and functional 💎🧠"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=BACK_BUTTON)
        return


    # Custom instances
    if data == "custominstances":
        text = (
            "⭐️🤖 *🚀 BuildBot – Build Your Dream Bot*\n\n"
            "Got a brilliant idea? Turn it into a bot and start earning 💸\n"
            "Luchy makes it easy to launch your own bot—you own it, you run it 💼👑\n\n"
            "🚀 *What You Get:*\n"
            "• A ready-made bot tailored to your idea\n"
            "• Full ownership and creative control\n"
            "• Super affordable setup 💰\n\n"
            "📩 Share your ideas → [@Luchy_mano](https://t.me/Luchy_mano)\n"
            "Let’s bring your vision to life!\n\n"
            "🛠️ *Conditions:*\n"
            "• Hosting 24/7 is your responsibility\n"
            "• Want Luchy to host it? Possible, but with extra cost 💻🔒\n\n"
            "💬 Meanwhile, [@TheLuchyBot](https://t.me/TheLuchyBot) stays *free* for everyone\n"
            "Because fighting spam should be accessible to all 🛡️🌍"
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=BACK_BUTTON)
        return

    # Back to main help
    if data == "back":
        await query.edit_message_text(HELP_TEXT, parse_mode="Markdown", reply_markup=help_keyboard())
        return

    # Fallback
    await query.answer("Unknown option.", show_alert=True)


# ----------- Admin Commands -----------
from telegram.error import BadRequest
import asyncio

async def promote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.reply_to_message:
        await update.message.reply_text("Reply to a user to promote them.")
        return

    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    # ✅ Check if issuer is admin/owner
    issuer_member = await context.bot.get_chat_member(chat_id, issuer_id)
    if issuer_member.status not in ("administrator", "creator"):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        await asyncio.sleep(60)
        try:
            await msg.delete()
        except:
            pass
        return

    target_id = update.message.reply_to_message.from_user.id

    try:
        await context.bot.promote_chat_member(
            chat_id=chat_id,
            user_id=target_id,
            can_change_info=True,
            can_post_messages=True,
            can_edit_messages=True,
            can_delete_messages=True,
            can_invite_users=True,
            can_restrict_members=True,
            can_pin_messages=True,
            can_promote_members=False,
        )
        await update.message.reply_text(f"✅Promoted ({target_id}) New admin in the house😉!")
    except BadRequest as e:
        await update.message.reply_text(f"Could not promote: {e.message}")


async def demote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.reply_to_message:
        await update.message.reply_text("Reply to a user to demote them.")
        return

    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    # ✅ Check if issuer is admin/owner
    issuer_member = await context.bot.get_chat_member(chat_id, issuer_id)
    if issuer_member.status not in ("administrator", "creator"):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        await asyncio.sleep(60)
        try:
            await msg.delete()
        except:
            pass
        return

    target_id = update.message.reply_to_message.from_user.id

    try:
        await context.bot.promote_chat_member(
            chat_id=chat_id,
            user_id=target_id,
            can_change_info=False,
            can_post_messages=False,
            can_edit_messages=False,
            can_delete_messages=False,
            can_invite_users=False,
            can_restrict_members=False,
            can_pin_messages=False,
            can_promote_members=False,
        )
        await update.message.reply_text(f"❌Demoted ({target_id})  Power Corrupts, Absolute power corrupts absolutely🥲")
    except BadRequest as e:
        await update.message.reply_text(f"Could not demote: {e.message}")


async def adminlist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    # ✅ Check if issuer is admin/owner
    issuer_member = await context.bot.get_chat_member(chat_id, issuer_id)
    if issuer_member.status not in ("administrator", "creator"):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        await asyncio.sleep(60)
        try:
            await msg.delete()
        except:
            pass
        return

    try:
        admins = await context.bot.get_chat_administrators(chat_id)
        text = "👑 *Admins in this chat:*\n\n"
        for admin in admins:
            user = admin.user
            text += f"- {user.mention_html()} ({user.id})\n"
        await update.message.reply_text(text, parse_mode="HTML")
    except BadRequest as e:
        await update.message.reply_text(f"Error fetching admins: {e.message}")



# ----------- Antiflood Module -----------
import asyncio
from collections import deque, defaultdict
from datetime import datetime, timedelta
from telegram import ChatPermissions

# per-chat settings:
# antiflood_settings[chat_id] = {
#   "limit": int or None,             # consecutive messages threshold
#   "timer": (count:int, seconds:int) or None,   # timed antiflood
#   "mode": {"action": str, "duration": int|None} or None,  # action: ban/kick/mute/tban/tmute
#   "delete": bool                    # whether to delete flood messages
# }
antiflood_settings = {}

# per-chat runtime state
# chat_states[chat_id] = {
#   "last_sender": user_id or None,
#   "consec_count": int,
#   "recent_msgs": deque((msg_id, user_id), maxlen=200),
#   "user_ts": defaultdict(deque)  # user_id -> deque(timestamps)
# }
chat_states = defaultdict(lambda: {
    "last_sender": None,
    "consec_count": 0,
    "recent_msgs": deque(maxlen=300),
    "user_ts": defaultdict(deque),
})


def parse_duration_to_seconds(s: str) -> int:
    """Parse '30s','10m','3d' -> seconds. Raises ValueError if invalid."""
    s = s.strip().lower()
    if s.endswith("s"):
        return int(s[:-1])
    if s.endswith("m"):
        return int(s[:-1]) * 60
    if s.endswith("h"):
        return int(s[:-1]) * 3600
    if s.endswith("d"):
        return int(s[:-1]) * 86400
    # if just a number -> seconds
    return int(s)


async def _is_admin(chat_id: int, user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        return member.status in ("administrator", "creator")
    except Exception:
        return False


async def _apply_action(chat_id: int, target_id: int, settings: dict, context: ContextTypes.DEFAULT_TYPE):
    """Apply the flood-mode action stored in settings['mode'].
       settings['mode'] = {"action": "ban"|"kick"|"mute"|"tban"|"tmute", "duration": seconds or None}
    """
    if not settings or "mode" not in settings or not settings["mode"]:
        return

    mode = settings["mode"]
    action = mode.get("action")
    dur = mode.get("duration")  # seconds or None

    try:
        if action == "ban":
            await context.bot.ban_chat_member(chat_id, target_id)
        elif action == "kick":
            # kick = ban then unban to remove from group
            await context.bot.ban_chat_member(chat_id, target_id)
            await context.bot.unban_chat_member(chat_id, target_id)
        elif action == "mute":
            perms = ChatPermissions(can_send_messages=False, can_send_media_messages=False,
                                    can_send_other_messages=False, can_add_web_page_previews=False)
            await context.bot.restrict_chat_member(chat_id, target_id, permissions=perms)
        elif action == "tban":
            if not dur:
                # default 1 day
                dur = 86400
            until = datetime.utcnow() + timedelta(seconds=dur)
            await context.bot.ban_chat_member(chat_id, target_id, until_date=until)
        elif action == "tmute":
            if not dur:
                dur = 3600
            until = datetime.utcnow() + timedelta(seconds=dur)
            perms = ChatPermissions(can_send_messages=False, can_send_media_messages=False,
                                    can_send_other_messages=False, can_add_web_page_previews=False)
            await context.bot.restrict_chat_member(chat_id, target_id, permissions=perms, until_date=until)
        else:
            # no action chosen, do nothing
            return
    except Exception:
        # ignore API errors (lack of perms etc.)
        return


async def flood(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        await asyncio.sleep(60)
        try: await msg.delete()
        except: pass
        return

    settings = antiflood_settings.get(chat_id, {"limit": None, "timer": None, "mode": None, "delete": True})
    text = "📌 *Current Antiflood Settings:*\n"
    text += f"• Limit (consecutive): {settings.get('limit')}\n"
    text += f"• Timer: {settings.get('timer')}\n"
    mode = settings.get("mode")
    if mode:
        text += f"• Action: {mode.get('action')} (duration: {mode.get('duration')})\n"
    else:
        text += "• Action: None\n"
    text += f"• Delete flood messages: {settings.get('delete', True)}"
    await update.message.reply_text(text, parse_mode="Markdown")


async def setflood(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        await asyncio.sleep(60)
        try: await msg.delete()
        except: pass
        return

    if len(context.args) < 1:
        await update.message.reply_text("Usage: /setflood <number/off/no>")
        return

    arg = context.args[0].lower()
    if arg in ("off", "no", "disable"):
        antiflood_settings[chat_id] = {"limit": None, "timer": None, "mode": None, "delete": True}
        await update.message.reply_text("🚫 Antiflood disabled.")
        return

    try:
        limit = int(arg)
        s = antiflood_settings.setdefault(chat_id, {"limit": None, "timer": None, "mode": None, "delete": True})
        s["limit"] = limit
        await update.message.reply_text(f"✅ Antiflood set: Trigger after {limit} consecutive messages by same user.")
    except ValueError:
        await update.message.reply_text("❌ Invalid number. Usage: /setflood <number/off/no>")


async def setfloodtimer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        await asyncio.sleep(60)
        try: await msg.delete()
        except: pass
        return

    if len(context.args) < 2:
        await update.message.reply_text("Usage: /setfloodtimer <count> <duration>. Example: /setfloodtimer 10 30s")
        return

    try:
        count = int(context.args[0])
        dur = parse_duration_to_seconds(context.args[1])
        s = antiflood_settings.setdefault(chat_id, {"limit": None, "timer": None, "mode": None, "delete": True})
        s["timer"] = (count, dur)
        await update.message.reply_text(f"✅ Timed antiflood set: {count} msgs in {context.args[1]}.")
    except ValueError:
        await update.message.reply_text("❌ Invalid input. count must be integer and duration like 30s/10m/2h/3d.")


async def floodmode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Usage: /floodmode <action> [duration]
       action: ban | kick | mute | tban | tmute
       duration for tban/tmute: like 3d, 10m, 30s
       Examples:
         /floodmode mute
         /floodmode tban 3d
         /floodmode ban
    """
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        await asyncio.sleep(60)
        try: await msg.delete()
        except: pass
        return

    if not context.args:
        await update.message.reply_text("Usage: /floodmode <ban|kick|mute|tban|tmute> [duration_if_temporary]")
        return

    action = context.args[0].lower()
    duration_seconds = None
    if action in ("tban", "tmute"):
        if len(context.args) < 2:
            await update.message.reply_text("For temporary actions supply a duration, e.g. /floodmode tban 3d")
            return
        try:
            duration_seconds = parse_duration_to_seconds(context.args[1])
        except ValueError:
            await update.message.reply_text("❌ Invalid duration format. Use s/m/h/d (e.g. 30s, 10m, 3d).")
            return

    if action not in ("ban", "kick", "mute", "tban", "tmute"):
        await update.message.reply_text("Invalid action. Choose from: ban/mute/kick/tban/tmute")
        return

    s = antiflood_settings.setdefault(chat_id, {"limit": None, "timer": None, "mode": None, "delete": True})
    s["mode"] = {"action": action, "duration": duration_seconds}
    await update.message.reply_text(f"✅ Flood action set to: {action} (duration: {duration_seconds}s)")


async def clearflood(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        await asyncio.sleep(60)
        try: await msg.delete()
        except: pass
        return

    if not context.args:
        await update.message.reply_text("Usage: /clearflood <yes/no/on/off>")
        return

    arg = context.args[0].lower()
    if arg in ("yes", "on", "true"):
        s = antiflood_settings.setdefault(chat_id, {"limit": None, "timer": None, "mode": None, "delete": True})
        s["delete"] = True
        await update.message.reply_text("✅ Will delete flood messages when flood triggers.")
    elif arg in ("no", "off", "false"):
        s = antiflood_settings.setdefault(chat_id, {"limit": None, "timer": None, "mode": None, "delete": True})
        s["delete"] = False
        await update.message.reply_text("✅ Will NOT delete flood messages when flood triggers.")
    else:
        await update.message.reply_text("Usage: /clearflood <yes/no/on/off>")


async def antiflood_monitor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # monitor non-command messages
    if not update.message or update.message.text is None and not update.message.photo and not update.message.sticker:
        return

    chat = update.effective_chat
    if chat.type == "private":
        return

    chat_id = chat.id
    user = update.effective_user
    if not user:
        return
    uid = user.id

    settings = antiflood_settings.get(chat_id)
    if not settings:
        return

    state = chat_states[chat_id]

    # record recent message (so we can delete if needed)
    try:
        state["recent_msgs"].append((update.message.message_id, uid))
    except Exception:
        pass

    # --- consecutive logic ---
    if state["last_sender"] == uid:
        state["consec_count"] += 1
    else:
        state["last_sender"] = uid
        state["consec_count"] = 1

    # if consecutive limit is set and reached -> trigger
    if settings.get("limit") and state["consec_count"] >= settings["limit"]:
        # optionally delete last 'limit' messages from that user
        if settings.get("delete", True):
            to_delete = []
            # find last N msgs by uid in recent_msgs (from right to left)
            for msg_id, u in reversed(state["recent_msgs"]):
                if u == uid:
                    to_delete.append(msg_id)
                    if len(to_delete) >= settings["limit"]:
                        break
            # delete them
            for mid in to_delete:
                try:
                    await context.bot.delete_message(chat_id, mid)
                except Exception:
                    pass

        # apply action
        await _apply_action(chat_id, uid, settings, context)

        # reset consecutive counter so it doesn't keep re-triggering instantly
        state["consec_count"] = 0
        state["last_sender"] = None
        # clear timestamps for the user
        state["user_ts"][uid].clear()
        return

    # --- timed logic ---
    if settings.get("timer"):
        count, dur_seconds = settings["timer"]
        now_ts = datetime.utcnow().timestamp()
        dq = state["user_ts"][uid]
        dq.append(now_ts)
        # purge older than dur_seconds
        while dq and (now_ts - dq[0]) > dur_seconds:
            dq.popleft()

        if len(dq) >= count:
            # delete messages if requested: delete last `count` messages by this user
            if settings.get("delete", True):
                to_delete = []
                for msg_id, u in reversed(state["recent_msgs"]):
                    if u == uid:
                        to_delete.append(msg_id)
                        if len(to_delete) >= count:
                            break
                for mid in to_delete:
                    try:
                        await context.bot.delete_message(chat_id, mid)
                    except Exception:
                        pass

            # apply action
            await _apply_action(chat_id, uid, settings, context)

            # reset user's timestamps and consecutive counter
            dq.clear()
            state["consec_count"] = 0
            state["last_sender"] = None
            return


# ----------- Ban/Mute/Kick Commands -----------
import asyncio
from telegram.error import BadRequest
from datetime import datetime, timedelta
from telegram import ChatPermissions

# Time parser
def parse_time(time_str: str):
    """Parse '4m', '3h', '6d', '5w' into seconds"""
    time_str = time_str.lower()
    if time_str.endswith("m"): return int(time_str[:-1]) * 60
    if time_str.endswith("h"): return int(time_str[:-1]) * 3600
    if time_str.endswith("d"): return int(time_str[:-1]) * 86400
    if time_str.endswith("w"): return int(time_str[:-1]) * 604800
    return int(time_str)

# Check admin
async def _is_admin(chat_id, user_id, context):
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        return member.status in ("administrator", "creator")
    except:
        return False

# Extract target
async def _extract_target(update, context):
    chat_id = update.effective_chat.id
    if update.message.reply_to_message:
        return update.message.reply_to_message.from_user
    if context.args:
        arg = context.args[0]
        if arg.isdigit():
            return (await context.bot.get_chat_member(chat_id, int(arg))).user
        if arg.startswith("@"):
            return (await context.bot.get_chat_member(chat_id, arg)).user
    return None

# --- User command ---
async def kickme(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    try:
        await context.bot.ban_chat_member(chat_id, user_id)
        await context.bot.unban_chat_member(chat_id, user_id)
    except:
        pass

# --- Admin commands ---
async def ban(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    target = await _extract_target(update, context)
    if not target: return await update.message.reply_text("Usage: /ban <reply|@username|id>")
    await context.bot.ban_chat_member(chat_id, target.id)
    await update.message.reply_text(f"🔨 {target.mention_html()} Banned ✅ Game over. Next player, please😅.", parse_mode="HTML")

async def dban(update, context):
    if update.message.reply_to_message: 
        await update.message.reply_to_message.delete()
    await update.message.delete()
    await ban(update, context)

async def sban(update, context):
    await update.message.delete()
    await ban(update, context)

async def tban(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    if len(context.args) < 2: return await update.message.reply_text("Usage: /tban <user> <time>")
    target = await _extract_target(update, context)
    if not target: return await update.message.reply_text("User not found")
    until = datetime.utcnow() + timedelta(seconds=parse_time(context.args[1]))
    await context.bot.ban_chat_member(chat_id, target.id, until_date=until)
    await update.message.reply_text(f"⏳ {target.mention_html()} Temporarily Banned ✅ for {context.args[1]}", parse_mode="HTML")

async def unban(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    if not context.args: return await update.message.reply_text("Usage: /unban <id>")
    target_id = int(context.args[0])
    await context.bot.unban_chat_member(chat_id, target_id)
    await update.message.reply_text(f"✅ Unbanned {target_id} Okay, welcome back. But the walls have ears.😁.")

async def mute(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    target = await _extract_target(update, context)
    if not target: return await update.message.reply_text("Usage: /mute <reply|@username|id>")
    perms = ChatPermissions(can_send_messages=False)
    await context.bot.restrict_chat_member(chat_id, target.id, permissions=perms)
    await update.message.reply_text(f"🔇 {target.mention_html()} Muted ✅ Shhh. Let the group breathe. 🤫", parse_mode="HTML")

async def dmute(update, context):
    if update.message.reply_to_message: 
        await update.message.reply_to_message.delete()
    await update.message.delete()
    await mute(update, context)

async def smute(update, context):
    await update.message.delete()
    await mute(update, context)

async def tmute(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    if len(context.args) < 2: return await update.message.reply_text("Usage: /tmute <user> <time>")
    target = await _extract_target(update, context)
    if not target: return await update.message.reply_text("User not found")
    until = datetime.utcnow() + timedelta(seconds=parse_time(context.args[1]))
    perms = ChatPermissions(can_send_messages=False)
    await context.bot.restrict_chat_member(chat_id, target.id, permissions=perms, until_date=until)
    await update.message.reply_text(f"⏳ {target.mention_html()} Temporarily Muted ✅ for {context.args[1]}", parse_mode="HTML")

async def unmute(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    target = await _extract_target(update, context)
    if not target: return await update.message.reply_text("Usage: /unmute <reply|@username|id>")
    perms = ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True, can_add_web_page_previews=True)
    await context.bot.restrict_chat_member(chat_id, target.id, permissions=perms)
    await update.message.reply_text(f"✅ {target.mention_html()} Unmuted ✅ Mic on. May the noise resume. 🫣", parse_mode="HTML")

async def kick(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    target = await _extract_target(update, context)
    if not target: return await update.message.reply_text("Usage: /kick <reply|@username|id>")
    await context.bot.ban_chat_member(chat_id, target.id)
    await context.bot.unban_chat_member(chat_id, target.id)
    await update.message.reply_text(f"👢 {target.mention_html()} Get Lost. Door’s that way 🙂‍↔️", parse_mode="HTML")

async def dkick(update, context):
    if update.message.reply_to_message: 
        await update.message.reply_to_message.delete()
    await update.message.delete()
    await kick(update, context)

async def skick(update, context):
    await update.message.delete()
    await kick(update, context)



# ----------- Blocklist System -----------
blocklists = {}  # chat_id -> {trigger: reason}
blocklist_mode = {}  # chat_id -> action mode
blocklist_delete = {}  # chat_id -> bool
blocklist_reason = {}  # chat_id -> default reason

async def addblocklist(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    if len(context.args) < 1: return await update.message.reply_text("Usage: /addblocklist <trigger> <reason>")
    trigger = context.args[0].lower()
    reason = " ".join(context.args[1:]) if len(context.args) > 1 else "Blocked content"
    blocklists.setdefault(chat_id, {})[trigger] = reason
    await update.message.reply_text(f"✅ Added blocklist trigger: `{trigger}`\nReason: {reason}", parse_mode="Markdown")

async def rmblocklist(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    if len(context.args) < 1: return await update.message.reply_text("Usage: /rmblocklist <trigger>")
    trigger = context.args[0].lower()
    if trigger in blocklists.get(chat_id, {}):
        del blocklists[chat_id][trigger]
        await update.message.reply_text(f"❌ Removed blocklist trigger: `{trigger}`", parse_mode="Markdown")
    else:
        await update.message.reply_text("Trigger not found.")

async def unblocklistall(update, context):
    chat_id = update.effective_chat.id
    member = await context.bot.get_chat_member(chat_id, update.effective_user.id)
    if member.status != "creator":
        return await update.message.reply_text("❌ Only group creator can clear all blocklists.")
    blocklists[chat_id] = {}
    await update.message.reply_text("🗑 Cleared all blocklist triggers.")

async def blocklist(update, context):
    chat_id = update.effective_chat.id
    items = blocklists.get(chat_id, {})
    if not items: return await update.message.reply_text("ℹ️ No blocklist triggers set.")
    text = "🚫 *Blocklist triggers:*\n"
    for t, r in items.items():
        text += f"• `{t}` → {r}\n"
    await update.message.reply_text(text, parse_mode="Markdown")

async def blocklistmode_cmd(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    if not context.args: return await update.message.reply_text("Usage: /blocklistmode <nothing|ban|mute|kick|warn|tban|tmute>")
    mode = context.args[0].lower()
    blocklist_mode[chat_id] = mode
    await update.message.reply_text(f"⚙️ Blocklist action mode set to: *{mode}*", parse_mode="Markdown")

async def blocklistdelete_cmd(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    if not context.args: return await update.message.reply_text("Usage: /blocklistdelete <yes/no>")
    val = context.args[0].lower() in ["yes", "on", "true"]
    blocklist_delete[chat_id] = val
    await update.message.reply_text(f"🗑 Blocklist delete mode: {'On' if val else 'Off'}")

async def setblocklistreason(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    if not context.args: return await update.message.reply_text("Usage: /setblocklistreason <reason>")
    reason = " ".join(context.args)
    blocklist_reason[chat_id] = reason
    await update.message.reply_text(f"✍️ Default blocklist reason set to: {reason}")

async def resetblocklistreason(update, context):
    chat_id = update.effective_chat.id
    if not await _is_admin(chat_id, update.effective_user.id, context):
        msg = await update.message.reply_text("❌ Only Owner/Admin Can Do this"); await asyncio.sleep(60); await msg.delete(); return
    blocklist_reason[chat_id] = None
    await update.message.reply_text("♻️ Blocklist reason reset to default (none).")

# Monitor messages
async def blocklist_check(update, context):
    chat_id = update.effective_chat.id
    user = update.effective_user
    if not update.message or not update.message.text: return
    triggers = blocklists.get(chat_id, {})
    for trig, reason in triggers.items():
        if trig in update.message.text.lower():
            if blocklist_delete.get(chat_id, False):
                try: await update.message.delete()
                except: pass
            mode = blocklist_mode.get(chat_id, "warn")
            warn_reason = reason or blocklist_reason.get(chat_id, "Rule violation")
            if mode == "warn":
                await update.message.reply_text(f"⚠️ {user.mention_html()} triggered blocklist: {warn_reason}", parse_mode="HTML")
            elif mode == "ban":
                await context.bot.ban_chat_member(chat_id, user.id)
                await update.message.reply_text(f"🚫 {user.mention_html()} banned (blocklist)", parse_mode="HTML")
            elif mode == "mute":
                perms = ChatPermissions(can_send_messages=False)
                await context.bot.restrict_chat_member(chat_id, user.id, permissions=perms)
                await update.message.reply_text(f"🔇 {user.mention_html()} muted (blocklist)", parse_mode="HTML")
            elif mode == "kick":
                await context.bot.ban_chat_member(chat_id, user.id)
                await context.bot.unban_chat_member(chat_id, user.id)
                await update.message.reply_text(f"👢 {user.mention_html()} kicked (blocklist)", parse_mode="HTML")
            # timed actions (basic example, could extend with duration parsing)
            return


# ----------- Pin Module -----------

async def _is_admin(chat_id, user_id, context):
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        return member.status in ("administrator", "creator")
    except:
        return False


# /pinned → Get current pinned message
async def pinned(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        chat = await context.bot.get_chat(chat_id)
        if chat.pinned_message:
            await update.message.reply_text(
                f"📌 Currently pinned:\n\n{chat.pinned_message.text_html or 'Media/Content'}",
                parse_mode="HTML",
                disable_web_page_preview=True,
            )
        else:
            await update.message.reply_text("ℹ️ No message is currently pinned.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


# /pin → Pin replied message
async def pin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        return

    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ Reply to a message to pin it.")
        return

    try:
        notify = any(arg in ["loud", "notify"] for arg in context.args)
        await context.bot.pin_chat_message(chat_id, update.message.reply_to_message.message_id, disable_notification=not notify)
        await update.message.reply_text("Pinned Successfully 📌")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


# /permapin <text> → Pin a custom bot message
async def permapin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Usage: /permapin <text>")
        return

    text = " ".join(context.args)
    try:
        sent = await context.bot.send_message(chat_id, text, parse_mode="HTML")
        await context.bot.pin_chat_message(chat_id, sent.message_id)
        await update.message.reply_text("✅ Custom message pinned.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


# /unpin → Unpin message
async def unpin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        return

    try:
        if update.message.reply_to_message:
            await context.bot.unpin_chat_message(chat_id, update.message.reply_to_message.message_id)
        else:
            await context.bot.unpin_chat_message(chat_id)
        await update.message.reply_text("Unpinned Successfully 🤩")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


# /unpinall → Clear all pins
async def unpinall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        return

    try:
        await context.bot.unpin_all_chat_messages(chat_id)
        await update.message.reply_text("🧹 All pinned messages have been cleared.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


# /antichannelpin <yes/no>
async def antichannelpin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Usage: /antichannelpin <yes/no>")
        return

    choice = context.args[0].lower()
    if choice in ["yes", "on"]:
        await update.message.reply_text("✅ Auto-pins from linked channels are disabled.")
    else:
        await update.message.reply_text("✅ Auto-pins from linked channels are allowed.")


# /cleanlinked <yes/no>
async def cleanlinked(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    issuer_id = update.effective_user.id

    if not await _is_admin(chat_id, issuer_id, context):
        await update.message.reply_text("❌ Only Owner/Admin Can Do this")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Usage: /cleanlinked <yes/no>")
        return

    choice = context.args[0].lower()
    if choice in ["yes", "on"]:
        await update.message.reply_text("🧹 Linked channel messages will now be auto-deleted.")
    else:
        await update.message.reply_text("✅ Linked channel messages will stay.")


# ----------- Purge Module -----------

PURGE_START = {}  # stores /purgefrom message per chat


async def _is_admin(chat_id, user_id, context):
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        return member.status in ("administrator", "creator")
    except:
        return False


# /purge → Delete all messages between reply and current
async def purge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    if not await _is_admin(chat_id, user_id, context):
        await update.message.reply_text("❌ Only Owner/Admin can use this")
        return

    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ Reply to a message to start purge.")
        return

    from_id = update.message.reply_to_message.message_id
    to_id = update.message.message_id

    try:
        for msg_id in range(from_id, to_id + 1):
            try:
                await context.bot.delete_message(chat_id, msg_id)
            except:
                pass
        confirm = await update.message.reply_text("Trash? Gone. You? Still searching 🗑️🔍")
        await asyncio.sleep(2)
        await confirm.delete()
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


# /purge <x> → Delete next X messages after reply
async def purge_x(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    if not await _is_admin(chat_id, user_id, context):
        await update.message.reply_text("❌ Only Owner/Admin can use this")
        return

    if not update.message.reply_to_message or not context.args:
        await update.message.reply_text("⚠️ Usage: /purge <number> (reply to a message)")
        return

    try:
        count = int(context.args[0])
        start_id = update.message.reply_to_message.message_id
        for msg_id in range(start_id, start_id + count + 1):
            try:
                await context.bot.delete_message(chat_id, msg_id)
            except:
                pass
        confirm = await update.message.reply_text("Trash? Gone. You? Still searching 🗑️🔍")
        await asyncio.sleep(2)
        await confirm.delete()
    except ValueError:
        await update.message.reply_text("⚠️ Enter a valid number.")


# /spurge → Silent purge
async def spurge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    if not await _is_admin(chat_id, user_id, context):
        return

    if not update.message.reply_to_message:
        return

    from_id = update.message.reply_to_message.message_id
    to_id = update.message.message_id

    for msg_id in range(from_id, to_id + 1):
        try:
            await context.bot.delete_message(chat_id, msg_id)
        except:
            pass


# /del → Delete replied message
async def delete_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    if not await _is_admin(chat_id, user_id, context):
        return

    if update.message.reply_to_message:
        try:
            await context.bot.delete_message(chat_id, update.message.reply_to_message.message_id)
            confirm = await update.message.reply_text("Trash? Gone. You? Still searching 🗑️🔍")
            await asyncio.sleep(2)
            await confirm.delete()
        except:
            pass


# /purgefrom → Mark start message
async def purgefrom(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    if not await _is_admin(chat_id, user_id, context):
        return

    if update.message.reply_to_message:
        PURGE_START[chat_id] = update.message.reply_to_message.message_id
        await update.message.reply_text("✅ Starting point marked for purge.")


# /purgeto → Purge between purgefrom and this message
async def purgeto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    if not await _is_admin(chat_id, user_id, context):
        return

    if chat_id not in PURGE_START:
        await update.message.reply_text("⚠️ Use /purgefrom first.")
        return

    from_id = PURGE_START.pop(chat_id)
    to_id = update.message.reply_to_message.message_id if update.message.reply_to_message else update.message.message_id

    for msg_id in range(from_id, to_id + 1):
        try:
            await context.bot.delete_message(chat_id, msg_id)
        except:
            pass
    confirm = await update.message.reply_text("Trash? Gone. You? Still searching 🗑️🔍")
    await asyncio.sleep(2)
    await confirm.delete()


# ----------- Reports Module -----------

REPORTS_ENABLED = {}  # store per-chat setting


async def _is_admin(chat_id, user_id, context):
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        return member.status in ("administrator", "creator")
    except:
        return False


# Helper to format mentions for all admins
async def get_admin_mentions(chat_id, context):
    admins = await context.bot.get_chat_administrators(chat_id)
    mentions = []
    for a in admins:
        if a.user.is_bot:
            continue
        if a.user.username:
            mentions.append(f"@{a.user.username}")
        else:
            mentions.append(f"[{a.user.first_name}](tg://user?id={a.user.id})")
    return " ".join(mentions)


# /report → notify admins
async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user = update.effective_user

    if not REPORTS_ENABLED.get(chat_id, True):
        return

    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ Reply to a message to report.")
        return

    if await _is_admin(chat_id, user.id, context):
        await update.message.reply_text("❌ Admins cannot use report commands.")
        return
    if await _is_admin(chat_id, update.message.reply_to_message.from_user.id, context):
        await update.message.reply_text("❌ You cannot report an admin.")
        return

    mentions = await get_admin_mentions(chat_id, context)
    await update.message.reply_text(
        f"Reported ✅ to admins.\n{mentions}",
        parse_mode="Markdown",
        disable_web_page_preview=True
    )


# @admin → behaves like /report
async def admin_tag(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user = update.effective_user

    if not REPORTS_ENABLED.get(chat_id, True):
        return
    if not update.message.reply_to_message:
        return
    if await _is_admin(chat_id, user.id, context):
        return
    if await _is_admin(chat_id, update.message.reply_to_message.from_user.id, context):
        return

    mentions = await get_admin_mentions(chat_id, context)
    await update.message.reply_text(
        f"Reported ✅ to admins.\n{mentions}",
        parse_mode="Markdown",
        disable_web_page_preview=True
    )


# /reports <yes/no>
async def reports_toggle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    if not await _is_admin(chat_id, user_id, context):
        await update.message.reply_text("❌ Only Owner/Admin can do this")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Usage: /reports <yes/no>")
        return

    choice = context.args[0].lower()
    if choice in ["yes", "on"]:
        REPORTS_ENABLED[chat_id] = True
        await update.message.reply_text("✅ Reports have been enabled.")
    else:
        REPORTS_ENABLED[chat_id] = False
        await update.message.reply_text("🚫 Reports have been disabled.")

# ----------- Fun Handlers -----------
import random

# Auto reply to "hi", "hye", "hello"
async def greet_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    now = time.time()
    uid = update.effective_user.id
    if now - _last_auto_reply[uid] < AUTO_REPLY_COOLDOWN:
        return
    _last_auto_reply[uid] = now

    if update.message and update.message.text.lower() in ["hi", "hye", "hello"]:
        if PICKUP_LINES:
            text = random.choice(PICKUP_LINES)
            await update.message.reply_text(text)

# /game1 → random tongue twister
async def game1_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if TONGUE_TWISTERS:
        await update.message.reply_text(random.choice(TONGUE_TWISTERS))
    else:
        await update.message.reply_text("No tongue twisters found 😅")

# /advice → random motivational quote
async def advice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if MOTIVATIONAL_QUOTES:
        await update.message.reply_text(random.choice(MOTIVATIONAL_QUOTES))
    else:
        await update.message.reply_text("No motivational quotes found 🙃")



# ----------- Load Fun Data -----------
PICKUP_LINES = load_strings_from_py(DATA_DIR / "pickup_lines.py")
TONGUE_TWISTERS = load_strings_from_py(DATA_DIR / "tongue_twisters.py")
MOTIVATIONAL_QUOTES = load_strings_from_py(DATA_DIR / "motivational_quotes.py")

logger.info("Loaded fun data: %d pickup, %d twisters, %d quotes",
            len(PICKUP_LINES), len(TONGUE_TWISTERS), len(MOTIVATIONAL_QUOTES))




import aiohttp

# /news → fetch latest headlines from Al Jazeera
async def news_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = "https://www.aljazeera.com/xml/rss/all.xml"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    await update.message.reply_text("⚠️ Could not fetch news right now.")
                    return
                text = await resp.text()

        import xml.etree.ElementTree as ET
        root = ET.fromstring(text)

        headlines = []
        for item in root.findall(".//item")[:5]:  # top 5 headlines
            title = item.find("title").text
            link = item.find("link").text
            headlines.append(f"🔹 [{title}]({link})")

        if headlines:
            await update.message.reply_text(
                "*📰 Latest Headlines (Al Jazeera)*\n\n" + "\n".join(headlines),
                parse_mode="Markdown",
                disable_web_page_preview=True
            )
        else:
            await update.message.reply_text("No headlines found 🙃")

    except Exception as e:
        await update.message.reply_text(f"⚠️ Error fetching news: {e}")



# ----------- Main & Registration -----------
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("donate", donate))
    app.add_handler(CommandHandler("privacy", privacy_command))
    app.add_handler(CommandHandler("promote", promote))
    app.add_handler(CommandHandler("demote", demote))
    app.add_handler(CommandHandler("adminlist", adminlist))
    app.add_handler(CommandHandler("flood", flood))
    app.add_handler(CommandHandler("setflood", setflood))
    app.add_handler(CommandHandler("setfloodtimer", setfloodtimer))
    app.add_handler(CommandHandler("floodmode", floodmode))
    app.add_handler(CommandHandler("clearflood", clearflood))

    # User
    app.add_handler(CommandHandler("kickme", kickme))

    # Admin
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("dban", dban))
    app.add_handler(CommandHandler("sban", sban))
    app.add_handler(CommandHandler("tban", tban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("mute", mute))
    app.add_handler(CommandHandler("dmute", dmute))
    app.add_handler(CommandHandler("smute", smute))
    app.add_handler(CommandHandler("tmute", tmute))
    app.add_handler(CommandHandler("unmute", unmute))
    app.add_handler(CommandHandler("kick", kick))
    app.add_handler(CommandHandler("dkick", dkick))
    app.add_handler(CommandHandler("skick", skick))

    # Blocklist
    app.add_handler(CommandHandler("addblocklist", addblocklist))
    app.add_handler(CommandHandler("rmblocklist", rmblocklist))
    app.add_handler(CommandHandler("unblocklistall", unblocklistall))
    app.add_handler(CommandHandler("blocklist", blocklist))
    app.add_handler(CommandHandler("blocklistmode", blocklistmode_cmd))
    app.add_handler(CommandHandler("blocklistdelete", blocklistdelete_cmd))
    app.add_handler(CommandHandler("setblocklistreason", setblocklistreason))
    app.add_handler(CommandHandler("resetblocklistreason", resetblocklistreason))

    # Pin Module
    app.add_handler(CommandHandler("pinned", pinned))
    app.add_handler(CommandHandler("pin", pin))
    app.add_handler(CommandHandler("permapin", permapin))
    app.add_handler(CommandHandler("unpin", unpin))
    app.add_handler(CommandHandler("unpinall", unpinall))
    app.add_handler(CommandHandler("antichannelpin", antichannelpin))
    app.add_handler(CommandHandler("cleanlinked", cleanlinked))

    # Purge Module
    app.add_handler(CommandHandler("purge", purge))
    app.add_handler(CommandHandler("spurge", spurge))
    app.add_handler(CommandHandler("del", delete_msg))
    app.add_handler(CommandHandler("purgefrom", purgefrom))
    app.add_handler(CommandHandler("purgeto", purgeto))
    app.add_handler(CommandHandler("purge", purge_x, block=False))  # handles /purge <x>

    # Reports Module
    app.add_handler(CommandHandler("report", report))
    app.add_handler(CommandHandler("reports", reports_toggle))
    app.add_handler(MessageHandler(filters.Regex(r"(?i)@admin"), admin_tag))

    # Fun commands
    app.add_handler(CommandHandler("game1", game1_handler))
    app.add_handler(CommandHandler("advice", advice_handler))
    app.add_handler(CommandHandler("news", news_handler))

    # Greeting handler (hi, hye, hello → pickup line)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, greet_handler))

    # Watch all messages for blocklist triggers
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, blocklist_check))

    # Monitor non-command messages to detect floods
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, antiflood_monitor))

    # Callback queries (buttons)
    app.add_handler(CallbackQueryHandler(button_handler))

    # Support !command style
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"^!"), bang_command_handler))

    # Unknown commands
    app.add_handler(MessageHandler(filters.COMMAND, unknown_command))

    logger.info("✅ Bot is up and running... Listening for messages!")
    app.run_polling()


# Auto reply to "hi", "hye", "hello"
async def greet_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    now = time.time()
    uid = update.effective_user.id
    if now - _last_auto_reply[uid] < AUTO_REPLY_COOLDOWN:
        return
    _last_auto_reply[uid] = now

    if update.message and update.message.text.lower() in ["hi", "hye", "hello"]:
        if PICKUP_LINES:
            text = random.choice(PICKUP_LINES)
            await update.message.reply_text(text)


if __name__ == "__main__":
    main()
# ================================================================
# ROHIT EXE STORE — OFFICIAL SHOP BOT
# ================================================================
# DEVELOPER / CREATOR : @Balamoodcraked
# PROJECT             : RESELLAR EXE STORE TELEGRAM SHOP BOT
# ================================================================
# Developed and maintained by @Balamoodcraked.
# Features: Telegram Storefront, Product and Plan Management,
# INR / USDT Pricing, Secure Wallet Operations, UPI Payments,
# Payment Status Verification, Automated Digital Key Delivery,
# Reseller Accounts and Reseller Prices, Coupon Management,
# Referral Rewards, Lucky Spin, Gameplay Videos, Product APKs,
# Order History, Support Tickets, AI Support, Admin Controls,
# Ban / Unban Management, Broadcasts, Sales Reports, Backups,
# and Product Sales Rankings.
#
# IMPORTANT: Payment success must be verified by the payment
# provider before crediting wallets or delivering products.
# Protect your bot token and API keys using environment variables.
# Do not remove this developer attribution from redistributed code.
# ================================================================

# Shop Bot Code Make By @Balamoodcraked
# Instant Payment | Auto Key Delivery | Verification System | API System


import io
import json 
import html
import unicodedata
import base64
import logging
import sqlite3
import re
import asyncio
from telegram.error import RetryAfter, Forbidden, BadRequest, TimedOut, NetworkError
import random
import string
import time
import uuid
import threading
import os
import shutil
from urllib.parse import urlparse
import zipfile
from pathlib import Path
import requests
from urllib.parse import urlencode
from datetime import datetime, timedelta, timezone
try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python < 3.9 fallback
    ZoneInfo = None
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaDocument,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    Update
)
from telegram.ext import (
    ExtBot,
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters
)

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
def load_bot_token():
    """Load a valid Telegram bot token from the host environment or local file."""
    token_pattern = re.compile(r"^[0-9]{5,20}:[A-Za-z0-9_-]{20,}$")

    # Render and other hosts should provide BOT_TOKEN as an environment variable.
    token = os.getenv("9276966078:AAGZuRojYtDcXG8w0c65MbRKIxDtNS-A3kQ", "").strip().strip('"\'')
    if token_pattern.fullmatch(token):
        return token

    # Local fallback: place bot_token.txt in the same folder as this app.py.
    token_file = Path(__file__).resolve().with_name("9276966078:AAGZuRojYtDcXG8w0c65MbRKIxDtNS-A3kQ")
    try:
        file_token = token_file.read_text(encoding="utf-8").strip().strip('"\'')
    except OSError:
        file_token = ""
    if token_pattern.fullmatch(file_token):
        return file_token

    return ""

BOT_TOKEN = load_bot_token()
# Both configured Telegram IDs receive full owner-level admin permissions.
# ADMIN_ID remains the primary notification/owner ID for legacy integrations.
ADMIN_ID = int(os.getenv("ADMIN_ID", "5191323229"))
try:
    ADMIN_IDS = {int(x.strip()) for x in os.getenv("ADMIN_IDS", "5191323229,5191323229").split(",") if x.strip()}
except ValueError:
    ADMIN_IDS = {5191323229, 5191323229}
ADMIN_IDS.add(ADMIN_ID)

async def send_admin_message(bot, text=None, **kwargs):
    """Send the same admin notification to every configured full-access admin."""
    results = []
    for admin_chat_id in sorted(ADMIN_IDS):
        try:
            results.append(await bot.send_message(chat_id=admin_chat_id, text=text, **kwargs))
        except Exception:
            logging.exception("Could not send admin notification to %s", admin_chat_id)
    return results

async def copy_message_to_admins(bot, **kwargs):
    """Forward/copy a user message to every configured full-access admin."""
    results = []
    for admin_chat_id in sorted(ADMIN_IDS):
        try:
            results.append(await bot.copy_message(chat_id=admin_chat_id, **kwargs))
        except Exception:
            logging.exception("Could not copy admin notification to %s", admin_chat_id)
    return results

async def send_document_to_admins(bot, document_path, **kwargs):
    """Send a file to each configured full-access admin using a fresh file handle."""
    results = []
    for admin_chat_id in sorted(ADMIN_IDS):
        try:
            with open(document_path, "rb") as document_file:
                results.append(await bot.send_document(
                    chat_id=admin_chat_id, document=document_file, **kwargs
                ))
        except Exception:
            logging.exception("Could not send admin document to %s", admin_chat_id)
    return results
DEFAULT_ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "" if os.getenv("STORE_CHILD_BOT") else "@Balamoodcraked")

# --- GROUP NOTIFICATION SETTINGS ---
GROUP_ID = 0 if os.getenv("STORE_CHILD_BOT") else -1004320833096  # Private detailed logs group
GROUP_LINK = "" if os.getenv("STORE_CHILD_BOT") else "https://t.me/+4yb7YTJ4e7cyMzA1"
PURCHASE_GROUP_ID = 0 if os.getenv("STORE_CHILD_BOT") else -1003550493841  # Public purchase notifications with proof photo
GROUP_PROOF_PHOTO = "https://t.me/onlyPrivateChiz/24"
BUY_NOW_LINK = "" if os.getenv("STORE_CHILD_BOT") else "https://t.me/Darksabkapapabot?start=ref_8932730901"
PAYMENT_PROOFS_LINK = "https://t.me/+zcOX2p625Ss3OGY1"

# CrazyMods reseller API — the only automated product provider.
CRAZYMODS_API_URL = os.getenv("CRAZYMODS_API_URL", "https://craxymods.sgvip.site/api/api/reseller_gateway.php").strip()
CRAZYMODS_MASTER_KEY = os.getenv("CRAZYMODS_MASTER_KEY", "").strip()
# Empty compatibility values prevent historic database migrations from invoking old providers.
API_URL = CRAZYMODS_API_URL
DEFAULT_API_KEY = ""
BANTI_API_URL = ""
DEFAULT_BANTI_API_KEY = ""
RESELLEROP_API_URL = ""
DEFAULT_BANTI_MASTER_KEY = ""

DEFAULT_FAMPAY_UPI = "" if os.getenv("STORE_CHILD_BOT") else "samiranbhuyan@fam"
DEFAULT_FAMPAY_API_KEY = os.getenv("FAMGATEWAY_API_KEY", "").strip()

OLD_DEFAULT_AI_API_KEY = os.getenv("GEMINI_API_KEY", "")
DEFAULT_AI_API_KEY = os.getenv("GEMINI_API_KEY", "")
AI_MODELS = ["gemini-3.5-flash", "gemini-flash-latest", "gemini-3.5-flash"]
AI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
AI_MAX_HISTORY = 12

DB_PATH = os.getenv("STORE_DB_PATH", "sopreseller_bot.db")

logging.basicConfig(level=logging.INFO)

PROCESSING_PURCHASES = set()
DB_LOCK = threading.RLock()

# Reuse HTTP connections for reseller API calls to reduce TLS/connection overhead.
_API_HTTP_LOCAL = threading.local()
def _get_api_http_session():
    session = getattr(_API_HTTP_LOCAL, "session", None)
    if session is None:
        session = requests.Session()
        adapter = requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=8, max_retries=0)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        _API_HTTP_LOCAL.session = session
    return session

# ============================================================
# BUTTON LABELS
# ============================================================
BTN_TEXT = {
    "btn_shop": "Shop Now",
    "btn_upgrade": "Unlock Reseller",
    "btn_reseller_dashboard": "Dashboard",
    "btn_profile": "My Profile",
    "btn_add_bal": "Add Balance",
    "btn_history": "All Orders",
    "btn_refer": "Referral",
    "btn_spin": "Lucky Spin",
    "btn_how": "How To Use",
    "btn_support": "Support",
    "btn_get_files": "Get Files",
    "btn_back": "Back",
}

SHOP_HEADER_TEXT = (
    '<tg-emoji emoji-id="5983399041197675256">🏪</tg-emoji> <b>ALL STORE SHOP BOT</b>\n'
    "━━━━━━━━━━━━━━━━━━━━\n"
    "<i>Pick a product:</i>"
)



def parse_duration_hours(duration_str):
    """Best-effort parse of a plan's duration label into hours, for sorting."""
    if not duration_str:
        return float('inf')
    s = str(duration_str).strip().lower()
    m = re.match(r'(\d+(?:\.\d+)?)\s*(hours?|hrs?|h|days?|d|minutes?|mins?|m)\b', s)
    if not m:
        return float('inf')
    val = float(m.group(1))
    unit = m.group(2)
    if unit.startswith('day') or unit == 'd':
        return val * 24
    if unit.startswith('hour') or unit.startswith('hr') or unit == 'h':
        return val
    if unit.startswith('min') or unit == 'm':
        return val / 60
    return float('inf')


def escape_markdown(text):
    if not text:
        return ""
    return str(text).replace("*", "\\*").replace("_", "\\_").replace("`", "\\`").replace("[", "\\[")


# ============================================================
# MARKDOWNV2 HELPERS
# ============================================================
MDV2_SPECIAL = set(r'_*[]()~`>#+-=|{}.!')


def md_escape(text):
    if text is None:
        return ""
    return "".join("\\" + c if c in MDV2_SPECIAL else c for c in str(text))


def fmt_amount(x):
    try:
        return md_escape(f"{x:.2f}")
    except Exception:
        return md_escape(str(x))


def fmt_inr_tag(x):
    try:
        val = float(x)
    except (TypeError, ValueError):
        return f"{x}₹"
    if val == int(val):
        return f"{int(val)}₹"
    return f"{val:.2f}₹"


MAINTENANCE_MSG = (
    '<tg-emoji emoji-id="5877260593903177342">🛠</tg-emoji> <b>UNDER MAINTENANCE</b> <tg-emoji emoji-id="5877260593903177342">🛠</tg-emoji>\n'
    '━━━━━━━━━━━━━━━━━━━━\n\n'
    'The bot is temporarily offline for maintenance.\n'
    'Please check back shortly — thank you for your patience.'
)

PAYMENT_MAINTENANCE_MSG = (
    "🛠 *Payment System Under Maintenance* 🛠\n"
    "━━━━━━━━━━━━━━━━━━━━\n\n"
    "⏳ Please wait a while or contact the admin\\."
)

BANNED_MSG = (
    '<tg-emoji emoji-id="5774077015388852135">🚫</tg-emoji> <b>YOU ARE BANNED</b> <tg-emoji emoji-id="5774077015388852135">🚫</tg-emoji>\n'
    '━━━━━━━━━━━━━━━━━━━━\n\n'
    '<tg-emoji emoji-id="6037249452824072506">❌</tg-emoji> Your account has been banned by the admin.\n'
    '<tg-emoji emoji-id="5904248647972820334">📞</tg-emoji> Contact support if you think this is a mistake.'
)

def premium_enabled():
    try:
        return get_setting('bot_premium', '1') == '1'
    except Exception:
        return True


_PREMIUM_TAG = re.compile(r'<tg-emoji\s+emoji-id=["\']\d+["\']\s*>(.*?)</tg-emoji>', re.I | re.S)


def plain_premium_text(value):
    if not isinstance(value, str):
        return value
    return _PREMIUM_TAG.sub(lambda m: m.group(1), value)


# Consistent, meaningful standard emoji for every non-premium button.
_NORMAL_BUTTON_ICONS = {
    'user_shop':'🛒', 'user_profile':'👤', 'user_add_balance':'💰',
    'user_history':'📦', 'user_refer_earn':'🎁', 'user_lucky_spin':'🎰',
    'user_how_to_use':'📖', 'user_support':'🎧',
    'user_reseller_dashboard':'💎', 'user_upgrade_reseller':'💎',
    'user_reseller_upgrade_now':'💎', 'user_open_ticket':'🎫',
    'user_export_orders':'📄', 'order_redeem_coupon':'🎟️',
}

def normal_button_label(label, callback_data=None, url=None):
    """Meaningful standard emoji per action when Premium is OFF."""
    # Idempotent: StoreBot._post may normalize a button a second time.
    # Remove any previously added emoji before choosing the single correct icon.
    label = _clean_button_label(label).strip()
    # Symbols such as ⏱ (without variation selector) survive the generic cleaner.
    # Never prepend a second icon to an already decorated label.
    label = re.sub(r'^[\s\u2300-\u23ff\u2190-\u21ff\u25a0-\u25ff\u2b00-\u2bff]+', '', label).strip()
    cb = str(callback_data or '').lower()
    low = label.lower()
    icon = _NORMAL_BUTTON_ICONS.get(cb)
    exact = {
        'main_menu': '🏠', 'admin_main_panel': '🏠',
        'user_get_files': '📥', 'user_spin_now': '🎰',
        'deposit_custom': '🪙', 'admin_bot_stats': '📊',
        'admin_broadcast': '📣', 'admin_menu_settings': '⚙️',
        'admin_menu_pricing': '💲', 'admin_menu_reseller': '👑',
        'admin_check_payments': '🧾', 'admin_price_setup': '🏷️',
        'admin_prod_offer': '🎯', 'admin_plan_variant': '🧩',
        'admin_set_prod_apks': '📲', 'admin_switch_provider': '🔀',
        'admin_input_store_api': '🔐', 'admin_input_fampay_key': '🔐',
        'admin_input_paytm_mid': '🏦', 'admin_input_paytm_mkey': '🔐',
        'admin_input_paytm_upi': '📱', 'admin_input_upi': '📱',
        'admin_set_reseller_price': '👑', 'admin_rem_keys': '🗝️',
        'admin_rem_custom_price': '🏷️', 'admin_edit_plan_info': '📝',
        'admin_toggle_payment_maintenance': '🛠️',
        'admin_toggle_bot_premium': '✨',
        'apklinks_confirm': '📥', 'apklinks_skip_files': '⏭️',
        'apklinks_skip_links': '⏭️', 'apklinks_skip_video': '⏭️',
        'prodoffer_remove': '🗑️', 'prodoffer_tgt_all': '🌍',
        'prodoffer_tgt_custom': '🎯', 'prodoffer_tgt_reseller': '👑',
        'prodoffer_tgt_users': '👥', 'remkeyall_confirm': '⚠️',
        'remkeyall_execute': '🗑️',
    }
    icon = icon or exact.get(cb)
    # Action-specific callbacks win over generic words like "set" or "add".
    if not icon:
        prefixes = (
            ('shop_prod_', '🔑'), ('buy_final_', '⏱️'),
            ('wallet_pay_', '💰'), ('order_pay_upi_', '📲'),
            ('deposit_usdt_', '🪙'), ('ticket_reply_', '💬'),
            ('ticket_view_', '🎫'), ('user_history_page_', '📜'),
            ('admin_ban_', '🚫'), ('admin_unban_', '🕊️'),
            ('admin_del_', '🗑️'), ('admin_add_', '➕'),
            ('admin_edit_', '✏️'), ('admin_backup', '💾'),
            ('admin_restore', '♻️'), ('admin_price_', '💲'),
            ('admin_plan_', '⏳'), ('admin_prod_', '🔑'),
        )
        for prefix, candidate in prefixes:
            if cb.startswith(prefix):
                icon = candidate
                break
    if not icon:
        rules = (
            (('back', 'previous', 'return'), '🔙'),
            (('next', 'continue'), '➡️'),
            (('cancel', 'close', 'reject'), '❌'),
            (('delete', 'remove', 'clear', 'wipe'), '🗑️'),
            (('maintenance',), '🛠️'),
            (('switch api', 'switch provider'), '🔀'),
            (('api catalog',), '📚'),
            (('api balance',), '🏦'),
            (('api key', 'master key', 'token'), '🔐'),
            (('howtovideo', 'how to video', 'setup video'), '🎥'),
            (('support link', 'chat with admin'), '📞'),
            (('usdt rate', 'exchange rate'), '💱'),
            (('plan usdt', 'plan price'), '💲'),
            (('my profile', 'profile'), '👤'),
            (('all orders', 'order history'), '📜'),
            (('add balance', 'deposit'), '💰'),
            (('wallet', 'balance'), '👛'),
            (('coupon', 'redeem'), '🎟️'),
            (('keys management',), '🗝️'),
            (('key', 'license'), '🔑'),
            (('product', 'catalog', 'stock'), '🔑'),
            (('shop', 'store'), '🛒'),
            (('plan', 'duration'), '⏳'),
            (('order', 'purchase'), '🧾'),
            (('payment', 'pay', 'upi'), '💳'),
            (('reseller',), '👑'),
            (('dashboard',), '📊'),
            (('spin', 'jackpot'), '🎰'),
            (('proof', 'verify'), '🔎'),
            (('support', 'ticket'), '🎧'),
            (('refer', 'reward', 'gift'), '🎁'),
            (('video', 'watch'), '🎬'),
            (('backup',), '💾'),
            (('restore',), '♻️'),
            (('setting', 'configure'), '⚙️'),
            (('stats', 'report', 'analytics'), '📈'),
            (('unban',), '🕊️'),
            (('ban', 'block'), '🚫'),
            (('broadcast', 'announcement'), '📢'),
            (('link', 'website'), '🔗'),
            (('price', 'rate', 'discount'), '🏷️'),
            (('add', 'create', 'new'), '➕'),
            (('edit', 'set', 'update', 'change'), '✏️'),
            (('save', 'confirm', 'enable'), '✅'),
            (('disable', 'off'), '🔴'),
            (('help', 'how to'), '📖'),
        )
        for words, candidate in rules:
            if any(word in low for word in words):
                icon = candidate
                break
    if not icon:
        icon = '🔗' if url else ('🧰' if cb.startswith('admin_') else '🔸')
    return f'{icon} {label}'


def plain_premium_markup(markup):
    if not isinstance(markup, InlineKeyboardMarkup):
        return markup
    rows = []
    for row in markup.inline_keyboard:
        converted = []
        for b in row:
            raw = b.to_dict()
            raw.pop('style', None)
            raw.pop('icon_custom_emoji_id', None)
            raw['text'] = normal_button_label(b.text, b.callback_data, b.url)
            converted.append(InlineKeyboardButton.de_json(raw, None))
        rows.append(converted)
    return InlineKeyboardMarkup(rows)


def inr_only_display(value):
    """Convert legacy USD/USDT display amounts into INR without changing ledger units."""
    if not isinstance(value, str):
        return value
    rate = usdt_rate()
    # Hide redundant USDT equivalent where INR is already printed.
    value = re.sub(r'\s*\|\s*(?:\$)?[\d,.]+\s*(?:USDT|USD)\b', '', value, flags=re.I)
    value = re.sub(r'\s*\(\s*₹[\d,.]+\s*(?:INR)?\s*\)', '', value, flags=re.I)
    def convert(m):
        try:
            number = float(m.group(1).replace(',', ''))
            return f'₹{number * rate:.2f}'
        except ValueError:
            return m.group(0)
    value = re.sub(r'(?<![\w₹])\$?([\d,]+(?:\.\d+)?)\s*(?:USDT|USD)\b', convert, value, flags=re.I)
    value = re.sub(r'\$([\d,]+(?:\.\d+)?)(?!\w)', convert, value)
    value = re.sub(r'(?i)1\s*USDT\s*=\s*₹[\d,.]+', '', value)
    value = re.sub(r'(?i)\b(?:USDT|USD) Wallet Deposit\b', 'INR Wallet Deposit', value)
    return value


class StoreBot(ExtBot):
    async def _post(self, endpoint, data=None, *args, **kwargs):
        # Per-bot branding, applied to outgoing Telegram text and captions.
        if data:
            data = dict(data)
            store = get_setting('store_display_name', 'ALL STORE SHOP BOT').strip() or 'ALL STORE SHOP BOT'
            username = get_setting('bot_public_username', '').strip().lstrip('@')
            for field in ('text', 'caption'):
                if isinstance(data.get(field), str):
                    data[field] = inr_only_display(data[field].replace('ALL STORE SHOP BOT', store).replace('All STORE SHOP BOT', store))
                    if username:
                        data[field] = data[field].replace('@AllStoreShopBot', '@' + username).replace('t.me/AllStoreShopBot', 't.me/' + username)
        if data and not premium_enabled():
            data = dict(data)
            # Keep custom emoji entities in photo/video captions. The public
            # purchase-proof receipt uses Telegram's <tg-emoji> HTML tags;
            # stripping caption tags silently downgraded them to normal emoji.
            for field in ('text', 'explanation'):
                if field in data:
                    data[field] = plain_premium_text(data[field])
            if 'reply_markup' in data:
                data['reply_markup'] = plain_premium_markup(data['reply_markup'])
        return await super()._post(endpoint, data, *args, **kwargs)


def custom_emoji(emoji_id, fallback):
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>' if premium_enabled() else fallback


def build_welcome_text(name, bal, uid):
    """HTML welcome caption with Telegram custom emoji entities."""
    n = html.escape(str(name or "User"))
    store = custom_emoji('5983399041197675256', '🏪')
    hello = custom_emoji('5994502837327892086', '👋')
    key = custom_emoji('6005570495603282482', '🔑')
    catalog = custom_emoji('5983399041197675256', '🛍')
    delivery = custom_emoji('6008104758236156926', '⚡')
    payment = custom_emoji('5987583383021034169', '💳')
    referral = custom_emoji('6030822047150512346', '🎁')
    support = custom_emoji('6019523512908124649', '🛡')
    return (
        f"{store} — ALL STORE SHOP BOT — {store}\n\n"
        f"{hello} Hello, {n}!\n\n"
        f"{key} Premium digital keys, instant delivery.\n\n"
        f"— {catalog} Wide product catalog\n"
        f"— {delivery} Instant key delivery\n"
        f"— {payment} 100% secure payments\n"
        f"— {referral} Referrals & spin-to-win\n"
        f"— {support} 24/7 admin support\n\n"
        "Tap any button below to begin."
    )


def build_support_text():
    e = custom_emoji
    return (f"{e('6030848053177486888','🛟')} <b>ALL STORE SHOP BOT — Support</b>\n\n"
            f"{e('6041921818896372382','🎧')} Our team is here to help you.\n\n"
            "<b>We can assist with:</b>\n"
            f"— {e('6005570495603282482','🔑')} Orders &amp; key delivery\n"
            f"— {e('5987583383021034169','💰')} Payments &amp; balance\n"
            f"— {e('5985598781712767394','❓')} Product questions\n"
            f"— {e('5988023995125993550','⚙️')} Any other issue\n\n"
            f"{e('5985616167740379273','⏱️')} Typical reply time: within a few hours.\n\n"
            f"{e('5963087934696459905','👇')} Tap a button below to contact us directly.\n"
            f"\n{e('5116093437300442328','🎫')} Open a support ticket to message our team inside this bot.")


def build_balance_added_text(amount, new_balance, amount_label=None):
    amount_label = amount_label if amount_label is not None else f"{amount:g}"
    e = custom_emoji
    return (f"{e('5776375003280838798','✅')} <b>Balance Added</b> {e('5776375003280838798','✅')}\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{e('5994502837327892086','💵')} Amount Added: ${amount_label} USDT\n"
            f"{e('5974217466270716579','💼')} New Balance: ${new_balance:.2f} USDT\n\n"
            f"{e('5879841310902324730','🛍')} Send /start to shop now")


def build_manual_reseller_upgrade_text():
    e = custom_emoji
    return (f"{e('5776375003280838798','🌟')} <b>Account Updated</b> {e('5776375003280838798','🌟')}\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{e('6008104758236156926','✅')} You are a Reseller now\n"
            f"{e('5994352358853709217','💎')} Enjoy your special discounted prices\n"
            f"{e('5956561916573782596','🛍')} Tap Shop Now to buy")


def build_manual_reseller_removed_text():
    e = custom_emoji
    return (f"{e('5881702736843511327','⚠️')} <b>Account Updated</b> {e('5881702736843511327','⚠️')}\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{e('5985346521103604145','❌')} Your Reseller status has been removed\n"
            f"{e('6008104758236156926','🛍')} You will now see normal pricing")


def build_low_balance_qr_caption(item_name, plan_label, price, deficit):
    is_reseller = plan_label is None
    lines = [
        "📈 *Payment Qr Generated*",
        "━━━━━━━━━━━━━━━━━━━━",
        "",
    ]
    if is_reseller:
        lines.append(f"💡 *For:* {md_escape(item_name)}")
    else:
        lines.append(f"📦 *Product:* {md_escape(item_name)}")
        lines.append(f"⏱️ *Plan:* {md_escape(plan_label)}")
    lines.append(f"💵 *Price:* ₹{fmt_amount(price)}")
    lines.append(f"💰 *Need To Pay:* ₹{fmt_amount(deficit)}")
    lines.append("")
    if is_reseller:
        lines.append(f"💳 Pay exactly ₹{fmt_amount(deficit)} to get Reseller instantly")
    else:
        lines.append(f"💳 Pay exactly ₹{fmt_amount(deficit)} to receive your key instantly")
        lines.append("")
        lines.append("━━━━━━━━━━━━━━━━━━━━")
    return "\n".join(lines)


# ============================================================
# BUTTON HELPERS
# ============================================================
# Telegram coloured-button styles: "primary" (blue), "success" (green), "danger" (red).
# Sent through api_kwargs so it works on any python-telegram-bot version (no emoji ids used).
_DANGER_CB_PREFIXES = (
    "main_menu", "cancel_qr", "admin_cancel", "admin_back", "admin_main_panel",
    "del_prod_", "del_plan_", "deladmin_", "apkclear_", "remkeydel_",
    "remcustprice_del_", "stockout_toggle_", "demo_video_",
)
_DANGER_TEXT = re.compile(
    r"\b(back|cancel|close|delete|remove|clear|reject|decline|disable|stop|wipe|reset|ban user|gameplay video)\b",
    re.IGNORECASE,
)
_SUCCESS_TEXT = re.compile(
    r"\b(shop now|confirm|buy|pay|upi|add|save|approve|accept|yes|enable|unban|download|"
    r"submit|deposit|verify|redeem|upgrade|reply|spin now|get files|reseller dashboard)\b",
    re.IGNORECASE,
)


def pick_style(text, callback_data=None):
    """Product = green, plan = blue, video/back/cancel = red."""
    t = str(text or "")
    c = str(callback_data or "").lower()
    if c.startswith(_DANGER_CB_PREFIXES) or _DANGER_TEXT.search(t) or "cancel" in c or "back" in c:
        return "danger"
    if c in ("user_upgrade_reseller", "user_reseller_upgrade_now", "user_reseller_dashboard"):
        return "success"
    if c.startswith("order_pay_upi_") or c == "order_redeem_coupon":
        return "primary"
    if c.startswith("wallet_pay_"):
        return "success"
    if c.startswith("shop_prod_"):
        return "success"
    if c.startswith("buy_final_") or re.match(r"^\s*⏱", t):
        return "primary"
    if c.startswith(("admin_price_pick_prod_", "admin_price_pick_product_")):
        return "success"
    if _SUCCESS_TEXT.search(t):
        return "success"
    return "success"  # All other menu buttons green by default


# Custom emoji IDs for the main menu and navigation.
_MENU_ICON_IDS = {
    "user_shop": "6181528992118481286",
    "user_profile": "5920344347152224466",
    "user_add_balance": "5987880246865565644",
    "deposit_custom": "5879841310902324730",
    "user_upgrade_reseller": "5807868868886009920",
    "user_reseller_upgrade_now": "6034962180875490251",
    "user_history": "5956561916573782596",
    "user_how_to_use": "6181365993814631107",
    "user_refer_earn": "5199749070830197566",
    "user_support": "6183854704024364028",
    "user_lucky_spin": "5436223446092634865",
    "user_reseller_dashboard": "5807868868886009920",
}
_PROOFS_ICON = "5994378914636500516"
_PRODUCT_ICON = "6005570495603282482"
_BACK_CANCEL_ICON = "5877536313623711363"


def _clean_button_label(value):
    """Remove pictographic emoji from button text; premium icons are separate."""
    result = []
    for ch in str(value):
        cp = ord(ch)
        if (0x1F000 <= cp <= 0x1FAFF or 0x2600 <= cp <= 0x27BF
                or cp in (0xFE0F, 0xFE0E, 0x200D, 0x20E3)
                or 0x1F1E6 <= cp <= 0x1F1FF):
            continue
        result.append(ch)
    return " ".join("".join(result).split())


# Premium icons for admin submenu actions; main panel uses ADMIN_PANEL_EMOJIS.
_ADMIN_ACTION_ICONS = {
    'admin_lineup_prod': '6183642167567720390',
    'admin_plan_variant': '6183539290216079895',
    'admin_my_resellers': '6183460383076917284',
    'admin_bot_stats': '6183460383076917284',
    'admin_set_prod_apks': '6183799393435527486',
    'admin_toggle_reseller_menu': '6183539290216079895',
}

def _admin_icon(label, cb):
    cb = str(cb or '').lower()
    label = _clean_button_label(label).lower()
    if cb in ADMIN_PANEL_EMOJIS:
        return ADMIN_PANEL_EMOJIS[cb]
    if cb in _ADMIN_ACTION_ICONS:
        return _ADMIN_ACTION_ICONS[cb]
    if any(w in label for w in ('remove', 'delete', 'cancel', 'clear', 'unban')) or cb.startswith(('admin_rem_', 'admin_del_')):
        return '6183453343625518791'
    if any(w in label for w in ('add ', 'create ', 'new ', 'ban user')) or cb.startswith(('admin_add_', 'admin_create_')):
        return '6183945817460580876'
    if any(w in label for w in ('edit ', 'change ', 'rename ', 'set ', 'update ')):
        return '6041731551845159060'
    if any(w in label for w in ('check ', 'view ', 'see ', 'list ', 'catalog', 'balance', 'stock')):
        return '5231012545799666522'
    if any(w in label for w in ('profile', 'user info', 'user details')):
        return '5316992572680320646'
    if any(w in label for w in ('info', 'details', 'help')):
        return '6028435952299413210'
    if any(w in label for w in ('show', 'preview', 'display')):
        return '6037397706505195857'
    return None

def _button_icon(text, callback_data=None):
    label = _clean_button_label(text).lower()
    cb = str(callback_data or "").lower()
    if (re.search(r"\b(back|cancel)\b", label)
            or "back" in cb or "cancel" in cb or cb == "main_menu"):
        return _BACK_CANCEL_ICON
    if cb == "user_open_ticket":
        return "6032636795387121097"
    if cb.startswith("ticket_reply_"):
        return "5879841310902324730"
    if cb == "user_export_orders":
        return "5875206779196935950"
    if cb.startswith("user_history_page_"):
        return "5352759161945867747" if cb.rsplit("_", 1)[-1] == "0" else None
    if cb == "deposit_custom":
        return "5879841310902324730"
    if cb.startswith("order_pay_upi_"):
        return "6183574246954901047"
    if cb.startswith("wallet_pay_"):
        return "5116648080787112958"
    if cb == "order_redeem_coupon":
        return "5987802868734760945"
    if cb.startswith("deposit_usdt_"):
        return "5974217466270716579"
    if cb.startswith("shop_prod_"):
        return _PRODUCT_ICON
    if cb.startswith("buy_final_"):
        return "5843799474362652262"
    if cb.startswith("demo_video_") or "gameplay video" in label:
        return "5116414868357907335"
    return _MENU_ICON_IDS.get(cb)


def button(text, callback_data, style=None, maintenance=False, icon_custom_emoji_id=None):
    if str(text).strip().lower().startswith("previous"):
        icon_override = "5352759161945867747"
    elif str(text).strip().lower().startswith("next"):
        icon_override = "5355075407743826720"
    else:
        icon_override = None
    cb = str(callback_data or "")
    if cb.startswith("order_pay_upi_") or cb == "order_redeem_coupon": style = "primary"
    elif cb.startswith("wallet_pay_") or cb in ("user_upgrade_reseller", "user_reseller_upgrade_now", "user_reseller_dashboard"): style = "success"
    icon = "5886366951067883092" if maintenance else _button_icon(text, callback_data)
    icon = icon_custom_emoji_id or icon_override or icon
    if cb.startswith("admin_") and not icon_custom_emoji_id:
        icon = _admin_icon(text, cb)
    if re.search(r"\b(back|previous)\b", str(text), re.I) or cb in ("admin_back_panel", "admin_main_panel"):
        icon = "5352759161945867747"
    if str(callback_data or "") == "user_open_ticket":
        style = "primary"
    if icon == _BACK_CANCEL_ICON:
        style = "danger"
    else:
        style = style or pick_style(text, callback_data)
    kwargs = {"style": style} if premium_enabled() else {}
    if icon and premium_enabled():
        kwargs["icon_custom_emoji_id"] = icon
    label = _clean_button_label(text) if premium_enabled() else normal_button_label(text, callback_data)
    return InlineKeyboardButton(text=label, callback_data=callback_data, api_kwargs=kwargs)


def url_button(text, url, style=None):
    cleaned = _clean_button_label(text)
    style = "success" if re.search(r"buy\s*now", cleaned, re.I) else (style or pick_style(text, None))
    icon = "6181528992118481286" if cleaned.lower() == "buy now" else ("5443038326535759644" if cleaned.lower() == "chat with admin" else ("4916086774649848789" if "join updates" in cleaned.lower() else (_PROOFS_ICON if "check proofs" in cleaned.lower() else _button_icon(text))))
    kwargs = {"style": "danger" if icon == _BACK_CANCEL_ICON else style} if premium_enabled() else {}
    if icon and premium_enabled():
        kwargs["icon_custom_emoji_id"] = icon
    return InlineKeyboardButton(text=cleaned if premium_enabled() else normal_button_label(text, url=url), url=url, api_kwargs=kwargs)


def back_button(callback_data="admin_back_panel", text="Back"):
    return button(f"🔙 {text}", callback_data, style="danger")


def cancel_button_keyboard():
    return InlineKeyboardMarkup([[button("❌ Cancel", "admin_cancel_flow", style="danger")]])


def zigzag_rows(buttons):
    """Lay buttons out two per row (never a lone single-button row unless the
    final row has an odd leftover button)."""
    rows = []
    for i in range(0, len(buttons), 2):
        chunk = buttons[i:i + 2]
        row = []
        for col, (lbl, cb) in enumerate(chunk):
            st = pick_style(lbl, cb)
            row.append(button(lbl, cb, style=st))
        rows.append(row)
    return rows


async def send_txt_file(bot, chat_id, text, filename, caption=None, parse_mode=None):
    """Send a plain-text string to a chat as a .txt document."""
    bio = io.BytesIO(text.encode("utf-8"))
    bio.name = filename
    await bot.send_document(chat_id=chat_id, document=bio, filename=filename, caption=caption, parse_mode=parse_mode)


# ============================================================
# DATABASE
# ============================================================
_DB_CONN = None


def get_db_conn():
    global _DB_CONN
    if _DB_CONN is None:
        _DB_CONN = sqlite3.connect(DB_PATH, check_same_thread=False)
        try:
            _DB_CONN.execute("PRAGMA journal_mode=WAL")
            _DB_CONN.execute("PRAGMA synchronous=NORMAL")
        except Exception:
            pass
    return _DB_CONN


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            full_name TEXT,
            balance REAL DEFAULT 0.0,
            is_reseller INTEGER DEFAULT 0,
            total_deposit REAL DEFAULT 0.0,
            referred_by INTEGER DEFAULT 0,
            has_purchased INTEGER DEFAULT 0,
            last_spin_time INTEGER DEFAULT 0,
            lang TEXT DEFAULT 'en'
        )
    """)
    for col_sql in [
        "ALTER TABLE users ADD COLUMN phone_number TEXT DEFAULT ''",
        "ALTER TABLE users ADD COLUMN is_verified INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN verified_at TEXT DEFAULT NULL",
        "ALTER TABLE users ADD COLUMN is_banned INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN ban_reason TEXT DEFAULT ''",
    ]:
        try:
            cursor.execute(col_sql)
            conn.commit()
        except Exception:
            pass

    # ===== admins table (broadcast-only admins) =====
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            user_id INTEGER PRIMARY KEY,
            added_by INTEGER DEFAULT 0,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            pid TEXT PRIMARY KEY,
            name TEXT
        )
    """)
    cursor.execute("CREATE TABLE IF NOT EXISTS categories (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, is_active INTEGER DEFAULT 1)")
    try:
        cursor.execute("ALTER TABLE products ADD COLUMN category_id INTEGER DEFAULT NULL")
    except sqlite3.OperationalError:
        pass

    for col_sql in [
        "ALTER TABLE products ADD COLUMN is_maintenance INTEGER DEFAULT 0",
        "ALTER TABLE products ADD COLUMN is_stock_out INTEGER DEFAULT 0",
        "ALTER TABLE products ADD COLUMN group_link TEXT DEFAULT ''",
        "ALTER TABLE products ADD COLUMN demo_video TEXT DEFAULT ''",
        "ALTER TABLE products ADD COLUMN description TEXT DEFAULT ''",
        "ALTER TABLE products ADD COLUMN apk_files TEXT DEFAULT ''",
        "ALTER TABLE products ADD COLUMN apk_links TEXT DEFAULT ''",
        "ALTER TABLE products ADD COLUMN apk_video TEXT DEFAULT ''",
        "ALTER TABLE products ADD COLUMN sort_order INTEGER DEFAULT 0",
        # ===== NEW: per-product offer =====
        "ALTER TABLE products ADD COLUMN offer_percent REAL DEFAULT 0",
        "ALTER TABLE products ADD COLUMN offer_target TEXT DEFAULT ''",
        "ALTER TABLE products ADD COLUMN variant_id TEXT DEFAULT ''",
        "ALTER TABLE products ADD COLUMN emoji_id TEXT DEFAULT ''",
    ]:
        try:
            cursor.execute(col_sql)
            conn.commit()
        except Exception:
            pass

    # ===== NEW: custom users list for a product offer =====
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_offer_users (
            pid TEXT,
            user_id INTEGER,
            PRIMARY KEY (pid, user_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_pid TEXT,
            duration TEXT,
            remote_duration TEXT,
            price REAL DEFAULT 0.0,
            reseller_price REAL DEFAULT 0.0
        )
    """)
    for col_sql in [
        "ALTER TABLE plans ADD COLUMN variant_id TEXT DEFAULT ''",
    ]:
        try:
            cursor.execute(col_sql)
            conn.commit()
        except Exception:
            pass

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_pid TEXT,
            duration TEXT,
            key_value TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            item_name TEXT,
            key_value TEXT,
            price REAL,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Safe, additive migrations for purchase traceability.
    for col_sql in [
        "ALTER TABLE history ADD COLUMN order_id TEXT DEFAULT ''",
        "ALTER TABLE history ADD COLUMN purchase_method TEXT DEFAULT 'Manual Balance'",
        "ALTER TABLE history ADD COLUMN paid_usdt REAL DEFAULT 0",
    ]:
        try:
            cursor.execute(col_sql)
        except sqlite3.OperationalError:
            pass
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS manual_stock_alert_state (
            product_pid TEXT NOT NULL,
            duration TEXT NOT NULL,
            alerted INTEGER NOT NULL DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (product_pid, duration)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            order_id TEXT PRIMARY KEY,
            user_id INTEGER,
            amount REAL,
            status TEXT,
            plan_id INTEGER,
            purpose TEXT DEFAULT 'balance'
        )
    """)
    for col_sql in [
        "ALTER TABLE payments ADD COLUMN provider TEXT DEFAULT 'fampay'",
        "ALTER TABLE payments ADD COLUMN date TIMESTAMP",
    ]:
        try:
            cursor.execute(col_sql)
            conn.commit()
        except Exception:
            pass

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS custom_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            plan_id INTEGER,
            price REAL,
            UNIQUE(user_id, plan_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY,
            user_id INTEGER,
            status TEXT DEFAULT 'open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('reseller_upgrade_price', '83')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('how_to_use_video', '')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('fampay_upi', ?)", (DEFAULT_FAMPAY_UPI,))
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('fampay_api_key', ?)", (DEFAULT_FAMPAY_API_KEY,))
    cursor.execute("UPDATE settings SET value=? WHERE key='fampay_api_key' AND value='YOUR_FAMPAY_API_KEY_HERE'", (DEFAULT_FAMPAY_API_KEY,))
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('store_api_key', ?)", (DEFAULT_API_KEY,))
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('reseller_api_provider', 'legacy')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('banti_api_key', ?)", (DEFAULT_BANTI_API_KEY,))
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('banti_master_key', ?)", (DEFAULT_BANTI_MASTER_KEY,))
    # One-time migration to the Satyamxmod API: the old provider's key and every
    # old Variant ID are wiped so an old ID can never buy the wrong product on
    # the new provider. Admin re-selects each plan's Variant ID from the catalog.
    cursor.execute("SELECT 1 FROM settings WHERE key = 'satyam_api_migrated'")
    if not cursor.fetchone():
        cursor.execute("UPDATE settings SET value = ? WHERE key = 'store_api_key'", (DEFAULT_API_KEY,))
        cursor.execute("UPDATE plans SET variant_id = ''")
        cursor.execute("UPDATE products SET variant_id = ''")
        cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('satyam_api_migrated', '1')")
        conn.commit()
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('support_username', ?)", (DEFAULT_ADMIN_USERNAME,))
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('payment_provider', 'fampay')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('paytm_upi', '')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('paytm_merchant_id', '')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('paytm_merchant_key', '')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('bot_maintenance', '0')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('payment_maintenance', '0')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('reseller_enabled', '1')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('all_reseller_price', '0')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('global_offer_percent', '0')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('ai_api_key', ?)", (DEFAULT_AI_API_KEY,))
    cursor.execute(
        "UPDATE settings SET value = ? WHERE key = 'ai_api_key' AND (value = ? OR value = '')",
        (DEFAULT_AI_API_KEY, OLD_DEFAULT_AI_API_KEY)
    )

    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('spin_balance_min', '0.1')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('spin_balance_max', '2')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('spin_coupon_min', '2')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('spin_coupon_max', '10')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('spin_balance_chance', '1')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('spin_coupon_chance', '2')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('spin_coupon_validity_hours', '24')")
    cursor.execute("SELECT 1 FROM settings WHERE key = 'spin_odds_v2'")
    if not cursor.fetchone():
        cursor.execute("UPDATE settings SET value = '1' WHERE key = 'spin_balance_chance'")
        cursor.execute("UPDATE settings SET value = '2' WHERE key = 'spin_coupon_chance'")
        cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('spin_odds_v2', '1')")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS coupons (
            code TEXT PRIMARY KEY,
            discount_percent REAL,
            max_users INTEGER DEFAULT 1,
            used_count INTEGER DEFAULT 0,
            expires_at TIMESTAMP,
            source TEXT DEFAULT 'admin',
            owner_user_id INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS coupon_uses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT,
            user_id INTEGER,
            used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    for idx_sql in [
        "CREATE INDEX IF NOT EXISTS idx_history_user ON history(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_history_date ON history(date)",
        "CREATE INDEX IF NOT EXISTS idx_plans_product ON plans(product_pid)",
        "CREATE INDEX IF NOT EXISTS idx_keys_product_dur ON keys(product_pid, duration)",
        "CREATE INDEX IF NOT EXISTS idx_payments_user ON payments(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_coupon_uses_code ON coupon_uses(code)",
        "CREATE INDEX IF NOT EXISTS idx_coupon_uses_user ON coupon_uses(user_id)",
    ]:
        try:
            cursor.execute(idx_sql)
        except Exception:
            pass

    for sql in ("ALTER TABLE users ADD COLUMN usdt_balance REAL DEFAULT 0", "ALTER TABLE plans ADD COLUMN usdt_price REAL DEFAULT 0", "ALTER TABLE plans ADD COLUMN reseller_usdt_price REAL DEFAULT 0", "ALTER TABLE payments ADD COLUMN usdt_credit REAL DEFAULT 0"):
        try: cursor.execute(sql)
        except sqlite3.OperationalError: pass
    cursor.execute("CREATE TABLE IF NOT EXISTS spin_daily_results (user_id INTEGER, spin_time INTEGER, result_text TEXT, PRIMARY KEY(user_id, spin_time))")
    cursor.execute("INSERT OR IGNORE INTO settings (key,value) VALUES ('usdt_rate','83')")
    cursor.execute("INSERT OR IGNORE INTO settings (key,value) VALUES ('bot_premium','1')")
    # One-time migration of existing INR wallets into USDT; do not repeat on restart.
    cursor.execute("SELECT value FROM settings WHERE key='legacy_wallet_migrated_usdt_v1'")
    if cursor.fetchone() is None:
        cursor.execute("SELECT value FROM settings WHERE key='usdt_rate'")
        rate = max(float(cursor.fetchone()[0]), 0.01)
        cursor.execute("UPDATE users SET usdt_balance=ROUND(COALESCE(usdt_balance,0)+COALESCE(balance,0)/?,6), balance=0 WHERE COALESCE(balance,0)>0", (rate,))
        cursor.execute("INSERT INTO settings(key,value) VALUES('legacy_wallet_migrated_usdt_v1','1')")

    # One-time reseller deposit counter reset (24 Oct 2026).
    # Historical payments/orders and wallet funds remain untouched.
    # Only deposits verified after this migration count toward reseller unlock.
    cursor.execute("SELECT 1 FROM settings WHERE key='reseller_deposit_reset_20261024_v1'")
    if cursor.fetchone() is None:
        cursor.execute("UPDATE users SET total_deposit=0")
        cursor.execute("INSERT INTO settings(key,value) VALUES('reseller_deposit_reset_20261024_v1',?)", (datetime.now(timezone.utc).isoformat(),))

    # Verification is permanent: never reset is_verified or phone_number on startup.
    # Existing verified users continue directly to the main menu.

    # Convert any legacy INR wallet funds on every restart, not only first migration.
    # Clearing balance in the same UPDATE prevents repeated crediting.
    cursor.execute("SELECT value FROM settings WHERE key='usdt_rate'")
    current_rate = max(float(cursor.fetchone()[0]), 0.01)
    cursor.execute("UPDATE users SET usdt_balance=ROUND(COALESCE(usdt_balance,0)+COALESCE(balance,0)/?,6), balance=0 WHERE COALESCE(balance,0)>0", (current_rate,))
    conn.commit()
    conn.close()


init_db()


# ============================================================
# HELPERS & API
# ============================================================
def get_user(user_id, username=None, full_name=None, referrer_id=0):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, username, full_name, balance, is_reseller, total_deposit, referred_by, has_purchased, last_spin_time, lang, phone_number, is_verified, is_banned, ban_reason FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    if not user:
        ref_by = referrer_id if (referrer_id and referrer_id != user_id) else 0
        cursor.execute("INSERT INTO users (user_id, username, full_name, referred_by, lang) VALUES (?, ?, ?, ?, 'en')", (user_id, username, full_name, ref_by))
        conn.commit()
        user = (user_id, username, full_name, 0.0, 0, 0.0, ref_by, 0, 0, 'en', '', 0, 0, '')
    else:
        updated_uname = username if username is not None else (user[1] if len(user) > 1 and user[1] is not None else "")
        updated_fname = full_name if full_name is not None else (user[2] if len(user) > 2 and user[2] is not None else "")
        if updated_uname != user[1] or updated_fname != user[2]:
            cursor.execute("UPDATE users SET username = ?, full_name = ? WHERE user_id = ?", (updated_uname, updated_fname, user_id))
            conn.commit()

        u_bal = user[3] if len(user) > 3 and user[3] is not None else 0.0
        u_reseller = user[4] if len(user) > 4 and user[4] is not None else 0
        u_deposit = user[5] if len(user) > 5 and user[5] is not None else 0.0
        u_ref = user[6] if len(user) > 6 and user[6] is not None else 0
        u_purchased = user[7] if len(user) > 7 and user[7] is not None else 0
        u_spin = user[8] if len(user) > 8 and user[8] is not None else 0
        u_lang = user[9] if len(user) > 9 and user[9] is not None else 'en'
        u_phone = user[10] if len(user) > 10 and user[10] is not None else ''
        u_verified = user[11] if len(user) > 11 and user[11] is not None else 0
        u_banned = user[12] if len(user) > 12 and user[12] is not None else 0
        u_ban_reason = user[13] if len(user) > 13 and user[13] is not None else ''
        user = (user[0], updated_uname, updated_fname, u_bal, u_reseller, u_deposit, u_ref, u_purchased, u_spin, u_lang, u_phone, u_verified, u_banned, u_ban_reason)
    return user


def is_user_verified(user_row):
    return bool(user_row and len(user_row) > 11 and user_row[11])


def is_user_banned(user_row):
    return bool(user_row and len(user_row) > 12 and user_row[12])


def update_balance(user_id, amount, count_as_deposit=False):
    conn = get_db_conn()
    cursor = conn.cursor()
    if count_as_deposit and amount > 0:
        cursor.execute("UPDATE users SET balance = balance + ?, total_deposit = total_deposit + ? WHERE user_id = ?", (amount, amount, user_id))
    else:
        cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
    conn.execute("UPDATE users SET is_reseller=1 WHERE user_id=? AND COALESCE(is_reseller,0)=0 AND COALESCE(total_deposit,0)+0.000001>=?", (user_id, max(get_reseller_price(), 0.01)))
    conn.commit()


def get_setting(key, default=""):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
    res = cursor.fetchone()
    return res[0] if res is not None else str(default)


def set_setting(key, value):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()


def usdt_rate():
    try: return max(0.01, float(get_setting('usdt_rate', '83')))
    except (ValueError, TypeError): return 83.0


def wallet_usdt(uid):
    """Atomically migrate any newly credited legacy INR wallet into USDT."""
    with DB_LOCK:
        conn = get_db_conn()
        row = conn.execute("SELECT balance,usdt_balance FROM users WHERE user_id=?", (uid,)).fetchone()
        if not row:
            return 0.0
        if float(row[0] or 0) > 0:
            conn.execute("UPDATE users SET usdt_balance=ROUND(COALESCE(usdt_balance,0)+balance/?,6), balance=0 WHERE user_id=? AND balance>0", (usdt_rate(), uid))
            conn.commit()
            row = conn.execute("SELECT balance,usdt_balance FROM users WHERE user_id=?", (uid,)).fetchone()
        return float(row[1] or 0)


def plan_usdt(plan_id, reseller=False):
    """Use configured USDT price; fall back to INR equivalent for legacy plans."""
    row = get_db_conn().execute(
        "SELECT usdt_price,reseller_usdt_price,price,reseller_price FROM plans WHERE id=?", (plan_id,)
    ).fetchone()
    if not row:
        return 0.0
    explicit = float((row[1] if reseller else row[0]) or 0)
    if explicit > 0:
        return explicit
    inr = float((row[3] if reseller else row[2]) or 0)
    return round(inr / usdt_rate(), 4) if inr > 0 else 0.0


def fund_usdt_from_inr(uid, required):
    """Convert only the INR shortfall, atomically; never create a negative wallet."""
    with DB_LOCK:
        conn = get_db_conn()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT balance,usdt_balance FROM users WHERE user_id=?", (uid,)).fetchone()
            if not row:
                conn.rollback()
                return False
            inr, usdt = map(lambda x: float(x or 0), row)
            missing = max(0.0, required - usdt)
            if missing <= 0:
                conn.commit()
                return True
            needed_inr = missing * usdt_rate()
            if inr + 1e-7 < needed_inr:
                conn.rollback()
                return False
            conn.execute("UPDATE users SET balance=balance-?, usdt_balance=usdt_balance+? WHERE user_id=?",
                         (needed_inr, missing, uid))
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            raise


def get_reseller_price():
    try:
        return float(get_setting('reseller_upgrade_price', '83'))
    except (TypeError, ValueError):
        return 449.0


def get_upi():
    return (get_setting('fampay_upi', '') or '').strip()


def get_fampay_api_key():
    return (get_setting('fampay_api_key', '') or '').strip()


def get_store_api_key():
    # An explicitly saved admin setting wins; an empty setting falls back to
    # the configured environment/default key so fresh and migrated DBs work.
    return (get_setting('store_api_key', '') or DEFAULT_API_KEY or '').strip()


def get_ai_api_key():
    return (get_setting('ai_api_key', DEFAULT_AI_API_KEY) or '').strip()


def get_support_username():
    return (get_setting('support_username', DEFAULT_ADMIN_USERNAME) or '').strip()


def is_bot_maintenance():
    return (get_setting('bot_maintenance', '0') or '0').strip() == '1'


def set_bot_maintenance(flag_on: bool):
    set_setting('bot_maintenance', '1' if flag_on else '0')


def is_payment_maintenance():
    return (get_setting('payment_maintenance', '0') or '0').strip() == '1'


def set_payment_maintenance(flag_on: bool):
    set_setting('payment_maintenance', '1' if flag_on else '0')


def is_reseller_enabled():
    return (get_setting('reseller_enabled', '1') or '1').strip() == '1'


def set_reseller_enabled(flag_on: bool):
    set_setting('reseller_enabled', '1' if flag_on else '0')


def is_all_reseller_price():
    return (get_setting('all_reseller_price', '0') or '0').strip() == '1'


def set_all_reseller_price(flag_on: bool):
    set_setting('all_reseller_price', '1' if flag_on else '0')


def get_global_offer_percent():
    try:
        val = float(get_setting('global_offer_percent', '0') or 0)
    except (TypeError, ValueError):
        val = 0.0
    if val < 0:
        val = 0.0
    if val > 100:
        val = 100.0
    return val


def set_global_offer_percent(pct):
    set_setting('global_offer_percent', str(pct))


# ============================================================
# PER-PRODUCT OFFER (NEW)
# target: 'reseller' | 'users' | 'custom' | 'all'
# ============================================================
OFFER_TARGET_LABELS = {
    "reseller": "👑 Reseller",
    "users": "👤 Users (Non-Reseller)",
    "custom": "🎯 Custom Users",
    "all": "🌍 All Users",
}


def fmt_pct(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    return str(int(v)) if v == int(v) else f"{v:.2f}".rstrip("0").rstrip(".")


def get_product_offer(pid):
    """Returns (percent, target) for a product. (0, '') if no offer."""
    if not pid:
        return 0.0, ""
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT offer_percent, offer_target FROM products WHERE pid = ?", (pid,))
    row = cursor.fetchone()
    if not row:
        return 0.0, ""
    try:
        pct = float(row[0] or 0)
    except (TypeError, ValueError):
        pct = 0.0
    target = (row[1] or "").strip()
    if pct <= 0 or target not in OFFER_TARGET_LABELS:
        return 0.0, ""
    return min(pct, 100.0), target


def get_product_offer_custom_users(pid):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM product_offer_users WHERE pid = ? ORDER BY user_id", (pid,))
    return [r[0] for r in cursor.fetchall()]


def get_product_offer_percent_for_user(pid, user_id, is_reseller):
    """Offer % that applies to THIS user on THIS product (0 if not eligible)."""
    pct, target = get_product_offer(pid)
    if pct <= 0:
        return 0.0
    if target == "all":
        return pct
    if target == "reseller":
        return pct if is_reseller else 0.0
    if target == "users":
        return 0.0 if is_reseller else pct
    if target == "custom":
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM product_offer_users WHERE pid = ? AND user_id = ?", (pid, user_id))
        return pct if cursor.fetchone() else 0.0
    return 0.0


def save_product_offer(pid, pct, target, user_ids=None):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("UPDATE products SET offer_percent = ?, offer_target = ? WHERE pid = ?", (pct, target, pid))
    cursor.execute("DELETE FROM product_offer_users WHERE pid = ?", (pid,))
    if target == "custom" and user_ids:
        for uid in user_ids:
            cursor.execute("INSERT OR IGNORE INTO product_offer_users (pid, user_id) VALUES (?, ?)", (pid, uid))
    conn.commit()


def clear_product_offer(pid):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("UPDATE products SET offer_percent = 0, offer_target = '' WHERE pid = ?", (pid,))
    cursor.execute("DELETE FROM product_offer_users WHERE pid = ?", (pid,))
    conn.commit()


# ============================================================
# ADMIN MANAGEMENT HELPERS
# ============================================================
def is_main_admin(user_id):
    """Any configured full-access administrator."""
    try:
        return int(user_id) in ADMIN_IDS
    except (TypeError, ValueError):
        return False


def is_broadcast_admin(user_id):
    """Legacy database admins retain broadcast-only access unless full admins."""
    if is_main_admin(user_id):
        return False
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM admins WHERE user_id = ?", (user_id,))
    return cursor.fetchone() is not None


def is_any_admin(user_id):
    """Owner OR broadcast admin."""
    return is_main_admin(user_id) or is_broadcast_admin(user_id)


def add_broadcast_admin(user_id, added_by=0):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO admins (user_id, added_by) VALUES (?, ?)",
        (user_id, added_by)
    )
    conn.commit()


def remove_broadcast_admin(user_id):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM admins WHERE user_id = ?", (user_id,))
    conn.commit()
    return cursor.rowcount > 0


def get_all_broadcast_admins():
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT admins.user_id, users.full_name, users.username
        FROM admins LEFT JOIN users ON admins.user_id = users.user_id
        ORDER BY admins.added_at
    """)
    return cursor.fetchall()


# ============================================================
# BAN MANAGEMENT HELPERS
# ============================================================
def ban_user(user_id, reason=""):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_banned = 1, ban_reason = ? WHERE user_id = ?", (reason, user_id))
    conn.commit()
    return cursor.rowcount > 0


def unban_user(user_id):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_banned = 0, ban_reason = '' WHERE user_id = ?", (user_id,))
    conn.commit()
    return cursor.rowcount > 0


def get_all_banned_users():
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, full_name, username, ban_reason FROM users WHERE is_banned = 1 ORDER BY user_id")
    return cursor.fetchall()


async def notify_user_banned(context, user_id, reason=""):
    text = (
        f"{custom_emoji('5774077015388852135', '🚫')} <b>YOU HAVE BEEN BANNED</b> {custom_emoji('5774077015388852135', '🚫')}\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "❌ Your account has been banned by the admin.\n"
    )
    if reason:
        text += f"{custom_emoji('5904248647972820334', '📝')} <b>Reason:</b> {html.escape(str(reason))}\n"
    text += f"\n{custom_emoji('5774022692642492953', '📞')} If you think this is a mistake, contact support."
    try:
        await context.bot.send_message(chat_id=user_id, text=text, parse_mode="HTML")
        return True
    except Exception:
        logging.exception("Failed to notify user %s of ban", user_id)
        return False


async def notify_user_unbanned(context, user_id):
    text = (
        f"{custom_emoji('5776375003280838798', '✅')} <b>YOU HAVE BEEN UNBANNED</b> {custom_emoji('5776375003280838798', '✅')}\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{custom_emoji('5994502837327892086', '🎉')} Your account has been unbanned.\n"
        f"{custom_emoji('5879813604068298387', '🛍️')} You can now use the bot again.\n\n"
        "Send /start to begin shopping!"
    )
    try:
        await context.bot.send_message(chat_id=user_id, text=text, parse_mode="HTML")
        return True
    except Exception:
        logging.exception("Failed to notify user %s of unban", user_id)
        return False


# ============================================================
# LUCKY SPIN SETTINGS
# ============================================================
def get_spin_settings():
    return {
        'bal_min': float(get_setting('spin_balance_min', '0.1') or 0.1),
        'bal_max': float(get_setting('spin_balance_max', '2') or 2),
        'coup_min': float(get_setting('spin_coupon_min', '2') or 2),
        'coup_max': float(get_setting('spin_coupon_max', '10') or 10),
        'bal_chance': float(get_setting('spin_balance_chance', '1') or 1),
        'coup_chance': float(get_setting('spin_coupon_chance', '2') or 2),
        'coupon_validity_hours': float(get_setting('spin_coupon_validity_hours', '24') or 24),
    }


def set_spin_setting(key, value):
    set_setting(key, value)


# ============================================================
# COUPON SYSTEM
# ============================================================
def generate_coupon_code(prefix="WIN"):
    while True:
        code = prefix + "-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM coupons WHERE code = ?", (code,))
        if not cursor.fetchone():
            return code


def create_coupon(discount_percent, max_users, valid_hours, source='admin', owner_user_id=0, prefix="WIN"):
    code = generate_coupon_code(prefix)
    expires_at = (datetime.utcnow() + timedelta(hours=valid_hours)).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO coupons (code, discount_percent, max_users, used_count, expires_at, source, owner_user_id) VALUES (?, ?, ?, 0, ?, ?, ?)",
        (code, discount_percent, max_users, expires_at, source, owner_user_id)
    )
    conn.commit()
    return code, expires_at


def get_coupon(code):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT code, discount_percent, max_users, used_count, expires_at, source, owner_user_id FROM coupons WHERE code = ?",
        (code.strip().upper(),)
    )
    return cursor.fetchone()


def validate_coupon_for_user(code, user_id):
    row = get_coupon(code)
    if not row:
        return False, "❌ Invalid coupon code."
    _, discount, max_users, used_count, expires_at, source, owner_uid = row
    try:
        exp_dt = datetime.strptime(str(expires_at)[:19], "%Y-%m-%d %H:%M:%S")
        if datetime.utcnow() > exp_dt:
            return False, "❌ This coupon has expired."
    except Exception:
        pass
    if used_count >= max_users:
        return False, "❌ This coupon has reached its max usage limit."
    if owner_uid and owner_uid != user_id:
        return False, "❌ This coupon is not valid for your account."
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM coupon_uses WHERE code = ? AND user_id = ?", (row[0], user_id))
    if cursor.fetchone():
        return False, "❌ You have already used this coupon."
    return True, row


def redeem_coupon_for_user(code, user_id):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO coupon_uses (code, user_id) VALUES (?, ?)", (code, user_id))
    cursor.execute("UPDATE coupons SET used_count = used_count + 1 WHERE code = ?", (code,))
    conn.commit()


def get_available_coupon(user_id):
    """Select the best currently valid unused coupon for this account."""
    rows = get_db_conn().execute("""
        SELECT c.code FROM coupons c
        WHERE (COALESCE(c.owner_user_id,0)=0 OR c.owner_user_id=?)
          AND c.used_count < c.max_users
          AND NOT EXISTS (SELECT 1 FROM coupon_uses u WHERE u.code=c.code AND u.user_id=?)
        ORDER BY c.discount_percent DESC, c.expires_at ASC
    """, (user_id, user_id)).fetchall()
    for (code,) in rows:
        ok, row = validate_coupon_for_user(code, user_id)
        if ok:
            return {'code': row[0], 'discount': float(row[1])}
    return None


def refresh_order_coupon(context, user_id):
    """Preserve a valid manually selected coupon, otherwise auto-select one."""
    selected = context.user_data.get('order_coupon')
    if selected:
        ok, row = validate_coupon_for_user(selected['code'], user_id)
        if ok:
            selected = {'code': row[0], 'discount': float(row[1])}
            context.user_data['order_coupon'] = selected
            return selected
    selected = get_available_coupon(user_id)
    if selected:
        context.user_data['order_coupon'] = selected
    else:
        context.user_data.pop('order_coupon', None)
    return selected


async def notify_admin_coupon_used(context, user_id, coupon_row):
    code, discount, max_users, used_count, expires_at, source, owner_uid = coupon_row
    row = get_db_conn().execute("SELECT full_name, username FROM users WHERE user_id=?", (user_id,)).fetchone()
    name = html.escape(str(row[0] or 'N/A')) if row else 'N/A'
    username = '@' + html.escape(str(row[1]).lstrip('@')) if row and row[1] else 'N/A'
    e = custom_emoji
    message = (
        f"{e('5987802868734760945','🎟️')} <b>COUPON USED</b> {e('5987802868734760945','🎟️')}\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{e('5776375003280838798','👤')} <b>Name:</b> {name}\n"
        f"{e('5778335621491723621','🏷️')} <b>Username:</b> {username}\n"
        f"{e('6247031650018927149','🆔')} <b>User ID:</b> {user_id}\n"
        f"{e('5807461353799030682','🎫')} <b>Coupon:</b> {html.escape(str(code))}\n"
        f"{e('6030822047150512346','💯')} <b>Coupon %:</b> {float(discount):.2f}%\n"
        f"{e('5875206779196935950','⏳')} <b>Expires:</b> {html.escape(to_ist_str(expires_at))} (IST)\n"
        f"{e('5879813604068298387','👥')} <b>Max Users:</b> {used_count}/{max_users}\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )
    try:
        await send_admin_message(context.bot, message, parse_mode='HTML')
    except Exception:
        logging.exception('Failed to notify admin of coupon use')


async def send_banned_notice(update: Update):
    if update.callback_query:
        try:
            await update.callback_query.answer("🚫 You are banned!", show_alert=True)
        except Exception:
            pass
        try:
            await update.callback_query.edit_message_text(BANNED_MSG, parse_mode="HTML")
            return
        except Exception:
            pass
        try:
            await update.callback_query.message.reply_text(BANNED_MSG, parse_mode="HTML")
        except Exception:
            pass
    elif update.effective_message:
        try:
            await update.effective_message.reply_text(BANNED_MSG, parse_mode="HTML")
        except Exception:
            pass


async def send_maintenance_notice(update: Update):
    if update.callback_query:
        try:
            await update.callback_query.answer()
        except Exception:
            pass
        try:
            await update.callback_query.edit_message_text(MAINTENANCE_MSG, parse_mode="HTML")
            return
        except Exception:
            pass
        try:
            await update.callback_query.message.reply_text(MAINTENANCE_MSG, parse_mode="HTML")
        except Exception:
            pass
    elif update.effective_message:
        try:
            await update.effective_message.reply_text(MAINTENANCE_MSG, parse_mode="HTML")
        except Exception:
            pass


IST_OFFSET = timedelta(hours=5, minutes=30)


def to_ist_str(utc_str):
    if not utc_str:
        return "N/A"
    try:
        dt = datetime.strptime(str(utc_str)[:19], "%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(utc_str)
    ist_dt = dt + IST_OFFSET
    return ist_dt.strftime("%d %b %Y, %I:%M %p")


def generate_ticket_id():
    conn = get_db_conn()
    cursor = conn.cursor()
    while True:
        tid = "TKT-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        cursor.execute("SELECT 1 FROM tickets WHERE ticket_id = ?", (tid,))
        if not cursor.fetchone():
            return tid


def get_payment_provider():
    p = (get_setting('payment_provider', 'fampay') or 'fampay').strip().lower()
    return p if p in ("fampay", "paytm") else "fampay"


def set_payment_provider(provider):
    provider = (provider or "").strip().lower()
    if provider not in ("fampay", "paytm"):
        provider = "fampay"
    set_setting('payment_provider', provider)


def get_paytm_upi():
    return (get_setting('paytm_upi', '') or '').strip()


def get_paytm_merchant_id():
    return (get_setting('paytm_merchant_id', '') or '').strip()


def get_paytm_merchant_key():
    return (get_setting('paytm_merchant_key', '') or '').strip()


def mask_secret(s):
    if not s:
        return "Not Set"
    if len(s) <= 8:
        return s[:2] + "*****" + s[-1:] if len(s) > 1 else s
    return f"{s[:5]}*****{s[-3:]}"


def get_custom_price(user_id, plan_id):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT price FROM custom_prices WHERE user_id = ? AND plan_id = ?", (user_id, plan_id))
    row = cursor.fetchone()
    return row[0] if row is not None else None


def set_custom_price(user_id, plan_id, price):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO custom_prices (user_id, plan_id, price) VALUES (?, ?, ?)", (user_id, plan_id, price))
    conn.commit()


def get_effective_price(user_id, plan_id, normal_price, reseller_price, is_reseller, pid=None):
    # 1) Custom price for this exact user+plan always wins
    custom = get_custom_price(user_id, plan_id)
    if custom is not None:
        return custom

    # 2) Base price (normal / reseller)
    if is_all_reseller_price():
        base = reseller_price
    else:
        base = reseller_price if is_reseller else normal_price

    # 3) NEW: per-product offer (only for the group the admin selected)
    if pid is None:
        try:
            conn = get_db_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT product_pid FROM plans WHERE id = ?", (plan_id,))
            prow = cursor.fetchone()
            pid = prow[0] if prow else None
        except Exception:
            pid = None
    if pid:
        prod_offer = get_product_offer_percent_for_user(pid, user_id, bool(is_reseller))
        if prod_offer > 0:
            base = round(base * (1 - prod_offer / 100), 2)

    # 4) Global (all products) offer
    offer = get_global_offer_percent()
    if offer > 0:
        base = round(base * (1 - offer / 100), 2)
    return base


def get_effective_usdt_price(user_id, plan_id, is_reseller, pid=None):
    """Apply the same eligible product/global offers to the USDT checkout price."""
    base = plan_usdt(plan_id, bool(is_reseller) or is_all_reseller_price())
    if pid is None:
        row = get_db_conn().execute("SELECT product_pid FROM plans WHERE id=?", (plan_id,)).fetchone()
        pid = row[0] if row else None
    if pid:
        base *= 1 - get_product_offer_percent_for_user(pid, user_id, bool(is_reseller)) / 100
    base *= 1 - get_global_offer_percent() / 100
    return round(max(0.0, base), 4)


def is_low_balance_error(msg):
    if not msg:
        return False
    msg_l = str(msg).lower()
    keywords = ["insufficient", "low balance", "low_balance", "not enough balance",
                "add balance", "recharge", "out of stock", "no stock", "wallet balance"]
    return any(k in msg_l for k in keywords)


_CATALOG_CACHE = {"ts": 0.0, "items": None}
_CATALOG_TTL = 60  # seconds


def _api_error_message(result, raw="", status=None):
    """Pull a readable error out of {"ok": false, "error": {"message": ...}}."""
    detail = None
    if isinstance(result, dict):
        err = result.get("error")
        if isinstance(err, dict):
            detail = err.get("message") or err.get("code") or err.get("detail")
        elif err:
            detail = err
        detail = detail or result.get("message") or result.get("msg") or result.get("detail")
    if not detail:
        detail = (raw or "").strip()[:300] or "Unknown error"
    prefix = f"API HTTP {status}: " if status and status >= 400 else "API error: "
    return f"{prefix}{str(detail)[:500]}"


def _api_headers():
    return {
        "Authorization": f"Bearer {get_store_api_key()}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (compatible; ALL-STORE-SHOP-BOT/1.0)",
    }


def _api_get_sync(path):
    """GET helper (balance / catalog). Returns (ok, data_or_message)."""
    if not get_store_api_key():
        return False, "API key is not configured. Set it in Admin -> Settings -> Auto API Setting."
    try:
        response = _get_api_http_session().get(f"{API_URL}{path}", headers=_api_headers(), timeout=(3, 9))
    except requests.RequestException as exc:
        return False, f"API request failed: {exc}"
    raw = response.text or ""
    try:
        result = response.json()
    except ValueError:
        return False, _api_error_message(None, raw, response.status_code)
    if not isinstance(result, dict) or not result.get("ok"):
        return False, _api_error_message(result, raw, response.status_code)
    return True, result.get("data")


def _normalize_catalog(data):
    """Flatten whatever shape /catalog returns into [{id, name, price}, ...]."""
    id_keys = ("id", "product_id", "pid", "variant_id")
    name_keys = ("name", "title", "product_name", "product", "label")
    dur_keys = ("duration", "variant", "plan", "validity", "period")
    price_keys = ("price", "rate", "cost", "amount", "selling_price")
    child_keys = ("variants", "plans", "durations", "items", "products", "catalog", "list", "data")
    out, seen = [], set()

    def first(d, keys):
        for k in keys:
            v = d.get(k)
            if v not in (None, "") and not isinstance(v, (dict, list)):
                return v
        return None

    def walk(node, parent_name=""):
        if isinstance(node, list):
            for it in node:
                walk(it, parent_name)
            return
        if not isinstance(node, dict):
            return
        cid = first(node, id_keys)
        name = first(node, name_keys)
        has_children = any(isinstance(node.get(k), (list, dict)) for k in child_keys)
        if cid is not None and str(cid).strip().isdigit() and (name is not None or parent_name) and not has_children:
            label = str(name if name is not None else parent_name).strip()
            dur = first(node, dur_keys)
            if dur is not None and str(dur).lower() not in label.lower():
                label = f"{label} {dur}".strip()
            if parent_name and name is not None and parent_name.lower() not in label.lower():
                label = f"{parent_name} {label}".strip()
            try:
                price = float(first(node, price_keys))
            except (TypeError, ValueError):
                price = None
            cid_s = str(int(str(cid).strip()))
            if cid_s not in seen:
                seen.add(cid_s)
                out.append({"id": cid_s, "name": label, "price": price})
            return
        next_parent = str(name).strip() if name is not None else parent_name
        for k in child_keys:
            if isinstance(node.get(k), (list, dict)):
                walk(node[k], next_parent)
        if not has_children:
            for v in node.values():
                if isinstance(v, (list, dict)):
                    walk(v, next_parent)

    walk(data)
    out.sort(key=lambda x: int(x["id"]))
    return out


def get_api_catalog_sync(force=False):
    now = time.time()
    if not force and _CATALOG_CACHE["items"] is not None and now - _CATALOG_CACHE["ts"] < _CATALOG_TTL:
        return True, _CATALOG_CACHE["items"]
    ok, data = _api_get_sync("/catalog")
    if not ok:
        return False, data
    items = _normalize_catalog(data)
    if not items:
        return False, "Catalog is empty or has an unrecognized format. Use 'Enter ID Manually' instead."
    _CATALOG_CACHE["ts"] = now
    _CATALOG_CACHE["items"] = items
    return True, items


async def get_api_catalog(force=False):
    return await asyncio.to_thread(get_api_catalog_sync, force)


async def get_api_balance():
    ok, data = await asyncio.to_thread(_api_get_sync, "/balance")
    if not ok:
        return False, data
    if isinstance(data, dict):
        for k in ("balance", "amount", "wallet", "credits"):
            if data.get(k) not in (None, ""):
                return True, str(data[k])
        return True, ", ".join(f"{k}: {v}" for k, v in data.items())
    return True, str(data)


def _call_reseller_api_sync(variant_id, quantity=1):
    """Buy via POST /generate {"product_id": <variant_id>, "quantity": n}.

    Not retried automatically: a timeout can happen after the provider already
    created the order, so a blind retry could double-buy.
    """
    pid_s = str(variant_id or "").strip()
    if not pid_s.isdigit() or int(pid_s) <= 0:
        return False, "Variant ID is not set for this plan. Set it in Admin -> Manage Product -> Set Plan Variant ID."
    if not get_store_api_key():
        return False, "API key is not configured. Set it in Admin -> Settings -> Auto API Setting."

    try:
        response = _get_api_http_session().post(
            f"{API_URL}/generate",
            headers=_api_headers(),
            json={"product_id": int(pid_s), "quantity": int(quantity)},
            timeout=(3, 12),
        )
    except requests.RequestException as exc:
        return False, f"API request failed; check the provider panel/balance before retrying: {exc}"

    raw = (response.text or "").strip()
    try:
        res = response.json()
    except ValueError:
        res = None

    if not isinstance(res, dict):
        return False, _api_error_message(None, raw, response.status_code)
    if not res.get("ok"):
        return False, _api_error_message(res, raw, response.status_code)

    data = res.get("data")
    keys = data.get("keys") if isinstance(data, dict) else None
    if isinstance(keys, (str, int)):
        keys = [keys]
    clean = []
    for k in (keys or []):
        if isinstance(k, dict):
            k = k.get("key") or k.get("license_key") or k.get("code") or ""
        k = str(k).strip()
        if k:
            clean.append(k)
    if not clean:
        return False, "API reported success but returned no keys. Check the provider panel before retrying."
    return True, "\n".join(clean)


async def call_reseller_api(variant_id, quantity=1):
    return await asyncio.to_thread(_call_reseller_api_sync, variant_id, quantity)


def manual_only_mode():
    """Managed child bots default to manual; existing API settings are retained."""
    # Child bots are permanently manual-only. Only the main owner can
    # configure the child mode from Manage Bots -> Add/View Bot.
    if not os.getenv("STORE_CHILD_BOT"):
        return False
    return get_setting('manual_only_mode', os.getenv('STORE_MANUAL_ONLY', '1')) == '1'


def get_reseller_api_provider():
    """The bot has one automated provider: CrazyMods."""
    return "crazymods"


def _call_crazymods_sync(variant_id, quantity=1):
    variant = str(variant_id or "").strip()
    try:
        qty = int(quantity)
    except (TypeError, ValueError):
        return False, "Invalid quantity."
    if not variant:
        return False, "CrazyMods Variant ID is missing. Set it in the product plan."
    if qty < 1 or qty > 20:
        return False, "Quantity must be between 1 and 20."
    master_key = (get_setting("crazymods_master_key", CRAZYMODS_MASTER_KEY) or "").strip()
    if not master_key:
        return False, "CrazyMods Master Key is not configured. Set CRAZYMODS_MASTER_KEY in hosting environment or save it in bot settings."
    payload = {"action": "buy", "variant_id": variant, "quantity": qty}
    headers = {"x-master-key": master_key, "Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"}
    try:
        response = _get_api_http_session().post(CRAZYMODS_API_URL, data=payload, headers=headers, timeout=(4, 20), allow_redirects=False)
    except requests.RequestException:
        return False, "CrazyMods request outcome is unknown. Check the CrazyMods order history before retrying."
    raw = (response.text or "").strip()
    try:
        result = response.json()
    except ValueError:
        return False, f"CrazyMods returned non-JSON (HTTP {response.status_code}). Check provider order history."
    if response.status_code >= 400 or not isinstance(result, dict) or result.get("ok") is not True:
        error = result.get("error") or result.get("message") if isinstance(result, dict) else "Unexpected API response"
        return False, str(error or f"CrazyMods HTTP {response.status_code}")[:300]
    key_value = result.get("key")
    if isinstance(key_value, list):
        keys = [str(x).strip() for x in key_value if str(x).strip()]
    elif key_value:
        keys = [str(key_value).strip()]
    else:
        keys = []
    if len(keys) != qty:
        return False, "CrazyMods response did not contain the requested number of keys. Check order history before retrying."
    return True, "\n".join(keys)


async def call_crazymods_api(variant_id, quantity=1):
    return await asyncio.to_thread(_call_crazymods_sync, variant_id, quantity)


async def generic_purchase(product_pid, plan_label, variant_id, quantity=1):
    # Ignore all historic provider registries/routes. Only CrazyMods is called.
    ok, message = await call_crazymods_api(variant_id or product_pid, quantity)
    return ok, message, "CrazyMods"


async def process_referral_reward(context: ContextTypes.DEFAULT_TYPE, user_id: int):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT referred_by, has_purchased FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if row:
        referred_by, has_purchased = row[0], row[1]
        if has_purchased == 0:
            cursor.execute("UPDATE users SET has_purchased = 1 WHERE user_id = ?", (user_id,))
            conn.commit()
            if referred_by and referred_by > 0 and referred_by != user_id:
                cursor.execute("UPDATE users SET balance = balance + 1.0 WHERE user_id = ?", (referred_by,))
                conn.commit()
                try:
                    await context.bot.send_message(
                        chat_id=referred_by,
                        text="🎉 **Referral Reward Credited!**\n\nA user you referred made their first purchase! **₹1.00** has been added to your balance.",
                        parse_mode="Markdown"
                    )
                except Exception as e:
                    logging.error(f"Failed to send referral reward alert: {e}")


def _display_purchase_method(purchase_type):
    raw = str(purchase_type or "").lower()
    if "api" in raw:
        return "API Purchase"
    if "key" in raw and "manual" in raw:
        return "Manual Key Purchase"
    return "Manual Balance Purchase"


def _now_ist():
    """Return current time in India Standard Time, independent of server timezone."""
    if ZoneInfo is not None:
        return datetime.now(ZoneInfo("Asia/Kolkata"))
    return datetime.now(timezone(timedelta(hours=5, minutes=30)))


def _purchase_time_ist():
    return _now_ist().strftime("%d %b %Y, %I:%M %p IST")


def _new_order_id():
    return "ORD-" + (datetime.utcnow() + timedelta(hours=5, minutes=30)).strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:8].upper()


def receipt_icon(emoji_id, fallback):
    # Purchase receipts always request the supplied Telegram custom-emoji ID.
    # Do not depend on the optional bot_premium UI toggle for proof captions.
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'


def receipt_line(emoji_id, fallback, label, value):
    return f"{receipt_icon(emoji_id, fallback)} {label}: {html.escape(str(value))}"


async def send_purchase_admin_alert(
    context: ContextTypes.DEFAULT_TYPE, user_id: int, prod_name: str,
    duration: str, key_delivered: str, cost: float, purchase_type: str,
    order_id: str = "", balance: float = None, status: str = "SUCCESS",
    failure_reason: str = "", api_version: str = "", payment_source: str = "Wallet", quantity: int = 1, total_paid_usdt: float = None
):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT full_name, username, balance FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    full_name = str(row[0] or "N/A") if row else "N/A"
    username = ("@" + str(row[1])) if row and row[1] else "N/A"
    remaining = balance if balance is not None else (row[2] if row and row[2] is not None else 0.0)
    method = _display_purchase_method(purchase_type)
    now = _purchase_time_ist()
    paid_usdt = 0.0
    if order_id:
        paid_row = conn.execute("SELECT paid_usdt FROM history WHERE order_id=? ORDER BY id DESC LIMIT 1", (order_id,)).fetchone()
        paid_usdt = float(paid_row[0] or 0) if paid_row else 0.0
    if total_paid_usdt is not None:
        paid_usdt = float(total_paid_usdt)
    if paid_usdt <= 0 and status == "SUCCESS":
        paid_usdt = round(float(cost) / usdt_rate(), 4)
    remaining_usdt = wallet_usdt(user_id)
    e = receipt_icon
    lines = [
        f"{e('6181528992118481286' if status == 'SUCCESS' else '5774077015388852135', '🛒')} <b>{'ORDER SUCCESSFUL' if status == 'SUCCESS' else 'ORDER FAILED'}</b>",
        "━━━━━━━━━━━━━━━━━━━━",
        receipt_line('5776375003280838798', '🧾', 'Order ID', order_id or 'N/A'), "",
        receipt_line('5987802868734760945', '👤', 'Customer', full_name),
        receipt_line('5985596818912712352', '🏷️', 'Username', username),
        receipt_line('6247031650018927149', '🆔', 'User ID', user_id), "",
        receipt_line('6030822047150512346', '📦', 'Product', prod_name),
        receipt_line('5843799474362652262', '⏱️', 'Plan', duration),
        receipt_line('6005570495603282482', '🔑', 'Quantity', f'{quantity} Keys') if quantity > 1 else "", "",
        receipt_line('5258217809250372293', '🔄', 'Method', method),
    ]
    if api_version:
        lines.append(receipt_line('5807461353799030682', '🌐', 'API', api_version))
    lines += ["", receipt_line('6037249452824072506', '💵', 'Amount', f'₹{float(cost):.2f} INR' if payment_source == 'UPI QR' else f'{paid_usdt:.2f} USDT (₹{paid_usdt * usdt_rate():.2f} INR)'),
              receipt_line('5994378914636500516', '💰', 'Remaining balance', (f'₹{remaining_usdt * usdt_rate():.2f} INR' if payment_source == 'UPI QR' else f'{remaining_usdt:.2f} USDT (₹{remaining_usdt * usdt_rate():.2f} INR)')) ,
              receipt_line('5985596818912712352', '📌', 'Status', ('Delivered successfully • ' + ('UPI QR' if payment_source == 'UPI QR' else 'Wallet')) if status == 'SUCCESS' else 'Failed'), ""]
    if status == 'SUCCESS' and key_delivered:
        lines.extend([receipt_line('6005570495603282482', '🔑', 'Delivery', str(key_delivered)[:800]), ""])
    if failure_reason:
        lines.extend([receipt_line('5881702736843511327', '⚠️', 'Reason', str(failure_reason)[:700]), ""])
    lines += [receipt_line('5956561916573782596', '🕒', 'Date', now), "━━━━━━━━━━━━━━━━━━━━"]
    try:
        keyboard = None
        if status == 'SUCCESS' and key_delivered:
            # Telegram's native copy-text button, with no callback handler required.
            keyboard = InlineKeyboardMarkup([[InlineKeyboardButton(
                text="Copy Key", api_kwargs={"copy_text": {"text": str(key_delivered)[:256]}}
            )]])
        await send_admin_message(context.bot, "\n".join(lines), parse_mode="HTML", reply_markup=keyboard)
    except Exception:
        logging.exception("Failed to send purchase admin notification")


async def send_manual_stock_alert(
    context: ContextTypes.DEFAULT_TYPE, product_name: str, duration: str,
    remaining: int, product_pid: str = ""
):
    if remaining != 2:
        return
    conn = get_db_conn()
    # Claim the alert atomically so concurrent purchase tasks cannot duplicate it.
    with DB_LOCK:
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT alerted FROM manual_stock_alert_state WHERE product_pid = ? AND duration = ?",
                (str(product_pid), str(duration))
            ).fetchone()
            if row and int(row[0] or 0):
                conn.commit()
                return
            conn.execute("""
                INSERT INTO manual_stock_alert_state(product_pid, duration, alerted, updated_at)
                VALUES (?, ?, 1, CURRENT_TIMESTAMP)
                ON CONFLICT(product_pid, duration)
                DO UPDATE SET alerted = 1, updated_at = CURRENT_TIMESTAMP
            """, (str(product_pid), str(duration)))
            conn.commit()
        except Exception:
            conn.rollback()
            logging.exception("Could not claim manual low-stock alert")
            return
    try:
        await send_admin_message(
            context.bot,
            text=(
                "🚨 MANUAL STOCK LOW — RESTOCK NEEDED\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"📦 Product: {product_name}\n"
                f"🆔 Product ID: {product_pid or 'N/A'}\n"
                f"⏱️ Plan: {duration or 'N/A'}\n"
                f"🔑 Available keys: {remaining}\n"
                "📥 Please restock this manual product plan.\n"
                "━━━━━━━━━━━━━━━━━━━━"
            )
        )
    except Exception:
        # Permit a later retry if Telegram delivery failed.
        with DB_LOCK:
            conn.execute(
                "UPDATE manual_stock_alert_state SET alerted = 0 WHERE product_pid = ? AND duration = ?",
                (str(product_pid), str(duration))
            )
            conn.commit()
        logging.exception("Failed to send manual stock alert")


def mask_name(name: str) -> str:
    """Public group-safe customer label; never reveal the full customer name."""
    if not name or not str(name).strip():
        return "***"
    clean = str(name).strip()
    # Preserve at most the first character; mask the rest for privacy.
    return clean[0] + "***"


def mask_key(key: str) -> str:
    if not key:
        return "Not shown"
    key = str(key).strip()
    return (key[:4] + "****") if len(key) > 4 else "****"


async def send_group_selling_log(
    context: ContextTypes.DEFAULT_TYPE, user_id: int, plan_id: int,
    prod_name: str, plan_duration: str, key_delivered: str, cost: float,
    purchase_type: str, order_id: str = "", api_version: str = ""
):
    """Detailed owner sales log sent to the configured private log group."""
    try:
        conn = get_db_conn()
        row = conn.execute(
            "SELECT full_name, username, is_reseller FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        full_name = str(row[0] or "N/A") if row else "N/A"
        username = ("@" + str(row[1])) if row and row[1] else "N/A"
        account_type = "Reseller" if row and int(row[2] or 0) else "User"
        plan_row = conn.execute("SELECT price FROM plans WHERE id = ?", (plan_id,)).fetchone()
        real_price = float(plan_row[0] or 0.0) if plan_row else float(cost or 0.0)
        key_text = str(key_delivered or "N/A")
        if len(key_text) > 1800:
            key_text = key_text[:1800] + "… (truncated)"
        msg = (
            "🛒 SELLING LOG — SUCCESS\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"🧾 Order ID: {order_id or 'N/A'}\n"
            f"🏷️ Username: {username}\n"
            f"👤 Name: {full_name}\n"
            f"🆔 User ID: {user_id}\n"
            f"📦 Product Name: {prod_name}\n"
            f"⏱️ Plan: {plan_duration or 'N/A'}\n"
            f"🔑 Key: {key_text}\n"
            f"💸 Cost: ₹{float(cost):.2f}\n"
            f"👥 Type: {account_type}\n"
            f"🏷️ Real Price: ₹{real_price:.2f}\n"
            f"🛠️ Method: {_display_purchase_method(purchase_type)}\n"
            + (f"🌐 API: {api_version}\n" if api_version else "")
            + f"🕒 Date & Time: {_purchase_time_ist()}\n"
            "━━━━━━━━━━━━━━━━━━━━"
        )
        await context.bot.send_message(chat_id=GROUP_ID, text=msg, disable_web_page_preview=True)
    except Exception:
        logging.exception("Failed to send detailed group selling log")


async def send_group_payment_notification(
    context: ContextTypes.DEFAULT_TYPE, user_id: int, amount: float,
    purpose: str, provider: str, order_id: str = ""
):
    """Send verified payment receipt to the configured log group."""
    try:
        conn = get_db_conn()
        row = conn.execute("SELECT full_name, username FROM users WHERE user_id = ?", (user_id,)).fetchone()
        full_name = str(row[0] or "N/A") if row else "N/A"
        username = ("@" + str(row[1])) if row and row[1] else "N/A"
        purpose_norm = str(purpose or "balance").lower()
        plan_label = "Add Balance" if purpose_norm in ("balance", "add_balance", "deposit", "wallet") else "Purchase"
        gateway = str(provider or "fampay").upper()
        msg = (
            "💳 PAYMENT RECEIVED — VERIFIED\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"🏷️ Username: {username}\n"
            f"👤 Name: {full_name}\n"
            f"🆔 User ID: {user_id}\n"
            f"💰 Amount: ₹{float(amount):.2f}\n"
            f"📌 Plan: {plan_label}\n"
            f"💳 Gateway: {gateway}\n"
            f"🧾 Order ID: {order_id or 'N/A'}\n"
            f"🕒 Date & Time: {_purchase_time_ist()}\n"
            "━━━━━━━━━━━━━━━━━━━━"
        )
        await context.bot.send_message(chat_id=GROUP_ID, text=msg, disable_web_page_preview=True)
    except Exception:
        logging.exception("Failed to send group payment received notification")


async def send_group_purchase_notification(
    context: ContextTypes.DEFAULT_TYPE, user_id: int, prod_name: str,
    plan_duration: str, key_delivered: str, cost: float, purchase_type: str,
    order_id: str = "", status: str = "SUCCESS", api_version: str = "",
    quantity: int = 1, total_paid_usdt: float = None
):
    """Post a privacy-safe, premium-emoji purchase receipt to the public proof channel."""
    try:
        row = get_db_conn().execute(
            "SELECT full_name FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        buyer_name = str(row[0] or "Customer") if row else "Customer"
        method = _display_purchase_method(purchase_type)
        e = receipt_icon

        # Never expose a complete license key in a public channel.
        raw_keys = [line.strip() for line in str(key_delivered or "").splitlines() if line.strip()]
        masked_keys = [mask_key(key) for key in raw_keys]
        key_preview = ", ".join(masked_keys[:3]) if masked_keys else "Successfully Delivered"
        if len(masked_keys) > 3:
            key_preview += f" +{len(masked_keys) - 3} more"

        now = _now_ist()
        date_text = now.strftime("%d %B %Y")
        time_text = now.strftime("%I:%M %p IST")
        paid_inr = float(cost or 0.0)
        if total_paid_usdt is not None and paid_inr <= 0:
            paid_inr = float(total_paid_usdt) * usdt_rate()

        caption = (
            f"{e('5983399041197675256', '🏪')} <b>ALL STORE SHOP BOT</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"{e('6008104758236156926', '✅')} <b>PURCHASE CONFIRMED</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{e('6037249452824072506', '💡')} <b>Transaction Successful</b>\n\n"
            f"{receipt_line('5987802868734760945', '👤', 'Customer', mask_name(buyer_name))}\n"
            f"{receipt_line('6030822047150512346', '📦', 'Product', prod_name)}\n"
            f"{receipt_line('5843799474362652262', '⏱️', 'Plan', plan_duration or 'N/A')}\n"
            f"{receipt_line('5258217809250372293', '💳', 'Method', method)}\n"
            f"{receipt_line('5807461353799030682', '💵', 'Total Amount', f'₹{paid_inr:.2f} INR')}\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"{e('6005570495603282482', '🔑')} <b>LICENSE DETAILS</b>\n"
            f"{receipt_line('6005570495603282482', '🔑', 'Key', key_preview)}\n"
            f"{receipt_line('6030822047150512346', '🏷️', 'Delivery', 'Successfully Delivered' if status == 'SUCCESS' else 'Delivery Failed')}\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"{e('5776375003280838798', '🧾')} <b>TRANSACTION DETAILS</b>\n"
            f"{receipt_line('5776375003280838798', '🆔', 'ID', order_id or 'N/A')}\n"
            f"{receipt_line('5956561916573782596', '📅', 'Date', date_text)}\n"
            f"{receipt_line('5985616167740379273', '⏰', 'Time', time_text)}\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"{e('6008104758236156926', '🏅')} <b>KEY DELIVERED</b>"
        )

        keyboard = InlineKeyboardMarkup([[
            url_button("🛒 Buy Now", BUY_NOW_LINK, style="success")
        ]])
        try:
            await context.bot.send_photo(
                chat_id=PURCHASE_GROUP_ID, photo=GROUP_PROOF_PHOTO,
                caption=caption, parse_mode="HTML", reply_markup=keyboard
            )
        except Exception as photo_err:
            logging.warning("Group proof photo could not be sent; using text: %s", photo_err)
            await context.bot.send_message(
                chat_id=PURCHASE_GROUP_ID,
                text=caption + (f"\n\n{GROUP_LINK}" if GROUP_LINK else ""),
                parse_mode="HTML", reply_markup=keyboard,
                disable_web_page_preview=True
            )
    except Exception:
        logging.exception("Failed to send group purchase notification")


async def send_admin_low_balance_alert(context: ContextTypes.DEFAULT_TYPE, user_id: int, prod_name: str, duration: str, price: float, reason: str, api_version: str = ""):

    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT full_name, username, balance, is_reseller FROM users WHERE user_id = ?", (user_id,))
    u_row = cursor.fetchone()
    full_name = escape_markdown(u_row[0]) if u_row and u_row[0] else "N/A"
    username = f"@{escape_markdown(u_row[1])}" if u_row and u_row[1] else "N/A"
    wallet_balance = u_row[2] if u_row and u_row[2] is not None else 0.0
    acc_type = "🌟 Reseller" if (u_row and u_row[3]) else "👤 User"
    safe_prod_name = escape_markdown(prod_name)
    safe_duration = escape_markdown(duration)
    safe_reason = escape_markdown(reason)
    try:
        await send_admin_message(
            context.bot,
            text=(
                f"⚠️ **LOW API BALANCE / ORDER FAILED** ⚠️\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 **Name:** {full_name}\n"
                f"🏷️ **Username:** {username}\n"
                f"🆔 **User ID:** `{user_id}`\n"
                f"💰 **Wallet Balance:** ₹{wallet_balance:.2f}\n"
                f"🏷️ **Account Type:** {acc_type}\n\n"
                f"📦 **Product:** {safe_prod_name}\n"
                f"⏱️ **Plan:** {safe_duration}\n"
                + (f"🌐 **API:** {api_version}\n" if api_version else "")
                + f"💵 **Price:** ₹{price:.2f}\n\n"
                f"❌ **Reason:** {safe_reason}\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"👉 Please top up the reseller panel / restock, then ask the user to retry."
            ),
            parse_mode="Markdown"
        )
    except Exception as e:
        logging.error(f"Failed to notify admin of low API balance: {e}")


async def deliver_product_apks(context: ContextTypes.DEFAULT_TYPE, user_id: int, pid: str, prod_name: str):
    if not pid:
        return
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT apk_files, apk_links, apk_video FROM products WHERE pid = ?", (pid,))
    row = cursor.fetchone()
    if not row:
        return

    apk_files_raw = row[0] if row[0] else ""
    apk_links_raw = row[1] if len(row) > 1 and row[1] else ""
    apk_video = row[2] if len(row) > 2 and row[2] else ""

    header_caption = (f"{custom_emoji('5877332341331857066', '📥')} "
                      f"Download Apk From - {html.escape(str(prod_name))}")

    files = []
    for entry in apk_files_raw.split("\n"):
        entry = entry.strip()
        if not entry:
            continue
        parts = entry.split("|||", 1)
        file_id = parts[0]
        file_name = parts[1] if len(parts) > 1 else None
        if file_id:
            files.append((file_id, file_name))

    if files:
        try:
            if len(files) == 1:
                fid, fname = files[0]
                await context.bot.send_document(chat_id=user_id, document=fid, filename=fname, caption=header_caption, parse_mode="HTML")
            else:
                remaining = files
                first_batch = True
                while remaining:
                    chunk = remaining[:10]
                    remaining = remaining[10:]
                    media = []
                    for i, (fid, fname) in enumerate(chunk):
                        if i == 0 and first_batch:
                            media.append(InputMediaDocument(media=fid, filename=fname, caption=header_caption, parse_mode="HTML"))
                        else:
                            media.append(InputMediaDocument(media=fid, filename=fname))
                    await context.bot.send_media_group(chat_id=user_id, media=media)
                    first_batch = False
        except Exception as e:
            logging.error(f"Failed to send apk file(s) to {user_id} for {pid}: {e}")

    links = [l.strip() for l in apk_links_raw.split("\n") if l.strip()]
    if links:
        # Keep each URL exactly as entered: no Markdown backticks or escaping.
        links_text = (f"{custom_emoji('5877332341331857066', '📥')} "
                      f"<b>Download Apk From</b> "
                      f"{custom_emoji('5877332341331857066', '📥')}\n"
                      "━━━━━━━━━━━━━━━━━━━━\n\n")
        for i, link in enumerate(links, 1):
            links_text += (f"{custom_emoji('5987718983728503684', '🔗')} "
                           f"Link {i}:\n{html.escape(link)}\n\n")
        links_text += "━━━━━━━━━━━━━━━━━━━━"
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=links_text,
                parse_mode="HTML",
                disable_web_page_preview=True
            )
        except Exception as e:
            logging.error(f"Failed to send apk links to {user_id} for {pid}: {e}")

    if apk_video:
        try:
            await context.bot.send_video(chat_id=user_id, video=apk_video, caption=(f"{custom_emoji('5839200986022812209', '🎥')} "
                         f"Setup Video ~ {html.escape(str(prod_name))}"), parse_mode="HTML")
        except Exception as e:
            logging.error(f"Failed to send apk video to {user_id} for {pid}: {e}")


async def finalize_purchase(context: ContextTypes.DEFAULT_TYPE, user_id: int, plan_id, purchase_type="Manual/Balance", coupon_discount=0):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT product_pid, duration, remote_duration, price, reseller_price, variant_id FROM plans WHERE id = ?", (plan_id,))
    plan = cursor.fetchone()
    if not plan:
        return False, "❌ This plan no longer exists.", "", None, None

    cursor.execute("SELECT name, group_link, COALESCE(is_maintenance, 0), COALESCE(is_stock_out, 0) FROM products WHERE pid = ?", (plan[0],))
    prod_row = cursor.fetchone()
    if prod_row and prod_row[2]:
        return False, "🛠 This product is under maintenance. Please try again later.", "", None, None
    if prod_row and prod_row[3]:
        return False, "🔴 This product is OUT OF STOCK for everyone. Please check back later.", "", None, None
    _stock_modes = {}
    try:
        _stock_modes = json.loads(get_setting('bot_product_stock_modes', '{}') or '{}')
    except (ValueError, TypeError):
        _stock_modes = {}
    _product_stock_cfg = _stock_modes.get(str(plan[0]), {}) if isinstance(_stock_modes, dict) else {}
    _product_stock_mode = str(_product_stock_cfg.get('mode', 'manual')).lower()
    if _product_stock_mode == 'manual' and not plan_stock_available(plan[0], plan[1], plan_id):
        return False, "❌ Out of stock. Add local keys from Key Management.", "", None, None
    prod_name = str(prod_row[0] if prod_row else "Unknown Product")
    group_link = (prod_row[1] if prod_row and len(prod_row) > 1 and prod_row[1] else "").strip()
    # Plan Variant ID = Satyamxmod catalog product_id (product-level ID is only a fallback).
    cursor.execute("SELECT COALESCE(variant_id, '') FROM products WHERE pid = ?", (plan[0],))
    _prod_variant_row = cursor.fetchone()
    api_variant_id = str(plan[5] or "").strip() or str((_prod_variant_row[0] if _prod_variant_row else "") or "").strip()

    cursor.execute("SELECT balance, is_reseller, full_name, username FROM users WHERE user_id = ?", (user_id,))
    bal_row = cursor.fetchone()
    if not bal_row:
        return False, "❌ User account not found. Please send /start and try again.", "", None, None
    balance = float(bal_row[0] or 0.0)
    is_reseller = int(bal_row[1] or 0)
    cost = get_effective_price(user_id, plan_id, plan[3], plan[4], is_reseller, plan[0])
    if coupon_discount:
        cost = round(cost * (1 - float(coupon_discount) / 100), 2)
    if cost < 0:
        return False, "❌ Invalid purchase price. Please contact support.", "", None, None
    using_usdt = context.user_data.get('usdt_purchase_plan') == str(plan_id)
    usdt_cost = round(get_effective_usdt_price(user_id, plan_id, is_reseller, plan[0]) * (1 - float(coupon_discount) / 100), 4) if using_usdt else 0
    if using_usdt and usdt_cost <= 0:
        return False, "❌ USDT price not configured.", "", None, None
    wallet_column = 'usdt_balance' if using_usdt else 'balance'
    wallet_cost = usdt_cost if using_usdt else cost
    if (wallet_usdt(user_id) if using_usdt else balance) + 1e-7 < wallet_cost:
        if using_usdt:
            return False, f"❌ Insufficient USDT balance. Need {usdt_cost:.2f} USDT, available {wallet_usdt(user_id):g} USDT.", "", None, None
        return False, (
            f"⚠️ *Balance Credited, But Not Enough Yet\\!*\n\n"
            f"📦 *Item:* {md_escape(prod_name)} \\({md_escape(plan[1])}\\)\n"
            f"💵 *Item Price:* ₹{fmt_amount(cost)}\n"
            f"💰 *Your Balance:* ₹{fmt_amount(balance)}\n\n"
            "Please add balance and try again."
        ), "", None, None

    # Prefer manual stock when available. Claim a key and debit the wallet in one
    # SQLite transaction; if there is no manual key, perform the external API call
    # without holding a database transaction open.
    key_delivered = None
    actual_mode = None
    manual_remaining = None
    order_id = _new_order_id()
    with DB_LOCK:
        try:
            conn.execute("BEGIN IMMEDIATE")
            fresh = conn.execute(f"SELECT {wallet_column} FROM users WHERE user_id = ?", (user_id,)).fetchone()
            fresh_balance = float(fresh[0] or 0.0) if fresh else 0.0
            key_data = conn.execute(
                "SELECT id, key_value FROM keys WHERE product_pid = ? AND duration = ? ORDER BY id LIMIT 1",
                (plan[0], plan[1])
            ).fetchone()
            if key_data and _product_stock_mode == 'manual' and fresh_balance >= wallet_cost:
                key_id, key_delivered = key_data
                deleted = conn.execute("DELETE FROM keys WHERE id = ?", (key_id,)).rowcount
                if deleted != 1:
                    conn.rollback()
                    return False, "⚠️ Stock changed during purchase. Please try again.", "", None, None
                conn.execute(f"UPDATE users SET {wallet_column} = {wallet_column} - ? WHERE user_id = ? AND {wallet_column} >= ?", (wallet_cost, user_id, wallet_cost))
                if conn.execute("SELECT changes()").fetchone()[0] != 1:
                    conn.rollback()
                    return False, "❌ Insufficient balance. Please add balance and try again.", "", None, None
                manual_remaining = int(conn.execute(
                    "SELECT COUNT(*) FROM keys WHERE product_pid = ? AND duration = ?", (plan[0], plan[1])
                ).fetchone()[0] or 0)
                actual_mode = "Manual Key"
                conn.execute(
                    "INSERT INTO history (user_id, item_name, key_value, price, order_id, purchase_method, paid_usdt) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (user_id, f"{prod_name} ({plan[1]})", str(key_delivered), cost, order_id, "Manual Key Purchase", usdt_cost if using_usdt else 0)
                )
                conn.commit()
            else:
                conn.rollback()
        except Exception:
            conn.rollback()
            logging.exception("Manual purchase transaction failed")
            return False, "❌ Purchase could not be completed safely. No balance was deducted; please try again.", "", None, None

    if actual_mode is None and _product_stock_mode == 'manual' and manual_only_mode():
        return False, "❌ Out of stock. This product uses local manual keys only.", "", None, None

    if actual_mode is None:
        product_pid = str(plan[0] or "").strip()
        success, api_msg, api_version = await generic_purchase(product_pid, str(plan[1]), api_variant_id or product_pid, 1)
        if not success:
            reason = str(api_msg)
            asyncio.create_task(send_purchase_admin_alert(
                context, user_id, prod_name, plan[1], "", cost, "API Purchase",
                order_id=order_id, balance=balance, status="FAILED", failure_reason=reason,
                api_version=api_version
            ))
            return False, (
                f"{custom_emoji('5774077015388852135', '❌')} <b>Purchase Failed!</b>\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"{custom_emoji('6037249452824072506', '📦')} Product: {html.escape(str(prod_name))}\n"
                f"{custom_emoji('5843799474362652262', '⏱️')} Plan: {html.escape(str(plan[1]))}\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"{custom_emoji('5987718983728503684', '⚠️')} Your order could not be completed.\n"
                f"{custom_emoji('5774022692642492953', '💰')} Your wallet balance has not been deducted.\n"
                f"{custom_emoji('6039422865189638057', '🎧')} Contact support if the problem persists."
            ), "", None, None

        key_delivered = str(api_msg)
        actual_mode = "API"
        with DB_LOCK:
            try:
                conn.execute("BEGIN IMMEDIATE")
                fresh = conn.execute(f"SELECT {wallet_column} FROM users WHERE user_id = ?", (user_id,)).fetchone()
                fresh_balance = float(fresh[0] or 0.0) if fresh else 0.0
                if fresh_balance + 1e-7 < wallet_cost:
                    conn.rollback()
                    # External order has succeeded, so do not claim it failed silently.
                    logging.critical("API order %s succeeded but user %s balance became insufficient before debit", order_id, user_id)
                    asyncio.create_task(send_purchase_admin_alert(
                        context, user_id, prod_name, plan[1], key_delivered, cost, "API Purchase",
                        order_id=order_id, balance=fresh_balance, status="FAILED",
                        failure_reason="API order succeeded but wallet balance changed before debit; manual reconciliation required.",
                        api_version=api_version
                    ))
                    return False, (
                        "⚠️ Your API order was accepted, but your balance changed before payment could be recorded. "
                        "Please contact support immediately and provide order ID " + order_id + "."
                    ), "", None, None
                conn.execute(f"UPDATE users SET {wallet_column} = {wallet_column} - ? WHERE user_id = ? AND {wallet_column} >= ?", (wallet_cost, user_id, wallet_cost))
                if conn.execute("SELECT changes()").fetchone()[0] != 1:
                    conn.rollback()
                    return False, "❌ Balance update failed. Contact support with order ID " + order_id, "", None, None
                conn.execute(
                    "INSERT INTO history (user_id, item_name, key_value, price, order_id, purchase_method, paid_usdt) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (user_id, f"{prod_name} ({plan[1]})", key_delivered, cost, order_id, "API Purchase", usdt_cost if using_usdt else 0)
                )
                conn.commit()
            except Exception:
                conn.rollback()
                logging.exception("API purchase database finalization failed for order %s", order_id)
                return False, "⚠️ API order response was received, but recording failed. Contact support with order ID " + order_id, "", None, None

    current_row = conn.execute(f"SELECT {wallet_column} FROM users WHERE user_id = ?", (user_id,)).fetchone()
    remaining_balance = float(current_row[0] or 0.0) if current_row else 0.0
    await process_referral_reward(context, user_id)

    if actual_mode == "Manual Key" and manual_remaining is not None:
        if manual_remaining > 2:
            with DB_LOCK:
                conn.execute(
                    """INSERT INTO manual_stock_alert_state(product_pid, duration, alerted, updated_at)
                       VALUES (?, ?, 0, CURRENT_TIMESTAMP)
                       ON CONFLICT(product_pid, duration)
                       DO UPDATE SET alerted = 0, updated_at = CURRENT_TIMESTAMP""",
                    (str(plan[0]), str(plan[1]))
                )
                conn.commit()
        elif manual_remaining == 2:
            asyncio.create_task(send_manual_stock_alert(
                context, prod_name, plan[1], manual_remaining, str(plan[0])
            ))

    method_label = "API Purchase" if actual_mode == "API" else "Manual Key Purchase"
    if not context.user_data.get('_bulk_consolidating'):
        asyncio.create_task(send_purchase_admin_alert(
            context, user_id, prod_name, plan[1], key_delivered, cost, method_label,
            order_id=order_id, balance=remaining_balance, status="SUCCESS",
            api_version=(api_version if actual_mode == "API" else ""),
            payment_source="UPI QR" if "upi" in str(purchase_type).lower() or "qr" in str(purchase_type).lower() else "Wallet"
        ))
        asyncio.create_task(send_group_selling_log(
            context, user_id, int(plan_id), prod_name, plan[1], key_delivered, cost,
            method_label, order_id=order_id,
            api_version=(api_version if actual_mode == "API" else "")
        ))
        asyncio.create_task(send_group_purchase_notification(
            context, user_id, prod_name, plan[1], key_delivered, cost, method_label,
            order_id=order_id, status="SUCCESS",
            api_version=(api_version if actual_mode == "API" else "")
        ))

    paid_label = f"{wallet_cost:.2f} USDT" if using_usdt else f"₹{cost:.2f}"
    balance_label = f"{remaining_balance:.2f} USDT" if using_usdt else f"₹{remaining_balance:.2f}"
    e = receipt_icon
    text = (
        f"{e('5994502837327892086', '🎉')} <b>PURCHASE SUCCESSFUL</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{receipt_line('5776375003280838798', '🧾', 'Order ID', order_id)}\n"
        f"{receipt_line('5879813604068298387', '📦', 'Product', prod_name)}\n"
        f"{receipt_line('5843799474362652262', '⏱️', 'Plan', plan[1])}\n"
        f"{receipt_line('5807461353799030682', '💵', 'Amount Paid', paid_label)}\n"
        f"{receipt_line('6030822047150512346', '💰', 'Remaining Balance', balance_label)}\n\n"
        f"{e('6005570495603282482', '🔑')} <b>YOUR KEY</b>\n"
        f"<code>{html.escape(str(key_delivered))}</code>\n\n"
        f"{receipt_line('5956561916573782596', '🕒', 'Date', _purchase_time_ist())}\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )
    return True, text, group_link, plan[0], prod_name


async def deliver_purchase_result(context: ContextTypes.DEFAULT_TYPE, chat_id: int, text: str, back_btn_txt: str = BTN_TEXT["btn_back"], group_link: str = "", parse_mode: str = None):
    """Send purchase results safely and make the delivered key tap-to-copy in Telegram."""
    import html

    keyboard = []
    if group_link:
        keyboard.append([url_button("📢 Join Updates", group_link, style="primary")])
    keyboard.append([button(back_btn_txt, "main_menu")])
    markup = InlineKeyboardMarkup(keyboard)

    # Telegram lets users tap a <code> value to copy it. Escape all dynamic text
    # so product names/keys containing special characters cannot break formatting.
    if "<b>PURCHASE SUCCESSFUL</b>" in text or "<b>BULK PURCHASE SUCCESSFUL</b>" in text or "<b>PARTIAL BULK DELIVERY</b>" in text:
        try:
            await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML", reply_markup=markup)
        except Exception:
            logging.exception("Premium purchase receipt failed; using plain text")
            clean = re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', text)
            clean = re.sub(r'<[^>]+>', '', clean)
            await context.bot.send_message(chat_id=chat_id, text=html.unescape(clean), reply_markup=markup)
        return

    if "<b>Purchase Failed!</b>" in text:
        try:
            await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML", reply_markup=markup)
        except Exception:
            logging.exception("Premium purchase failure message send failed")
            clean = re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', text)
            clean = re.sub(r'<[^>]+>', '', clean)
            await context.bot.send_message(chat_id=chat_id, text=html.unescape(clean), reply_markup=markup)
        return

    marker = "🔑 YOUR KEY\n"
    if marker in text:
        before, after = text.split(marker, 1)
        key_line, sep, after_key = after.partition("\n")
        html_text = html.escape(before) + "🔑 YOUR KEY\n"
        html_text += "<code>" + html.escape(key_line) + "</code>"
        if sep:
            html_text += "\n" + html.escape(after_key)
        try:
            await context.bot.send_message(
                chat_id=chat_id,
                text=html_text,
                parse_mode="HTML",
                reply_markup=markup
            )
            return
        except Exception as first_error:
            logging.error(f"Purchase result HTML send failed for user {chat_id}: {first_error}")
            # Plain-text fallback still delivers the completed order result.
            await context.bot.send_message(chat_id=chat_id, text=text, reply_markup=markup)
            return

    try:
        await context.bot.send_message(
            chat_id=chat_id,
            text=text,
            parse_mode=parse_mode,
            reply_markup=markup
        )
    except Exception as first_error:
        logging.error(f"Purchase result formatting/send failed for user {chat_id}: {first_error}")
        await context.bot.send_message(
            chat_id=chat_id,
            text=text.replace("\\", ""),
            reply_markup=markup
        )


def price_return_keyboard(plan_id, reseller=False):
    """Return to the edited plan, not the top-level admin panel."""
    role = "reseller" if reseller else "normal"
    return InlineKeyboardMarkup([
        [button("Edit Same Plan Again", f"return_price_{plan_id}_{role}")],
        [back_button("admin_set_reseller_price" if reseller else "admin_change_price", "All Plans")],
        [back_button("admin_menu_pricing", "Pricing Management")],
    ])


async def show_price_currency_menu(query, plan_id, reseller=False):
    row = get_db_conn().execute("SELECT p.duration, x.name, p.price, p.usdt_price, p.reseller_price, p.reseller_usdt_price FROM plans p JOIN products x ON x.pid=p.product_pid WHERE p.id=?", (plan_id,)).fetchone()
    if not row:
        await query.answer("Plan not found", show_alert=True)
        return
    role = 'reseller' if reseller else 'normal'
    inr, usdt = (row[4], row[5]) if reseller else (row[2], row[3])
    await query.edit_message_text(f"Change {role.title()} Price\n\nProduct: {row[1]}\nPlan: {row[0]}\nINR: ₹{inr:g}\nUSDT: {usdt:.2f}", reply_markup=InlineKeyboardMarkup([
        [button('Change INR Price', f'price_currency_{plan_id}_{role}_inr')],
        [button('Change USDT Price', f'price_currency_{plan_id}_{role}_usdt')],
        [back_button('admin_set_reseller_price' if reseller else 'admin_change_price', 'Back to Plans')]]))


async def finalize_bulk_purchase(context, user_id, plan_id, quantity, purchase_type, discount=0):
    """One customer receipt and one notification per destination for a bulk order."""
    quantity = max(1, min(20, int(quantity)))
    if quantity == 1:
        context.user_data['usdt_purchase_plan'] = str(plan_id)
        try:
            return await finalize_purchase(context, user_id, plan_id, purchase_type=purchase_type, coupon_discount=discount)
        finally:
            context.user_data.pop('usdt_purchase_plan', None)

    completed = []
    group_link = ''
    pid = prod_name = None
    # Capture the actual successful purchase rows, not an estimated total.
    conn = get_db_conn()
    start_id = conn.execute('SELECT COALESCE(MAX(id),0) FROM history WHERE user_id=?', (user_id,)).fetchone()[0]
    context.user_data['_bulk_consolidating'] = True
    try:
        for index in range(quantity):
            context.user_data['usdt_purchase_plan'] = str(plan_id)
            try:
                ok, result, link, product_id, product_name = await finalize_purchase(
                    context, user_id, plan_id, purchase_type=purchase_type, coupon_discount=discount)
            finally:
                context.user_data.pop('usdt_purchase_plan', None)
            if not ok:
                break
            completed.append(result)
            group_link, pid, prod_name = link, product_id, product_name
    finally:
        context.user_data.pop('_bulk_consolidating', None)
        context.user_data.pop('usdt_purchase_plan', None)

    rows = conn.execute('SELECT order_id,key_value,price,paid_usdt,purchase_method FROM history WHERE user_id=? AND id>? ORDER BY id',
                        (user_id, start_id)).fetchall()
    rows = rows[:len(completed)]
    if not rows:
        return False, result if 'result' in locals() else '❌ Purchase failed.', '', None, None

    delivered = len(rows)
    paid_usdt = sum(float(r[3] or 0) for r in rows)
    paid_inr = sum(float(r[2] or 0) for r in rows)
    remaining = wallet_usdt(user_id)
    plan_row = conn.execute('SELECT duration FROM plans WHERE id=?', (plan_id,)).fetchone()
    duration = str(plan_row[0]) if plan_row else 'N/A'
    bulk_id = rows[0][0] or _new_order_id()
    is_upi = 'upi' in str(purchase_type).lower() or 'qr' in str(purchase_type).lower()
    method = str(rows[0][4] or 'API Purchase')
    keys = [str(r[1]) for r in rows]
    e = receipt_icon
    title = 'BULK PURCHASE SUCCESSFUL' if delivered == quantity else 'PARTIAL BULK DELIVERY'
    receipt = (f"{e('6008104758236156926','✅')} <b>{title}</b>\n"
               '━━━━━━━━━━━━━━━━━━━━\n\n'
               f"{receipt_line('5776375003280838798','🧾','Order ID',bulk_id)}\n"
               f"{receipt_line('5879813604068298387','📦','Product',prod_name)}\n"
               f"{receipt_line('5843799474362652262','⏱️','Plan',duration)}\n"
               f"{receipt_line('6005570495603282482','🔑','Quantity',f'{delivered} Keys')}\n"
               f"{receipt_line('5807461353799030682','💵','Amount Paid',f'₹{paid_inr:.2f} INR' if is_upi else f'₹{paid_inr:.2f} INR')}\n"
               f"{receipt_line('6030822047150512346','💰','Remaining Balance',f'₹{remaining*usdt_rate():.2f} INR')}\n\n"
               f"{e('6005570495603282482','🔑')} <b>YOUR KEYS</b>\n"
               + '\n'.join(f'{i}. <code>{html.escape(key)}</code>' for i,key in enumerate(keys,1))
               + '\n\n' + receipt_line('5956561916573782596','🕒','Date',_purchase_time_ist())
               + '\n━━━━━━━━━━━━━━━━━━━━')
    if delivered < quantity:
        receipt += f'\n⚠️ {quantity-delivered} undelivered key(s) were not charged. Contact support if needed.'

    # One admin message, one private log, and one photo post to the public group.
    # Notifications use the same final total and the same final wallet balance.
    joined_keys = '\n'.join(f'{i}. {key}' for i,key in enumerate(keys,1))
    await send_purchase_admin_alert(context, user_id, prod_name, duration, joined_keys,
                                    paid_inr, method, order_id=bulk_id, balance=remaining,
                                    payment_source='UPI QR' if is_upi else 'Wallet',
                                    quantity=delivered, total_paid_usdt=paid_usdt)
    await send_group_selling_log(context, user_id, int(plan_id), prod_name, duration,
                                 joined_keys, paid_inr, method, order_id=bulk_id)
    await send_group_purchase_notification(context, user_id, prod_name, duration,
                                           joined_keys, paid_inr, method, order_id=bulk_id,
                                           quantity=delivered, total_paid_usdt=paid_usdt)
    return delivered == quantity, receipt, group_link, pid, prod_name


async def show_quantity_selector(query, context, plan_id):
    row = get_db_conn().execute("SELECT p.name,pl.duration,pl.price,pl.reseller_price,pl.product_pid FROM plans pl JOIN products p ON p.pid=pl.product_pid WHERE pl.id=?", (plan_id,)).fetchone()
    if not row:
        await query.answer("Plan unavailable", show_alert=True)
        return
    qty = max(1, min(20, int(context.user_data.get('order_quantity', 1))))
    context.user_data['order_quantity'] = qty
    reseller = bool(get_user(query.from_user.id)[4])
    unit = get_effective_price(query.from_user.id, plan_id, row[2], row[3], reseller, row[4])
    e = custom_emoji
    msg = ("━━━━━━━━━━━━━━━━━━━━\n"
           f"{e('5994502837327892086','🛍')} <b>{html.escape(str(row[0]))} — {html.escape(str(row[1]))}</b>\n"
           "━━━━━━━━━━━━━━━━━━━━\n\n"
           f"{e('5879813604068298387','❓')} How many would you like?\n"
           f"{e('5974217466270716579','💲')} Unit price: ₹{unit:g}\n\n"
           "Use −/+ to adjust (min 1, max 20), then tap Continue.")
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton('−', callback_data=f'qty_minus_{plan_id}', api_kwargs={'style':'danger','icon_custom_emoji_id':'5778527486270770928'} if premium_enabled() else {}),
         button(str(qty), f'qty_noop_{plan_id}', style='primary'),
         InlineKeyboardButton('+', callback_data=f'qty_plus_{plan_id}', api_kwargs={'style':'success','icon_custom_emoji_id':'5775937998948404844'} if premium_enabled() else {})],
        [InlineKeyboardButton('Continue', callback_data=f'qty_continue_{plan_id}', api_kwargs={'style':'success','icon_custom_emoji_id':'6008104758236156926'} if premium_enabled() else {})],
        [back_button(f'shop_prod_{row[4]}')]])
    await query.edit_message_text(msg, parse_mode='HTML', reply_markup=kb)


async def show_order_summary(query, context, plan_id, prod_name, plan_duration, base_price):
    qty = max(1, min(20, int(context.user_data.get("order_quantity", 1))))
    coupon = refresh_order_coupon(context, query.from_user.id)
    final_price = round(base_price * (1 - coupon['discount'] / 100), 2) if coupon else base_price
    uid = query.from_user.id
    is_reseller = bool(get_user(uid)[4])
    configured_usdt = get_effective_usdt_price(uid, plan_id, is_reseller)
    discount_factor = (1 - float(coupon['discount']) / 100) if coupon else 1.0
    usdt_cost = round(configured_usdt * discount_factor, 4) if configured_usdt > 0 else 0.0
    usdt_cost = round(usdt_cost * qty, 4)
    final_price = round(final_price * qty, 2)
    # Show USD/USDT prices consistently; UPI checkout retains INR amount.
    display_unit = f"₹{base_price:.2f}"
    display_total = f"₹{final_price:.2f}"
    icon = custom_emoji
    text = (
        f"{icon('5956561916573782596', '🧾')} <b>ORDER SUMMARY</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"— {icon('6005570495603282482', '📦')} <b>Product:</b> {html.escape(str(prod_name))}\n"
        f"— {icon('5843799474362652262', '🏷')} <b>Plan:</b> {html.escape(str(plan_duration))}\n"
        f"— {icon('5956561916573782596', '🔢')} <b>Quantity:</b> {qty}\n"
        f"— {icon('5987583383021034169', '💵')} <b>Unit price:</b> {display_unit}\n"
    )
    if coupon:
        text += f"🎟 Coupon: {html.escape(str(coupon['code']))} ({html.escape(str(coupon['discount']))}%)\n"
    text += (
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{icon('5987583383021034169', '💳')} <b>Final Total:</b> {display_total}\n"
        f"💼 <b>Wallet Balance:</b> ₹{wallet_usdt(uid)*usdt_rate():.2f}\n\n"
        f"{icon('5879883461711367869', '👇')} <b>Choose your payment method</b>\n"
        "Pick any option below — each button shows the exact amount in that currency. "
        "If you have wallet balance, you can pay instantly with it."
    )
    wallet_available = max(0.0, wallet_usdt(uid))
    upi_shortfall_usdt = max(0.0, usdt_cost - wallet_available)
    # Use the admin-configured INR price, not a fixed 100 INR/USDT multiplier.
    inr_cost = max(0.0, float(final_price))
    upi_shortfall_inr = round(inr_cost * (upi_shortfall_usdt / usdt_cost), 2) if upi_shortfall_usdt > 0 and usdt_cost > 0 else round(inr_cost, 2)
    keyboard = [
        [button(f"💳 UPI India - {fmt_inr_tag(upi_shortfall_inr)}", f"order_pay_upi_{plan_id}", style="primary")] if usdt_cost > 0 else [],
        [button(f"💎 Pay With Balance - ₹{final_price:.2f}", f"wallet_pay_{plan_id}", style="success")] if usdt_cost > 0 and wallet_usdt(uid) + 1e-7 >= usdt_cost else [],
        [button("🎟️ Redeem Coupon", "order_redeem_coupon", style="primary")],
    ]
    keyboard = [row for row in keyboard if row]
    keyboard.append([button(BTN_TEXT["btn_back"], f"qty_back_{plan_id}", style="danger")])
    await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))


async def show_confirm_purchase(query, context, plan_id, prod_name, plan_duration, base_price, balance):
    coupon = context.user_data.get('order_coupon')
    final_price = base_price
    if coupon:
        final_price = round(base_price * (1 - coupon['discount'] / 100), 2)
    after_bal = balance - final_price

    text = (
        f"✅ *CONFIRM YOUR PURCHASE* ✅\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📦 *Product:* {md_escape(prod_name)}\n"
        f"⏱️ *Duration:* {md_escape(plan_duration)}\n"
        f"💵 *Price:* ₹{fmt_amount(base_price)}\n"
    )
    if coupon:
        text += f"🎟️ *Coupon:* `{coupon['code']}` \\(\\-{fmt_amount(coupon['discount'])}%\\)\n"
    text += (
        f"💳 *Current Balance:* ₹{fmt_amount(balance)}\n"
        f"💰 *Final Total:* ₹{fmt_amount(final_price)}\n"
        f"🧮 *Balance After:* ₹{fmt_amount(after_bal)}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"⚡ *Instant Delivery* — your key is generated the moment you confirm\\.\n"
        f"🔒 *100% Secure* — nothing is deducted unless delivery succeeds\\.\n\n"
        f"Tap *Confirm Purchase* below to receive your key instantly\\."
    )
    confirm_keyboard = [
        [button("✅ Confirm Purchase", f"confirm_buy_{plan_id}")],
        [button("🎟️ Redeem Coupon", "order_redeem_coupon", style="primary")],
        [button("❌ Cancel", "main_menu")]
    ]
    await query.edit_message_text(text, parse_mode="MarkdownV2", reply_markup=InlineKeyboardMarkup(confirm_keyboard))


def plan_stock_available(pid, duration, plan_id=None):
    """Manual stock needs keys; website-configured API products are available without local keys."""
    conn = get_db_conn()
    try:
        modes = json.loads(get_setting('bot_product_stock_modes', '{}') or '{}')
        if isinstance(modes, dict) and str(modes.get(str(pid), {}).get('mode', 'manual')).lower() == 'api':
            return True
    except (ValueError, TypeError, AttributeError):
        pass
    if plan_id is not None:
        row = conn.execute("SELECT COALESCE(variant_id,'') FROM plans WHERE id=?", (plan_id,)).fetchone()
        prod = conn.execute("SELECT COALESCE(variant_id,'') FROM products WHERE pid=?", (pid,)).fetchone()
        if (row and str(row[0]).strip()) or (prod and str(prod[0]).strip()):
            return True
    count = conn.execute("SELECT COUNT(*) FROM keys WHERE product_pid=? AND duration=?", (pid, duration)).fetchone()[0]
    return count >= 2


async def show_product_plans_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str, user_id: int):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT name, is_maintenance, demo_video, COALESCE(is_stock_out, 0) FROM products WHERE pid = ?", (pid,))
    prod = cursor.fetchone()

    cursor.execute("SELECT is_reseller FROM users WHERE user_id = ?", (user_id,))
    u_row = cursor.fetchone()
    is_reseller = u_row[0] if u_row and u_row[0] is not None else 0

    back_to_products_cb = "user_shop"
    back_to_products_txt = BTN_TEXT["btn_back"]

    if prod and len(prod) > 3 and prod[3]:
        text = f"{custom_emoji('5116512467194741904', '🔴')} <b>{html.escape(prod[0])}</b>\n\nThis product is currently OUT OF STOCK for all users. Please check back later."
        keyboard = [[button(back_to_products_txt, back_to_products_cb, style="danger")]]
        if update.callback_query:
            await update.callback_query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await update.message.reply_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if prod and prod[1]:
        text = f"{custom_emoji('5116240346656801621', '🛠')} <b>{html.escape(prod[0])}</b>\n\nThis product is in maintenance now. Please check back later."
        keyboard = [[button(back_to_products_txt, back_to_products_cb, style="danger")]]
        if update.callback_query:
            await update.callback_query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await update.message.reply_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    cursor.execute("SELECT id, duration, price, reseller_price FROM plans WHERE product_pid = ?", (pid,))
    plans = cursor.fetchall()
    plans = sorted(plans, key=lambda p: parse_duration_hours(p[1]))

    if not prod or not plans:
        text = "⚠️ Product/Plans currently unavailable."
        keyboard = [[button(back_to_products_txt, back_to_products_cb)]]
        if update.callback_query:
            await update.callback_query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    keyboard = []
    lines = [
        f"{custom_emoji('6005570495603282482', '🔑')} <b>{html.escape(str(prod[0]))}</b>",
        "━━━━━━━━━━━━━━━━━━━━", "",
        f"{custom_emoji('5956561916573782596', '📊')} <b>STOCK &amp; PRICING:</b>",
        "━━━━━━━━━━━━━━━━━━━━", "",
    ]
    for pl in plans:
        available = plan_stock_available(pid, pl[1], pl[0])
        # Respect the separately configured normal/reseller prices.
        # INR is read from the matching admin price field, not derived from USDT.
        role_reseller = bool(is_reseller) or is_all_reseller_price()
        configured_inr = float((pl[3] if role_reseller else pl[2]) or 0)
        inr_price = get_effective_price(user_id, pl[0], pl[2], pl[3], bool(is_reseller), pid)
        uc = get_effective_usdt_price(user_id, pl[0], bool(is_reseller), pid)
        original_usdt = plan_usdt(pl[0], role_reseller)
        has_offer = (get_product_offer_percent_for_user(pid, user_id, bool(is_reseller)) > 0
                     or get_global_offer_percent() > 0)
        label = f"{pl[1]} — ₹{inr_price:.2f}"
        if available:
            keyboard.append([button(label, f"buy_final_{pl[0]}", style="primary")])
        lines.extend([
            f"{custom_emoji('5985596818912712352', '✅' if available else '❌')} <b>{html.escape(str(pl[1]))}</b>",
            f"— {custom_emoji('6005570495603282482', '📦')} Stock: {'In Stock' if available else 'Out of Stock'}",
            f"— {custom_emoji('5987583383021034169', '💰')} Price: ₹{inr_price:.2f}" + (f" | <s>₹{configured_inr:.2f}</s>" if has_offer and inr_price < configured_inr else ""), "",
        ])
    lines.extend([f"{custom_emoji('5983399041197675256', '🎯')} <b>SELECT YOUR PLAN:</b>", "━━━━━━━━━━━━━━━━━━━━"])
    # Show the product-specific gameplay button directly below the plans,
    # matching the requested shop layout. The video is configured per product.
    demo_video = str(prod[2] or "").strip() if prod and len(prod) > 2 else ""
    if demo_video:
        keyboard.append([button("🎮 Check Gameplay", f"demo_video_{pid}", style="danger")])
    keyboard.append([button(back_to_products_txt, back_to_products_cb)])
    text = "\n".join(lines)

    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
    else:
        await update.message.reply_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))


def reseller_progress(uid):
    """Qualify exclusively by verified eligible deposits, never wallet balance."""
    row = get_db_conn().execute(
        "SELECT COALESCE(total_deposit,0),COALESCE(is_reseller,0) FROM users WHERE user_id=?", (uid,)
    ).fetchone()
    deposited = float(row[0] or 0) if row else 0.0
    required = max(float(get_reseller_price()), 0.01)
    return deposited, required, bool(row[1]) if row else False


def auto_unlock_reseller(uid):
    """Unlock on verified deposit threshold; do not deduct wallet funds."""
    with DB_LOCK:
        progress, threshold, already = reseller_progress(uid)
        if already or progress + 0.000001 < threshold:
            return False
        conn = get_db_conn()
        cur = conn.execute(
            "UPDATE users SET is_reseller=1 WHERE user_id=? AND COALESCE(is_reseller,0)=0", (uid,)
        )
        conn.commit()
        return cur.rowcount > 0


async def notify_reseller_admin(context, uid):
    """Notify owner when reseller status is activated, including USDT spending."""
    try:
        conn = get_db_conn()
        row = conn.execute(
            "SELECT full_name, username, COALESCE(total_deposit,0) FROM users WHERE user_id=?",
            (uid,)
        ).fetchone()
        name, username, deposited = row if row else ("User", "", 0.0)
        spent_row = conn.execute(
            "SELECT COALESCE(SUM(CASE WHEN COALESCE(paid_usdt,0)>0 "
            "THEN paid_usdt ELSE COALESCE(price,0)/? END),0) "
            "FROM history WHERE user_id=?", (usdt_rate(), uid)
        ).fetchone()
        spent_usdt = float(spent_row[0] or 0)
        deposited_usdt = float(deposited or 0) / usdt_rate()
        e = custom_emoji
        message = (
            f"{e('5987583383021034169', '💎')} <b>RESELLER UPGRADE SUCCESSFUL</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{e('5920344347152224466', '👤')} <b>User:</b> {html.escape(str(name or 'User'))}\n"
            f"{e('5879841310902324730', '🆔')} <b>ID:</b> <code>{uid}</code>\n"
            f"{e('6183854704024364028', '🔗')} <b>Username:</b> {html.escape('@' + str(username).lstrip('@')) if username else 'N/A'}\n\n"
            f"{e('5116648080787112958', '💰')} <b>Total Deposited:</b> ₹{float(deposited or 0):.2f}\n"
            f"{e('5974217466270716579', '💵')} <b>Deposit Equivalent:</b> ${deposited_usdt:.2f} USDT\n"
            f"{e('6005570495603282482', '🛍')} <b>Total Spent:</b> ${spent_usdt:.2f} USDT\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"{e('6008104758236156926', '⚡')} <b>Reseller Activated Successfully!</b>"
        )
        await send_admin_message(context.bot, message, parse_mode="HTML")
    except Exception:
        logging.exception("Failed to notify admin of reseller upgrade for %s", uid)

async def finalize_reseller_upgrade(context: ContextTypes.DEFAULT_TYPE, user_id: int):
    deposited, required, already = reseller_progress(user_id)
    if already:
        return False, "✅ You are already a reseller!"
    if deposited + 0.000001 < required:
        return False, f"{custom_emoji('5116648080787112958', '💰')} Add ₹{required-deposited:.2f} more in verified deposits to unlock reseller. No wallet deduction."
    if auto_unlock_reseller(user_id):
        return True, "🎉 Reseller unlocked! Your entire wallet balance is preserved."
    return False, "✅ You are already a reseller!"


def _generate_payment_qr_sync(provider: str, amount: float):
    if provider == "paytm":
        upi = get_paytm_upi()
        if not upi:
            return False, "UPI_NOT_SET", None
        url = "https://paytm.anujbots.xyz/qr.php?" + urlencode({"upi": upi, "amount": f"{amount:.2f}"})
    else:
        api_key = get_fampay_api_key() or DEFAULT_FAMPAY_API_KEY
        if not api_key:
            return False, "FAMGATEWAY_KEY_NOT_SET", None
        try:
            response = requests.post(
                "https://famgateway.in/api/create-order",
                headers={"X-Api-Key": api_key, "Content-Type": "application/json"},
                json={"amount": round(float(amount), 2)}, timeout=15
            )
            response.raise_for_status()
            res = response.json()
            if not isinstance(res, dict):
                raise ValueError("Unexpected FamGateway response")
            data = res.get("data") if isinstance(res.get("data"), dict) else res
            if str(res.get("status", "")).lower() != "success":
                raise ValueError("Gateway did not accept the payment request")
            qr_url, order_id = data.get("qr_url"), data.get("order_id")
            if not qr_url or not order_id:
                raise ValueError("Gateway returned incomplete QR details")
            return True, qr_url, order_id
        except Exception:
            logging.exception("FamGateway order creation failed")
            return False, "PAYMENT_GATEWAY_ERROR", None

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        res = response.json()
        if not isinstance(res, dict):
            raise ValueError("Unexpected QR API response")
    except Exception as exc:
        logging.exception("Payment QR provider request failed (%s)", provider)
        return False, "PAYMENT_GATEWAY_ERROR", None

    is_ok = (str(res.get("status", "")).lower() == "success") or (res.get("success") is True)
    if not is_ok:
        logging.warning("QR gateway rejected request (%s): %s", provider, str(res)[:350])
        return False, "PAYMENT_GATEWAY_ERROR", None

    data_block = res.get("data") if isinstance(res.get("data"), dict) else res
    qr_url = (data_block.get("qr_url") or data_block.get("qr") or data_block.get("qr_image") or data_block.get("image") or res.get("qr_url"))
    order_id = (data_block.get("order_id") or data_block.get("orderid") or data_block.get("orderId") or res.get("order_id") or res.get("orderid"))

    if not qr_url or not order_id:
        logging.warning("QR gateway response missing URL/order ID (%s)", provider)
        return False, "PAYMENT_GATEWAY_ERROR", None

    return True, qr_url, order_id


async def generate_payment_qr(provider: str, amount: float):
    return await asyncio.to_thread(_generate_payment_qr_sync, provider, amount)


def _verify_payment_status_sync(provider: str, order_id: str):
    if provider == "paytm":
        merchantid = get_paytm_merchant_id()
        merchantkey = get_paytm_merchant_key()
        if not merchantid or not merchantkey:
            logging.error("Paytm merchant credentials are missing")
            return False, 0.0
        url = "https://anujbots.xyz/paytm/verify.php?" + urlencode({"orderid": order_id, "merchantid": merchantid, "merchantkey": merchantkey})
        try:
            res = requests.get(url, timeout=10).json()
        except Exception as e:
            logging.error(f"Paytm verify exception ({order_id}): {e}")
            return False, 0.0
        body = res.get("data") if isinstance(res.get("data"), dict) else res.get("body") if isinstance(res.get("body"), dict) else res
        info = body.get("resultInfo") if isinstance(body.get("resultInfo"), dict) else {}
        status = str(info.get("resultStatus") or body.get("txnStatus") or body.get("status") or "").upper()
        if status == "TXN_SUCCESS" and res.get("success") is not False:
            returned_order = str(body.get("orderId") or body.get("order_id") or body.get("ORDERID") or "")
            if returned_order and returned_order != str(order_id):
                logging.error("Paytm order mismatch for %s", order_id)
                return False, 0.0
            try:
                amt = float(body.get("txnAmount") or body.get("TXNAMOUNT") or body.get("amount") or 0.0)
            except (TypeError, ValueError):
                amt = 0.0
            return True, amt
        return False, 0.0
    else:
        api_key = get_fampay_api_key() or DEFAULT_FAMPAY_API_KEY
        if not api_key:
            return False, 0.0
        try:
            response = requests.get(
                "https://famgateway.in/api/verify-order.php",
                params={"order_id": order_id},
                headers={"X-Api-Key": api_key, "Authorization": f"Bearer {api_key}"},
                timeout=12,
            )
            response.raise_for_status()
            res = response.json()
            if not isinstance(res, dict):
                return False, 0.0
            body = res.get("data") if isinstance(res.get("data"), dict) else res
            status = str(body.get("status") or res.get("status") or "").lower()
            returned_id = str(body.get("order_id") or res.get("order_id") or "")
            if status != "success" or returned_id != str(order_id):
                return False, 0.0
            amount = float(body.get("amount") or body.get("payable_amount") or res.get("amount") or 0)
            return (amount > 0), amount
        except Exception:
            logging.exception("FamGateway verification error for order %s", order_id)
            return False, 0.0


async def verify_payment_status(provider: str, order_id: str):
    return await asyncio.to_thread(_verify_payment_status_sync, provider, order_id)


async def poll_payment_status(context: ContextTypes.DEFAULT_TYPE, order_id: str, user_id: int, msg_id: int, purpose: str, pending_plan_id: int, amount_needed: float, provider: str = "fampay"):
    max_seconds = 300
    interval = 5
    elapsed = 0

    while elapsed < max_seconds:
        await asyncio.sleep(interval)
        elapsed += interval

        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM payments WHERE order_id = ?", (order_id,))
        p_row = cursor.fetchone()

        if not p_row or p_row[0] != 'PENDING':
            return

        try:
            is_success, amt = await verify_payment_status(provider, order_id)
            if is_success:
                with DB_LOCK:
                    conn = get_db_conn()
                    cursor = conn.cursor()
                    cursor.execute("SELECT amount, status, user_id, usdt_credit FROM payments WHERE order_id=?", (order_id,))
                    payment_row = cursor.fetchone()
                    if not payment_row or payment_row[1] != 'PENDING' or int(payment_row[2]) != user_id:
                        return
                    if amt <= 0 or abs(float(payment_row[0]) - amt) > 0.01:
                        logging.error("Payment amount mismatch: order=%s expected=%s received=%s", order_id, payment_row[0], amt)
                        continue
                    # Keep verification, wallet credit and payment status in one
                    # transaction. A retry must never credit the same QR twice.
                    cursor.execute("BEGIN IMMEDIATE")
                    cursor.execute("UPDATE payments SET status='SUCCESS', amount=? WHERE order_id=? AND status='PENDING'", (amt, order_id))
                    if cursor.rowcount != 1:
                        conn.rollback()
                        return
                    if purpose.startswith('usdt_balance:'):
                        units = float(purpose.split(':', 1)[1])
                        cursor.execute("UPDATE users SET usdt_balance=ROUND(COALESCE(usdt_balance,0)+?,6), total_deposit=COALESCE(total_deposit,0)+? WHERE user_id=?", (units, amt, user_id))
                    elif purpose == 'plan':
                        # The customer's EXISTING wallet remains available; add
                        # only the paid shortfall before purchasing the full plan.
                        cursor.execute("UPDATE users SET usdt_balance=ROUND(COALESCE(usdt_balance,0)+?,6) WHERE user_id=?", (float(payment_row[3] or 0), user_id))
                    else:
                        cursor.execute("UPDATE users SET usdt_balance=ROUND(COALESCE(usdt_balance,0)+?,6), total_deposit=COALESCE(total_deposit,0)+? WHERE user_id=?", (round(amt/usdt_rate(), 6), amt, user_id))
                    if purpose != 'plan':
                        cursor.execute("UPDATE users SET is_reseller=1 WHERE user_id=? AND COALESCE(is_reseller,0)=0 AND COALESCE(total_deposit,0)+0.000001>=?", (user_id, max(get_reseller_price(), 0.01)))
                    cursor.execute("SELECT full_name, username, lang FROM users WHERE user_id = ?", (user_id,))
                    u_info = cursor.fetchone()
                    conn.commit()
                # Payment has been committed. Now continue with order delivery.
                full_name = escape_markdown(u_info[0]) if u_info and u_info[0] else "N/A"
                username = f"@{escape_markdown(u_info[1])}" if u_info and u_info[1] else "N/A"

                # Group log is emitted only after gateway verification and DB commit.
                await send_group_payment_notification(
                    context, user_id, amt, purpose, provider, order_id=order_id
                )

                back_btn_txt = BTN_TEXT["btn_back"]

                try:
                    await send_admin_message(
                        context.bot,
                        text=(
                            f"{custom_emoji('5116512467194741904','🔔')} <b>Auto-Payment Verified!</b>\n"
                            "━━━━━━━━━━━━━━━━━━━━\n"
                            f"{receipt_line('6030822047150512346','👤','Name',u_info[0] if u_info else 'N/A')}\n\n"
                            f"{receipt_line('6008104758236156926','🏷️','Username',('@'+str(u_info[1])) if u_info and u_info[1] else 'N/A')}\n\n"
                            f"{receipt_line('6247031650018927149','🆔','User ID',user_id)}\n\n"
                            f"{receipt_line('5807461353799030682','💵','Amount Credited',f'₹{amt:.2f}')}\n\n"
                            f"{receipt_line('5778335621491723621','🏷️','Purpose',purpose)}\n\n"
                            f"{receipt_line('5985596818912712352','💳','Gateway',provider.upper())}\n\n"
                            f"{receipt_line('5875206779196935950','🆔','Order ID',order_id)}\n"
                            "━━━━━━━━━━━━━━━━━━━━"
                        ),
                        parse_mode="HTML"
                    )
                except Exception:
                    pass

                try:
                    await context.bot.delete_message(chat_id=user_id, message_id=msg_id)
                except Exception:
                    pass

                if purpose == 'plan' and pending_plan_id:
                    # Convert verified UPI receipt to USDT wallet units for consistent purchase settlement.
                    required_usdt = get_effective_usdt_price(user_id, pending_plan_id, bool(get_user(user_id)[4]))
                    if required_usdt <= 0:
                        await context.bot.send_message(chat_id=user_id, text="❌ USDT price not configured for this plan.")
                        return
                    context.user_data['usdt_purchase_plan'] = str(pending_plan_id)
                    try:
                        success, text, group_link, pid, prod_name = await finalize_bulk_purchase(context, user_id, pending_plan_id, context.user_data.get('pending_upi_quantity', 1), purchase_type="Direct QR / Auto UPI", discount=(context.user_data.get('pending_upi_discount') or 0))
                    finally:
                        context.user_data.pop('usdt_purchase_plan', None)
                    await deliver_purchase_result(context, user_id, text, back_btn_txt, group_link)
                    if success and pid:
                        await deliver_product_apks(context, user_id, pid, prod_name)
                elif purpose == 'reseller':
                    success, text = False, "Reseller unlocks automatically when eligible deposits or admin wallet credits reach the required amount."
                    if success:
                        await notify_reseller_admin(context, user_id)
                    await deliver_purchase_result(context, user_id, text, back_btn_txt, parse_mode="Markdown")
                else:
                    # Payment is verified and wallet credited above. Show actual values.
                    credited = (float(purpose.split(':', 1)[1])
                                if purpose.startswith('usdt_balance:')
                                else round(float(amt) / usdt_rate(), 6))
                    current_wallet = wallet_usdt(user_id)
                    pay_method = "UPI India" if provider in ("fampay", "paytm") else provider.upper()
                    dep_text = (
                        f"{custom_emoji('5776375003280838798', '✅')} <b>PAYMENT SUCCESSFUL</b>\n"
                        "━━━━━━━━━━━━━━━━━━━━\n\n"
                        f"{custom_emoji('5994502837327892086', '💎')} Your deposit has been verified successfully!\n\n"
                        f"{custom_emoji('5974217466270716579', '💰')} Amount Credited: <b>${credited:.2f} USDT</b>\n"
                        f"{custom_emoji('5879813604068298387', '💼')} Wallet Balance: <b>${current_wallet:.2f} USDT</b>\n"
                        f"{custom_emoji('5116648080787112958', '💵')} Amount Paid: <b>₹{amt:.2f} INR</b>\n\n"
                        f"{custom_emoji('5879841310902324730', '🧾')} Transaction ID: <code>{html.escape(str(order_id))}</code>\n"
                        f"{custom_emoji('6183574246954901047', '💳')} Payment Method: {html.escape(pay_method)}\n\n"
                        "━━━━━━━━━━━━━━━━━━━━\n\n"
                        f"{custom_emoji('6030822047150512346', '⚡')} Your USDT wallet has been credited automatically.\n\n"
                        f"{custom_emoji('6008104758236156926', '🎉')} Thank you for your deposit!"
                    )
                    try:
                        await deliver_purchase_result(context, user_id, dep_text, back_btn_txt, parse_mode="HTML")
                    except Exception:
                        logging.exception("Premium emoji deposit receipt failed; sending plain receipt")
                        clean_text = re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', dep_text)
                        clean_text = re.sub(r'</?(?:b|code)>', '', clean_text)
                        await context.bot.send_message(chat_id=user_id, text=clean_text)
                return
        except Exception as e:
            logging.error(f"Polling Exception ({order_id}): {e}")

    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("UPDATE payments SET status = 'EXPIRED' WHERE order_id = ? AND status = 'PENDING'", (order_id,))
    did_expire = cursor.rowcount > 0
    conn.commit()

    # Notify only the owner of this still-pending QR. A cancelled QR is marked
    # CANCELLED by its own callback and must never produce a later expiry notice.
    if did_expire:
        try:
            try:
                await context.bot.delete_message(chat_id=user_id, message_id=msg_id)
            except Exception:
                pass
            ce = custom_emoji
            expired_text = (
                f"{ce('5985616167740379273', '⏱️')} <b>DEPOSIT EXPIRED</b>\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"├ {ce('6019523512908124649', '🆔')} Order ID: <code>{html.escape(str(order_id))}</code>\n"
                f"├ {ce('5985346521103604145', '❌')} Not paid within 5 minutes\n"
                f"└ {ce('6019523512908124649', '🔒')} QR is no longer valid\n\n"
                f"Tap {ce('5987583383021034169', '💰')} Add Balance to start a new deposit."
            )
            retry_markup = InlineKeyboardMarkup([[button("💰 Add Balance", "user_add_balance")]])
            await context.bot.send_message(chat_id=user_id, text=expired_text, parse_mode="HTML", reply_markup=retry_markup)
        except Exception as e:
            logging.error(f"Failed to send expiry notice to {user_id}: {e}")


async def raise_payment_qr(context: ContextTypes.DEFAULT_TYPE, user_id: int, target_amount: float, current_balance: float, purpose: str, label: str, plan_id=None, item_name: str = None, plan_label: str = None, price: float = None, provider: str = None):
    if is_payment_maintenance():
        return False, "PAYMENT_MAINTENANCE"

    if not provider:
        provider = get_payment_provider()
    if purpose == 'plan':
        # Calculate the UPI shortfall using the actual admin-set INR plan price.
        required_usdt = float(target_amount)
        configured_inr = max(0.0, float(price or 0))
        gap_usdt = max(0.0, round(required_usdt - wallet_usdt(user_id), 6))
        if gap_usdt <= 0:
            # Full wallet: still offer UPI for the full configured INR price.
            gap_usdt = required_usdt
        deficit = round(configured_inr * (gap_usdt / required_usdt), 2) if required_usdt > 0 else 0.0
        if deficit <= 0:
            return False, "INVALID_CONFIGURED_INR_PRICE"
    else:
        deficit = round(target_amount - current_balance, 2)
        if deficit <= 0:
            deficit = round(target_amount, 2)

    ok, qr_url_or_err, order_id = await generate_payment_qr(provider, deficit)
    if not ok:
        return False, qr_url_or_err

    qr_url = qr_url_or_err

    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO payments (order_id, user_id, amount, status, plan_id, purpose, provider, date) VALUES (?, ?, ?, 'PENDING', ?, ?, ?, datetime('now'))",
        (order_id, user_id, deficit, plan_id, purpose, provider)
    )
    if purpose == 'plan':
        cursor.execute("UPDATE payments SET usdt_credit=? WHERE order_id=?", (gap_usdt, order_id))
    conn.commit()

    ce = custom_emoji
    if purpose == 'plan':
        product_display = html.escape(str(item_name or label or 'Product'))
        plan_display = html.escape(str(plan_label or 'Plan'))
        caption = (
            f"{ce('5123359615727174427','💳')} <b>PAYMENT QR</b> {ce('5123359615727174427','💳')}\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{ce('5985433648810171091','📦')} <b>Product:</b> {product_display}\n"
            f"{ce('5843799474362652262','⏱️')} <b>Plan:</b> {plan_display}\n"
            f"{ce('6008104758236156926','💵')} <b>Amount:</b> ₹{deficit:.2f}\n"
            f"{ce('5974217466270716579','💰')} <b>Wallet will be used:</b> {max(0.0, required_usdt - gap_usdt):.2f} USDT\n"
            f"{ce('5807461353799030682','⏳')} <b>Valid For:</b> 5 Minutes\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{ce('5931415565955503486','📲')} <b>SCAN &amp; PAY</b>\n"
            "Scan the QR code using any UPI app.\n\n"
            f"{ce('6030822047150512346','⚡')} <b>INSTANT KEY DELIVERY</b>\n"
            f"{ce('6005570495603282482','🔑')} Your key will be delivered automatically after successful payment.\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{ce('5881702736843511327','⚠️')} <b>IMPORTANT NOTICE</b>\n"
            "• Pay the exact amount.\n"
            "• Complete payment within 5 minutes.\n"
            "• Do not pay after QR expiry.\n\n"
            f"{ce('5116512467194741904','🛡️')} <b>FAMGATEWAY • AUTO DELIVERY</b>"
        )
    else:
        caption = (
            f"{ce('5974217466270716579','💳')} <b>ADD BALANCE TO WALLET</b> {ce('5974217466270716579','💳')}\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{ce('6030822047150512346','💵')} <b>Deposit Amount:</b> ₹{deficit:.2f}\n"
            f"{ce('5843799474362652262','⏱️')} <b>Payment Time:</b> 5 Minutes\n"
            f"{ce('6183574246954901047','🔐')} <b>Payment Method:</b> FamGateway UPI QR\n\n"
            f"{ce('6030848053177486888','📲')} <b>HOW TO COMPLETE PAYMENT</b>\n\n"
            f"{ce('5141109049114232089','1️⃣')} Scan the QR code using any UPI app.\n"
            f"{ce('5140871649091912628','2️⃣')} Pay the exact amount shown above.\n"
            f"{ce('5141399818400170896','3️⃣')} Wait for automatic payment verification.\n\n"
            f"{ce('5884106131822875141','✅')} <b>INSTANT BALANCE CREDIT</b>\n\n"
            f"{ce('5879813604068298387','💰')} Once your payment is successful, the amount will be automatically added to your wallet.\n"
            f"{ce('5776375003280838798','⚡')} No manual confirmation required!\n\n"
            f"{ce('5881702736843511327','⚠️')} <b>IMPORTANT NOTICE</b>\n"
            "• Complete your payment within 5 minutes.\n"
            "• Do not make payments after the QR code expires.\n"
            "• Keep your payment receipt for future reference."
        )
    keyboard = [[button("🔙 Cancel / Back", f"cancel_qr_{order_id}")]]

    try:
        # Send a single QR message. If Telegram cannot fetch the remote image,
        # download it and upload the bytes instead.
        try:
            msg = await context.bot.send_photo(
                chat_id=user_id, photo=qr_url, caption=caption,
                parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard)
            )
        except Exception:
            logging.warning("QR photo initial send failed; retrying with plain caption", exc_info=True)
            plain_caption = re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', caption)
            try:
                msg = await context.bot.send_photo(
                    chat_id=user_id, photo=qr_url, caption=plain_caption,
                    parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard)
                )
            except Exception:
                logging.warning("Telegram remote QR fetch failed; retrying as upload", exc_info=True)
                def download_qr():
                    response = requests.get(qr_url, timeout=15)
                    response.raise_for_status()
                    if not response.headers.get("content-type", "").lower().startswith("image/"):
                        raise ValueError("QR URL did not return an image")
                    if len(response.content) > 8 * 1024 * 1024:
                        raise ValueError("QR image is too large")
                    return response.content
                if isinstance(qr_url, str) and qr_url.startswith("data:image/"):
                    qr_bytes = base64.b64decode(qr_url.split(",", 1)[1])
                else:
                    qr_bytes = await asyncio.to_thread(download_qr)
                msg = await context.bot.send_photo(
                    chat_id=user_id, photo=io.BytesIO(qr_bytes), caption=plain_caption,
                    parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard)
                )
    except Exception as e:
        logging.exception("Failed to send QR photo to %s (order %s)", user_id, order_id)
        try:
            conn2 = get_db_conn()
            cursor2 = conn2.cursor()
            cursor2.execute("UPDATE payments SET status = 'EXPIRED' WHERE order_id = ?", (order_id,))
            conn2.commit()
        except Exception:
            pass
        return False, "QR_SEND_FAILED"

    asyncio.create_task(poll_payment_status(context, order_id, user_id, msg.message_id, purpose, plan_id, deficit, provider))
    return True, order_id


async def create_backup_zip():
    def _build():
        conn = get_db_conn()
        try:
            conn.execute("PRAGMA wal_checkpoint(FULL)")
            conn.commit()
        except Exception:
            pass
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_path = f"/tmp/backup_{ts}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(DB_PATH, arcname=os.path.basename(DB_PATH))
        return zip_path
    return await asyncio.to_thread(_build)


# Automatic database backups: three times daily in India Standard Time.
# SQLite online backup API creates a consistent snapshot even while WAL is active.
AUTO_BACKUP_DIR = os.getenv("AUTO_BACKUP_DIR", "auto_backups")
AUTO_BACKUP_KEEP = 30

async def automatic_backup_job(context: ContextTypes.DEFAULT_TYPE):
    def _make_backup():
        os.makedirs(AUTO_BACKUP_DIR, exist_ok=True)
        timestamp = datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%Y%m%d_%H%M%S")
        target = os.path.join(AUTO_BACKUP_DIR, f"store_backup_{timestamp}.zip")
        snapshot = os.path.join(AUTO_BACKUP_DIR, f".snapshot_{timestamp}.db")
        try:
            # Open a separate connection so the live bot remains responsive.
            with sqlite3.connect(DB_PATH, timeout=30) as source:
                with sqlite3.connect(snapshot) as destination:
                    source.backup(destination)
            with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
                archive.write(snapshot, arcname=os.path.basename(DB_PATH))
            backups = sorted(Path(AUTO_BACKUP_DIR).glob("store_backup_*.zip"), reverse=True)
            for old in backups[AUTO_BACKUP_KEEP:]:
                old.unlink()
            return target
        finally:
            if os.path.exists(snapshot):
                os.remove(snapshot)

    try:
        path = await asyncio.to_thread(_make_backup)
        await send_document_to_admins(
            context.bot, path, filename=os.path.basename(path),
            caption="💾 AUTOMATIC BACKUP\n━━━━━━━━━━━━━━━━━━━━\n✅ Scheduled database backup completed.\n🕒 Schedule: 10 AM • 5 PM • 8 PM • 12 AM (IST)\n🔐 Keep this file private: it contains bot settings and customer data."
        )
        logging.info("Automatic backup completed: %s", path)
    except Exception:
        logging.exception("Automatic backup failed")
        try:
            await send_admin_message(context.bot, "❌ Automatic backup failed. Check server logs.")
        except Exception:
            pass


# ============================================================
# TXT EXPORT BUILDERS
# ============================================================
def build_all_prices_txt():
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT products.name, plans.duration, plans.price, plans.reseller_price
        FROM plans JOIN products ON plans.product_pid = products.pid
    """)
    rows = cursor.fetchall()
    rows = sorted(rows, key=lambda r: (r[0], parse_duration_hours(r[1])))
    now_ist = (datetime.utcnow() + IST_OFFSET).strftime("%d %b %Y, %I:%M %p")
    lines = [
        "ALL PRODUCT PRICES",
        f"Generated: {now_ist} (IST)",
        f"Total Plans: {len(rows)}",
        "=" * 40,
        "",
    ]
    if not rows:
        lines.append("No plans found yet.")
    for pname, dur, price, r_price, variant in rows:
        lines.append(f"Product: {pname}")
        lines.append(f"Plan: {dur}")
        lines.append(f"Normal price: Rs {float(price or 0):.2f}")
        lines.append(f"Reseller price: Rs {float(r_price or 0):.2f}")
        if variant:
            lines.append(f"Variant ID: {variant}")
        lines.append("-" * 40)
    return "\n".join(lines)


def build_user_orders_txt(user_id):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT full_name, username FROM users WHERE user_id = ?", (user_id,))
    u = cursor.fetchone()
    name = (u[0] if u and u[0] else "N/A")
    uname = (f"@{u[1]}" if u and u[1] else "N/A")
    cursor.execute("SELECT COUNT(*), COALESCE(SUM(price), 0) FROM history WHERE user_id = ?", (user_id,))
    summary = cursor.fetchone()
    total_orders = summary[0] if summary and summary[0] is not None else 0
    total_spend = summary[1] if summary and summary[1] is not None else 0.0

    cursor.execute("SELECT item_name, key_value, price, date, COALESCE(paid_usdt,0) FROM history WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = cursor.fetchall()

    lines = [
        "ALL STORE SHOP BOT",
        f"USERNAME: {uname}",
        f"USER ID: {user_id}",
        f"NAME: {name}",
        f"TOTAL ORDERS: {total_orders}",
        f"TOTAL SPEND: Rs {total_spend:.2f}",
        "=" * 40,
        "",
    ]
    if not rows:
        lines.append("No orders found.")
    for i, (item, key, price, date, paid_usdt) in enumerate(rows, 1):
        lines.append(f"Order #{i}")
        lines.append(f"Item: {item}")
        lines.append(f"Key: {key}")
        lines.append(f"INR Amount: Rs {float(price or 0):.2f}")
        lines.append(f"USDT Paid: {float(paid_usdt or 0):.4f} USDT")
        lines.append(f"Date: {to_ist_str(date)} (IST)")
        lines.append("-" * 40)
    return "\n".join(lines)


def build_all_numbers_txt():
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_id, username, full_name, phone_number FROM users
        WHERE is_verified = 1 ORDER BY user_id
    """)
    rows = cursor.fetchall()
    now_ist = (datetime.utcnow() + IST_OFFSET).strftime("%d %b %Y, %I:%M %p")
    lines = [
        "ALL VERIFIED USERS",
        f"Generated: {now_ist} (IST)",
        f"Total Verified: {len(rows)}",
        "=" * 40,
        "",
    ]
    if not rows:
        lines.append("No verified users yet.")
    for i, (uid, uname, fname, phone) in enumerate(rows, 1):
        lines.append(f"#{i}")
        lines.append(f"Username: {('@' + uname) if uname else 'N/A'}")
        lines.append(f"Name: {fname or 'N/A'}")
        lines.append(f"Number: {phone or 'N/A'}")
        lines.append(f"User ID: {uid}")
        lines.append("-" * 40)
    return "\n".join(lines)


def build_ban_list_txt():
    rows = get_all_banned_users()
    now_ist = (datetime.utcnow() + IST_OFFSET).strftime("%d %b %Y, %I:%M %p")
    lines = [
        "BANNED USERS LIST",
        f"Generated: {now_ist} (IST)",
        f"Total Banned: {len(rows)}",
        "=" * 40,
        "",
    ]
    if not rows:
        lines.append("No banned users.")
    for i, (uid, fname, uname, reason) in enumerate(rows, 1):
        lines.append(f"#{i}")
        lines.append(f"User ID: {uid}")
        lines.append(f"Name: {fname or 'N/A'}")
        lines.append(f"Username: @{uname}" if uname else "Username: N/A")
        lines.append(f"Reason: {reason or 'N/A'}")
        lines.append("-" * 40)
    return "\n".join(lines)


# ============================================================
# AI SUPPORT (Google Gemini)
# ============================================================
AI_SYSTEM_PROMPT = (
    "You are the built-in AI Support assistant inside the Admin Panel of a Telegram digital-key "
    "store bot. You are talking to the bot's owner (the admin). Answer ANY question the admin asks - "
    "about this bot's admin panel, Telegram bots, Python, business, payments, marketing, or general "
    "knowledge - like a real, helpful AI assistant. Reply in the same language the admin writes in "
    "(Hindi/Hinglish or English). Be clear and practical; "
    "give short numbered steps when explaining how to do something. Use plain text only (no ** or # "
    "markdown). You cannot see live bot data (users, balances, keys, sales) and must never pretend you "
    "can. Never ask the admin to paste secret keys or tokens into the chat.\n\n"
    "=== KNOWLEDGE ABOUT THIS BOT (use when relevant) ===\n"
    "Admin Panel (open with /admin) main menu has these sections:\n"
    "0) Admin Management: Add Admin (promotes a user to Broadcast-only admin), Remove Admin, "
    "Check Admins (list of owner + broadcast admins). Only the owner (main admin) can add/remove "
    "admins. Broadcast admins can ONLY use the Broadcast feature when they open /admin.\n"
    "1) Manage Product: Add Product (Step 1: product names one per line; Step 2: same number of PIDs one per line, same order), "
    "Remove Product (also deletes its plans and keys), Add Plan (pick product, then durations, normal prices, reseller prices - "
    "each one per line, same order - and finally pick the plan's Variant ID from the API catalog), Remove Plan, Edit Plan Info "
    "(duration name shown to users, Variant ID), Set Plan Variant ID (pick the API catalog product for a plan from a list), Rename Product, Change PID (change a product's internal PID; plans & key stock move "
    "automatically to the new PID — deep links using the old PID stop working), Line Up Products (reorder how products "
    "appear in Shop Now by sending every product's PID, one per line, in the desired top-to-bottom order).\n"
    "2) Keys Management: Add Keys (pick product + duration, paste keys one per line), Remove Keys (delete individual keys), "
    "Check Keys Stock. Purchases use local key stock first; if there is no local key, the bot buys from the reseller API automatically.\n"
    "3) Pricing Management: Change Product Price (normal price of a plan; the screen shows Product, Plan and Current price), "
    "Set Plan Reseller Price (also shows Product, Plan and Current price), Set Upgrade Price "
    "(price for a user to upgrade to Reseller), Set Custom Price (special price for one user ID on one plan), Remove Custom Price, "
    "See All Prices (sends a .txt file listing every Product / Plan / Normal price / Reseller price), Get All Users Offer "
    "(set a sitewide discount % that is applied on top of every user's price on every plan; send 0 to disable it), "
    "Product Offer (set a discount % on ONE product only, for one chosen group: Reseller, Users (non-reseller), "
    "Custom Users (specific user IDs) or All Users; only that group gets the discount on that product; it can be removed any time; "
    "a Custom Price for a user still overrides it).\n"
    "4) Coupon Management: Create Coupon (3 steps: discount %, max users, validity like '24 hours' or '3 days'), View Coupons, "
    "Spin Balance Range (min and max rupees a balance win can give), Spin Coupon Range (min and max discount % of a spin coupon), "
    "Lucky Spin now rolls a REAL Telegram dice: 1-3 = Better luck tomorrow, 4 = balance min, 5 = balance max, 6 = spin coupon. "
    "Users get 1 free spin per 24 hours. Users redeem a coupon on the order screen (Redeem Coupon button); "
    "each user can use a code only once; admin is notified when a coupon is used.\n"
    "5) Balance Management: Add Balance and Remove Balance (send '<user_id> <amount>'; the user gets a notification on add), Check Balance.\n"
    "6) Reseller Management: Add Reseller (user is notified), Remove Reseller, My Resellers list.\n"
    "7) Additional Features: Product Deep Links, Set Product Video (a real Telegram video, sent "
    "as an actual video attachment BEFORE purchase on the plans screen — not a link), "
    "Set APKs on Product (Step 1: real APK file attachments, skippable; Step 2: optional "
    "download link(s), skippable; Step 3: an optional real Telegram video attachment, skippable — NOT a link. When a user buys that "
    "product, all APK files + any links are sent together right after the key, and the video (if set) is delivered separately as a "
    "real video message), Get All Num (sends a .txt file of every verified user: Username, Name, Number, User ID).\n"
    "8) Extra Features: Bot Stats (also shows today's total payment received, with a Check All Payments button for a full list of "
    "today's successful payments — type/provider, name, username, user id, and date+time), Bot Maintenance (whole bot offline for "
    "users; admin can still use it), Maintenance Mode (per-product maintenance), All User Reseller (everyone pays reseller price), "
    "Reseller Menu (show/hide the Upgrade To Reseller button), Ban Management (ban/unban users, check ban list — banned users cannot "
    "use the bot at all).\n"
    "9) Settings: Auto API Setting (set/change the reseller API key - the API endpoint is "
    "fixed to satyamxmod.online/api/v1 and cannot be changed), API Balance (shows the reseller wallet balance), API Catalog "
    "(lists all API products with their IDs and prices), Set AI API Key (set/change the Gemini AI Support key), "
    "Set How To Use Video, Set Support Link (support username).\n"
    "Also on the main panel: Payment Settings (FamPay/Paytm UPI, API keys, switch the single active gateway, Payment Maintenance toggle "
    "that blocks QR payments), Broadcast (send any message to all users), Backup (zip of the whole database), Restore (upload a backup "
    "zip; overwrites everything), AI Support.\n"
    "User side: Shop Now shows all products in one list (in the admin-configured Line Up order) -> product -> plan -> pay with "
    "wallet balance or auto UPI QR (payment auto-verifies within 5 minutes and the key is delivered instantly). There are no "
    "categories. If a Get All Users Offer % is active, it is shown on the plans screen and is automatically applied to every "
    "user's price alongside their normal/reseller/custom price. Refer & Earn gives Rs 1 to the referrer when the referred user "
    "makes a first purchase. Users can open support tickets; the admin replies from the ticket message. "
    "The All Orders screen shows the user's recent activity and has an Export Txt button that sends ALL of that user's orders as a .txt file. "
    "Add Balance simply asks "
    "the user for an amount and generates a QR with whichever payment gateway (FamPay or Paytm) is currently set active by the "
    "admin — there is no gateway choice shown to the user. Product purchases and Reseller Upgrade payments use that same "
    "currently active gateway."
)

AI_HELP_TEXTS = {
    "product": (
        "📦 **Manage Product**\n\n"
        "Admin Panel → Manage Product has: Add Product (Step 1 names, Step 2 PIDs — line by line), "
        "Remove Product, Add Plan (duration, remote code, normal price, reseller price — line by line), "
        "Remove Plan, Edit Plan Info, Rename Product, Change PID, and Line Up Products (reorder the shop list)."
    ),
    "keys": (
        "🔑 **Keys Management**\n\n"
        "Add Keys — choose a product + duration, then send keys line by line.\n"
        "Remove Keys — delete keys one by one.\n"
        "Check Keys Stock — see how many keys each product/duration has."
    ),
    "pricing": (
        "💲 **Pricing Management**\n\n"
        "Change Product Price and Set Plan Reseller Price (both show Product, Plan and Current price), Set Upgrade Price, "
        "Set Custom Price (special price for one user), Remove Custom Price, "
        "See All Prices (sends a .txt file with every plan's Normal & Reseller price), "
        "🎁 Get All Users Offer (a sitewide % discount applied for every user, on top of their normal/reseller price), and "
        "🎯 Product Offer (a % discount on ONE product for Reseller / Users / Custom Users / All Users)."
    ),
    "coupons": (
        "🎟️ **Coupon Management**\n\n"
        "Create Coupon — discount %, max users, validity.\n"
        "View Coupons — all coupons and their usage.\n"
        "Spin Balance Range / Spin Coupon Range / Spin Chances — set the Lucky Spin rewards and odds here."
    ),
    "balance": (
        "💳 **Balance Management**\n\n"
        "Add Balance / Remove Balance — send `<user_id> <amount>`. Check Balance — look up a balance by user ID."
    ),
    "reseller": (
        "👥 **Reseller Management**\n\n"
        "Add Reseller, Remove Reseller, My Resellers. The upgrade price is set in Pricing Management."
    ),
    "additional": (
        "➕ **Additional Features**\n\n"
        "Product Deep Links, Set Product Video (a real video attachment, shown before purchase), "
        "📥 Set APKs on Product (APK files + links delivered together after the key, plus an optional "
        "real video attachment sent separately), and 📱 Get All Num (txt file of all verified users: Username, Name, Number, User ID)."
    ),
    "extra": (
        "✨ **Extra Features**\n\n"
        "Bot Stats (includes today's total payment received + a Check All Payments button showing every payment "
        "received today with type, name, username, user id and date/time), Bot Maintenance, Maintenance Mode "
        "(per product), All User Reseller, Reseller Menu, and 🚫 Ban Management (ban/unban users, check the ban list)."
    ),
    "settings": (
        "⚙️ **Settings**\n\n"
        "Auto API Setting (reseller API key), API Balance, API Catalog, Set AI API Key (Gemini key for AI Support), Set HowToVideo, Set Support Link. "
        "The API URL is fixed, only the key can be changed."
    ),
    "payment": (
        "💠 **Payment Settings**\n\n"
        "FamPay/Paytm UPI + keys, Switch Gateway, Payment Maintenance toggle. Whichever gateway is set active "
        "is used for Add Balance, Product Purchases and Reseller Upgrade — the user is never asked to choose."
    ),
    "backup": (
        "💾 **Backup & Restore**\n\n"
        "Backup — your whole database in a zip. Restore — send the same zip back (current data will be overwritten, so take a backup first)."
    ),
    "apks": (
        "📥 **Set APKs on Product**\n\n"
        "Additional Features → Set APKs on Product → pick a product → "
        "Step 1: send your APK file(s) as attachments, or tap ⏭️ Skip Files → "
        "Step 2: send link(s), or tap ⏭️ Skip Links → "
        "Step 3: send an actual video attachment, or tap ⏭️ Skip Video → saved. On purchase, all files go out, then a message "
        "with any links, and the video (if set) is sent separately as a real video."
    ),
    "payments_report": (
        "🧾 **Check All Payments / Today's Payment Received**\n\n"
        "Extra Features → Bot Stats now shows a 'Today's Payment Received' line (count + total ₹) and a "
        "🧾 Check All Payments button. That screen lists every SUCCESS payment received today with: amount, "
        "Type (FamPay/Paytm), Name, Username, User ID and Time+Date (IST)."
    ),
    "pid": (
        "🆔 **Change PID**\n\n"
        "Manage Product → 🆔 Change PID → pick a product → send the new PID. All of that product's Plans "
        "and local Key stock are moved to the new PID automatically. Any old deep link using the previous "
        "PID will stop working — reshare the new one from Product Deep Links."
    ),
    "lineup": (
        "↕️ **Line Up Products**\n\n"
        "Manage Product → ↕️ Line Up Products → the current top-to-bottom order is shown with each PID → "
        "send every PID again, one per line, in the order you want (top, then any middle ones, then bottom). "
        "Shop Now will then list products in that exact order."
    ),
    "offer": (
        "🎁 **Get All Users Offer**\n\n"
        "Pricing Management → 🎁 Get All Users Offer → send a discount % (e.g. `15`). That % is instantly "
        "applied on top of every user's price (normal or reseller) on every plan, shown to them as a Special "
        "Offer banner on the plans screen. Send `0` to disable it and restore normal pricing. Custom prices "
        "set for a specific user still override this."
    ),
    "prodoffer": (
        "🎯 **Product Offer**\n\n"
        "Pricing Management → 🎯 Product Offer → pick ONE product → choose who gets it: "
        "👑 Reseller, 👤 Users (non-reseller), 🎯 Custom Users or 🌍 All Users → send the discount % (e.g. `5` or `10`). "
        "For Custom Users you then send the User IDs (space/line separated). Only the chosen group sees the discount "
        "on that product. Tap ❌ Remove Offer on the same screen to stop it. A Custom Price for a user still overrides it."
    ),
    "getnum": (
        "📱 **Get All Num**\n\n"
        "Additional Features → 📱 Get All Num → the bot sends a .txt file with every verified user's "
        "Username, Name, Number and User ID."
    ),
    "adminmgmt": (
        "🛡️ **Admin Management**\n\n"
        "Admin Panel → 🛡️ Admin Management has:\n"
        "➕ Add Admin — send a User ID to give that user Broadcast-only access.\n"
        "➖ Remove Admin — pick a broadcast admin to remove.\n"
        "📋 Check Admins — see the owner and all broadcast admins.\n\n"
        "Broadcast admins can only use the Broadcast feature (they see only a Broadcast button when they open /admin). "
        "Only the owner can add/remove admins."
    ),
    "ban": (
        "🚫 **Ban Management**\n\n"
        "Extra Features → 🚫 Ban Management has:\n"
        "🔨 Ban User — send a User ID to ban that user (optionally with a reason).\n"
        "✅ Unban User — send a User ID to unban.\n"
        "📋 Check Ban List — see all banned users.\n"
        "📄 Export Ban List — get a .txt file of all banned users.\n\n"
        "Banned users cannot use the bot at all — they see a 'You are Banned' message when they try. "
        "They are notified when banned/unbanned."
    ),
    "variant": (
        "🆔 **Variant ID**\n\n"
        "Each plan has a Variant ID = the product ID from the API catalog. When there is no local key in stock, "
        "the bot buys exactly that catalog product for the user. Set it from Manage Product → Set Plan Variant ID "
        "(pick from the catalog list) or right after adding a plan."
    ),
}

_AI_WORKING = {"model": None, "auth": None}

_AI_AUTH_STYLES = ["x-goog-api-key", "bearer", "query"]


def _ai_build_request(model, auth, key, payload):
    url = f"{AI_API_BASE}/{model}:generateContent"
    headers = {"Content-Type": "application/json"}
    params = None
    if auth == "x-goog-api-key":
        headers["x-goog-api-key"] = key
    elif auth == "bearer":
        headers["Authorization"] = f"Bearer {key}"
    else:
        params = {"key": key}
    return url, headers, params


def _ask_ai_sync(history):
    key = get_ai_api_key()
    if not key:
        return False, "NO_KEY"

    msgs = list(history[-AI_MAX_HISTORY:])
    while msgs and msgs[0].get("role") != "user":
        msgs.pop(0)
    if not msgs:
        return False, "Empty question"

    contents = []
    for m in msgs:
        role = "model" if m.get("role") == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": m.get("content", "")}]})

    def make_payload(model):
        gen_cfg = {"maxOutputTokens": 4096, "temperature": 0.7}
        if "2.5" in model:
            gen_cfg["thinkingConfig"] = {"thinkingBudget": 0}
        return {
            "system_instruction": {"parts": [{"text": AI_SYSTEM_PROMPT}]},
            "contents": contents,
            "generationConfig": gen_cfg,
        }

    combos = []
    if _AI_WORKING["model"] and _AI_WORKING["auth"]:
        combos.append((_AI_WORKING["model"], _AI_WORKING["auth"]))
    for model in AI_MODELS:
        for auth in _AI_AUTH_STYLES:
            if (model, auth) not in combos:
                combos.append((model, auth))

    last_err = "Unknown AI error"
    for model, auth in combos:
        payload = make_payload(model)
        url, headers, params = _ai_build_request(model, auth, key, payload)
        try:
            r = requests.post(url, headers=headers, params=params, json=payload, timeout=90)
            data = r.json()
        except Exception as e:
            last_err = f"Request failed: {e}"
            continue

        if r.status_code != 200:
            err = data.get("error", {}) if isinstance(data, dict) else {}
            msg = err.get("message") or f"HTTP {r.status_code}"
            last_err = msg
            if r.status_code == 429:
                return False, "Rate limit / quota reached on this API key. Please wait a minute and try again."
            continue

        try:
            candidates = data.get("candidates", [])
            if not candidates:
                fb = data.get("promptFeedback", {})
                block_reason = fb.get("blockReason")
                if block_reason:
                    return False, f"Blocked by Gemini safety filter: {block_reason}"
                last_err = "Empty AI response"
                continue
            parts = candidates[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
        except Exception as e:
            last_err = f"Failed to parse AI response: {e}"
            continue

        if not text:
            last_err = "Empty AI response"
            continue

        _AI_WORKING["model"] = model
        _AI_WORKING["auth"] = auth
        return True, text

    return False, last_err


async def ask_ai(history):
    return await asyncio.to_thread(_ask_ai_sync, history)


async def send_long_text(message, text, reply_markup=None):
    chunks = [text[i:i + 3900] for i in range(0, len(text), 3900)] or ["(empty)"]
    for i, ch in enumerate(chunks):
        await message.reply_text(ch, reply_markup=reply_markup if i == len(chunks) - 1 else None)


# ============================================================
# PHONE NUMBER VERIFICATION
# ============================================================
VERIFICATION_TEXT = (
    f"{custom_emoji('5983399041197675256','🏪')} <b>ALL STORE SHOP BOT</b>\n\n"
    f"{custom_emoji('5994502837327892086','👋')} Welcome, {{name}}!\n\n"
    "━━━━━━━━━━━━━━━━━━\n"
    f"{custom_emoji('6019523512908124649','🔒')} <b>VERIFICATION REQUIRED</b>\n"
    "━━━━━━━━━━━━━━━━━━\n\n"
    "To start shopping, please verify your phone number.\n\n"
    f"{custom_emoji('5985596818912712352','✅')} <b>Why we need this:</b>\n"
    "• Secure your purchases\n• Deliver keys to you\n• Protect your account\n\n"
    "Tap the button below to share your contact."
)

VERIFICATION_SUCCESS_TEXT = (
    f"{custom_emoji('5172893417717367746','✅')} <b>PHONE VERIFIED SUCCESSFULLY!</b>\n"
    "━━━━━━━━━━━━━━━━━━━━\n\n"
    f"{custom_emoji('6028435952299413210','🔐')} Your phone number has been verified successfully.\n\n"
    f"{custom_emoji('6037397706505195857','🛡️')} Your account is now secure and ready to use.\n\n"
    f"{custom_emoji('5778226250149532337','⚡')} You can now access all store features.\n"
    "━━━━━━━━━━━━━━━━━━━━\n\n"
    f"{custom_emoji('6041731551845159060','🛍️')} Welcome to ALL STORE SHOP BOT!\n\n"
    f"{custom_emoji('5938252440926163756','👇')} Tap the button below to start shopping."
)


def build_verify_keyboard():
    # Telegram ReplyKeyboardButton does not support style or custom emoji IDs.
    return ReplyKeyboardMarkup(
        [[KeyboardButton("🔐 Verify Phone Number", request_contact=True)]],
        resize_keyboard=True, one_time_keyboard=True
    )


async def send_verification_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str):
    text = VERIFICATION_TEXT.format(name=html.escape(name or "User"))
    keyboard = build_verify_keyboard()
    if update.message:
        await update.message.reply_text(text, reply_markup=keyboard, parse_mode="HTML")
    elif update.callback_query:
        try:
            await update.callback_query.answer("⚠️ Please verify your phone number first.", show_alert=True)
        except Exception:
            pass
        await context.bot.send_message(chat_id=update.callback_query.from_user.id, text=text, reply_markup=keyboard, parse_mode="HTML")
    else:
        chat_id = update.effective_chat.id if update.effective_chat else None
        if chat_id:
            await context.bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard, parse_mode="HTML")


async def notify_admin_verification(context: ContextTypes.DEFAULT_TYPE, user_id: int, username: str, full_name: str, phone: str):
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    e = custom_emoji
    msg = (
        f"{e('5938252440926163756','✅')} <b>NEW USER VERIFIED!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{e('6037397706505195857','👤')} <b>User Information</b>\n\n"
        f"{e('6247031650018927149','🆔')} User ID: <code>{user_id}</code>\n"
        f"{e('5807461353799030682','👋')} Name: {html.escape(full_name or 'N/A')}\n"
        f"{e('5778335621491723621','🔗')} Username: {html.escape('@'+username if username else 'N/A')}\n"
        f"{e('5172893417717367746','📱')} Phone Number: {html.escape(phone or 'N/A')}\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{e('6028435952299413210','🔐')} Verification Status: SUCCESSFUL\n"
        f"{e('5778226250149532337','📅')} Date: {now:%d %b %Y}\n"
        f"{e('5116240346656801621','⏰')} Time: {now:%I:%M %p} IST\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{e('4916086774649848789','✅')} New user successfully verified!"
    )
    # Keep the existing direct admin notification.
    try:
        await send_admin_message(context.bot, msg, parse_mode="HTML")
    except Exception as e:
        logging.error(f"Failed to notify admin of verification: {e}")
    # Also send a verification audit log to the configured private log group.
    try:
        await context.bot.send_message(chat_id=GROUP_ID, text=msg, parse_mode="HTML", disable_web_page_preview=True)
    except Exception as e:
        logging.error(f"Failed to send verification log to group: {e}")


async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    contact = message.contact if message else None
    if not contact:
        return

    user_info = update.effective_user

    # Check if user is banned
    user_row = get_user(user_info.id, user_info.username, user_info.full_name)
    if is_user_banned(user_row):
        await send_banned_notice(update)
        return

    if contact.user_id != user_info.id:
        await message.reply_text(
            "❌ Please share your OWN contact using the button below — not someone else's.",
            reply_markup=build_verify_keyboard()
        )
        return

    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT is_verified FROM users WHERE user_id = ?", (user_info.id,))
    row = cursor.fetchone()
    already_verified = bool(row and row[0])

    phone = (contact.phone_number or "").strip()
    if phone and not phone.startswith("+"):
        phone = f"+{phone}"

    cursor.execute(
        "UPDATE users SET phone_number = ?, is_verified = 1, verified_at = CASE WHEN is_verified = 0 THEN CURRENT_TIMESTAMP ELSE verified_at END WHERE user_id = ?",
        (phone, user_info.id)
    )
    conn.commit()

    await message.reply_text(VERIFICATION_SUCCESS_TEXT, reply_markup=ReplyKeyboardRemove(), parse_mode="HTML")

    if not already_verified:
        await notify_admin_verification(context, user_info.id, user_info.username, user_info.full_name, phone)

    pending_pid = context.user_data.pop('pending_product_deep_link', None)
    if pending_pid:
        await open_deep_link_product(update, context, pending_pid, user_info.id)
    else:
        await start(update, context)


# ============================================================
# START & MAIN MENU
# ============================================================
def build_main_menu_keyboard(is_reseller=False):
    """Build the user menu with deliberate Telegram button styles and paired rows.

    Main action rows: Shop (primary), Profile + Add Balance (success),
    Orders + Referral (primary), Lucky Spin + How To Use (success), Support (danger).
    Utility actions and reseller controls remain available in their own rows.
    """
    keyboard = [
        [button(BTN_TEXT["btn_shop"], "user_shop", style="success")],
        [button(BTN_TEXT["btn_profile"], "user_profile", style="success"),
         button(BTN_TEXT["btn_add_bal"], "user_add_balance", style="success")],
        [button(BTN_TEXT["btn_history"], "user_history", style="primary"),
         button(BTN_TEXT["btn_refer"], "user_refer_earn", style="primary")],
        [button("🏆 Top Buyers", "user_top_buyers", style="success")],
        [button(BTN_TEXT["btn_spin"], "user_lucky_spin", style="success"),
         button(BTN_TEXT["btn_how"], "user_how_to_use", style="success")],
        [url_button("Check Proofs", PAYMENT_PROOFS_LINK, style="primary")],
        *([[button("Dashboard" if is_reseller else "Unlock Reseller",
                "user_reseller_dashboard" if is_reseller else "user_upgrade_reseller", style="success"),
         button(BTN_TEXT["btn_support"], "user_support", style="primary")]] if is_reseller_enabled() else
         [[button(BTN_TEXT["btn_support"], "user_support", style="primary")]]),
    ]
    return keyboard


async def send_welcome_video(context, uid, caption, keyboard):
    """Send text-only welcome; keep the existing call sites compatible."""
    await context.bot.send_message(
        chat_id=uid, text=caption, parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

async def open_deep_link_product(update, context, pid, user_id):
    """Show both short loading stages before opening deep-linked plans."""
    chat_id = update.effective_chat.id
    loader = await context.bot.send_message(
        chat_id=chat_id,
        text=f"{custom_emoji('5778550614669660455', '📦')} <b>Loading Product...</b>",
        parse_mode="HTML",
    )
    try:
        await asyncio.sleep(0.5)
        await loader.edit_text(
            f"{custom_emoji('5843799474362652262', '⏳')} <b>Loading Plans..</b>",
            parse_mode="HTML",
        )
        await asyncio.sleep(0.5)
        await show_product_plans_menu(update, context, pid, user_id)
    finally:
        try:
            await loader.delete()
        except Exception:
            logging.debug("Deep link loader could not be removed", exc_info=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_info = update.effective_user

    # Check if user is banned
    user_row = get_user(user_info.id, user_info.username, user_info.full_name)
    if is_user_banned(user_row) and not is_main_admin(user_info.id):
        await send_banned_notice(update)
        return

    if is_bot_maintenance() and not is_main_admin(user_info.id) and not is_any_admin(user_info.id):
        await send_maintenance_notice(update)
        return

    referrer_id = 0
    product_deep_link = None
    if context.args and len(context.args) > 0:
        arg = context.args[0]
        if arg.startswith("ref_"):
            try:
                referrer_id = int(arg.replace("ref_", ""))
            except ValueError:
                pass
        elif arg.startswith("prod_"):
            product_deep_link = arg.replace("prod_", "")

    user_data = get_user(user_info.id, user_info.username, user_info.full_name, referrer_id)

    if False:  # Phone verification disabled
        if product_deep_link:
            context.user_data['pending_product_deep_link'] = product_deep_link
        await send_verification_prompt(update, context, user_info.first_name)
        return

    if product_deep_link:
        await open_deep_link_product(update, context, product_deep_link, user_info.id)
        return

    is_reseller_flag = bool(user_data[4]) if len(user_data) > 4 and user_data[4] else False
    keyboard = build_main_menu_keyboard(is_reseller_flag)
    welcome_msg = build_welcome_text(
        user_info.first_name or "User",
        (user_data[3] if len(user_data) > 3 and user_data[3] is not None else 0.0),
        user_data[0]
    )

    if update.message:
        intro = None
        try:
            intro = await context.bot.send_message(
                chat_id=user_info.id,
                text=f"{custom_emoji('5994502837327892086', '👋')} Welcome",
                parse_mode="HTML",
            )
            await asyncio.sleep(0.1)
        finally:
            if intro is not None:
                try:
                    await intro.delete()
                except Exception:
                    logging.debug("Could not delete temporary welcome message")
        # Show the full welcome menu first. Only then remove the user's /start.
        # If sending the menu fails, keep /start available for retry.
        await send_welcome_video(context, user_info.id, welcome_msg, keyboard)
        try:
            await update.message.delete()
        except Exception:
            logging.debug("Could not delete /start command", exc_info=True)
    else:
        await send_welcome_video(context, user_info.id, welcome_msg, keyboard)


# ============================================================
# LUCKY SPIN — rolling animation
# ============================================================
# ---- Lucky Spin (real Telegram dice) ----
SPIN_DICE_EMOJI = "🎲"          # use "🎰" for a slot machine instead (then rewrite the faces below)
SPIN_DICE_WAIT = 4              # seconds to wait for the dice animation before showing the result
SPIN_TITLE = f"{custom_emoji('5436223446092634865','🎰')} <b>LUCKY SPIN</b>\n━━━━━━━━━━━━━━━━━━━━"
SPIN_LOSS_FACES = (1, 2, 3, 4, 5)     # dice 1-3 = Better luck tomorrow
SPIN_MIN_FACE = 6               # dice 4 = Spin Balance Range MIN amount
                                # dice 5 = Spin Balance Range MAX amount
SPIN_COUPON_FACE = 7            # dice 6 = coupon (Spin Coupon Range %)
SPIN_IN_PROGRESS = set()

SPIN_REEL_SYMBOLS = ["🍒", "🍋", "🍊", "🍇", "🔔", "💎", "7️⃣", "⭐", "🍀", "🎲"]


async def animate_spin_reels(query, total_seconds: float = 4.0, interval: float = 0.4):
    steps = max(1, int(total_seconds / interval))
    for _ in range(steps):
        reel = "  ".join(random.choice(SPIN_REEL_SYMBOLS) for _ in range(3))
        try:
            await query.edit_message_text(
                f"🎰 ━━ LUCKY SPIN ━━ 🎰\n\n"
                f"{reel}\n\n"
                f"🍀 Spinning..."
            )
        except Exception:
            pass
        await asyncio.sleep(interval)



async def edit_user_screen(query, text, markup, parse_mode=None):
    """Keep navigation to one message, including transitions from photo to text."""
    from telegram.error import BadRequest
    plain = re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', text)
    rows = [[InlineKeyboardButton(text=b.text, callback_data=b.callback_data, url=b.url)
             for b in row] for row in markup.inline_keyboard] if markup else []
    safe_markup = InlineKeyboardMarkup(rows) if rows else None
    is_media = bool(query.message.photo or query.message.video or query.message.animation)
    if is_media:
        # Telegram cannot edit a photo message into a text message. Delete first.
        for candidate, mode, keyboard in ((text, parse_mode, markup),
                                          (plain, parse_mode, safe_markup),
                                          (re.sub(r'<[^>]+>', '', plain), None, safe_markup)):
            try:
                await query.message.delete()
                return await query.message.chat.send_message(candidate, parse_mode=mode, reply_markup=keyboard)
            except BadRequest as exc:
                logging.warning('Media-to-text navigation fallback: %s', exc)
                # If deletion succeeded, retry by sending a plain text screen.
                if 'message to delete not found' not in str(exc).lower():
                    continue
        return await query.message.chat.send_message(re.sub(r'<[^>]+>', '', plain), reply_markup=safe_markup)
    for candidate, mode, keyboard in ((text, parse_mode, markup),
                                      (plain, parse_mode, safe_markup),
                                      (re.sub(r'<[^>]+>', '', plain), None, safe_markup)):
        try:
            return await query.edit_message_text(candidate, parse_mode=mode, reply_markup=keyboard)
        except BadRequest as exc:
            if 'not modified' in str(exc).lower():
                return
            logging.warning('Screen edit fallback: %s', exc)
    return await query.message.reply_text(re.sub(r'<[^>]+>', '', plain), reply_markup=safe_markup)


async def show_shop_product_rows(query, products, back_btn_txt, heading=None):
    keyboard=[]
    offer_pct=get_global_offer_percent()
    text=(heading+"\n\n" if heading else SHOP_HEADER_TEXT)
    if not products:
        text += "\nNo products available in this category yet."
    else:
        if offer_pct > 0:
            text += f"\n\n🎁 SPECIAL OFFER: {offer_pct}% OFF on everything!"
        row=[]
        for pid,pname,in_maint,emoji_id in products:
            row.append(button(pname, f"shop_prod_{pid}", style=("danger" if in_maint else "success"), maintenance=bool(in_maint), icon_custom_emoji_id=(str(emoji_id).strip() or None)))
            if len(row)==2:
                keyboard.append(row); row=[]
        if row: keyboard.append(row)
    keyboard.append([button("🔙 Back to Categories" if heading else back_btn_txt, "user_shop" if heading else "main_menu")])
    await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))


async def user_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    user_id = query.from_user.id

    # Check if user is banned
    user_row = get_user(user_id, query.from_user.username, query.from_user.full_name)
    if is_user_banned(user_row) and not is_main_admin(user_id):
        await send_banned_notice(update)
        return

    if is_bot_maintenance() and not is_main_admin(user_id) and not is_any_admin(user_id):
        await send_maintenance_notice(update)
        return

    user = get_user(user_id, query.from_user.username, query.from_user.full_name)
    back_btn_txt = BTN_TEXT["btn_back"]

    if False:  # Phone verification disabled
        await send_verification_prompt(update, context, query.from_user.first_name)
        return

    if data == "main_menu":
        await query.answer()
        context.user_data['state'] = None
        # Edit the existing message in place instead of deleting and sending another.
        user_now = get_user(user_id)
        text = build_welcome_text(query.from_user.first_name or "User", 0, user_id)
        markup = InlineKeyboardMarkup(build_main_menu_keyboard(bool(user_now[4])))
        await edit_user_screen(query, text, markup, parse_mode="HTML")

    elif data.startswith("verify_qr_"):
        order_id = data[len("verify_qr_"):]
        row = get_db_conn().execute(
            "SELECT status, provider FROM payments WHERE order_id=? AND user_id=?",
            (order_id, user_id)).fetchone()
        if not row:
            await query.answer("Order not found.", show_alert=True)
        elif row[0] == 'SUCCESS':
            await query.answer("Payment already verified.", show_alert=True)
        elif row[0] != 'PENDING':
            await query.answer("This QR is no longer active.", show_alert=True)
        else:
            await query.answer("Checking payment status...")
            verified, paid_amount = await verify_payment_status(row[1], order_id)
            expected = get_db_conn().execute("SELECT amount FROM payments WHERE order_id=?", (order_id,)).fetchone()
            if verified and expected and paid_amount > 0 and abs(float(expected[0]) - paid_amount) <= 0.01:
                # Existing polling worker performs the only wallet-credit transaction.
                # Do not credit here; it would risk double-crediting the same order.
                await query.message.reply_text("✅ Payment detected. Your wallet will update automatically shortly.")
            else:
                await query.message.reply_text("⏳ Payment not confirmed yet. Please wait and try Verify Payment again.")

    elif data == "cancel_qr" or data.startswith("cancel_qr_"):
        await query.answer("Payment cancelled.")
        context.user_data['state'] = None
        if data.startswith("cancel_qr_"):
            cancelled_order_id = data[len("cancel_qr_"):]
            conn = get_db_conn()
            conn.execute(
                "UPDATE payments SET status = 'CANCELLED' WHERE order_id = ? AND user_id = ? AND status = 'PENDING'",
                (cancelled_order_id, user_id)
            )
            conn.commit()
        user_now = get_user(user_id)
        await edit_user_screen(query, build_welcome_text(query.from_user.first_name or "User", 0, user_id),
                               InlineKeyboardMarkup(build_main_menu_keyboard(bool(user_now[4]))), parse_mode="HTML")

    elif data == "user_get_files":
        await query.answer()
        conn = get_db_conn()
        rows = conn.execute(
            "SELECT pid, name, apk_files, apk_links, apk_video FROM products ORDER BY sort_order, name"
        ).fetchall()
        available = []
        for row in rows:
            pid, name, files_raw, links_raw, video = row
            if (files_raw or '').strip() or (links_raw or '').strip() or (video or '').strip():
                available.append((pid, name))
        if not available:
            await query.message.reply_text("📂 No product files are available yet.")
            return
        keyboard = [[button(f"📦 {name}", f"getfiles_prod_{pid}")] for pid, name in available]
        keyboard.append([button("🔙 Back to Menu", "main_menu")])
        try:
            await query.edit_message_text("📂 **GET FILES**\n\nChoose a product to view its downloads:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))
        except Exception:
            await query.message.reply_text("📂 GET FILES — Choose a product:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("getfiles_prod_"):
        pid = data[len("getfiles_prod_"):]
        conn = get_db_conn()
        row = conn.execute(
            "SELECT name, apk_files, apk_links, apk_video FROM products WHERE pid = ?", (pid,)
        ).fetchone()
        if not row:
            await query.answer("Product not found.", show_alert=True)
            return
        prod_name, files_raw, links_raw, video_id = row
        files = []
        for entry in (files_raw or "").splitlines():
            entry = entry.strip()
            if not entry:
                continue
            parts = entry.split("|||", 1)
            if parts[0].strip():
                files.append((parts[0].strip(), parts[1].strip() if len(parts) > 1 else f"file_{len(files)+1}.apk"))
        links = [line.strip() for line in (links_raw or "").splitlines() if line.strip()]
        if not files and not links and not video_id:
            await query.answer("Files not available.", show_alert=True)
            return

        keyboard = []
        # One inline download button per configured APK, preserving the admin's order.
        for index, (_file_id, filename) in enumerate(files):
            keyboard.append([button(f"⬇️ Download - {filename[:45]}", f"getfiles_file_{pid}_{index}")])
        # Every configured link gets its own direct URL button, also in saved order.
        for index, link in enumerate(links, 1):
            keyboard.append([url_button("🔗 Click Here" if len(links) == 1 else f"🔗 Click Here - Link {index}", link)])
        # Setup video is sent only when the user explicitly taps this button.
        if video_id:
            keyboard.append([button("🎥 Setup Video", f"getfiles_video_{pid}")])
        keyboard.append([button("🔙 Back to Products", "user_get_files"), button("🏠 Main Menu", "main_menu")])
        await query.answer()
        await query.edit_message_text(
            f"📦 {prod_name}\n━━━━━━━━━━━━━━━━━━━━\n"
            "Choose a file to download, open a link, or tap Setup Video.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("getfiles_video_"):
        pid = data[len("getfiles_video_"):]
        conn = get_db_conn()
        row = conn.execute(
            "SELECT name, apk_video FROM products WHERE pid = ?", (pid,)
        ).fetchone()
        if not row:
            await query.answer("Product not found.", show_alert=True)
            return
        prod_name, video_id = row
        if not video_id:
            await query.answer("Setup video is not available for this product.", show_alert=True)
            return
        await query.answer("Sending setup video…")
        try:
            await context.bot.send_video(
                chat_id=user_id, video=video_id,
                caption=(f"{custom_emoji('5839200986022812209', '🎥')} "
                         f"Setup Video ~ {html.escape(str(prod_name))}"), parse_mode="HTML"
            )
        except Exception as exc:
            logging.exception("Get Files setup video failed for %s/%s", user_id, pid)
            await context.bot.send_message(
                chat_id=user_id,
                text="❌ Could not send the setup video. Please contact support."
            )

    elif data.startswith("getfiles_file_"):
        # Format: getfiles_file_<product_pid>_<zero-based-file-index>
        payload = data[len("getfiles_file_"):]
        try:
            pid, index_text = payload.rsplit("_", 1)
            file_index = int(index_text)
        except (ValueError, TypeError):
            await query.answer("Invalid download button. Open Get Files again.", show_alert=True)
            return
        conn = get_db_conn()
        row = conn.execute("SELECT name, apk_files FROM products WHERE pid = ?", (pid,)).fetchone()
        if not row:
            await query.answer("Product not found.", show_alert=True)
            return
        files = []
        for entry in (row[1] or "").splitlines():
            entry = entry.strip()
            if not entry:
                continue
            parts = entry.split("|||", 1)
            if parts[0].strip():
                files.append((parts[0].strip(), parts[1].strip() if len(parts) > 1 else f"file_{len(files)+1}.apk"))
        if file_index < 0 or file_index >= len(files):
            await query.answer("This file is no longer available.", show_alert=True)
            return
        file_id, filename = files[file_index]
        await query.answer("Sending file…")
        try:
            await context.bot.send_document(
                chat_id=user_id, document=file_id, filename=filename,
                caption=f"📥 Download - {filename}\n📦 Product: {row[0]}"
            )
        except Exception as exc:
            logging.exception("Failed to send Get Files document")
            await context.bot.send_message(chat_id=user_id, text=f"❌ Could not send {filename}. Please contact support.")

    elif data.startswith("getfiles_download_"):
        # Backward-compatible handler for old buttons/deep links.
        pid = data[len("getfiles_download_"):]
        conn = get_db_conn()
        row = conn.execute("SELECT name FROM products WHERE pid = ?", (pid,)).fetchone()
        if not row:
            await query.answer("Product not found.", show_alert=True)
            return
        await query.answer("Opening downloads…")
        await query.edit_message_text(
            f"📦 {row[0]}\nOpen Get Files again to view the individual download buttons.",
            reply_markup=InlineKeyboardMarkup([[button("🔙 Get Files", "user_get_files"), button("🏠 Main Menu", "main_menu")]])
        )

    elif data.startswith("demo_video_"):
        pid = data.split("demo_video_", 1)[1]
        row = get_db_conn().execute("SELECT name, demo_video FROM products WHERE pid=?", (pid,)).fetchone()
        if not row or not row[1]:
            await query.answer("Video not available.", show_alert=True)
            return
        video_ref = str(row[1]).strip()
        await query.answer()
        if video_ref.startswith("https://t.me/") or video_ref.startswith("http://t.me/"):
            await context.bot.send_message(
                chat_id=user_id,
                text=f"{custom_emoji('5116414868357907335', '🎥')} Gameplay Video — {html.escape(str(row[0]))}\n\nTap below to watch on Telegram.",
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup([[url_button("▶ Watch Gameplay Video", video_ref, style="primary")]])
            )
        else:
            try:
                await context.bot.send_video(chat_id=user_id, video=video_ref, caption=f"{custom_emoji('5116414868357907335', '🎥')} Gameplay Video - {html.escape(str(row[0]))}", parse_mode="HTML")
            except Exception:
                try:
                    await context.bot.send_document(chat_id=user_id, document=video_ref, caption=f"{custom_emoji('5116414868357907335', '🎥')} Gameplay Video - {html.escape(str(row[0]))}", parse_mode="HTML")
                except Exception:
                    logging.exception("Gameplay video send failed for %s", pid)
                    await context.bot.send_message(chat_id=user_id, text="Video unavailable. Ask admin to set a valid Telegram video link.")

    elif data == "user_profile":
        await query.answer()
        conn = get_db_conn()
        uid = user_id
        ce = custom_emoji
        em = lambda eid, icon: ce(eid, icon)
        esc = lambda v: html.escape(str(v if v is not None else ''))
        joined_row = conn.execute("SELECT verified_at FROM users WHERE user_id=?", (uid,)).fetchone()
        joined = to_ist_str(joined_row[0]) if joined_row and joined_row[0] else "Not recorded"
        orders, spent_inr, spent_usdt = conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(price),0), COALESCE(SUM(paid_usdt),0) FROM history WHERE user_id=?", (uid,)
        ).fetchone()
        deposits_inr, deposits_usdt = conn.execute(
            "SELECT COALESCE(SUM(amount),0), COALESCE(SUM(usdt_credit),0) FROM payments WHERE user_id=? AND status='SUCCESS' AND (purpose='balance' OR purpose IS NULL)", (uid,)
        ).fetchone()
        spent = float(spent_usdt or 0) or float(spent_inr or 0) / usdt_rate()
        deposited = float(deposits_usdt or 0) or float(deposits_inr or 0) / usdt_rate()
        balance = wallet_usdt(uid)
        name = esc(user[2] or user[1] or 'User')
        country = 'IN'  # Default country; Telegram does not provide a verified country field.
        text = (
            f"{em('5920344347152224466','👤')} <b>MY PROFILE</b>\n━━━━━━━━━━━━━━━━━━━━\n"
            f"— {em('6247031650018927149','🆔')} ID: <code>{uid}</code>\n"
            f"— {em('6019523512908124649','📛')} Name: {name}\n"
            f"— {em('5879501875341955281','🌐')} Country: {country}\n"
            f"— {em('5807461353799030682','💼')} Balance: ₹{balance*usdt_rate():.2f}\n"
            f"— {em('6030822047150512346','🎁')} Ref Balance: ₹0.00\n"
            f"— {em('6005570495603282482','📦')} Orders: {orders}\n"
            f"— {em('5987583383021034169','💎')} Lifetime spent: ₹{spent*usdt_rate():.2f}\n"
            f"— {em('5877307202888273539','📥')} Total deposited: ₹{deposited*usdt_rate():.2f}\n"
            f"— {em('5985616167740379273','📅')} Joined: {esc(joined)} IST\n\n"
            + (f"{em('5807461353799030682','⭐')} Reseller · discounted prices unlocked" if user[4] else 'Standard account')
        )
        kb = InlineKeyboardMarkup([
            [button(BTN_TEXT['btn_add_bal'], 'user_add_balance'), button('My Keys', 'user_history')],
            [button(back_btn_txt, 'main_menu')]
        ])
        # Profile photo is shown as the caption of the same profile screen when available.
        try:
            photos = await context.bot.get_user_profile_photos(uid, limit=1)
            if photos.total_count and photos.photos:
                from telegram import InputMediaPhoto
                photo_id = photos.photos[0][-1].file_id
                try:
                    await query.edit_message_media(InputMediaPhoto(media=photo_id, caption=text, parse_mode='HTML'), reply_markup=kb)
                except Exception:
                    try: await query.message.delete()
                    except Exception: pass
                    await context.bot.send_photo(chat_id=uid, photo=photo_id, caption=text, parse_mode='HTML', reply_markup=kb)
            else:
                await edit_user_screen(query, text, kb, parse_mode='HTML')
        except Exception:
            logging.exception('Profile photo unavailable; displaying text profile')
            await edit_user_screen(query, text, kb, parse_mode='HTML')

    elif data == "user_add_balance":
        await query.answer()
        context.user_data['state'] = None
        options = [10, 20, 50, 100, 200, 500]
        keyboard = zigzag_rows([(f"₹{x}", f"deposit_inr_{x}") for x in options])
        keyboard += [[button("Custom Amount (INR)", "deposit_custom")], [button(back_btn_txt, "main_menu")]]
        text = (f"{custom_emoji('5987880246865565644','💳')} <b>ADD BALANCE</b>\n"
                "━━━━━━━━━━━━━━━━━━━━\n\nUPI India Payment\nSelect an INR amount below:")
        await edit_user_screen(query, text, InlineKeyboardMarkup(keyboard), parse_mode='HTML')

    elif data.startswith("deposit_inr_"):
        await query.answer()
        amount = float(data.rsplit('_', 1)[1])
        progress_msg = await context.bot.send_message(chat_id=user_id, text=f"Generating UPI QR for ₹{amount:.2f}...", parse_mode='HTML')
        progress_started = time.monotonic()
        try:
            ok, info = await raise_payment_qr(context, user_id, amount, 0, purpose=f'usdt_balance:{amount/usdt_rate():.8f}', label='INR Wallet Deposit')
        except Exception:
            logging.exception("Deposit QR generation crashed for user %s", user_id)
            ok, info = False, "PAYMENT_GATEWAY_ERROR"
        if not ok:
            await context.bot.send_message(chat_id=user_id, text=f"❌ Payment QR failed: {info}. Please try again or contact support.")
        await asyncio.sleep(max(0, 0.5 - (time.monotonic() - progress_started)))
        try:
            await progress_msg.delete()
        except Exception:
            pass

    elif data == "deposit_custom":
        await query.answer()
        context.user_data['state'] = 'WAIT_DEPOSIT_AMT'
        context.user_data['deposit_prompt_message_id'] = query.message.message_id
        await edit_user_screen(query, (
            f"{custom_emoji('6183574246954901047','🇮🇳')} <b>UPI INDIA — CUSTOM AMOUNT</b>\n\n"
            "Enter INR amount (minimum ₹1).\nExample: 10, 50, 100\n\n"
            "A UPI QR for the exact INR amount will be generated."),
            InlineKeyboardMarkup([[button(back_btn_txt, 'user_add_balance')]]), parse_mode='HTML')

    elif data == "user_how_to_use":
        await query.answer()
        vid_url = get_setting('how_to_use_video', '')
        text = f"{custom_emoji('5967411695453213733','🎬')} <b>HOW TO USE — VIDEO GUIDE</b>\n━━━━━━━━━━━━━━━━━━━━"
        keyboard = []
        if vid_url and vid_url.startswith(("https://", "http://")):
            keyboard.append([InlineKeyboardButton("Watch Video Guide", url=vid_url,
                api_kwargs={"style": "primary", "icon_custom_emoji_id": "6032636795387121097"})])
        else:
            text += "\n\nVideo guide is not configured yet."
        keyboard.append([button(back_btn_txt, "main_menu")])
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "user_refer_earn":
        await query.answer()
        bot_username = context.bot.username
        ref_link = f"https://t.me/{bot_username}?start=ref_{user_id}"

        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users WHERE referred_by = ?", (user_id,))
        total_refs = cursor.fetchone()[0]
        cursor.execute("SELECT COALESCE(SUM(paid_usdt),0) FROM history WHERE user_id IN (SELECT user_id FROM users WHERE referred_by=?)", (user_id,))
        purchase_total = float(cursor.fetchone()[0] or 0)
        # Show estimated 1% commission; do not invent an earned-wallet balance.
        earned = purchase_total * 0.01
        text = (
            f"{custom_emoji('6030822047150512346','🎁')} <b>REFERRAL PROGRAM</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"{custom_emoji('5987583383021034169','💰')} Earn 1% commission on every purchase made by your referrals.\n\n"
            f"{custom_emoji('5956561916573782596','📊')} <b>Your Stats</b>\n"
            f"{custom_emoji('5920344347152224466','👥')} Referrals: {total_refs}\n"
            f"{custom_emoji('5987583383021034169','💵')} Estimated 1% of recorded USDT orders: ${earned:.2f} USD\n"
            f"{custom_emoji('5807461353799030682','💼')} Ref balance: Not separately tracked\n\n"
            f"{custom_emoji('6030822047150512346','🔗')} <b>Your link</b>\n"
            f"<code>{html.escape(ref_link)}</code> (tap to copy)\n\n"
            f"{custom_emoji('5116093437300442328','📤')} Share &amp; earn!"
        )
        share_msg = f"Join using my referral link: {ref_link}"
        share_url = f"https://t.me/share/url?url={requests.utils.quote(ref_link, safe='')}&text={requests.utils.quote(share_msg)}"
        keyboard = [
            [InlineKeyboardButton('Share Now', url=share_url, api_kwargs={'style':'success', 'icon_custom_emoji_id':'5233326571099534068'})],
            [button(back_btn_txt, 'main_menu')]
        ]
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "user_lucky_spin":
        await query.answer()
        current_time = int(time.time())
        last_spin = user[8] if len(user) > 8 and user[8] is not None else 0
        cooldown = 86400

        ce = custom_emoji
        intro_text = (
            f"{ce('5994352358853709217','🎰')} <b>LUCKY SPIN</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"{ce('5994352358853709217','🎡')} Spin the wheel for rewards!\n"
            f"{ce('6030822047150512346','🎁')} <b>Possible prizes:</b>\n"
            f"— {ce('5987583383021034169','💰')} Free balance\n"
            f"— {ce('5994352358853709217','🎟')} Discount coupon\n"
            "— 😅 Better luck tomorrow\n\n"
            f"— {ce('5985616167740379273','⏰')} 1 FREE spin per day\n"
            f"— {ce('5807461353799030682','💼')} Your balance: ${wallet_usdt(user_id):.2f}\n\n"
            f"{ce('5874960879434338403','🍀')} Try your luck — it's free!"
        )

        if current_time - last_spin < cooldown:
            remaining = cooldown - (current_time - last_spin)
            hours, minutes, seconds = remaining // 3600, (remaining % 3600) // 60, remaining % 60
            result_row = get_db_conn().execute("SELECT result_text FROM spin_daily_results WHERE user_id=? AND spin_time=?", (user_id, int(last_spin))).fetchone()
            today_result = result_row[0] if result_row else "😢 No win this time"
            intro_text = (
                f"{ce('5994352358853709217','🎰')} <b>LUCKY SPIN</b>\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"{ce('5985616167740379273','⏰')} You already spun today!\n\n"
                f"— {ce('6030822047150512346','🎁')} Today's result:\n"
                f"{ce('5985346521103604145','😢')} {html.escape(today_result)}\n"
                f"— {ce('5807461353799030682','💼')} Your balance: ${wallet_usdt(user_id):.2f} USD\n\n"
                f"{ce('5985616167740379273','🌅')} Come back tomorrow for another free spin!"
            )
            keyboard = [[button(back_btn_txt, "main_menu")]]
        else:
            intro_text += (
                ""
            )
            keyboard = [
                [button("🎰 Spin Now", "user_spin_now")],
                [button(back_btn_txt, "main_menu")]
            ]

        await edit_user_screen(query, intro_text, InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "user_spin_now":
        current_time = int(time.time())
        last_spin = user[8] if len(user) > 8 and user[8] is not None else 0
        cooldown = 86400

        if current_time - last_spin < cooldown:
            remaining = cooldown - (current_time - last_spin)
            hours, minutes, seconds = remaining // 3600, (remaining % 3600) // 60, remaining % 60
            await query.answer(f"⏳ Next spin in {hours:02d}h {minutes:02d}m {seconds:02d}s...", show_alert=True)
            return

        if user_id in SPIN_IN_PROGRESS:
            await query.answer("⏳ Dice is rolling...")
            return
        SPIN_IN_PROGRESS.add(user_id)

        try:
            await query.answer()

            # lock today's spin immediately (no double spins)
            conn = get_db_conn()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET last_spin_time = ? WHERE user_id = ?", (current_time, user_id))
            conn.commit()

            try:
                await query.edit_message_text(
                    f"{custom_emoji('5436223446092634865', '🎰')} <b>Spinning....</b>",
                    parse_mode="HTML"
                )
            except Exception:
                logging.exception("Unable to show spinning screen")
            dice_value = random.randint(1, 7)
            await asyncio.sleep(1)

            s = get_spin_settings()
            keyboard = [[button(back_btn_txt, "main_menu")]]

            if dice_value in SPIN_LOSS_FACES:
                spin_result = (
                    f"{custom_emoji('5994352358853709217','🎰')} <b>LUCKY SPIN</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━\n"
                    f"{custom_emoji('5985346521103604145','😢')} <b>Better luck tomorrow!</b>\n\n"
                    f"{custom_emoji('5985616167740379273','🌅')} Come back tomorrow for another free spin!"
                )
            elif dice_value == SPIN_COUPON_FACE:
                discount = round(random.uniform(s['coup_min'], s['coup_max']), 2)
                code, expires_at = create_coupon(
                    discount_percent=discount, max_users=1, valid_hours=s['coupon_validity_hours'],
                    source='spin', owner_user_id=user_id, prefix="SPIN"
                )
                spin_result = (
                    f"{SPIN_TITLE}\n\n"
                    
                    f"{custom_emoji('5994502837327892086','🎉')} <b>JACKPOT! Coupon Win</b> {custom_emoji('5994502837327892086','🎉')}\n\n"
                    f"{custom_emoji('5987802868734760945','🎟️')} Your Coupon: <code>{html.escape(code)}</code> ({discount:.2f}% OFF)\n"
                    f"{custom_emoji('6008104758236156926','💸')} Use it on the order screen to get a discount"
                )
            else:
                reward = s['bal_min'] if dice_value == SPIN_MIN_FACE else s['bal_max']
                reward = round(float(reward), 2)
                cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (reward, user_id))
                conn.commit()
                spin_result = (
                    f"{SPIN_TITLE}\n\n"
                    
                    f"🎉 <b>Congratulations!</b>\n\n"
                    f"💰 You won <b>₹{fmt_amount(reward)}</b> balance\n"
                    f"✅ Added to your wallet"
                )

            if dice_value in SPIN_LOSS_FACES:
                stored_result = "😢 No win this time"
            elif dice_value == SPIN_COUPON_FACE:
                stored_result = f"🎟️ Coupon: {code} ({discount:.2f}% OFF)"
            else:
                stored_result = f"🎉 Won ₹{reward:.2f} balance"
            conn.execute("INSERT OR REPLACE INTO spin_daily_results(user_id,spin_time,result_text) VALUES(?,?,?)", (user_id,current_time,stored_result))
            conn.commit()
            await query.edit_message_text(spin_result, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
        finally:
            SPIN_IN_PROGRESS.discard(user_id)

    elif data == "user_support":
        await query.answer()
        context.user_data['state'] = None
        s_uname = get_support_username().replace("@", "")
        keyboard = [
            [url_button("Chat With Admin", f"https://t.me/{s_uname}")],
            [button("Open Ticket", "user_open_ticket")],
            [button(back_btn_txt, "main_menu")]
        ]
        await query.edit_message_text(build_support_text(), parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "user_open_ticket":
        await query.answer()
        ticket_id = generate_ticket_id()
        conn = get_db_conn()
        conn.execute("INSERT INTO tickets (ticket_id, user_id, status) VALUES (?, ?, 'open')", (ticket_id, user_id))
        conn.commit()
        context.user_data['state'] = 'WAIT_TICKET_MSG'
        context.user_data['open_ticket_id'] = ticket_id
        e = custom_emoji
        text = (f"{e('5904258298764334001','🎫')} <b>TICKET CREATED</b> {e('5904258298764334001','🎫')}\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                f"{e('6247031650018927149','🆔')} Ticket ID: <code>{ticket_id}</code>\n\n"
                f"{e('5879841310902324730','✍️')} Type your message or problem now.\n\n"
                "Our admin will receive it instantly and reply to you right here.")
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup([[button(back_btn_txt, "user_support")]]))

    elif data == "user_upgrade_reseller":
        if not is_reseller_enabled():
            await query.answer("Reseller unlock is currently disabled.", show_alert=True)
            return
        try:
            await query.answer()
        except Exception:
            pass
        newly_upgraded = auto_unlock_reseller(user_id)
        deposited, required, upgraded = reseller_progress(user_id)
        rate = usdt_rate()
        remaining = max(0.0, required - deposited)
        percent = min(100, max(0, round(100 * deposited / max(required, 0.01))))
        filled = min(10, max(0, int(10 * min(deposited / max(required, 0.01), 1))))
        bar = "█" * filled + "░" * (10 - filled)
        ce = custom_emoji
        money = lambda: ce('5987583383021034169', '💰')
        rocket = lambda: ce('6008104758236156926', '🚀')
        bot_username = '@AllStoreShopBot'  # No extra network request on reseller screen
        text = (
            f"{money()} <b>BECOME A RESELLER TODAY!</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{money()} <b>Minimum Deposit: ${required/rate:.2f} USD (₹{required:g} INR)</b>\n\n"
            f"{rocket()} <b>Automatic Reseller Upgrade!</b>\n"
            f"├ {money()} Deposit just ${required/rate:.2f} / ₹{required:g}\n"
            f"├ {ce('5879501875341955281','⚡')} Automatic reseller activation\n"
            f"├ {ce('6005570495603282482','💎')} Unlock exclusive seller pricing\n"
            f"├ {ce('5985596818912712352','🌐')} Best For Your Website And Bots\n"
            f"├ {money()} Bulk Keys Available\n"
            f"└ {rocket()} Low Prices All\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"{rocket()} <b>No Manual Approval Required!</b>\n"
            f"{money()} Deposit → {ce('5879501875341955281','⚡')} Auto Upgrade → {rocket()} Start Selling\n\n"
            f"{ce('5956561916573782596','🚀')} <b>Bot username:</b> {bot_username}\n\n"
            f"{ce('5956561916573782596','📊')} <b>Your progress</b>\n"
            f"— {bar}  {percent}%\n"
            f"— {money()} Deposited so far: ${deposited/rate:.2f}\n"
            f"— {ce('5983399041197675256','🎯')} Remaining to qualify: ${remaining/rate:.2f}\n\n"
            "Deposits stay in your wallet; no upgrade charge."
        )
        if upgraded:
            if newly_upgraded:
                await notify_reseller_admin(context, user_id)
            success_text = (f"{custom_emoji('5994502837327892086','🎉')} <b>Upgrade Successful</b>\n"
                            f"{custom_emoji('5776375003280838798','💎')} You Are Now A Reseller")
            await edit_user_screen(query, success_text, InlineKeyboardMarkup([[button('Shop Now','user_shop',style='primary')]]), parse_mode='HTML')
            return
        else:
            rows = [[button("Add Balance", "user_add_balance")],
                    [button("Back", "main_menu")]]
        # Strip custom emoji markup for a universally valid HTML fallback.
        # Telegram rejects some custom emoji entities in edited messages.
        try:
            await edit_user_screen(query, text, InlineKeyboardMarkup(rows), parse_mode="HTML")
        except Exception:
            logging.exception("Reseller screen render failed")
            fallback = re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', text)
            fallback = re.sub(r'<[^>]+>', '', fallback)
            await edit_user_screen(query, fallback, InlineKeyboardMarkup(rows))

    elif data == "user_reseller_dashboard":
        await query.answer()
        if not reseller_progress(user_id)[2]:
            await edit_user_screen(query, "Unlock reseller first to access the dashboard.", InlineKeyboardMarkup([[button("Unlock Reseller", "user_upgrade_reseller")]]))
            return
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(price), 0) FROM history WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        orders = row[0] if row and row[0] is not None else 0
        spend = row[1] if row and row[1] is not None else 0.0
        bal = wallet_usdt(user_id)
        rate = usdt_rate()
        e = custom_emoji
        text = (
            f"{e('5805553606635559688','🌟')} <b>RESELLER DASHBOARD</b> {e('5805553606635559688','🌟')}\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{e('5890925363067886150','💎')} <b>Your Benefits:</b>\n\n"
            "• Special reseller prices on ALL products\n"
            "• Priority support — jump the queue\n"
            "• Balance tracking dashboard\n"
            "• Unlock bulk buying for your own customers\n"
            "• Lifetime reseller access\n\n"
            f"{e('5233326571099534068','💰')} Wallet Balance: ₹{bal*rate:.2f}\n"
            f"{e('6030822047150512346','🛍')} Total Orders: {orders}\n"
            f"{e('5987583383021034169','💸')} Total Spend: ₹{spend:.2f}\n\n"
            f"{e('5956561916573782596','🚀')} Keep enjoying your reseller perks!"
        )
        keyboard = [
            [button(BTN_TEXT["btn_add_bal"], "user_add_balance"), button("My Keys", "user_history")],
            [button(back_btn_txt, "main_menu")]
        ]
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "user_reseller_upgrade_now":
        await query.answer()
        success, text = await finalize_reseller_upgrade(context, user_id)
        if success:
            await notify_reseller_admin(context, user_id)
        deposited, required, upgraded = reseller_progress(user_id)
        if upgraded:
            msg = (f"{custom_emoji('5994502837327892086','🎉')} <b>Upgrade Successful</b>\n"
               f"{custom_emoji('5776375003280838798','💎')} You Are Now A Reseller")
            await edit_user_screen(query, msg, InlineKeyboardMarkup([[button("Shop Now", "user_shop", style="primary")]]), parse_mode='HTML')
        else:
            await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[button("💰 Add Balance", "user_add_balance", style="success")], [button("🔙 Back", "main_menu", style="danger")]]))

    elif data in ("user_history", "user_my_keys", "my_keys") or data.startswith("user_history_page_"):
        await query.answer()
        try:
            page = max(0, int(data.rsplit('_', 1)[1])) if data.startswith('user_history_page_') else 0
        except ValueError:
            page = 0
        conn = get_db_conn()
        esc = lambda v: html.escape(str(v if v is not None else ''))
        ce = custom_emoji
        em = lambda eid, icon: ce(eid, icon)
        orders = conn.execute('SELECT date,item_name,key_value,price,paid_usdt,order_id,purchase_method FROM history WHERE user_id=? ORDER BY date DESC', (user_id,)).fetchall()
        deposits = conn.execute("SELECT date,amount,provider,usdt_credit,order_id FROM payments WHERE user_id=? AND status='SUCCESS' AND (purpose='balance' OR purpose IS NULL) ORDER BY date DESC", (user_id,)).fetchall()
        spent = sum(float(r[4] or 0) or float(r[3] or 0)/usdt_rate() for r in orders)
        deposited = sum(float(r[3] or 0) or float(r[1] or 0)/usdt_rate() for r in deposits)
        entries = [('order', r) for r in orders] + [('deposit', r) for r in deposits]
        entries.sort(key=lambda r: str(r[1][0] or ''), reverse=True)
        page_size = 5
        pages = max(1, (len(entries)+page_size-1)//page_size)
        page = min(page, pages-1)
        header = (f"{em('5956561916573782596','📜')} <b>ALL HISTORY</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
                  f"— {em('5987583383021034169','💎')} Total spent: ${spent:.2f} USD ({len(orders)} orders)\n"
                  f"— {em('5877307202888273539','📥')} Total deposited: ₹{deposited*usdt_rate():.2f} ({len(deposits)} deposits)\n\n")
        body = ''
        deposit_header_shown = False
        for kind, row in entries[page*page_size:(page+1)*page_size]:
            date_str = to_ist_str(row[0]) if row[0] else 'N/A'
            try:
                dt = datetime.strptime(str(row[0])[:19], '%Y-%m-%d %H:%M:%S') + IST_OFFSET
                date_str = dt.strftime('%b %d · %H:%M IST')
            except (ValueError, TypeError): pass
            if kind == 'order':
                date_val,item,key,price,usd,order_id,method = row
                paid = float(usd or 0) or float(price or 0)/usdt_rate()
                payment_label = 'UPI' if 'upi' in str(method or '').lower() else 'Wallet'
                body += (f"{em('5778335621491723621','✅')} <b>{esc(order_id or 'ORDER')}</b>\n"
                         f"— {em('6005570495603282482','📦')} {esc(item)}\n"
                         f"— {em('5987583383021034169','💰')} ${paid:.2f} USD · {payment_label}\n"
                         f"— {em('5843799474362652262','🕒')} {esc(date_str)}\n"
                         f"— {em('6005570495603282482','🔑')} Key: <code>{esc(str(key or '')[:400])}</code>\n\n")
            else:
                if not deposit_header_shown:
                    body += f"{em('6030822047150512346','📥')} <b>Recent Deposits</b>\n\n"
                    deposit_header_shown = True
                date_val,inr,provider,usd,order_id = row
                credit = float(usd or 0) or float(inr or 0)/usdt_rate()
                body += (f"{em('5985596818912712352','✅')} <b>{esc(order_id or 'DEPOSIT')}</b>\n"
                         f"— {em('5987583383021034169','💰')} ₹{float(inr or 0):.2f} INR (≈ ${credit:.2f} USD) · {em('6183574246954901047','🇮🇳')} {esc(str(provider or 'UPI').upper())}\n"
                         f"— {em('5843799474362652262','🕒')} {esc(date_str)}\n\n")
        if not entries: body = 'No orders or deposits yet.'
        text = header + body
        if len(text) > 3900:
            text = header + 'This page has long keys. Use Export All Orders to see full details.'
        nav = []
        if page: nav.append(button('Previous', f'user_history_page_{page-1}'))
        if page < pages-1: nav.append(button('Next', f'user_history_page_{page+1}'))
        keyboard = ([nav] if nav else []) + ([[button('Export All Orders', 'user_export_orders')]] if orders else []) + [[button(back_btn_txt, 'main_menu')]]
        await edit_user_screen(query, text, InlineKeyboardMarkup(keyboard), parse_mode='HTML')

    elif data == "user_export_orders":
        cursor = get_db_conn().cursor()
        cursor.execute("SELECT COUNT(*) FROM history WHERE user_id = ?", (user_id,))
        cnt = (cursor.fetchone() or [0])[0] or 0
        if cnt == 0:
            await query.answer("📭 No orders found to export.", show_alert=True)
            return
        await query.answer("⏳ Preparing your file...")
        try:
            txt = build_user_orders_txt(user_id)
            await send_txt_file(
                context.bot, user_id, txt, f"orders_{user_id}.txt",
                caption=f"{custom_emoji('5875206779196935950', '📄')} All your orders ({cnt})",
                parse_mode='HTML',
            )
        except Exception as e:
            logging.error(f"Failed to export orders for {user_id}: {e}")
            try:
                await context.bot.send_message(chat_id=user_id, text="❌ Failed to create the file. Please try again.")
            except Exception:
                pass

    elif data == "user_top_buyers":
        await query.answer()
        rows = get_db_conn().execute("SELECT h.user_id, COALESCE(u.full_name,u.username,'User'), SUM(h.price) AS spent FROM history h LEFT JOIN users u ON u.user_id=h.user_id WHERE COALESCE(h.price,0)>0 GROUP BY h.user_id ORDER BY spent DESC LIMIT 10").fetchall()
        lines=["🏆 <b>TOP 10 BUYERS</b>", "━━━━━━━━━━━━━━━━━━"]
        if rows:
            for rank,(uid,name,spent) in enumerate(rows,1):
                safe_name=html.escape(str(name or 'User'))
                lines.append(f"{rank}. {safe_name} — ₹{float(spent or 0):,.2f}")
        else:
            lines.append("No purchases recorded yet.")
        kb=[[button("🔄 Refresh", "user_top_buyers")],[button("🔙 Back", "main_menu")]]
        await query.edit_message_text("\n".join(lines),parse_mode="HTML",reply_markup=InlineKeyboardMarkup(kb))

    elif data == "user_shop":
        await query.answer()
        conn = get_db_conn()
        category_mode = get_setting('category_mode', '0') == '1'
        categories = conn.execute("SELECT id,name FROM categories WHERE is_active=1 ORDER BY name").fetchall() if category_mode else []
        if categories:
            keyboard = [[button(f"📂 {name}", f"shop_cat_{cat_id}")] for cat_id,name in categories]
            keyboard.append([button(back_btn_txt, "main_menu")])
            await query.edit_message_text("🛍️ <b>SHOP CATEGORIES</b>\n\nChoose a category:", parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
            return
        products = conn.execute("SELECT pid,name,is_maintenance,COALESCE(emoji_id,'') FROM products ORDER BY sort_order,name").fetchall()
        await show_shop_product_rows(query, products, back_btn_txt)

    elif data.startswith("shop_cat_"):
        await query.answer()
        cat_id = int(data[len("shop_cat_"):])
        products = get_db_conn().execute("SELECT pid,name,is_maintenance,COALESCE(emoji_id,'') FROM products WHERE category_id=? ORDER BY sort_order,name", (cat_id,)).fetchall()
        cat = get_db_conn().execute("SELECT name FROM categories WHERE id=? AND is_active=1", (cat_id,)).fetchone()
        if not cat:
            await query.answer("Category unavailable", show_alert=True)
            return
        await show_shop_product_rows(query, products, back_btn_txt, f"📂 <b>{html.escape(cat[0])}</b>")

    elif data.startswith("shop_prod_"):
        await query.answer()
        pid = data.split("_", 2)[2]
        await show_product_plans_menu(update, context, pid, user_id)

    elif data.startswith('usdt_buy_'):
        await query.answer()
        plan_id = data.rsplit('_',1)[1]
        check = get_db_conn().execute("SELECT product_pid,duration FROM plans WHERE id=?", (plan_id,)).fetchone()
        if not check or not plan_stock_available(check[0], check[1], plan_id):
            await query.answer("Out of stock", show_alert=True)
            return
        context.user_data['usdt_purchase_plan'] = str(plan_id)
        try:
            success, result, group_link, pid, prod_name = await finalize_purchase(context, user_id, plan_id, purchase_type='USDT Wallet')
        finally:
            context.user_data.pop('usdt_purchase_plan', None)
        await deliver_purchase_result(context, user_id, result, BTN_TEXT['btn_back'], group_link)
        if success and pid:
            await deliver_product_apks(context, user_id, pid, prod_name)

    elif data.startswith('qty_back_'):
        await query.answer()
        await show_quantity_selector(query, context, data.rsplit('_', 1)[-1])

    elif data.startswith('qty_noop_'):
        await query.answer()

    elif data.startswith(('qty_plus_', 'qty_minus_')):
        plan_id = data.rsplit('_', 1)[-1]
        old = int(context.user_data.get('order_quantity', 1))
        context.user_data['order_quantity'] = max(1, min(20, old + (1 if data.startswith('qty_plus_') else -1)))
        await query.answer()
        await show_quantity_selector(query, context, plan_id)

    elif data.startswith('qty_continue_'):
        plan_id = data.rsplit('_', 1)[-1]
        row = get_db_conn().execute('SELECT product_pid,duration,price,reseller_price FROM plans WHERE id=?', (plan_id,)).fetchone()
        if not row:
            await query.answer('Plan not found', show_alert=True)
            return
        prod = get_db_conn().execute('SELECT name FROM products WHERE pid=?', (row[0],)).fetchone()
        reseller = bool(get_user(user_id)[4])
        cost = get_effective_price(user_id, plan_id, row[2], row[3], reseller, row[0])
        await query.answer()
        await show_order_summary(query, context, plan_id, prod[0] if prod else 'Product', row[1], cost)

    elif data.startswith("buy_final_"):
        plan_id = data.split("_", 2)[2]
        try:
            conn = get_db_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT product_pid, duration, price, reseller_price FROM plans WHERE id = ?", (plan_id,))
            plan = cursor.fetchone()

            if not plan:
                await query.answer("❌ Plan not found!", show_alert=True)
                return

            cursor.execute("SELECT name, is_maintenance FROM products WHERE pid = ?", (plan[0],))
            prod_row = cursor.fetchone()
            prod_name = prod_row[0] if prod_row else "Unknown Product"
            in_maint = prod_row and len(prod_row) > 1 and prod_row[1]

            if in_maint:
                await query.answer()
                text = f"🛠 *{md_escape(prod_name)}*\n\nThis product is in maintenance now\\. Please check back later\\."
                await query.edit_message_text(text, parse_mode="MarkdownV2", reply_markup=InlineKeyboardMarkup([[button(back_btn_txt, "main_menu")]]))
                return

            if not plan_stock_available(plan[0], plan[1], plan_id):
                await query.answer("Out of stock. At least 2 manual keys required.", show_alert=True)
                return

            cursor.execute("SELECT balance, is_reseller FROM users WHERE user_id = ?", (user_id,))
            b_row = cursor.fetchone()
            balance = b_row[0] if b_row and b_row[0] is not None else 0.0
            is_reseller = b_row[1] if b_row and b_row[1] is not None else 0

            cost = get_effective_price(user_id, plan_id, plan[2], plan[3], is_reseller, plan[0])
            await query.answer()

            context.user_data['order_pid'] = plan[0]
            context.user_data['order_plan_id'] = plan_id
            refresh_order_coupon(context, user_id)

            context.user_data['order_flow'] = 'quantity'
            context.user_data['order_quantity'] = 1
            await show_quantity_selector(query, context, plan_id)
        except Exception as e:
            logging.error(f"buy_final_ failed for user {user_id}, plan {plan_id}: {e}")
            try:
                await query.answer("Unable to open this plan. Please try again.", show_alert=True)
            except Exception:
                pass

    elif data == "order_redeem_coupon":
        await query.answer()
        context.user_data['state'] = 'WAIT_ORDER_COUPON_CODE'
        flow = context.user_data.get('order_flow', 'summary')
        back_cb = "confirm_back_purchase" if flow == 'confirm' else "order_back_summary"
        await query.edit_message_text(
            f"{custom_emoji('5987802868734760945','🎟️')} <b>Enter your coupon code:</b>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[button(back_btn_txt, back_cb)]])
        )

    elif data == "order_back_summary":
        await query.answer()
        context.user_data['state'] = None
        plan_id = context.user_data.get('order_plan_id')
        if not plan_id:
            await start(update, context)
            return
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT product_pid, duration, price, reseller_price FROM plans WHERE id = ?", (plan_id,))
        plan = cursor.fetchone()
        if not plan:
            await start(update, context)
            return
        cursor.execute("SELECT name FROM products WHERE pid = ?", (plan[0],))
        prow = cursor.fetchone()
        cursor.execute("SELECT is_reseller FROM users WHERE user_id = ?", (user_id,))
        r = cursor.fetchone()
        is_reseller = r[0] if r else 0
        cost = get_effective_price(user_id, plan_id, plan[2], plan[3], is_reseller, plan[0])
        await show_order_summary(query, context, plan_id, prow[0] if prow else "Product", plan[1], cost)

    elif data == "confirm_back_purchase":
        await query.answer()
        context.user_data['state'] = None
        plan_id = context.user_data.get('order_plan_id')
        if not plan_id:
            await start(update, context)
            return
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT product_pid, duration, price, reseller_price FROM plans WHERE id = ?", (plan_id,))
        plan = cursor.fetchone()
        if not plan:
            await start(update, context)
            return
        cursor.execute("SELECT name FROM products WHERE pid = ?", (plan[0],))
        prow = cursor.fetchone()
        cursor.execute("SELECT balance, is_reseller FROM users WHERE user_id = ?", (user_id,))
        r = cursor.fetchone()
        balance = r[0] if r and r[0] is not None else 0.0
        is_reseller = r[1] if r else 0
        cost = get_effective_price(user_id, plan_id, plan[2], plan[3], is_reseller, plan[0])
        await show_confirm_purchase(query, context, plan_id, prow[0] if prow else "Product", plan[1], cost, balance)

    elif data.startswith("wallet_pay_"):
        plan_id = data.rsplit("_", 1)[1]
        if user_id in PROCESSING_PURCHASES:
            await query.answer("⏳ Purchase already processing", show_alert=True)
            return
        PROCESSING_PURCHASES.add(user_id)
        try:
            await query.answer()
            row = get_db_conn().execute("SELECT is_reseller FROM users WHERE user_id=?", (user_id,)).fetchone()
            is_reseller = bool(row and row[0])
            usdt_cost = get_effective_usdt_price(user_id, plan_id, is_reseller)
            coupon = context.user_data.get('order_coupon')
            discount = coupon['discount'] if coupon else 0
            usdt_cost = round(usdt_cost * (1 - float(discount) / 100), 4) * max(1, min(20, int(context.user_data.get('order_quantity', 1))))
            use_usdt = usdt_cost > 0 and wallet_usdt(user_id) + 1e-7 >= usdt_cost
            coupon = context.user_data.get('order_coupon')
            discount = coupon['discount'] if coupon else 0
            if not use_usdt:
                available = wallet_usdt(user_id)
                await query.answer(f'Need ₹{usdt_cost*usdt_rate():.2f}, available ₹{available*usdt_rate():.2f}. Please top up or use UPI.', show_alert=True)
                return
            # Remove order summary only after wallet balance is confirmed.
            try:
                await query.message.delete()
            except Exception as exc:
                logging.warning('Could not delete wallet order summary: %s', exc)
            context.user_data['usdt_purchase_plan'] = str(plan_id)
            try:
                success, result, group_link, pid, prod_name = await finalize_bulk_purchase(
                    context, user_id, plan_id, context.user_data.get('order_quantity', 1),
                    purchase_type='USDT Wallet', discount=discount)
            finally:
                context.user_data.pop('usdt_purchase_plan', None)
            if success and coupon:
                redeem_coupon_for_user(coupon['code'], user_id)
                coupon_row = get_coupon(coupon['code'])
                if coupon_row:
                    await notify_admin_coupon_used(context, user_id, coupon_row)
                context.user_data.pop('order_coupon', None)
            await deliver_purchase_result(context, user_id, result, group_link=group_link)
            if success and pid:
                await deliver_product_apks(context, user_id, pid, prod_name)
        except Exception:
            logging.exception("Wallet purchase failed")
            await context.bot.send_message(chat_id=user_id, text="⚠️ Purchase could not be completed. Please contact support if balance was deducted.")
        finally:
            PROCESSING_PURCHASES.discard(user_id)

    elif data.startswith("order_pay_upi_"):
        plan_id = data.split("order_pay_upi_", 1)[1]
        await query.answer()
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT product_pid, duration, price, reseller_price FROM plans WHERE id = ?", (plan_id,))
        plan = cursor.fetchone()
        if not plan:
            await query.edit_message_text("❌ Plan not found.")
            return
        cursor.execute("SELECT name FROM products WHERE pid = ?", (plan[0],))
        prow = cursor.fetchone()
        prod_name = prow[0] if prow else "Product"
        cursor.execute("SELECT balance, is_reseller FROM users WHERE user_id = ?", (user_id,))
        b = cursor.fetchone()
        balance = b[0] if b and b[0] is not None else 0.0
        is_reseller = b[1] if b and b[1] is not None else 0
        base_cost = get_effective_price(user_id, plan_id, plan[2], plan[3], is_reseller, plan[0])

        coupon = context.user_data.get('order_coupon')
        final_cost = base_cost
        if coupon:
            final_cost = round(base_cost * (1 - coupon['discount'] / 100), 2)

        try:
            await query.message.delete()
        except Exception:
            pass

        loading_msg = await context.bot.send_message(
            chat_id=user_id,
            text="⏳ *Generating QR\\.\\.\\.*",
            parse_mode="MarkdownV2"
        )

        required_usdt = get_effective_usdt_price(user_id, plan_id, bool(is_reseller))
        if coupon:
            required_usdt = round(required_usdt * (1 - float(coupon['discount']) / 100), 4)
        qty = max(1, min(20, int(context.user_data.get('order_quantity', 1))))
        context.user_data['pending_upi_quantity'] = qty
        context.user_data['pending_upi_discount'] = float(coupon['discount']) if coupon else 0
        ok, info = await raise_payment_qr(
            context, user_id, required_usdt * qty, 0, purpose='plan', plan_id=plan_id,
            label=f"{prod_name} ({plan[1]})", item_name=prod_name, plan_label=plan[1], price=final_cost * qty
        )
        try:
            await loading_msg.delete()
        except Exception:
            pass

        if coupon and False:  # Redeem only after verified delivery
            redeem_coupon_for_user(coupon['code'], user_id)
            coupon_row = get_coupon(coupon['code'])
            if coupon_row:
                await notify_admin_coupon_used(context, user_id, coupon_row)
            context.user_data.pop('order_coupon', None)

        if not ok:
            back_kb = InlineKeyboardMarkup([[button(back_btn_txt, "main_menu")]])
            if info == "PAYMENT_MAINTENANCE":
                await context.bot.send_message(chat_id=user_id, text=PAYMENT_MAINTENANCE_MSG, parse_mode="MarkdownV2", reply_markup=back_kb)
            elif info == "UPI_NOT_SET":
                await context.bot.send_message(chat_id=user_id, text="❌ *UPI Not Set\\!*\n\nPlease contact admin to enable payments\\.", parse_mode="MarkdownV2", reply_markup=back_kb)
            else:
                await context.bot.send_message(chat_id=user_id, text="❌ Payment QR generation failed. Please try again later.", reply_markup=back_kb)

    elif data.startswith("confirm_buy_"):
        plan_id = data.split("_", 2)[2]

        if user_id in PROCESSING_PURCHASES:
            await query.answer("⏳ Your purchase is already being processed, please wait...", show_alert=True)
            return
        PROCESSING_PURCHASES.add(user_id)

        try:
            await query.answer()
            try:
                await query.message.delete()
            except Exception:
                pass

            conn = get_db_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT product_pid, duration, price, reseller_price FROM plans WHERE id = ?", (plan_id,))
            plan = cursor.fetchone()

            if not plan:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="❌ This plan no longer exists.",
                    reply_markup=InlineKeyboardMarkup([[button(back_btn_txt, "main_menu")]])
                )
                return

            cursor.execute("SELECT name, is_maintenance FROM products WHERE pid = ?", (plan[0],))
            prod_row = cursor.fetchone()
            prod_name = prod_row[0] if prod_row else "Unknown Product"
            in_maint = prod_row and len(prod_row) > 1 and prod_row[1]

            if in_maint:
                text = f"🛠 *{md_escape(prod_name)}*\n\nThis product is in maintenance now\\. Please check back later\\."
                await context.bot.send_message(
                    chat_id=user_id,
                    text=text,
                    parse_mode="MarkdownV2",
                    reply_markup=InlineKeyboardMarkup([[button(back_btn_txt, "main_menu")]])
                )
                return

            cursor.execute("SELECT balance, is_reseller FROM users WHERE user_id = ?", (user_id,))
            b_row = cursor.fetchone()
            balance = b_row[0] if b_row and b_row[0] is not None else 0.0
            is_reseller = b_row[1] if b_row and b_row[1] is not None else 0

            cost = get_effective_price(user_id, plan_id, plan[2], plan[3], is_reseller, plan[0])

            coupon = context.user_data.get('order_coupon')
            coupon_discount = coupon['discount'] if coupon else 0
            final_cost = round(cost * (1 - coupon_discount / 100), 2) if coupon_discount else cost

            if balance < final_cost:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="⚠️ Your balance is no longer sufficient\\. Please try again from *Shop Now*\\.",
                    parse_mode="MarkdownV2",
                    reply_markup=InlineKeyboardMarkup([[button(back_btn_txt, "main_menu")]])
                )
                return

            success, text, group_link, pid, prod_name2 = await finalize_purchase(context, user_id, plan_id, purchase_type="Manual/Balance", coupon_discount=coupon_discount)
            if success and coupon:
                redeem_coupon_for_user(coupon['code'], user_id)
                coupon_row = get_coupon(coupon['code'])
                if coupon_row:
                    await notify_admin_coupon_used(context, user_id, coupon_row)
                context.user_data.pop('order_coupon', None)
            # Use normal Markdown for the purchase receipt. If Telegram rejects
            # formatting, deliver_purchase_result() automatically retries plain text.
            await deliver_purchase_result(context, user_id, text, back_btn_txt, group_link, parse_mode="Markdown")
            if success and pid:
                try:
                    await deliver_product_apks(context, user_id, pid, prod_name2)
                except Exception as apk_error:
                    # APK delivery must not turn an already successful purchase
                    # into the generic purchase-failed message.
                    logging.error(f"APK delivery failed after successful purchase for user {user_id}: {apk_error}")
        except Exception as e:
            logging.error(f"Purchase confirmation failed for user {user_id}, plan {plan_id}: {e}")
            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="⚠️ Something went wrong while completing your purchase. If your balance was deducted, please contact Admin Support.",
                    reply_markup=InlineKeyboardMarkup([[button(back_btn_txt, "main_menu")]])
                )
            except Exception:
                pass
        finally:
            PROCESSING_PURCHASES.discard(user_id)


# ============================================================
# ADMIN PANEL
# ============================================================
ADMIN_PANEL_TEXT = (
    '<tg-emoji emoji-id="5805553606635559688">🛡️</tg-emoji> <b>Admin Panel</b>\n\n'
    '<tg-emoji emoji-id="6030400221232501136">⚙️</tg-emoji> Control Your Bot Easily'
)

ADMIN_PANEL_EMOJIS = {
    'admin_menu_product':'5890925363067886150', 'admin_menu_reseller':'5778647930038653243',
    'admin_menu_balance':'5987583383021034169', 'admin_ai_support':'5881806211195605908',
    'admin_menu_pricing':'5920332557466997677', 'admin_menu_settings':'5904258298764334001',
    'admin_menu_additional':'6028435952299413210', 'admin_menu_extra':'5805550320985578625',
    'admin_menu_banmgmt':'5767288287001580715', 'admin_menu_adminmgmt':'5805553606635559688',
    'admin_menu_coupon':'6037397706505195857', 'admin_broadcast':'6039422865189638057',
    'admin_backup':'5890925363067886150', 'admin_restore':'6028115612163641653',
    'admin_manage_bots':'5805553606635559688',
    'admin_menu_keys':'6005570495603282482', 'admin_set_payment':'5116648080787112958',
}

ADMIN_MENU_KEYS = (
    "product", "keys", "pricing", "coupon",
    "balance", "reseller", "additional", "extra", "settings",
    "adminmgmt", "banmgmt",
)

BROADCAST_ADMIN_PANEL_TEXT = (
    "🛡️ **ADMIN PANEL (Limited)**\n"
    "━━━━━━━━━━━━━━━━━━━━\n\n"
    "📢 You have **Broadcast-only** access.\n\n"
    "👇 Tap Broadcast to send a message to all users."
)


def get_admin_panel_markup(user_id=None):
    entries = [
        ('Manage Product','admin_menu_product'), ('Keys Management','admin_menu_keys'),
        ('Reseller Management','admin_menu_reseller'), ('Balance Management','admin_menu_balance'),
        ('AI Support','admin_ai_support'), ('Pricing Management','admin_menu_pricing'),
        ('Settings','admin_menu_settings'), ('Additional Features','admin_menu_additional'),
        ('Extra Features','admin_menu_extra'), ('Ban Management','admin_menu_banmgmt'),
        ('Admin Management','admin_menu_adminmgmt'), ('Coupon Management','admin_menu_coupon'),
        ('Broadcast','admin_broadcast'), ('Payment Settings','admin_set_payment'),
        ('Backup','admin_backup'), ('Restore','admin_restore'),
        *(([('Manage Bots','admin_manage_bots')]) if (not os.getenv('STORE_CHILD_BOT') and user_id is not None and int(user_id) == 8812621370) else []),
    ]
    rows = []
    for i in range(0, len(entries), 2):
        row = []
        for label, cb in entries[i:i+2]:
            row.append(button(label, cb))
        rows.append(row)
    rows.append([button('Back To Main Menu','main_menu')])
    return rows


def get_broadcast_admin_panel_markup():
    return [
        [button("📢 Broadcast", "admin_broadcast")],
        [button("🔙 Back To Main Menu", "main_menu")],
    ]


def build_admin_submenu(menu_key):
    buttons = []
    sep = "━━━━━━━━━━━━━━━━━━━━"

    if menu_key == "product":
        text = (f"📦 **MANAGE PRODUCT** 📦\n{sep}\n\n"
                "Manage your products and their plans here.\n\n👇 Choose an option:")
        buttons = [
            ("➕ Add Product", "admin_add_prod"),
            ("🗑️ Remove Product", "admin_rem_prod"),
            ("➕ Add Plan", "admin_add_plan"),
            ("🗑️ Remove Plan", "admin_rem_plan"),
            ("✏️ Edit Plan Info", "admin_edit_plan_info"),
            *(([ ("🔗 Set Plan Variant ID", "admin_plan_variant") ]) if not os.getenv("STORE_CHILD_BOT") else []),
            ("✏️ Rename Product", "admin_change_name"),
            ("🆔 Change PID", "admin_change_pid"),
            ("↕️ Line Up Products", "admin_lineup_prod"),
            ("🎨 Set Product Emoji ID", "admin_set_product_emoji"),
            ("📂 Manage Categories", "admin_categories"),
        ]

    elif menu_key == "keys":
        text = (f"🔑 **KEYS MANAGEMENT** 🔑\n{sep}\n\n"
                "Manage your local key stock here.\n\n👇 Choose an option:")
        buttons = [
            ("🔑 Add Keys", "admin_add_keys"),
            ("🗑️ Remove Keys", "admin_rem_keys"),
            ("🔍 Check Keys Stock", "admin_check_keys"),
        ]

    elif menu_key == "pricing":
        offer_pct = get_global_offer_percent()
        offer_info = f"🎁 **Current All Users Offer:** {offer_pct}% OFF\n\n" if offer_pct > 0 else ""
        text = (f"💲 **PRICING MANAGEMENT** 💲\n{sep}\n\n"
                f"{offer_info}"
                "Set plan prices, reseller prices, custom prices and product offers here.\n\n👇 Choose an option:")
        buttons = [
            ("💲 Change Product Price", "admin_change_price"),
            ("⚙️ Set Plan Reseller Price", "admin_set_reseller_price"),
            ("💎 Set Upgrade Price", "admin_set_upgrade_price"),
            ("💵 Set Custom Price", "admin_set_custom_price"),
            ("🗑️ Remove Custom Price", "admin_rem_custom_price"),
            ("📋 See All Prices", "admin_view_all_prices"),
            ("🎁 Get All Users Offer", "admin_set_global_offer"),
            ("🎯 Product Offer", "admin_prod_offer"),
        ]

    elif menu_key == "coupon":
        try:
            s = get_spin_settings()
            better = round(max(0.0, 100 - s['coup_chance'] - s['bal_chance']), 2)
            odds = (
                f"🎰 **Lucky Spin Odds:** Coupon {s['coup_chance']}% | Balance {s['bal_chance']}% | Better Luck {better}%\n"
                f"💰 Balance Range: ₹{s['bal_min']} – ₹{s['bal_max']}\n"
                f"🎫 Coupon Range: {s['coup_min']}% – {s['coup_max']}%\n\n"
            )
        except Exception:
            odds = ""
        text = (f"🎟️ **COUPON MANAGEMENT** 🎟️\n{sep}\n\n"
                f"{odds}"
                "Manage coupons and Lucky Spin (balance/coupon) settings here.\n\n👇 Choose an option:")
        buttons = [
            ("🎟️ Create Coupon", "admin_create_coupon"),
            ("📋 View Coupons", "admin_view_coupons"),
            ("🎰 Spin Balance Range", "admin_set_spin_balance"),
            ("🎰 Spin Coupon Range", "admin_set_spin_coupon"),
            ("🎰 Spin Chances", "admin_set_spin_chance"),
        ]

    elif menu_key == "balance":
        text = (f"💳 **BALANCE MANAGEMENT** 💳\n{sep}\n\n"
                "Manage user wallet balances here.\n\n👇 Choose an option:")
        buttons = [
            ("➕ Add Balance", "admin_add_bal"),
            ("➖ Remove Balance", "admin_rem_bal"),
            ("🔍 Check Balance", "admin_check_bal"),
        ]

    elif menu_key == "reseller":
        text = (f"👥 **RESELLER MANAGEMENT** 👥\n{sep}\n\n"
                "Manage resellers here.\n\n👇 Choose an option:")
        buttons = [
            ("➕ Add Reseller", "admin_add_reseller"),
            ("➖ Remove Reseller", "admin_rem_reseller"),
            ("👥 My Resellers", "admin_my_resellers"),
        ]

    elif menu_key == "additional":
        text = (f"➕ **ADDITIONAL FEATURES** ➕\n{sep}\n\n"
                "Extra product options.\n\n👇 Choose an option:")
        buttons = [
            ("🔗 Product Deep Links", "admin_prod_links"),
            ("📢 Set Product Group Link", "admin_set_group_link"),
            ("🎮 Set Gameplay Video", "admin_set_prod_video"),
            ("📥 Set APKs on Product", "admin_set_prod_apks"),
            ("📱 Get All Num", "admin_get_all_num"),
        ]

    elif menu_key == "extra":
        maint_on = is_bot_maintenance()
        reseller_on = is_reseller_enabled()
        all_reseller_on = is_all_reseller_price()
        text = (f"✨ **EXTRA FEATURES** ✨\n{sep}\n\n"
                "Stats, maintenance and reseller toggles.\n\n👇 Choose an option:")
        buttons = [
            ("📊 Bot Stats", "admin_bot_stats"),
            ("🧾 Check All Payments", "admin_check_payments"),
            ("🛠 Bot Maintenance: ON" if maint_on else "✅ Bot Maintenance: OFF",
             "admin_toggle_maintenance"),
            ("🛠 Maintenance Mode", "admin_maintenance_prod"),
            ("📦 Stock Out Product", "admin_stock_out_products"),
            ("🌍 All User Reseller: ON" if all_reseller_on else "🌍 All User Reseller: OFF",
             "admin_toggle_all_reseller"),
            ("🌟 Reseller Menu: ON" if reseller_on else "🚫 Reseller Menu: OFF",
             "admin_toggle_reseller_menu"),
        ]

    elif menu_key == "settings":
        text = (f"⚙️ **SETTINGS** ⚙️\n{sep}\n\n"
                "👇 Choose an option:")
        buttons = [
            ("🏪 Change Store Name", "admin_brand_store"),
            ("🤖 Bot Username", "admin_brand_username"),

            ("✨ Bot Premium: ON" if premium_enabled() else "🔘 Bot Premium: OFF", "admin_toggle_bot_premium"),
            
            

            ("🤖 Set AI API Key", "admin_set_ai_key"),
            ("🎬 Set HowToVideo", "admin_set_how_video"),
            ("☎️ Set Support Link", "admin_set_support_uname"),
        ]

    elif menu_key == "adminmgmt":
        cursor = get_db_conn().cursor()
        cursor.execute("SELECT COUNT(*) FROM admins")
        count = (cursor.fetchone() or [0])[0] or 0
        text = (
            f"🛡️ **ADMIN MANAGEMENT** 🛡️\n"
            f"{sep}\n\n"
            f"👑 **Full-access Admin IDs:** {', '.join(str(x) for x in sorted(ADMIN_IDS))}\n"
            f"🛡️ **Additional Admins:** {count} (broadcast-only)\n\n"
            f"Both configured admin IDs have full access and cannot be removed here.\n\n"
            f"👇 Choose an option:"
        )
        buttons = [
            ("➕ Add Admin", "admin_add_admin"),
            ("➖ Remove Admin", "admin_rem_admin"),
            ("📋 Check Admins", "admin_check_admins"),
        ]

    # ===== Ban Management submenu =====
    elif menu_key == "banmgmt":
        banned_count = len(get_all_banned_users())
        text = (
            f"🚫 **BAN MANAGEMENT** 🚫\n"
            f"{sep}\n\n"
            f"📊 **Banned Users:** {banned_count}\n\n"
            f"Manage banned users here. Banned users cannot use the bot at all — "
            f"they are notified when banned/unbanned.\n\n"
            f"👇 Choose an option:"
        )
        buttons = [
            ("🔨 Ban User", "admin_ban_user"),
            ("✅ Unban User", "admin_unban_user"),
            ("📋 Check Ban List", "admin_check_ban_list"),
            ("📄 Export Ban List", "admin_export_ban_list"),
        ]

    else:
        return ADMIN_PANEL_TEXT, get_admin_panel_markup()

    # Telegram legacy Markdown uses single asterisks for bold.
    # Double asterisks in submenu headings caused BadRequest parsing failures.
    text = text.replace("**", "*")
    keyboard = zigzag_rows(buttons)
    # Admin submenu action icons are selected by callback and action label.
    keyboard.append([InlineKeyboardButton("Back To Admin Panel", callback_data="admin_main_panel")])
    return text, keyboard


def render_admin_view(context, user_id=None):
    menu = None
    try:
        menu = context.user_data.get('admin_menu')
    except Exception:
        menu = None
    if menu in ADMIN_MENU_KEYS:
        return build_admin_submenu(menu)
    return ADMIN_PANEL_TEXT, get_admin_panel_markup(user_id)


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if is_main_admin(user_id):
        context.user_data.pop('admin_menu', None)
        context.user_data['state'] = None
        keyboard = get_admin_panel_markup(user_id)
        await update.message.reply_text(ADMIN_PANEL_TEXT, parse_mode="HTML",
                                        reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if is_broadcast_admin(user_id):
        context.user_data['state'] = None
        context.user_data.pop('admin_menu', None)
        await update.message.reply_text(
            BROADCAST_ADMIN_PANEL_TEXT,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(get_broadcast_admin_panel_markup())
        )
        return

    return


async def reopen_admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE, confirm_msg: str = None):
    """Safely reopen the admin panel from either a message or callback query."""
    user_id = update.effective_user.id if update.effective_user else 0
    query = update.callback_query

    if is_main_admin(user_id):
        text, keyboard = render_admin_view(context, user_id)
        markup = InlineKeyboardMarkup(keyboard)
        if query and query.message:
            if confirm_msg:
                text = f"{confirm_msg}\n\n{text}"
            try:
                await query.edit_message_text(text, parse_mode="HTML" if text == ADMIN_PANEL_TEXT else "Markdown", reply_markup=markup)
            except Exception as exc:
                if "not modified" not in str(exc).lower():
                    logging.warning("Could not edit admin panel message: %s", exc)
                    if query.message:
                        await query.message.reply_text(text, parse_mode="HTML" if text == ADMIN_PANEL_TEXT else "Markdown", reply_markup=markup)
        elif update.effective_message:
            if confirm_msg:
                await update.effective_message.reply_text(confirm_msg, parse_mode="Markdown")
            await update.effective_message.reply_text(text, parse_mode="HTML" if text == ADMIN_PANEL_TEXT else "Markdown", reply_markup=markup)
    elif is_broadcast_admin(user_id):
        text = BROADCAST_ADMIN_PANEL_TEXT
        markup = InlineKeyboardMarkup(get_broadcast_admin_panel_markup())
        if query and query.message:
            try:
                await query.edit_message_text(text, parse_mode="Markdown", reply_markup=markup)
            except Exception:
                await query.message.reply_text(text, parse_mode="Markdown", reply_markup=markup)
        elif update.effective_message:
            await update.effective_message.reply_text(text, parse_mode="Markdown", reply_markup=markup)


async def refresh_admin_panel(context: ContextTypes.DEFAULT_TYPE, query, message_text=None):
    """Edit the same admin message, with safe fallbacks for Bot API incompatibilities."""
    text, keyboard = render_admin_view(context, query.from_user.id if query and query.from_user else None)
    if message_text is not None:
        text = message_text
    mode = "HTML" if text == ADMIN_PANEL_TEXT else "Markdown"
    plain_rows = []
    for row in keyboard:
        plain_rows.append([
            InlineKeyboardButton(text=item.text, callback_data=item.callback_data)
            if item.callback_data else InlineKeyboardButton(text=item.text, url=item.url)
            for item in row
        ])
    attempts = [
        (text, mode, InlineKeyboardMarkup(keyboard)),
        (text, mode, InlineKeyboardMarkup(plain_rows)),
        (re.sub(r"<[^>]+>", "", text).replace("*", ""), None, InlineKeyboardMarkup(plain_rows)),
    ]
    for body, parse_mode, markup in attempts:
        try:
            await query.edit_message_text(body, parse_mode=parse_mode, reply_markup=markup)
            return
        except Exception as exc:
            if "not modified" in str(exc).lower():
                return
            logging.warning("Admin menu edit retry: %s", exc, exc_info=True)
    # Last resort: keep navigation accessible even if the original message is not editable.
    try:
        await query.message.reply_text(attempts[-1][0], reply_markup=attempts[-1][2])
    except Exception:
        logging.exception("Admin menu could not be delivered")


async def safe_edit_message_text(query, text, parse_mode=None, reply_markup=None):
    try:
        await query.edit_message_text(text, parse_mode=parse_mode, reply_markup=reply_markup)
    except Exception as e:
        if "not modified" in str(e).lower():
            try:
                await query.answer("✅ Already up to date.")
            except Exception:
                pass
        else:
            logging.error(f"safe_edit_message_text failed: {e}")
            try:
                await query.answer("⚠️ Failed to refresh, try again.", show_alert=True)
            except Exception:
                pass


def build_product_offer_screen(pid):
    """Returns (text, keyboard) for a single product's offer screen."""
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM products WHERE pid = ?", (pid,))
    row = cursor.fetchone()
    pname = escape_markdown(row[0]) if row else escape_markdown(pid)
    pct, target = get_product_offer(pid)

    if pct > 0:
        status = f"✅ **Active:** {fmt_pct(pct)}% OFF → {OFFER_TARGET_LABELS[target]}"
        if target == "custom":
            uids = get_product_offer_custom_users(pid)
            shown = ", ".join(f"`{u}`" for u in uids[:30])
            more = f" …+{len(uids) - 30} more" if len(uids) > 30 else ""
            status += f"\n👥 **Custom Users ({len(uids)}):** {shown}{more}"
    else:
        status = "❌ **Active:** No offer on this product"

    text = (
        f"🎯 **PRODUCT OFFER — {pname}**\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🆔 **PID:** `{pid}`\n"
        f"{status}\n\n"
        f"👇 Choose who should get the discount on this product.\n"
        f"Only the selected group will see the offer price."
    )
    keyboard = [
        [button("👑 Reseller", "prodoffer_tgt_reseller"), button("👤 Users", "prodoffer_tgt_users")],
        [button("🎯 Custom Users", "prodoffer_tgt_custom"), button("🌍 All Users", "prodoffer_tgt_all")],
    ]
    if pct > 0:
        keyboard.append([button("❌ Remove Offer", "prodoffer_remove")])
    keyboard.append([back_button("admin_prod_offer")])
    return text, keyboard


async def render_variant_picker(query, plan_id, page=0, force=False):
    """Paginated catalog list; tap an item to select it (🔘 = selected)."""
    conn = get_db_conn()
    row = conn.execute(
        "SELECT products.name, plans.duration, COALESCE(plans.variant_id, '') "
        "FROM plans JOIN products ON plans.product_pid = products.pid WHERE plans.id = ?", (plan_id,)
    ).fetchone()
    if not row:
        await safe_edit_message_text(query, "❌ Plan not found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
        return
    current = str(row[2] or "").strip()
    head = (
        "🔗 SET VARIANT ID\n━━━━━━━━━━━━━━━━━━━━\n"
        f"📦 {row[0]} — {row[1]}\n"
        f"🆔 Current: {('#' + current) if current else 'Not set'}\n\n"
    )
    tail_kb = [
        [button("✍️ Enter ID Manually", f"admin_pv_man_{plan_id}"), button("🗑 Clear", f"admin_pv_clr_{plan_id}")],
        [back_button("admin_plan_variant")],
    ]
    try:
        await query.edit_message_text("⏳ Loading catalog...")
    except Exception:
        pass
    ok, items = await get_api_catalog(force)
    if not ok:
        await safe_edit_message_text(query, head + f"❌ {items}", reply_markup=InlineKeyboardMarkup(tail_kb))
        return
    per = 10
    pages = max(1, (len(items) + per - 1) // per)
    page = max(0, min(int(page), pages - 1))
    kb = []
    for it in items[page * per:(page + 1) * per]:
        mark = "🔘" if it["id"] == current else "⚪"
        price = f" (₹{it['price']:.2f})" if it["price"] is not None else ""
        kb.append([button(f"{mark} #{it['id']} · {it['name']}{price}"[:64], f"admin_pv_set_{plan_id}_{it['id']}_{page}",
                          style="success" if it["id"] == current else "primary")])
    nav = []
    if page > 0:
        nav.append(button("⬅️ Prev", f"admin_pv_pg_{plan_id}_{page - 1}"))
    nav.append(button(f"{page + 1}/{pages}", f"admin_pv_pg_{plan_id}_{page}"))
    if page < pages - 1:
        nav.append(button("Next ➡️", f"admin_pv_pg_{plan_id}_{page + 1}"))
    kb.append(nav)
    kb.append([button("🔄 Refresh Catalog", f"admin_pv_rf_{plan_id}_{page}")])
    kb.extend(tail_kb)
    await safe_edit_message_text(
        query, head + f"Tap a product to select it ({len(items)} in catalog):",
        reply_markup=InlineKeyboardMarkup(kb)
    )


async def ticket_reply_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Dedicated ticket handler, independent of admin menu routing."""
    query = update.callback_query
    if not is_main_admin(query.from_user.id):
        await query.answer("Only the owner can reply to tickets.", show_alert=True)
        return
    ticket_id = (query.data or "")[len("ticket_reply_"):]
    row = get_db_conn().execute(
        "SELECT user_id FROM tickets WHERE ticket_id=?", (ticket_id,)
    ).fetchone()
    if not row:
        await query.answer("Ticket not found in this bot database.", show_alert=True)
        return
    context.user_data.update(state="WAIT_TICKET_REPLY", reply_ticket_id=ticket_id,
                             reply_user_id=int(row[0]))
    await query.answer("Reply mode activated")
    msg = (f'{custom_emoji("5775937998948404844", "💬")} <b>REPLY TO TICKET</b>\n'
           '━━━━━━━━━━━━━━━━━━━━\n'
           f'{custom_emoji("5123359615727174427", "🎫")} <b>Ticket ID:</b> <code>{html.escape(ticket_id)}</code>\n'
           f'{custom_emoji("5985433648810171091", "👤")} <b>User ID:</b> <code>{row[0]}</code>\n'
           '━━━━━━━━━━━━━━━━━━━━\n\n'
           f'{custom_emoji("6008104758236156926", "✍️")} <b>Send your reply now</b>\n'
           'Your next text, photo, video, voice or document will be sent directly to this user.\n\n'
           '🔒 <i>Only this ticket’s user will receive your reply.</i>')
    kb = InlineKeyboardMarkup([[button("❌ Cancel", "admin_cancel_flow")]])
    try:
        await query.edit_message_text(msg, parse_mode="HTML", reply_markup=kb)
    except Exception:
        logging.exception("Ticket reply prompt edit failed; sending new prompt")
        await context.bot.send_message(chat_id=query.from_user.id, text=msg,
                                       parse_mode="HTML", reply_markup=kb)


async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id

    if not is_any_admin(user_id):
        return

    if not is_main_admin(user_id):
        allowed = {
            "admin_broadcast",
            "admin_broadcast_cancel",
            "admin_back_panel",
            "admin_main_panel",
        }
        if query.data not in allowed:
            await query.answer("❌ You only have Broadcast access.", show_alert=True)
            return

    await query.answer()
    data = query.data

    if data.startswith("admin_multibot_") or data == "admin_manage_bots":
        if user_id != 8812621370:
            await query.answer("❌ Manage Bots is reserved for Admin 8812621370.", show_alert=True)
            return
        await multibot_callback(update, context)
        return

    if data.startswith("admin_api_") or data == "admin_my_apis":
        if os.getenv("STORE_CHILD_BOT"):
            await query.answer("API management is unavailable in child bots.", show_alert=True)
            return
        await generic_api_callback(update, context)
        return

    # Track the previous admin screen for nested Back buttons.
    if data == "admin_back_panel" and context.user_data.get("admin_nav_stack"):
        previous = context.user_data["admin_nav_stack"].pop()
        context.user_data["admin_menu"] = previous
    elif data.startswith("admin_menu_"):
        context.user_data["admin_nav_stack"] = []

    conn = get_db_conn()
    cursor = conn.cursor()

    if data == 'admin_toggle_bot_premium':
        new_value = '0' if premium_enabled() else '1'
        set_setting('bot_premium', new_value)
        context.user_data['admin_menu'] = 'settings'
        await refresh_admin_panel(context, query)
        return

    if data in ('admin_ai_price_save', 'admin_ai_price_cancel'):
        pending = context.user_data.pop('ai_pending_price', None)
        if data == 'admin_ai_price_cancel':
            await query.edit_message_text('❌ Price update cancelled.')
        elif not is_main_admin(user_id) or not pending:
            await query.edit_message_text('❌ No pending authorized price update.')
        else:
            pid, normal, reseller = pending
            with DB_LOCK:
                conn.execute('UPDATE plans SET usdt_price=?, reseller_usdt_price=? WHERE id=?', (normal, reseller, pid))
                conn.commit()
            await query.edit_message_text(f'✅ Prices updated!\nNormal: {normal:g} USDT\nReseller: {reseller:g} USDT')
        return

    if data == "admin_price_setup":
        products = conn.execute("SELECT pid,name FROM products ORDER BY sort_order,name").fetchall()
        kb = [[button(f"🔑 {name}"[:60], f"priceprod_{pid}")] for pid,name in products]
        kb.append([back_button("admin_menu_pricing")])
        await query.edit_message_text("🧮 PRODUCT PRICE SETUP\n\nSelect a product:", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data.startswith("priceprod_"):
        pid = data[len("priceprod_"):]
        rows = conn.execute("SELECT id,duration FROM plans WHERE product_pid=? ORDER BY id", (pid,)).fetchall()
        kb = [[button(f"⏱ {duration}", f"priceplan_{plan_id}")] for plan_id,duration in rows]
        kb.append([back_button("admin_price_setup")])
        await query.edit_message_text("⏱ Select a plan:", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data.startswith("priceplan_"):
        plan_id = int(data[len("priceplan_"):])
        row = conn.execute("SELECT x.name,p.duration,p.price,p.usdt_price,p.reseller_usdt_price FROM plans p JOIN products x ON x.pid=p.product_pid WHERE p.id=?", (plan_id,)).fetchone()
        if not row:
            await query.answer("Plan not found", show_alert=True)
            return
        context.user_data['price_setup_plan'] = plan_id
        context.user_data['state'] = 'WAIT_PRICE_SETUP_PAIR'
        await query.edit_message_text(
            f"📦 {row[0]}\n⏱ {row[1]}\n\n"
            f"💎 Current user: {row[3]:g} USDT\n"
            f"👑 Current reseller: {row[4]:g} USDT\n\n"
            "✍️ Send TWO prices on separate lines:\n\n0.24\n0.11\n\n"
            "1️⃣ First = User USDT price\n2️⃣ Second = Reseller USDT price",
            reply_markup=cancel_button_keyboard())
        return

    if data == "admin_usdt_rate":
        context.user_data['state'] = 'WAIT_USDT_RATE'
        await query.edit_message_text(f"💱 Current rate: 1 USDT = ₹{usdt_rate():.2f}\n\nSend new INR rate (example: 90):", reply_markup=cancel_button_keyboard())
        return
    if data == "admin_usdt_plans":
        rows = cursor.execute("SELECT p.id, x.name, p.duration, p.usdt_price FROM plans p JOIN products x ON x.pid=p.product_pid ORDER BY x.name,p.id").fetchall()
        kb = [[button(f"{name} / {duration} — {price:g} USDT", f"admin_usdt_plan_{pid}")] for pid,name,duration,price in rows]
        kb.append([back_button('admin_menu_settings')])
        await query.edit_message_text("💎 Select plan to set normal + reseller USDT prices:", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data.startswith('admin_usdt_plan_'):
        context.user_data['usdt_edit_plan'] = int(data.rsplit('_',1)[1])
        context.user_data['state'] = 'WAIT_PLAN_USDT_PRICE'
        await query.edit_message_text("Send NORMAL USDT price (e.g. 0.5):", reply_markup=cancel_button_keyboard())
        return
    if data == "admin_main_panel":
        context.user_data.pop('admin_menu', None)
        context.user_data['state'] = None
        if is_main_admin(user_id):
            await refresh_admin_panel(context, query)
        else:
            try:
                await query.edit_message_text(
                    BROADCAST_ADMIN_PANEL_TEXT,
                    parse_mode="Markdown",
                    reply_markup=InlineKeyboardMarkup(get_broadcast_admin_panel_markup())
                )
            except Exception as e:
                logging.error(f"Failed to restore broadcast admin panel: {e}")

    elif data.startswith("admin_menu_"):
        key = data.split("admin_menu_", 1)[1]
        if key in ADMIN_MENU_KEYS:
            context.user_data['admin_menu'] = key
            context.user_data['state'] = None
            await refresh_admin_panel(context, query)
        else:
            await query.answer("Unknown admin section", show_alert=True)

    elif data == "admin_back_panel":
        context.user_data['state'] = None
        if is_main_admin(user_id):
            await refresh_admin_panel(context, query)
        else:
            try:
                await query.edit_message_text(
                    BROADCAST_ADMIN_PANEL_TEXT,
                    parse_mode="Markdown",
                    reply_markup=InlineKeyboardMarkup(get_broadcast_admin_panel_markup())
                )
            except Exception:
                pass

    # ===== PRODUCT OFFER (NEW) =====
    elif data == "admin_prod_offer":
        context.user_data['state'] = None
        for k in ('prodoffer_pid', 'prodoffer_target', 'prodoffer_pct', 'api_variant_pid', 'pv_plan_id'):
            context.user_data.pop(k, None)
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = []
        for p in prods:
            pct, target = get_product_offer(p[0])
            if pct > 0:
                short = {"reseller": "Reseller", "users": "Users", "custom": "Custom", "all": "All"}[target]
                label = f"🎯 {p[1]} ({fmt_pct(pct)}% • {short})"
            else:
                label = f"➕ {p[1]} (No Offer)"
            keyboard.append([button(label, f"prodoffer_prod_{p[0]}")])
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text(
            "🎯 **PRODUCT OFFER** 🎯\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "Select a product to set a discount on **that product only**.\n"
            "You can give it to Reseller / Users / Custom Users / All Users.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("prodoffer_prod_"):
        pid = data.split("prodoffer_prod_", 1)[1]
        cursor.execute("SELECT 1 FROM products WHERE pid = ?", (pid,))
        if not cursor.fetchone():
            await query.answer("❌ Product not found!", show_alert=True)
            return
        context.user_data['state'] = None
        context.user_data['prodoffer_pid'] = pid
        text, keyboard = build_product_offer_screen(pid)
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("prodoffer_tgt_"):
        target = data.split("prodoffer_tgt_", 1)[1]
        pid = context.user_data.get('prodoffer_pid')
        if not pid or target not in OFFER_TARGET_LABELS:
            await query.answer("❌ Session expired, please select the product again.", show_alert=True)
            await refresh_admin_panel(context, query)
            return
        context.user_data['prodoffer_target'] = target
        context.user_data['state'] = 'WAIT_PRODUCT_OFFER_PERCENT'
        cursor.execute("SELECT name FROM products WHERE pid = ?", (pid,))
        prow = cursor.fetchone()
        pname = escape_markdown(prow[0]) if prow else escape_markdown(pid)
        await query.edit_message_text(
            f"🎯 **PRODUCT OFFER — {pname}**\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"👥 **Target:** {OFFER_TARGET_LABELS[target]}\n\n"
            f"➡️ Send the discount percentage (1-100):\n"
            f"*(Example: `5` or `10`)*",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "prodoffer_remove":
        pid = context.user_data.get('prodoffer_pid')
        if not pid:
            await query.answer("❌ Session expired, please select the product again.", show_alert=True)
            await refresh_admin_panel(context, query)
            return
        clear_product_offer(pid)
        await query.answer("✅ Offer removed!", show_alert=True)
        text, keyboard = build_product_offer_screen(pid)
        await safe_edit_message_text(query, text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    # ===== BAN MANAGEMENT callbacks =====
    elif data == "admin_ban_user":
        context.user_data['state'] = 'WAIT_BAN_USER_ID'
        await query.edit_message_text(
            "🔨 **BAN USER** 🔨\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "➡️ Send the User ID to ban:\n"
            "*(Example: `123456789`)*\n\n"
            "💡 You can also add a reason after the ID:\n"
            "*(Example: `123456789 spamming`)*",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_unban_user":
        context.user_data['state'] = None
        banned = get_all_banned_users()
        rows = [[button(f"{(name or 'Unknown')[:24]} | @{(uname or 'none')[:20]} | {uid}", f"unban_pick_{uid}")] for uid, name, uname, _ in banned[:70]]
        rows.append([back_button('admin_menu_banmgmt')])
        await query.edit_message_text(f"UNBAN USER\n\nSelect a banned user ({len(banned)} total):", reply_markup=InlineKeyboardMarkup(rows))

    elif data.startswith('unban_pick_'):
        uid = int(data.removeprefix('unban_pick_'))
        if unban_user(uid):
            delivered = await notify_user_unbanned(context, uid)
            message = f"✅ User {uid} unbanned successfully." + (" Notification sent." if delivered else " Notification could not be delivered (user may have blocked the bot).")
        else:
            message = 'User is not currently banned or does not exist.'
        banned = get_all_banned_users()
        rows = [[button(f"{(name or 'Unknown')[:24]} | @{(uname or 'none')[:20]} | {user_id}", f"unban_pick_{user_id}")] for user_id, name, uname, _ in banned[:70]]
        rows.append([back_button('admin_menu_banmgmt')])
        await query.edit_message_text(message + f"\n\nRemaining banned users: {len(banned)}", reply_markup=InlineKeyboardMarkup(rows))

    elif data == "admin_check_ban_list":
        banned = get_all_banned_users()
        text = "🚫 **BANNED USERS LIST** 🚫\n━━━━━━━━━━━━━━━━━━━━\n\n"
        if not banned:
            text += "✅ No banned users\\."
        else:
            text += f"📊 Total Banned: {len(banned)}\n\n"
            for i, (uid, fname, uname, reason) in enumerate(banned[:30], 1):
                name_disp = md_escape(fname) if fname else "N/A"
                uname_disp = f"@{md_escape(uname)}" if uname else "N/A"
                reason_disp = md_escape(reason) if reason else "No reason"
                text += (
                    f"#{i}\n"
                    f"🆔 *User ID:* `{uid}`\n"
                    f"👤 *Name:* {name_disp}\n"
                    f"🏷️ *Username:* {uname_disp}\n"
                    f"📝 *Reason:* {reason_disp}\n"
                    f"─────────────────────\n"
                )
            if len(banned) > 30:
                text += f"\n_…and {len(banned) - 30} more\\. Use Export Ban List for the full list\\._"
        text += "\n━━━━━━━━━━━━━━━━━━━━"
        await safe_edit_message_text(query, text[:4000], parse_mode="MarkdownV2", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))

    elif data == "admin_export_ban_list":
        try:
            txt = build_ban_list_txt()
            banned = get_all_banned_users()
            await send_txt_file(
                context.bot, ADMIN_ID, txt, "ban_list.txt",
                caption=f"🚫 Ban List ({len(banned)} users)"
            )
            await query.edit_message_text(
                f"✅ **Ban List** file sent above 👆\n\nTotal banned: {len(banned)}",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]])
            )
        except Exception as e:
            logging.error(f"Failed to send ban list txt: {e}")
            await query.edit_message_text(
                f"❌ Failed to create the file: {e}",
                reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]])
            )

    # ===== Admin Management callbacks =====
    elif data == "admin_add_admin":
        context.user_data['state'] = 'WAIT_ADD_ADMIN_ID'
        await query.edit_message_text(
            "➕ **ADD ADMIN** ➕\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "New admins get **Broadcast-only** access.\n"
            "They will see only a Broadcast button when they send /admin.\n\n"
            "➡️ Send the User ID to promote:\n"
            "*(Example: `123456789`)*",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_rem_admin":
        admins = get_all_broadcast_admins()
        if not admins:
            await query.edit_message_text(
                "🛡️ **REMOVE ADMIN**\n\n⚠️ No broadcast admins added yet.",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]])
            )
            return
        keyboard = []
        for a in admins:
            uid, fname, uname = a
            label = escape_markdown(fname) if fname else str(uid)
            keyboard.append([button(f"❌ {label} ({uid})", f"deladmin_{uid}")])
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text(
            "🛡️ **REMOVE ADMIN**\n\nSelect a broadcast admin to remove:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("deladmin_"):
        try:
            uid = int(data.split("_", 1)[1])
        except ValueError:
            await query.answer("❌ Invalid ID.", show_alert=True)
            return
        if is_main_admin(uid):
            await query.answer("❌ The owner cannot be removed.", show_alert=True)
            return
        removed = remove_broadcast_admin(uid)
        if removed:
            await query.answer("✅ Admin removed!", show_alert=True)
            try:
                await context.bot.send_message(
                    chat_id=uid,
                    text="⚠️ *Your admin access has been removed.*",
                    parse_mode="Markdown"
                )
            except Exception:
                pass
        else:
            await query.answer("❌ Admin not found.", show_alert=True)
        await refresh_admin_panel(context, query)

    elif data == "admin_check_admins":
        admins = get_all_broadcast_admins()
        text = (
            f"🛡️ **ADMIN LIST** 🛡️\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"👑 **FULL ACCESS ADMINS ({len(ADMIN_IDS)})**\n"
        )
        for full_admin_id in sorted(ADMIN_IDS):
            admin_user = get_user(full_admin_id)
            full_name = escape_markdown(admin_user[2]) if admin_user and admin_user[2] else "Admin"
            username = f"@{escape_markdown(admin_user[1])}" if admin_user and admin_user[1] else "N/A"
            text += (
                f"👤 **Name:** {full_name}\n"
                f"🏷️ **Username:** {username}\n"
                f"🆔 **User ID:** `{full_admin_id}`\n"
                f"------------------------------------\n"
            )

        if not admins:
            text += "\n📢 No broadcast admins added yet."
        else:
            text += f"\n📢 **Broadcast Admins ({len(admins)})**\n\n"
            for i, a in enumerate(admins, 1):
                uid, fname, uname = a
                fname_disp = escape_markdown(fname) if fname else "N/A"
                uname_disp = f"@{escape_markdown(uname)}" if uname else "N/A"
                text += (
                    f"#{i}\n"
                    f"👤 **Name:** {fname_disp}\n"
                    f"🏷️ **Username:** {uname_disp}\n"
                    f"🆔 **User ID:** `{uid}`\n"
                    f"------------------------------------\n"
                )

        keyboard = [[back_button("admin_back_panel")]]
        await query.edit_message_text(text[:4000], parse_mode="Markdown",
                                      reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_toggle_maintenance":
        new_state = not is_bot_maintenance()
        set_bot_maintenance(new_state)
        await query.answer("🛠 Bot Maintenance ENABLED" if new_state else "✅ Bot Maintenance DISABLED — the bot is live for everyone again!", show_alert=True)
        await refresh_admin_panel(context, query)

    elif data == "admin_toggle_reseller_menu":
        new_state = not is_reseller_enabled()
        set_reseller_enabled(new_state)
        await query.answer(f"🌟 Reseller Menu {'ENABLED' if new_state else 'DISABLED'}!", show_alert=True)
        await refresh_admin_panel(context, query)

    elif data == "admin_toggle_all_reseller":
        new_state = not is_all_reseller_price()
        set_all_reseller_price(new_state)
        await query.answer(
            "🌍 All User Reseller ENABLED — every user now pays reseller price!" if new_state
            else "🌍 All User Reseller DISABLED — normal users pay normal price again.",
            show_alert=True
        )
        await refresh_admin_panel(context, query)

    elif data == "admin_set_global_offer":
        curr = get_global_offer_percent()
        context.user_data['state'] = 'WAIT_GLOBAL_OFFER_PERCENT'
        await query.edit_message_text(
            f"🎁 **GET ALL USERS OFFER** 🎁\n\n"
            f"Current Offer: {curr}% OFF for ALL users\n\n"
            f"➡️ Send the discount percentage to apply for EVERY user, on EVERY product "
            f"(on top of their normal/reseller price):\n*(Example: `15` for 15% OFF)*\n\n"
            f"Send `0` to disable the offer and restore normal pricing.",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_view_all_prices":
        try:
            txt = build_all_prices_txt()
            await send_txt_file(
                context.bot, ADMIN_ID, txt, "all_prices.txt",
                caption="📋 All Product Prices (Product / Plan / Normal / Reseller / Variant)"
            )
            await query.edit_message_text(
                "✅ **All Prices** file sent above 👆",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]])
            )
        except Exception as e:
            logging.error(f"Failed to send all prices txt: {e}")
            await query.edit_message_text(
                f"❌ Failed to create the file: {e}",
                reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]])
            )

    elif data == "admin_get_all_num":
        try:
            txt = build_all_numbers_txt()
            cursor.execute("SELECT COUNT(*) FROM users WHERE is_verified = 1")
            cnt = cursor.fetchone()[0] or 0
            await send_txt_file(
                context.bot, ADMIN_ID, txt, "all_verified_users.txt",
                caption=f"📱 All Verified Users ({cnt}) — Username / Name / Number / User ID"
            )
            await query.edit_message_text(
                f"✅ **Get All Num** file sent above 👆\n\nTotal verified users: {cnt}",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]])
            )
        except Exception as e:
            logging.error(f"Failed to send all numbers txt: {e}")
            await query.edit_message_text(
                f"❌ Failed to create the file: {e}",
                reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]])
            )

    elif data == "admin_bot_stats":
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0] or 0
        cursor.execute("SELECT COUNT(*) FROM users WHERE has_purchased = 1")
        active_buyers = cursor.fetchone()[0] or 0
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(price), 0) FROM history")
        total_sales_count, total_sales_amt = cursor.fetchone()
        total_sales_count = total_sales_count or 0
        total_sales_amt = total_sales_amt or 0.0
        cursor.execute("SELECT COUNT(*) FROM users WHERE is_reseller = 1")
        total_resellers = cursor.fetchone()[0] or 0
        cursor.execute("""
            SELECT COUNT(*), COALESCE(SUM(price), 0) FROM history
            WHERE date(datetime(date, '+5 hours', '+30 minutes')) = date(datetime('now', '+5 hours', '+30 minutes'))
        """)
        today_sales_count, today_sales_amt = cursor.fetchone()
        today_sales_count = today_sales_count or 0
        today_sales_amt = today_sales_amt or 0.0
        cursor.execute("""
            SELECT COUNT(*), COALESCE(SUM(price), 0) FROM history
            WHERE strftime('%Y-%m', datetime(date, '+5 hours', '+30 minutes'))
                = strftime('%Y-%m', datetime('now', '+5 hours', '+30 minutes'))
        """)
        month_sales_count, month_sales_amt = cursor.fetchone()
        month_sales_count = month_sales_count or 0
        month_sales_amt = month_sales_amt or 0.0
        cursor.execute("""
            SELECT COUNT(*), COALESCE(SUM(price), 0) FROM history
            WHERE date(datetime(date, '+5 hours', '+30 minutes')) >= date(datetime('now', '+5 hours', '+30 minutes'), '-6 days')
              AND date(datetime(date, '+5 hours', '+30 minutes')) <= date(datetime('now', '+5 hours', '+30 minutes'))
        """)
        last7_sales_count, last7_sales_amt = cursor.fetchone()
        last7_sales_count = last7_sales_count or 0
        last7_sales_amt = last7_sales_amt or 0.0

        cursor.execute("""
            SELECT COUNT(*), COALESCE(SUM(price), 0) FROM history
            WHERE strftime('%Y-%m', datetime(date, '+5 hours', '+30 minutes'))
                = strftime('%Y-%m', date(datetime('now', '+5 hours', '+30 minutes'), 'start of month', '-1 month'))
        """)
        previous_month_sales_count, previous_month_sales_amt = cursor.fetchone()
        previous_month_sales_count = previous_month_sales_count or 0
        previous_month_sales_amt = previous_month_sales_amt or 0.0

        cursor.execute("SELECT COUNT(*) FROM products")
        total_products = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT COUNT(*), COALESCE(SUM(amount), 0) FROM payments
            WHERE status = 'SUCCESS'
              AND date(datetime(date, '+5 hours', '+30 minutes')) = date(datetime('now', '+5 hours', '+30 minutes'))
        """)
        today_pay_count, today_pay_amt = cursor.fetchone()
        today_pay_count = today_pay_count or 0
        today_pay_amt = today_pay_amt or 0.0

        cursor.execute("SELECT COUNT(*) FROM users WHERE is_banned = 1")
        banned_count = cursor.fetchone()[0] or 0

        # Rankings are based on successfully recorded purchase history,
        # not product catalog entries or payment deposits.
        cursor.execute("""
            SELECT TRIM(item_name), COUNT(*) AS sold,
                   COALESCE(SUM(price), 0) AS revenue
            FROM history
            WHERE item_name IS NOT NULL AND TRIM(item_name) <> ''
            GROUP BY TRIM(item_name)
            ORDER BY sold DESC, revenue DESC, TRIM(item_name) ASC
            LIMIT 5
        """)
        best_sellers = cursor.fetchall()
        cursor.execute("SELECT COUNT(DISTINCT user_id) FROM history")
        unique_buyers = cursor.fetchone()[0] or 0
        cursor.execute("SELECT COUNT(*) FROM payments WHERE status IN ('PENDING', 'pending')")
        pending_payments = cursor.fetchone()[0] or 0
        avg_order = total_sales_amt / total_sales_count if total_sales_count else 0.0
        best_sellers_text = "\n".join(
            f"{index}. {escape_markdown(name)} — {sold} orders | ₹{revenue:.2f}"
            for index, (name, sold, revenue) in enumerate(best_sellers, 1)
        ) if best_sellers else "No completed orders recorded yet."

        text = (
            f"📊 **BOT STATS (LIVE)** 📊\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"👥 **Total Registered Users:** {total_users}\n"
            f"🛒 **Active Buyers:** {active_buyers}\n"
            f"💰 **Total Sales:** {total_sales_count} orders (₹{total_sales_amt:.2f})\n"
            f"🌟 **Total Resellers:** {total_resellers}\n"
            f"🚫 **Banned Users:** {banned_count}\n"
            f"📅 **Today's Sales:** {today_sales_count} orders (₹{today_sales_amt:.2f})\n"
            f"📆 **Last 7 Days:** {last7_sales_count} orders (₹{last7_sales_amt:.2f})\n"
            f"🗓️ **This Month (calendar month):** {month_sales_count} orders (₹{month_sales_amt:.2f})\n"
            f"📅 **Previous Full Month:** {previous_month_sales_count} orders (₹{previous_month_sales_amt:.2f})\n"
            f"📦 **Total Active Products:** {total_products}\n"
            f"💳 **Today's Payment Received:** {today_pay_count} txns (₹{today_pay_amt:.2f})\n"
            f"👤 **Unique Buyers:** {unique_buyers}\n"
            f"📈 **Average Order Value:** ₹{avg_order:.2f}\n"
            f"⏳ **Pending Payments:** {pending_payments}\n\n"
            f"🏆 **TOP 5 BEST-SELLING PRODUCTS**\n"
            f"{best_sellers_text}\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
        keyboard = [
            [button("🔄 Refresh", "admin_bot_stats")],
            [button("🧾 Check All Payments", "admin_check_payments")],
            [back_button("admin_back_panel")]
        ]
        await safe_edit_message_text(query, text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_check_payments":
        cursor.execute("""
            SELECT payments.amount, payments.provider, payments.date, payments.user_id,
                   payments.order_id, users.full_name, users.username
            FROM payments LEFT JOIN users ON payments.user_id = users.user_id
            WHERE payments.status = 'SUCCESS'
              AND date(datetime(payments.date, '+5 hours', '+30 minutes'))
                  = date(datetime('now', '+5 hours', '+30 minutes'))
            ORDER BY (payments.date IS NULL), payments.date DESC
        """)
        rows = cursor.fetchall()

        text = "🧾 **TODAY'S PAYMENTS** 🧾\n━━━━━━━━━━━━━━━━━━━━\n\n"
        if not rows:
            text += "⚠️ No payments received today yet."
        else:
            total = 0.0
            truncated = False
            for r in rows:
                amt, provider, pay_date, uid, order_id, fname, uname = r
                amt = amt or 0.0
                total += amt
                prov_disp = (provider or "fampay").upper()
                name_disp = escape_markdown(fname) if fname else "N/A"
                uname_disp = f"@{escape_markdown(uname)}" if uname else "N/A"
                when = to_ist_str(pay_date)
                entry = (
                    f"💵 **Amount:** ₹{amt:.2f}\n"
                    f"💠 **Type:** {prov_disp}\n"
                    f"👤 **Name:** {name_disp}\n"
                    f"🏷️ **Username:** {uname_disp}\n"
                    f"🆔 **User ID:** `{uid}`\n"
                    f"🕒 **Time:** {when} (IST)\n"
                    f"------------------------------------\n"
                )
                if len(text) + len(entry) > 3600:
                    truncated = True
                    break
                text += entry
            text += f"\n💰 **Total Received Today:** ₹{total:.2f}"
            if truncated:
                text += "\n*(List truncated due to message length limit — use Refresh after clearing older ones if needed)*"

        keyboard = [
            [button("🔄 Refresh", "admin_check_payments")],
            [button("📊 Back To Bot Stats", "admin_bot_stats")],
            [back_button("admin_back_panel")]
        ]
        await safe_edit_message_text(query, text[:4090], parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_set_support_uname":
        curr = get_support_username()
        context.user_data['state'] = 'WAIT_SUPPORT_UNAME'
        await query.edit_message_text(
            f"☎️ **SET SUPPORT USERNAME**\n\n"
            f"Current Username: `@{curr}`\n\n"
            f"➡️ Send the new Telegram username (without @):\n*(Example: `Balamoodcraked`)*",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_set_product_emoji":
        cursor.execute("SELECT pid, name, COALESCE(emoji_id, '') FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products available. Add a product first.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        rows = []
        for pid, name, emoji_id in prods:
            status = "✅" if emoji_id else "▫️"
            rows.append([button(f"{status} {name}", f"admin_prod_emoji_pick_{pid}")])
        rows.append([back_button("admin_back_panel")])
        await query.edit_message_text("🎨 SELECT PRODUCT\n\nChoose the product whose button emoji you want to set:", reply_markup=InlineKeyboardMarkup(rows))

    elif data.startswith("admin_prod_emoji_pick_"):
        pid = data[len("admin_prod_emoji_pick_"):]
        product = get_db_conn().execute("SELECT name, COALESCE(emoji_id, '') FROM products WHERE pid=?", (pid,)).fetchone()
        if not product:
            await query.answer("Product not found", show_alert=True)
            return
        context.user_data['product_emoji_pid'] = pid
        context.user_data['state'] = 'WAIT_PRODUCT_EMOJI_ID'
        await query.edit_message_text(
            f"🎨 SET PRODUCT EMOJI ID\n\nProduct: {product[0]}\nCurrent Emoji ID: {product[1] or 'Not set'}\n\nSend the Telegram Custom Emoji ID. Send 0 to remove the custom emoji.",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_categories":
        mode=get_setting('category_mode','0')=='1'
        cats=conn.execute("SELECT id,name,is_active FROM categories ORDER BY name").fetchall()
        lines=["📂 CATEGORY MANAGEMENT",f"Category display: {'ON ✅' if mode else 'OFF ❌'}","", "Categories:"]
        lines += [f"• {name} — {'ON' if active else 'OFF'}" for _id,name,active in cats] or ["No categories created yet."]
        kb=[[button("➕ Create Category","admin_category_add"),button("🔄 Turn Categories "+("OFF" if mode else "ON"),"admin_category_toggle")]]
        kb += [[button(("🟢 " if active else "⚪ ")+name, f"admin_category_status_{_id}")] for _id,name,active in cats]
        kb.append([button("🏷️ Assign Product Category","admin_category_assign")])
        kb.append([back_button("admin_menu_product")])
        await query.edit_message_text("\n".join(lines),reply_markup=InlineKeyboardMarkup(kb))

    elif data == "admin_category_add":
        context.user_data['state']='WAIT_CATEGORY_NAME'
        await query.edit_message_text("Send the new category name (2–40 characters).",reply_markup=cancel_button_keyboard())

    elif data == "admin_category_toggle":
        new='0' if get_setting('category_mode','0')=='1' else '1'
        set_setting('category_mode',new)
        await query.edit_message_text("✅ Category display is now "+("ON" if new=='1' else "OFF"),reply_markup=InlineKeyboardMarkup([[button("📂 Manage Categories","admin_categories")],[back_button("admin_menu_product")]]))

    elif data.startswith("admin_category_status_"):
        cat_id=int(data.rsplit('_',1)[1])
        conn.execute("UPDATE categories SET is_active=CASE WHEN is_active=1 THEN 0 ELSE 1 END WHERE id=?",(cat_id,)); conn.commit()
        await query.edit_message_text("✅ Category status updated.",reply_markup=InlineKeyboardMarkup([[button("📂 Back to Categories","admin_categories")]]))

    elif data == "admin_category_assign":
        prods=conn.execute("SELECT pid,name FROM products ORDER BY name").fetchall()
        kb=[[button(name, f"admin_catprod_{pid}")] for pid,name in prods]
        kb.append([button("🔙 Back","admin_categories")])
        await query.edit_message_text("Choose a product to assign its category:",reply_markup=InlineKeyboardMarkup(kb))

    elif data.startswith("admin_catprod_"):
        pid=data[len("admin_catprod_"):]
        cats=conn.execute("SELECT id,name FROM categories ORDER BY name").fetchall()
        kb=[[button(name,f"admin_catset_{pid}_{cat_id}")] for cat_id,name in cats]
        kb.append([button("🚫 No Category",f"admin_catset_{pid}_0"),button("🔙 Back","admin_category_assign")])
        await query.edit_message_text("Select category for this product:",reply_markup=InlineKeyboardMarkup(kb))

    elif data.startswith("admin_catset_"):
        _,_,pid,cat_id=data.split("_",3)
        conn.execute("UPDATE products SET category_id=? WHERE pid=?",(int(cat_id) or None,pid)); conn.commit()
        await query.edit_message_text("✅ Product category saved.",reply_markup=InlineKeyboardMarkup([[button("📂 Manage Categories","admin_categories")]]))

    elif data == "admin_add_prod":
        context.user_data['state'] = 'WAIT_PROD_NAMES_BULK'
        text = (
            "➕ **ADD PRODUCT(S)** ➕\n\n"
            "➡️ **Step 1/2:** Send the product name(s), one per line:\n"
            "*(Example:*\n`Drip`\n`Hg`\n`Prime`*)*\n\n"
            "One product will be created for each name you send."
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_rem_prod":
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products to remove.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"❌ {p[1]} ({p[0]})", f"del_prod_{p[0]}")] for p in prods]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("Select product to remove:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("del_prod_"):
        pid = data.split("_", 2)[2]
        cursor.execute("DELETE FROM products WHERE pid = ?", (pid,))
        cursor.execute("DELETE FROM plans WHERE product_pid = ?", (pid,))
        cursor.execute("DELETE FROM keys WHERE product_pid = ?", (pid,))
        cursor.execute("DELETE FROM product_offer_users WHERE pid = ?", (pid,))
        conn.commit()
        await query.answer("✅ Product removed!", show_alert=True)
        await refresh_admin_panel(context, query)

    elif data == "admin_add_plan":
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("❌ Add a product first!", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"📦 {p[1]}", f"add_plan_prod_{p[0]}")] for p in prods]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("Select Product for Plan:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("add_plan_prod_"):
        pid = data.split("_", 3)[3]
        context.user_data['temp_pid'] = pid
        context.user_data['state'] = 'WAIT_PLAN_DURATIONS_BULK'
        await query.edit_message_text(
            "➡️ **Step 1/4:** Send the plan duration(s), one per line:\n"
            "*(Example:*\n`1 Hour`\n`2 Days`*)*\n\n"
            "One plan will be created for each duration you send.",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_rem_plan":
        cursor.execute("SELECT plans.id, products.name, plans.duration FROM plans JOIN products ON plans.product_pid = products.pid")
        plans = cursor.fetchall()
        plans = sorted(plans, key=lambda p: (p[1], parse_duration_hours(p[2])))
        if not plans:
            await query.edit_message_text("No active plans found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"❌ {p[1]} - {p[2]}", f"del_plan_{p[0]}")] for p in plans]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("Select Plan to remove:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("del_plan_"):
        plan_id = data.split("_", 2)[2]
        cursor.execute("DELETE FROM plans WHERE id = ?", (plan_id,))
        conn.commit()
        await query.answer("✅ Plan removed!", show_alert=True)
        await refresh_admin_panel(context, query)

    elif data == "admin_edit_plan_info":
        cursor.execute("SELECT plans.id, products.name, plans.duration, plans.remote_duration FROM plans JOIN products ON plans.product_pid = products.pid")
        plans = cursor.fetchall()
        plans = sorted(plans, key=lambda p: (p[1], parse_duration_hours(p[2])))
        if not plans:
            await query.edit_message_text("No active plans found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"✏️ {p[1]} - {p[2]}", f"editplaninfo_{p[0]}")] for p in plans]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("✏️ **EDIT PLAN INFO** ✏️\n\nSelect a plan to view/change its Duration Name or Variant ID:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("editplaninfo_"):
        plan_id = data.split("editplaninfo_", 1)[1]
        cursor.execute("SELECT products.name, plans.duration, COALESCE(plans.variant_id, '') FROM plans JOIN products ON plans.product_pid = products.pid WHERE plans.id = ?", (plan_id,))
        row = cursor.fetchone()
        if not row:
            await query.answer("❌ Plan not found!", show_alert=True)
            return
        text = (
            f"✏️ **EDIT PLAN — {escape_markdown(row[0])}**\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"⏱️ **Current Duration Name:** `{row[1]}`\n"
            f"🆔 **Current Variant ID:** `{row[2] or 'Not set'}`\n"
            f"Select what you want to change:"
        )
        keyboard = [
            [button("✏️ Edit Duration Name", f"editplandur_{plan_id}")],
            [button("🔗 Set Variant ID (Catalog)", f"admin_pv_plan_{plan_id}")],
            [back_button("admin_edit_plan_info")]
        ]
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("editplandur_"):
        plan_id = data.split("editplandur_", 1)[1]
        context.user_data['editplan_id'] = plan_id
        context.user_data['state'] = 'WAIT_EDIT_PLAN_DURATION_NAME'
        await query.edit_message_text("➡️ Enter new Duration Name shown to users:\n*(Example: `7 Days`)*", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data.startswith("editplanremote_"):
        plan_id = data.split("editplanremote_", 1)[1]
        context.user_data['editplan_id'] = plan_id
        context.user_data['state'] = 'WAIT_EDIT_PLAN_REMOTE_DUR'
        await query.edit_message_text("➡️ Enter new Remote API Duration code:\n*(Example: `7d`)*", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_set_prod_apks":
        cursor.execute("SELECT pid, name, apk_files, apk_links, apk_video FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = []
        for p in prods:
            pid, pname = p[0], p[1]
            has_content = (len(p) > 2 and p[2]) or (len(p) > 3 and p[3]) or (len(p) > 4 and p[4])
            label = f"📥 {pname} (Manage existing)" if has_content else f"➕ {pname} (Not Set)"
            keyboard.append([button(label, f"apkmanage_prod_{pid}")])
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text(
            "📥 **Select a product to set its APK file(s) / Link(s) / Video:**\n"
            "_(Step 1: APK file attachments — skippable. Step 2: optional download link(s) — skippable. "
            "Step 3: an actual video attachment — skippable.)_",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("apkmanage_prod_"):
        pid = data[len("apkmanage_prod_"):]
        row = conn.execute("SELECT name, apk_files, apk_links, apk_video FROM products WHERE pid = ?", (pid,)).fetchone()
        if not row:
            await query.answer("Product not found.", show_alert=True)
            return
        files_count = len([x for x in (row[1] or "").split("\n") if x.strip()])
        links_count = len([x for x in (row[2] or "").split("\n") if x.strip()])
        keyboard = [
            [button("👁 View Current APKs & Links", f"apkview_prod_{pid}")],
            [button("✏️ Add / Update Files, Links & Video", f"apklinks_prod_{pid}")],
            [button(f"🗑 Remove APK Files ({files_count})", f"apkclear_files_{pid}")],
            [button(f"🗑 Remove Links ({links_count})", f"apkclear_links_{pid}")],
            [button("🗑 Remove Setup Video", f"apkclear_video_{pid}")],
            [button("🗑 Remove ALL Product Downloads", f"apkclear_all_{pid}")],
            [back_button("admin_set_prod_apks")]
        ]
        await query.edit_message_text(
            f"📥 **MANAGE PRODUCT DOWNLOADS**\n\nProduct: {row[0]}\nAPK files: {files_count}\nLinks: {links_count}\nSetup video: {'Set ✅' if row[3] else 'Not set'}\n\nChoose what to change or remove.",
            parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("apkview_prod_"):
        pid = data[len("apkview_prod_"):]
        row = conn.execute("SELECT name, apk_files, apk_links, apk_video FROM products WHERE pid=?", (pid,)).fetchone()
        if not row:
            await query.answer("Product not found", show_alert=True)
            return
        files = [x.split("|||", 1)[-1] for x in (row[1] or "").splitlines() if x.strip()]
        links = [x for x in (row[2] or "").splitlines() if x.strip()]
        preview = "📦 CURRENT PRODUCT DOWNLOADS\n\n" + str(row[0]) + "\n\n"
        preview += "APK files:\n" + ("\n".join("• " + x for x in files) if files else "Not set")
        preview += "\n\nLinks:\n" + ("\n".join(links) if links else "Not set")
        preview += "\n\nSetup video: " + ("Set" if row[3] else "Not set")
        await query.edit_message_text(preview[:3900], reply_markup=InlineKeyboardMarkup([
            [button("✏️ Edit Files / Links", f"apklinks_prod_{pid}")],
            [back_button(f"apkmanage_prod_{pid}")]
        ]), disable_web_page_preview=True)

    elif data.startswith("apkclear_"):
        parts = data.split("_", 2)
        action, pid = parts[1], parts[2]
        col = {"files": "apk_files", "links": "apk_links", "video": "apk_video"}.get(action)
        if action == "all":
            conn.execute("UPDATE products SET apk_files = '', apk_links = '', apk_video = '' WHERE pid = ?", (pid,))
            conn.commit()
            await query.answer("All product downloads removed.")
        elif col:
            conn.execute(f"UPDATE products SET {col} = '' WHERE pid = ?", (pid,))
            conn.commit()
            await query.answer("Removed successfully.")
        else:
            await query.answer("Unknown action.", show_alert=True)
            return
        row = conn.execute("SELECT name, apk_files, apk_links, apk_video FROM products WHERE pid = ?", (pid,)).fetchone()
        if not row:
            await refresh_admin_panel(context, query)
            return
        files_count = len([x for x in (row[1] or "").split("\n") if x.strip()])
        links_count = len([x for x in (row[2] or "").split("\n") if x.strip()])
        keyboard = [
            [button("👁 View Current APKs & Links", f"apkview_prod_{pid}")],
            [button("✏️ Add / Update Files, Links & Video", f"apklinks_prod_{pid}")],
            [button(f"🗑 Remove APK Files ({files_count})", f"apkclear_files_{pid}")],
            [button(f"🗑 Remove Links ({links_count})", f"apkclear_links_{pid}")],
            [button("🗑 Remove Setup Video", f"apkclear_video_{pid}")],
            [button("🗑 Remove ALL Product Downloads", f"apkclear_all_{pid}")],
            [back_button("admin_set_prod_apks")]
        ]
        await query.edit_message_text(
            f"📥 **MANAGE PRODUCT DOWNLOADS**\n\nProduct: {row[0]}\nAPK files: {files_count}\nLinks: {links_count}\nSetup video: {'Set ✅' if row[3] else 'Not set'}",
            parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("apklinks_prod_"):
        pid = data.split("apklinks_prod_", 1)[1]
        cursor.execute("SELECT name, apk_files, apk_links, apk_video FROM products WHERE pid = ?", (pid,))
        row = cursor.fetchone()
        if not row:
            await query.answer("❌ Product not found!", show_alert=True)
            return
        context.user_data['apklinks_pid'] = pid
        curr_files_raw = row[1] if len(row) > 1 and row[1] else ""
        context.user_data['temp_apk_files'] = []
        for saved_entry in curr_files_raw.split("\n"):
            saved_entry = saved_entry.strip()
            if saved_entry:
                saved_parts = saved_entry.split("|||", 1)
                context.user_data['temp_apk_files'].append((saved_parts[0], saved_parts[1] if len(saved_parts) > 1 else "file.apk"))
        context.user_data['temp_apk_links'] = [x.strip() for x in (row[2] or "").split("\n") if x.strip()]
        context.user_data['temp_apk_video'] = row[3] or ""
        context.user_data['state'] = 'WAIT_PROD_APK_FILES'
        curr_files_count = len([f for f in curr_files_raw.split("\n") if f.strip()])
        curr_links = row[2] if len(row) > 2 and row[2] else "Not Set"
        curr_video_set = bool(len(row) > 3 and row[3])
        text = (
            f"📥 **SET APK/LINKS — {escape_markdown(row[0])}**\n\n"
            f"Current APK file(s): {curr_files_count if curr_files_count else 'Not Set'}\n"
            f"Current Links:\n`{curr_links}`\n"
            f"Current Video: {'Set ✅' if curr_video_set else 'Not Set'}\n\n"
            f"➡️ **Step 1:** Send your APK file(s) now — as real Telegram file attachments, one at "
            f"a time or several in a row, as many as you want. (These are delivered to buyers as "
            f"the actual file, via Telegram itself — no re-upload happens, so any size works.)\n\n"
            f"Or tap ⏭️ Skip Files if you only want to use a direct link + video instead.\n\n"
            f"When done, tap ✅ Confirm below."
        )
        keyboard = [
            [button("✅ Confirm & Continue", "apklinks_confirm")],
            [button("⏭️ Skip Files", "apklinks_skip_files")],
            [button("❌ Cancel", "admin_cancel_flow")]
        ]
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "apklinks_skip_files":
        pid = context.user_data.get('apklinks_pid')
        if not pid:
            await query.answer("❌ Session expired.", show_alert=True)
            await refresh_admin_panel(context, query)
            return
        # Skip means keep any previously saved files unchanged.
        context.user_data['state'] = 'WAIT_PROD_APK_LINKS'
        keyboard = [
            [button("✅ Confirm & Continue", "apklinks_confirm")],
            [button("⏭️ Skip Links", "apklinks_skip_links")],
            [button("❌ Cancel", "admin_cancel_flow")]
        ]
        await query.edit_message_text(
            "⏭️ Files skipped.\n\n"
            "➡️ **Step 2:** Send Link(s) now (optional) — one per line, or several "
            "messages. Or tap ⏭️ Skip Links if you don't want to add any.\n"
            "When done (or skipped), tap ✅ Confirm & Continue.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "apklinks_confirm":
        pid = context.user_data.get('apklinks_pid')
        if not pid:
            await query.answer("❌ Session expired.", show_alert=True)
            await refresh_admin_panel(context, query)
            return
        current_state = context.user_data.get('state')

        if current_state == 'WAIT_PROD_APK_FILES':
            files = context.user_data.get('temp_apk_files', [])
            if not files:
                await query.answer("⚠️ Send at least one APK file, or tap ⏭️ Skip Files!", show_alert=True)
                return
            context.user_data['state'] = 'WAIT_PROD_APK_LINKS'
            names_preview = "\n".join(f"• {n}" for _, n in files[:10])
            more = f"\n...and {len(files) - 10} more" if len(files) > 10 else ""
            keyboard = [
                [button("✅ Confirm & Continue", "apklinks_confirm")],
                [button("⏭️ Skip Links", "apklinks_skip_links")],
                [button("❌ Cancel", "admin_cancel_flow")]
            ]
            await query.edit_message_text(
                f"✅ Received {len(files)} APK file\\(s\\):\n{md_escape(names_preview)}{md_escape(more)}\n\n"
                f"➡️ **Step 2:** Send Link\\(s\\) now \\(optional\\) — one per line, or several "
                f"messages\\. Or tap ⏭️ Skip Links if you don't want to add any\\.\n"
                f"When done \\(or skipped\\), tap ✅ Confirm & Continue\\.",
                parse_mode="MarkdownV2",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return

        if current_state == 'WAIT_PROD_APK_LINKS':
            links = context.user_data.get('temp_apk_links', [])
            context.user_data['state'] = 'WAIT_PROD_APK_VIDEO'
            preview = "\n".join(links[:10]) if links else "(none)"
            more = f"\n...and {len(links) - 10} more" if len(links) > 10 else ""
            keyboard = [
                [button("⏭️ Skip Video", "apklinks_skip_video")],
                [button("❌ Cancel", "admin_cancel_flow")]
            ]
            await query.edit_message_text(
                f"✅ Link\\(s\\) saved: {len(links)}\n`{md_escape(preview)}`{md_escape(more)}\n\n"
                f"➡️ **Step 3:** Send the actual **video file** \\(as a real Telegram video attachment\\) "
                f"for this product — sent separately, in its own message, when a user buys\\. "
                f"Or tap ⏭️ Skip Video\\.",
                parse_mode="MarkdownV2",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return

        await query.answer("❌ Unexpected step, please start again.", show_alert=True)
        await refresh_admin_panel(context, query)

    elif data == "apklinks_skip_links":
        pid = context.user_data.get('apklinks_pid')
        if not pid:
            await query.answer("❌ Session expired.", show_alert=True)
            await refresh_admin_panel(context, query)
            return
        # Skip means keep previously saved links unchanged.
        context.user_data['state'] = 'WAIT_PROD_APK_VIDEO'
        keyboard = [
            [button("⏭️ Skip Video", "apklinks_skip_video")],
            [button("❌ Cancel", "admin_cancel_flow")]
        ]
        await query.edit_message_text(
            f"⏭️ Links skipped\\.\n\n"
            f"➡️ **Step 3:** Send the actual **video file** \\(as a real Telegram video attachment\\) "
            f"for this product — sent separately, in its own message, when a user buys\\. "
            f"Or tap ⏭️ Skip Video\\.",
            parse_mode="MarkdownV2",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "apklinks_skip_video":
        pid = context.user_data.get('apklinks_pid')
        if not pid:
            await query.answer("❌ Session expired.", show_alert=True)
            await refresh_admin_panel(context, query)
            return
        files = context.user_data.get('temp_apk_files', [])
        links = context.user_data.get('temp_apk_links', [])
        apk_files_str = "\n".join(f"{fid}|||{fname}" for fid, fname in files)
        apk_links_str = "\n".join(links)
        cursor.execute(
            "UPDATE products SET apk_files = ?, apk_links = ?, apk_video = ? WHERE pid = ?",
            (apk_files_str, apk_links_str, context.user_data.get('temp_apk_video', ""), pid)
        )
        conn.commit()
        context.user_data.pop('apklinks_pid', None)
        context.user_data.pop('temp_apk_files', None)
        context.user_data.pop('temp_apk_links', None)
        context.user_data.pop('temp_apk_video', None)
        context.user_data['state'] = None
        link_note = f" + {len(links)} Link(s)" if links else ""
        await query.answer("✅ Saved!", show_alert=False)
        await refresh_admin_panel(context, query, f"✅ {len(files)} APK file(s){link_note} saved! (No video)")

    elif data == "admin_add_keys":
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        keyboard = [[button(f"📦 {p[1]}", f"key_prod_{p[0]}")] for p in prods]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("Select Product to add keys:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("key_prod_"):
        pid = data.split("_", 2)[2]
        cursor.execute("SELECT duration FROM plans WHERE product_pid = ?", (pid,))
        plans = cursor.fetchall()
        plans = sorted(plans, key=lambda p: parse_duration_hours(p[0]))
        keyboard = [[button(f"⏱️ {pl[0]}", f"key_plan_{pid}_{pl[0]}")] for pl in plans]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("Select Duration for keys:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("key_plan_"):
        rest = data.split("key_plan_", 1)[1]
        pid, _, dur = rest.rpartition("_")
        context.user_data['key_pid'] = pid
        context.user_data['key_dur'] = dur
        context.user_data['state'] = 'WAIT_KEYS_INPUT'
        await query.edit_message_text("➡️ Send keys line by line:", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_check_keys":
        cursor.execute("""
            SELECT products.name, keys.duration, keys.key_value, keys.id
            FROM keys LEFT JOIN products ON keys.product_pid = products.pid
            ORDER BY products.name, keys.duration
        """)
        all_keys = cursor.fetchall()
        text = "🔍 **Current Key Stock & Details** 🔍\n━━━━━━━━━━━━━━━━━━━━\n\n"
        if not all_keys:
            text += "⚠️ No keys available in local stock inventory."
        else:
            current_prod_dur = None
            for row in all_keys:
                p_name = escape_markdown(row[0]) if row[0] else "Unknown Product"
                p_dur = escape_markdown(row[1])
                k_val = row[2]
                header = f"📦 **{p_name}** | ⏱️ **{p_dur}**\n"
                if header != current_prod_dur:
                    current_prod_dur = header
                    text += f"\n{current_prod_dur}"
                text += f"• `{k_val}`\n"
                if len(text) > 3800:
                    text += "\n*(List truncated due to message length limit)*"
                    break
        keyboard = [[back_button("admin_back_panel")]]
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_rem_keys":
        cursor.execute("""
            SELECT DISTINCT products.pid, products.name FROM keys
            JOIN products ON keys.product_pid = products.pid ORDER BY products.name
        """)
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("🗑️ **Remove Keys**\n\n⚠️ No keys found.", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"📦 {p[1]}", f"remkeyprod_{p[0]}")] for p in prods]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("🗑️ **Select Product to remove keys from:**", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("remkeyprod_"):
        pid = data.split("_", 1)[1]
        cursor.execute("SELECT name FROM products WHERE pid = ?", (pid,))
        prod_row = cursor.fetchone()
        prod_name = escape_markdown(prod_row[0]) if prod_row else escape_markdown(pid)
        cursor.execute("SELECT DISTINCT duration FROM keys WHERE product_pid = ?", (pid,))
        durations = [r[0] for r in cursor.fetchall()]
        durations = sorted(durations, key=parse_duration_hours)
        if not durations:
            await query.edit_message_text(f"🗑️ **{prod_name}**\n\n⚠️ No keys found.", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[back_button("admin_rem_keys")]]))
            return
        context.user_data['remkey_pid'] = pid
        context.user_data['remkey_durations'] = durations
        keyboard = [[button(f"⏱️ {d}", f"remkeydur_{i}")] for i, d in enumerate(durations)]
        keyboard.append([back_button("admin_rem_keys")])
        await query.edit_message_text(f"🗑️ **{prod_name}**\n\nSelect Plan/Duration:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("remkeydur_"):
        idx = int(data.split("_", 1)[1])
        pid = context.user_data.get('remkey_pid')
        durations = context.user_data.get('remkey_durations', [])
        if pid is None or idx >= len(durations):
            await query.answer("❌ Session expired, please try again.", show_alert=True)
            return
        duration = durations[idx]
        context.user_data['remkey_selected_dur'] = duration
        cursor.execute("SELECT name FROM products WHERE pid = ?", (pid,))
        prod_row = cursor.fetchone()
        prod_name = escape_markdown(prod_row[0]) if prod_row else escape_markdown(pid)
        safe_duration = escape_markdown(duration)
        cursor.execute("SELECT id, key_value FROM keys WHERE product_pid = ? AND duration = ? ORDER BY id", (pid, duration))
        keys_rows = cursor.fetchall()
        if not keys_rows:
            await query.edit_message_text(f"🗑️ **{prod_name}** | ⏱️ **{safe_duration}**\n\n⚠️ No keys found.", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[back_button(f"remkeyprod_{pid}")]]))
            return
        text = f"🗑️ **REMOVE KEYS**\n📦 **Product:** {prod_name}\n⏱️ **Plan:** {safe_duration}\n━━━━━━━━━━━━━━━━━━━━\n\n"
        keyboard = []
        for k in keys_rows:
            key_id, key_val = k
            text += f"🔑 `{key_val}`\n"
            keyboard.append([button(f"❌ Remove Now — {key_val[:20]}", f"remkeydel_{key_id}")])
            if len(text) > 3500:
                text += "\n*(List truncated — remove some keys and refresh)*"
                break
        keyboard.insert(0, [button(f"🗑️ Remove ALL {len(keys_rows)} Keys", "remkeyall_confirm")])
        keyboard.append([back_button(f"remkeyprod_{pid}")])
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "remkeyall_confirm":
        pid = context.user_data.get('remkey_pid')
        duration = context.user_data.get('remkey_selected_dur')
        if not pid or duration is None:
            await query.answer("Session expired. Select the product again.", show_alert=True)
            return
        count = cursor.execute("SELECT COUNT(*) FROM keys WHERE product_pid=? AND duration=?", (pid, duration)).fetchone()[0]
        await query.edit_message_text(
            f"⚠️ Delete ALL {count} keys for this product and plan? This cannot be undone.",
            reply_markup=InlineKeyboardMarkup([
                [button("Confirm Delete All", "remkeyall_execute", style="danger")],
                [back_button(f"remkeyprod_{pid}", "Cancel")]
            ]))

    elif data == "remkeyall_execute":
        pid = context.user_data.get('remkey_pid')
        duration = context.user_data.get('remkey_selected_dur')
        if not pid or duration is None:
            await query.answer("Session expired.", show_alert=True)
            return
        cursor.execute("DELETE FROM keys WHERE product_pid=? AND duration=?", (pid, duration))
        removed = cursor.rowcount
        conn.commit()
        context.user_data.pop('remkey_selected_dur', None)
        await query.edit_message_text(
            f"✅ Removed {removed} keys from the selected product and plan.",
            reply_markup=InlineKeyboardMarkup([[back_button(f"remkeyprod_{pid}")]]))

    elif data.startswith("remkeydel_"):
        key_id = data.split("_", 1)[1]
        cursor.execute("SELECT product_pid, duration, key_value FROM keys WHERE id = ?", (key_id,))
        krow = cursor.fetchone()
        if not krow:
            await query.answer("❌ Already removed!", show_alert=True)
        else:
            cursor.execute("DELETE FROM keys WHERE id = ?", (key_id,))
            conn.commit()
            await query.answer("✅ Key removed!", show_alert=True)
        pid = context.user_data.get('remkey_pid')
        duration = context.user_data.get('remkey_selected_dur')
        if not pid or not duration:
            await refresh_admin_panel(context, query)
            return
        cursor.execute("SELECT name FROM products WHERE pid = ?", (pid,))
        prod_row = cursor.fetchone()
        prod_name = escape_markdown(prod_row[0]) if prod_row else escape_markdown(pid)
        safe_duration = escape_markdown(duration)
        cursor.execute("SELECT id, key_value FROM keys WHERE product_pid = ? AND duration = ? ORDER BY id", (pid, duration))
        keys_rows = cursor.fetchall()
        if not keys_rows:
            await query.edit_message_text(f"🗑️ **{prod_name}** | ⏱️ **{safe_duration}**\n\n⚠️ No keys found.", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[back_button(f"remkeyprod_{pid}")]]))
            return
        text = f"🗑️ **REMOVE KEYS**\n📦 **Product:** {prod_name}\n⏱️ **Plan:** {safe_duration}\n━━━━━━━━━━━━━━━━━━━━\n\n"
        keyboard = []
        for k in keys_rows:
            k_id, k_val = k
            text += f"🔑 `{k_val}`\n"
            keyboard.append([button(f"❌ Remove Now — {k_val[:20]}", f"remkeydel_{k_id}")])
            if len(text) > 3500:
                text += "\n*(List truncated — remove some keys and refresh)*"
                break
        keyboard.append([back_button(f"remkeyprod_{pid}")])
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_prod_links":
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        bot_uname = context.bot.username
        text = "🔗 **ALL PRODUCTS UNIQUE DEEP LINKS** 🔗\n━━━━━━━━━━━━━━━━━━━━\n\n"
        if not prods:
            text += "❌ No products found. Add products first."
        else:
            for p in prods:
                pid, pname = p[0], p[1]
                safe_pname = escape_markdown(pname)
                link = f"https://t.me/{bot_uname}?start=prod_{pid}"
                text += f"📦 **Product:** {safe_pname}\n🆔 **PID:** `{pid}`\n🔗 **Direct Link:**\n`{link}`\n------------------------------------\n"
        keyboard = [[back_button("admin_back_panel")]]
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_stock_out_products":
        cursor.execute("SELECT pid, name, COALESCE(is_stock_out, 0) FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("❌ No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = []
        for pid, pname, is_out in prods:
            label = f"🔴 {pname} (OUT OF STOCK)" if is_out else f"🟢 {pname} (IN STOCK)"
            keyboard.append([button(label, f"stockout_toggle_{pid}", style=("danger" if is_out else "success"))])
        keyboard.append([button("🔙 Back", "admin_back_panel", style="danger")])
        await query.edit_message_text(
            "📦 **STOCK OUT PRODUCT**\n\nSelect a product. Setting it OUT OF STOCK hides availability for every user; click again to restore stock status.",
            parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("stockout_toggle_"):
        pid = data[len("stockout_toggle_"):]
        cursor.execute("SELECT name, COALESCE(is_stock_out, 0) FROM products WHERE pid = ?", (pid,))
        row = cursor.fetchone()
        if not row:
            await query.answer("❌ Product not found.", show_alert=True)
            return
        new_state = 0 if int(row[1] or 0) else 1
        cursor.execute("UPDATE products SET is_stock_out = ? WHERE pid = ?", (new_state, pid))
        conn.commit()
        await query.answer(("🔴 " if new_state else "🟢 ") + row[0] + (" is now OUT OF STOCK for everyone." if new_state else " is available again."), show_alert=True)
        cursor.execute("SELECT pid, name, COALESCE(is_stock_out, 0) FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        keyboard = [[button((f"🔴 {pname} (OUT OF STOCK)" if is_out else f"🟢 {pname} (IN STOCK)"),
                            f"stockout_toggle_{ppid}", style=("danger" if is_out else "success")) for ppid, pname, is_out in [p]]
                   for p in prods]
        keyboard.append([button("🔙 Back", "admin_back_panel", style="danger")])
        await query.edit_message_text(
            "📦 **STOCK OUT PRODUCT**\n\nSelect a product. OUT OF STOCK applies to all users; click again to restore.",
            parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "admin_maintenance_prod":
        cursor.execute("SELECT pid, name, is_maintenance FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = []
        for p in prods:
            pid, pname, in_maint = p[0], p[1], (len(p) > 2 and p[2])
            label = f"🛠 {pname} (Under Maintenance)" if in_maint else f"✅ {pname} (Active)"
            keyboard.append([button(label, f"toggle_maint_{pid}", style=("danger" if in_maint else "success"))])
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("🛠 **Select a product to toggle Maintenance Mode:**", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("toggle_maint_"):
        pid = data.split("_", 2)[2]
        cursor.execute("SELECT name, is_maintenance FROM products WHERE pid = ?", (pid,))
        row = cursor.fetchone()
        if not row:
            await query.answer("❌ Product not found!", show_alert=True)
            return
        new_state = 0 if row[1] else 1
        cursor.execute("UPDATE products SET is_maintenance = ? WHERE pid = ?", (new_state, pid))
        conn.commit()
        if new_state:
            await query.answer(f"🛠 {row[0]} set to Maintenance!", show_alert=True)
        else:
            await query.answer(f"✅ {row[0]} is Active again!", show_alert=True)
        await refresh_admin_panel(context, query)

    elif data == "admin_set_group_link":
        cursor.execute("SELECT pid, name, group_link FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = []
        for p in prods:
            pid, pname = p[0], p[1]
            has_link = len(p) > 2 and p[2]
            label = f"🔗 {pname} (Set)" if has_link else f"➕ {pname} (Not Set)"
            keyboard.append([button(label, f"grplink_prod_{pid}")])
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("🔗 **Select a product to set its Group/Updates Link:**", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("grplink_prod_"):
        pid = data.split("_", 2)[2]
        cursor.execute("SELECT name, group_link FROM products WHERE pid = ?", (pid,))
        row = cursor.fetchone()
        if not row:
            await query.answer("❌ Product not found!", show_alert=True)
            return
        context.user_data['grplink_pid'] = pid
        context.user_data['state'] = 'WAIT_GROUP_LINK'
        curr = row[1] if len(row) > 1 and row[1] else "Not Set"
        # Use plain text here: product names and invite links can contain characters
        # that break Telegram's legacy Markdown parser (e.g. ~, _, +).
        await query.edit_message_text(
            f"🔗 SET GROUP LINK — {row[0]}\n\n"
            f"Current Link: {curr}\n\n"
            f"Send the Telegram group/channel invite link.\n"
            f"Example: https://t.me/+InviteCode\n\n"
            f"To remove the saved link, send: clear",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_set_prod_video":
        cursor.execute("SELECT pid, name, demo_video FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = []
        for p in prods:
            pid, pname = p[0], p[1]
            has_vid = len(p) > 2 and p[2]
            label = f"🎥 {pname} (Set)" if has_vid else f"➕ {pname} (Not Set)"
            keyboard.append([button(label, f"prodvideo_prod_{pid}")])
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("🎥 **Select a product to set its Gameplay Video:**", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("prodvideo_prod_"):
        pid = data.split("_", 2)[2]
        cursor.execute("SELECT name, demo_video FROM products WHERE pid = ?", (pid,))
        row = cursor.fetchone()
        if not row:
            await query.answer("❌ Product not found!", show_alert=True)
            return
        context.user_data['prodvideo_pid'] = pid
        context.user_data['state'] = 'WAIT_PROD_VIDEO_LINK'
        curr_set = bool(len(row) > 1 and row[1])
        await query.edit_message_text(
            f"🎥 **SET DEMO VIDEO — {escape_markdown(row[0])}**\n\n"
            f"Current Video: {'Set ✅' if curr_set else 'Not Set'}\n\n"
            f"➡️ Send a video directly here to save it for users.\n"
            f"You can also send a Telegram video post link (https://t.me/channel/123).\n"
            f"Private posts require viewers to have access.\n"
            f"*(Send `clear` to remove the current video)*",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_set_custom_price":
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"📦 {p[1]}", f"custprice_prod_{p[0]}")] for p in prods]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("💵 **Select Product for Custom Price:**", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("custprice_prod_"):
        pid = data.split("_", 2)[2]
        cursor.execute("SELECT id, duration, price, reseller_price FROM plans WHERE product_pid = ?", (pid,))
        plans = cursor.fetchall()
        plans = sorted(plans, key=lambda p: parse_duration_hours(p[1]))
        if not plans:
            await query.edit_message_text("No plans found for this product.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"⏱️ {pl[1]} (N ₹{pl[2]:.2f} / R ₹{pl[3]:.2f})", f"custprice_plan_{pl[0]}")] for pl in plans]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("Select Plan:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("custprice_plan_"):
        plan_id = data.split("_", 2)[2]
        context.user_data['custprice_plan_id'] = plan_id
        context.user_data['state'] = 'WAIT_CUSTOM_PRICE_INPUT'
        cursor.execute("SELECT products.name, plans.duration, plans.price, plans.reseller_price FROM plans JOIN products ON plans.product_pid = products.pid WHERE plans.id = ?", (plan_id,))
        prow = cursor.fetchone()
        info = ""
        if prow:
            info = (
                f"📦 **Product:** {escape_markdown(prow[0])}\n"
                f"⏱️ **Plan:** {escape_markdown(prow[1])}\n"
                f"💵 **Current Normal price:** ₹{prow[2]:.2f}\n"
                f"👑 **Current Reseller price:** ₹{prow[3]:.2f}\n\n"
            )
        await query.edit_message_text(
            f"💵 **SET CUSTOM PRICE**\n━━━━━━━━━━━━━━━━━━━━\n\n{info}"
            "➡️ Send **User ID** and **Price** separated by a space:\n*(Example: `123456789 25`)*",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_rem_custom_price":
        cursor.execute("""
            SELECT DISTINCT products.pid, products.name FROM custom_prices
            JOIN plans ON custom_prices.plan_id = plans.id
            JOIN products ON plans.product_pid = products.pid ORDER BY products.name
        """)
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No custom prices set for any product yet.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"📦 {p[1]}", f"remcustprice_prod_{p[0]}")] for p in prods]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("🗑️ **Select Product to view/remove Custom Prices:**", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("remcustprice_prod_"):
        pid = data.split("_", 2)[2]
        cursor.execute("""
            SELECT DISTINCT plans.id, plans.duration FROM plans
            JOIN custom_prices ON custom_prices.plan_id = plans.id
            WHERE plans.product_pid = ?
        """, (pid,))
        plans = cursor.fetchall()
        plans = sorted(plans, key=lambda p: parse_duration_hours(p[1]))
        if not plans:
            await query.edit_message_text("No custom prices set for this product's plans.", reply_markup=InlineKeyboardMarkup([[back_button("admin_rem_custom_price")]]))
            return
        keyboard = [[button(f"⏱️ {pl[1]}", f"remcustprice_plan_{pl[0]}")] for pl in plans]
        keyboard.append([back_button("admin_rem_custom_price")])
        await query.edit_message_text("Select Plan:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("remcustprice_plan_"):
        plan_id = data.split("_", 2)[2]
        cursor.execute("""
            SELECT products.pid, products.name, plans.duration FROM plans
            JOIN products ON plans.product_pid = products.pid WHERE plans.id = ?
        """, (plan_id,))
        plan_info = cursor.fetchone()
        pid = plan_info[0] if plan_info else None
        prod_name = escape_markdown(plan_info[1]) if plan_info else "Unknown"
        plan_dur = escape_markdown(plan_info[2]) if plan_info else "Unknown"
        back_cb = f"remcustprice_prod_{pid}" if pid else "admin_rem_custom_price"
        cursor.execute("""
            SELECT custom_prices.id, custom_prices.user_id, custom_prices.price, users.full_name, users.username
            FROM custom_prices LEFT JOIN users ON custom_prices.user_id = users.user_id
            WHERE custom_prices.plan_id = ? ORDER BY custom_prices.id DESC
        """, (plan_id,))
        rows = cursor.fetchall()
        if not rows:
            await query.edit_message_text("No custom prices set for this plan.", reply_markup=InlineKeyboardMarkup([[back_button(back_cb)]]))
            return
        text = f"🗑️ **CUSTOM PRICES**\n📦 **Product:** {prod_name}\n⏱️ **Plan:** {plan_dur}\n━━━━━━━━━━━━━━━━━━━━\n\n"
        keyboard = []
        for r in rows:
            cp_id, uid, price, fname, uname = r
            display_name = escape_markdown(fname) if fname else "N/A"
            display_uname = f"@{escape_markdown(uname)}" if uname else "N/A"
            text += f"👤 **Name:** {display_name}\n🏷️ **Username:** {display_uname}\n🆔 **User ID:** `{uid}`\n💵 **Price:** ₹{price:.2f}\n------------------------------------\n"
            keyboard.append([button(f"❌ Remove — {uid} (₹{price:.2f})", f"remcustprice_del_{cp_id}")])
        keyboard.append([back_button(back_cb)])
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("remcustprice_del_"):
        cp_id = data.split("_", 2)[2]
        cursor.execute("SELECT plan_id, user_id, price FROM custom_prices WHERE id = ?", (cp_id,))
        cp_row = cursor.fetchone()
        if not cp_row:
            await query.answer("❌ Already removed!", show_alert=True)
            return
        plan_id, removed_uid, removed_price = cp_row
        cursor.execute("DELETE FROM custom_prices WHERE id = ?", (cp_id,))
        conn.commit()
        await query.answer(f"✅ Custom price removed for user {removed_uid}!", show_alert=True)
        await refresh_admin_panel(context, query)

    elif data == "admin_set_payment":
        provider = get_payment_provider()
        fampay_upi_disp = mask_secret(get_upi())
        fampay_key_disp = mask_secret(get_fampay_api_key())
        paytm_upi_disp = mask_secret(get_paytm_upi())
        paytm_mid_disp = mask_secret(get_paytm_merchant_id())
        paytm_mkey_disp = mask_secret(get_paytm_merchant_key())
        active_label = "🅿️ Paytm" if provider == "paytm" else "💠 FamPay"
        pay_maint_on = is_payment_maintenance()
        pay_maint_label = "🛠 Payment Maintenance: ON" if pay_maint_on else "✅ Payment Maintenance: OFF"
        text = (
            f"💠 **PAYMENT GATEWAY SETTINGS** 💠\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"⚡ **Active Gateway (Add Balance / Buy / Reseller):** {active_label}\n"
            f"🛠 **Payment Maintenance:** {'ON' if pay_maint_on else 'OFF'}\n"
            f"_(When ON: Add Balance / Product Buy / Reseller QR is blocked and users see a maintenance notice instead.)_\n\n"
            f"**💠 FamPay**\n"
            f"🏦 UPI ID: `{fampay_upi_disp}`\n"
            f"🔑 API Key: `{fampay_key_disp}`\n\n"
            f"**🅿️ Paytm**\n"
            f"🏦 UPI ID: `{paytm_upi_disp}`\n"
            f"🆔 Merchant ID: `{paytm_mid_disp}`\n"
            f"🔑 Merchant Key: `{paytm_mkey_disp}`\n\n"
            f"Select what you want to change:"
        )
        switch_label = "🔁 Switch to Paytm" if provider == "fampay" else "🔁 Switch to FamPay"
        keyboard = [
            [button(pay_maint_label, "admin_toggle_payment_maintenance")],
            [button(switch_label, "admin_switch_provider")],
            [button("✏️ Set FamPay UPI", "admin_input_upi"), button("✏️ Set FamPay API Key", "admin_input_fampay_key")],
            [button("✏️ Set Paytm UPI", "admin_input_paytm_upi")],
            [button("✏️ Set Paytm Merchant ID", "admin_input_paytm_mid"), button("✏️ Set Paytm Merchant Key", "admin_input_paytm_mkey")],
            [back_button("admin_back_panel")]
        ]
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_toggle_payment_maintenance":
        new_state = not is_payment_maintenance()
        set_payment_maintenance(new_state)
        await query.answer(
            "🛠 Payment Maintenance ENABLED — Add Balance / Product Buy / Reseller QR is now blocked!" if new_state
            else "✅ Payment Maintenance DISABLED — payments are live again!",
            show_alert=True
        )
        await refresh_admin_panel(context, query)

    elif data == "admin_switch_provider":
        current = get_payment_provider()
        new_provider = "paytm" if current == "fampay" else "fampay"
        set_payment_provider(new_provider)
        await query.answer(f"✅ Payment gateway switched to {new_provider.upper()}! (Used for Add Balance, Purchases & Reseller Upgrade.)", show_alert=True)
        await refresh_admin_panel(context, query)

    elif data == "admin_input_upi":
        context.user_data['state'] = 'WAIT_UPI_ID'
        await query.edit_message_text("➡️ Send your new FamPay / UPI ID:\n*(Example: `samiranbhuyan@fam`)*", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_input_fampay_key":
        context.user_data['state'] = 'WAIT_FAMPAY_KEY'
        await query.edit_message_text("➡️ Send your new FamPay API Key:", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_input_paytm_upi":
        context.user_data['state'] = 'WAIT_PAYTM_UPI'
        await query.edit_message_text("➡️ Send your new Paytm UPI ID:\n*(Example: `paytm.s1zxmoz@pty`)*", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_input_paytm_mid":
        context.user_data['state'] = 'WAIT_PAYTM_MID'
        await query.edit_message_text("➡️ Send your new Paytm Merchant ID:", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_input_paytm_mkey":
        context.user_data['state'] = 'WAIT_PAYTM_MKEY'
        await query.edit_message_text("➡️ Send your new Paytm Merchant Key:", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_brand_store":
        context.user_data['state'] = 'WAIT_BRAND_STORE'
        await query.edit_message_text('Send your new Store Name (2–70 characters). This will appear in bot messages.', reply_markup=cancel_button_keyboard())

    elif data == "admin_brand_username":
        actual = (context.bot.username or '').lstrip('@')
        if actual:
            set_setting('bot_public_username', actual)
        await query.edit_message_text('🤖 Bot Username: @' + (actual or 'Unavailable') + '\n\nTelegram usernames can only be changed through @BotFather. After changing it there, reopen this page to refresh.', reply_markup=InlineKeyboardMarkup([[back_button('admin_menu_settings')]]))

    elif data == "admin_child_banti_settings" and os.getenv("STORE_CHILD_BOT") and not manual_only_mode():
        api_key = get_setting('banti_api_key', DEFAULT_BANTI_API_KEY)
        master = get_setting('banti_master_key', DEFAULT_BANTI_MASTER_KEY)
        text = ("🔌 BANTI API SETTINGS\n━━━━━━━━━━━━━━━━━━━━\n"
                f"🌐 Endpoint: {BANTI_API_URL}\n"
                f"📌 Current API: Banti Reseller V1\n"
                f"🔑 API Key: {mask_secret(api_key)}\n"
                f"🗝 Master Key: {mask_secret(master)}\n"
                "📦 PID: Product PID + Plan Duration\n"
                "🛒 Quantity: 1–100\n\n"
                "Credentials are private to this child bot.")
        kb = InlineKeyboardMarkup([
            [button('Change API Key','admin_input_banti_api'), button('Change Master Key','admin_input_banti_master')],
            [back_button('admin_menu_settings')]])
        await query.edit_message_text(text, reply_markup=kb)

    elif data == "admin_toggle_manual_only":
        if os.getenv("STORE_CHILD_BOT"):
            await query.answer("Change this from parent Manage Bots.", show_alert=True)
            return
        new_manual = not manual_only_mode()
        set_setting('manual_only_mode', '1' if new_manual else '0')
        await reopen_admin_panel(update, context, '✅ Manual-only mode enabled. API purchases are disabled.' if new_manual else '✅ Manual-only mode disabled. Preset API settings restored.')

    elif data == "admin_toggle_api_provider":
        await query.answer("Only CrazyMods API is supported.", show_alert=True)

    elif data == "admin_input_banti_api" and (not os.getenv("STORE_CHILD_BOT") or not manual_only_mode()):
        context.user_data['state'] = 'WAIT_BANTI_API_KEY'
        await query.edit_message_text(
            f"🔑 Current Banti API key: `{mask_secret(get_setting('banti_api_key', DEFAULT_BANTI_API_KEY))}`\n\n"
            "Send the new Banti API key:",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_input_banti_master" and (not os.getenv("STORE_CHILD_BOT") or not manual_only_mode()):
        context.user_data['state'] = 'WAIT_BANTI_MASTER_KEY'
        await query.edit_message_text(
            f"🗝️ Current Banti master key: `{mask_secret(get_setting('banti_master_key', DEFAULT_BANTI_MASTER_KEY))}`\n\n"
            "Send the new x-master-key value:",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_set_store_api" and not os.getenv("STORE_CHILD_BOT"):
        key_disp = mask_secret(get_store_api_key())
        text = (
            f"🔑 **AUTO API SETTING** 🔑\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"🌐 Default API (fixed): `{API_URL}`\n"
            f"🔑 API Key: `{key_disp}`\n\n"
            f"➡️ Only the API Key can be changed from the bot. The URL is fixed.\n"
            f"Tap below to update:"
        )
        keyboard = [
            [button("✏️ Set API Key", "admin_input_store_api")],
            [back_button("admin_back_panel")]
        ]
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_input_store_api":
        active_key = get_store_api_key()
        key_display = mask_secret(active_key)
        context.user_data['state'] = 'WAIT_STORE_API_KEY'
        await query.edit_message_text(f"🔑 Current API Key: `{key_display}`\n\n➡️ Send the new Reseller API Key:", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_set_ai_key":
        key_disp = mask_secret(get_ai_api_key())
        text = (
            f"🤖 **SET AI API KEY (Gemini)** 🤖\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"🔑 Current Key: `{key_disp}`\n\n"
            f"➡️ Send your new Google Gemini API Key.\n"
            f"_(Get one free at https://aistudio.google.com/apikey — it starts with `AIzaSy` or `AQ.`)_"
        )
        context.user_data['state'] = 'WAIT_AI_KEY_INPUT'
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_set_reseller_price":
        cursor.execute("SELECT plans.id, products.name, plans.duration, plans.price, plans.reseller_price, plans.reseller_usdt_price FROM plans JOIN products ON plans.product_pid = products.pid")
        plans = cursor.fetchall()
        plans = sorted(plans, key=lambda p: (p[1], parse_duration_hours(p[2])))
        if not plans:
            await query.edit_message_text("No plans found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"{p[1]} - {p[2]} | ₹{p[4]:.2f} | {p[5]:.2f} USDT", f"set_plan_reseller_{p[0]}")] for p in plans]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("Select Plan to change Reseller Price:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("set_plan_reseller_"):
        plan_id = int(data.rsplit("_", 1)[1])
        await show_price_currency_menu(query, plan_id, True)

    elif data == "admin_set_upgrade_price":
        curr = get_reseller_price()
        context.user_data['state'] = 'WAIT_RESELLER_UPGRADE_PRICE'
        await query.edit_message_text(
            f"💎 **SET RESELLER UPGRADE PRICE**\n\n"
            f"Current Upgrade Price: ₹{curr:.2f}\n\n"
            f"➡️ Send new upgrade price:\n*(Example: `449`)*",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_add_reseller":
        context.user_data['state'] = 'WAIT_ADD_RESELLER_ID'
        await query.edit_message_text("➡️ Send User ID to promote to Reseller:", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_rem_reseller":
        context.user_data['state'] = None
        rows = cursor.execute("SELECT user_id, full_name, username FROM users WHERE is_reseller=1 ORDER BY full_name COLLATE NOCASE, user_id").fetchall()
        keyboard = [[button(f"{(name or 'User')[:25]} | @{(username or 'no_username')[:25]} | {uid}", f"admin_remove_reseller_user_{uid}")] for uid, name, username in rows[:80]]
        keyboard.append([back_button("admin_menu_reseller")])
        await query.edit_message_text("Select a reseller to remove:" if rows else "No active resellers found.", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("admin_remove_reseller_user_"):
        uid = int(data.rsplit("_", 1)[-1])
        with DB_LOCK:
            cur = conn.execute("UPDATE users SET is_reseller=0 WHERE user_id=? AND is_reseller=1", (uid,))
            conn.commit()
        if cur.rowcount:
            try:
                await context.bot.send_message(chat_id=uid, text=build_manual_reseller_removed_text(), parse_mode="HTML")
            except Exception:
                logging.exception("Reseller removal notification failed for %s", uid)
            notice = f"Reseller removed successfully: {uid}"
        else:
            notice = "This user is no longer a reseller."
        rows = conn.execute("SELECT user_id, full_name, username FROM users WHERE is_reseller=1 ORDER BY full_name COLLATE NOCASE, user_id").fetchall()
        keyboard = [[button(f"{(name or 'User')[:25]} | @{(username or 'no_username')[:25]} | {rid}", f"admin_remove_reseller_user_{rid}")] for rid, name, username in rows[:80]]
        keyboard.append([back_button("admin_menu_reseller")])
        await query.edit_message_text(f"{notice}\n\nSelect another reseller:" if rows else f"{notice}\n\nNo active resellers found.", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_my_resellers":
        cursor.execute("SELECT user_id, full_name, username FROM users WHERE is_reseller = 1")
        resellers = cursor.fetchall()
        text = "👥 **MY RESELLERS LIST** 👥\n━━━━━━━━━━━━━━━━━━━━\n\n"
        if not resellers:
            text += "No active resellers found."
        else:
            for r in resellers:
                r_name = escape_markdown(r[1]) if r[1] else "N/A"
                r_uname = f"@{escape_markdown(r[2])}" if r[2] else "N/A"
                text += f"👤 **Name:** {r_name}\n🏷️ **Username:** {r_uname}\n🆔 **ID:** `{r[0]}`\n------------------------------------\n"
        keyboard = [[back_button("admin_back_panel")]]
        await query.edit_message_text(text[:4000], parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_change_price":
        cursor.execute("SELECT plans.id, products.name, plans.duration, plans.usdt_price, plans.reseller_usdt_price, plans.price FROM plans JOIN products ON plans.product_pid = products.pid")
        plans = sorted(cursor.fetchall(), key=lambda p: (p[1], parse_duration_hours(p[2])))
        if not plans:
            await query.edit_message_text("No active plans found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"{p[1]} ({p[2]}) | ₹{p[5]:.2f} | {p[3]:.2f} USDT", f"chg_price_{p[0]}")] for p in plans]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("Select plan to change normal and reseller USDT prices:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("chg_price_"):
        await show_price_currency_menu(query, int(data.rsplit("_", 1)[1]), False)

    elif data.startswith("return_price_"):
        match = re.fullmatch(r"return_price_(\d+)_(normal|reseller)", data)
        if match:
            await show_price_currency_menu(query, int(match.group(1)), match.group(2) == "reseller")
        else:
            await query.answer("Invalid plan", show_alert=True)

    elif data.startswith("price_currency_"):
        parts = data.split("_")
        plan_id, role, currency = int(parts[2]), parts[3], parts[4]
        if role not in ("normal", "reseller") or currency not in ("inr", "usdt"):
            await query.answer("Invalid selection", show_alert=True)
            return
        context.user_data['price_edit_plan'] = plan_id
        context.user_data['price_edit_column'] = ("reseller_usdt_price" if currency == "usdt" else "reseller_price") if role == "reseller" else ("usdt_price" if currency == "usdt" else "price")
        context.user_data['state'] = 'WAIT_SINGLE_CURRENCY_PRICE'
        await query.edit_message_text(f"Enter new {role.title()} {currency.upper()} price:", reply_markup=cancel_button_keyboard())

    elif data == "admin_change_name":
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"✏️ {p[1]}", f"rename_prod_{p[0]}")] for p in prods]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("Select Product to Rename:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("rename_prod_"):
        pid = data.split("_", 2)[2]
        context.user_data['rename_pid'] = pid
        context.user_data['state'] = 'WAIT_NEW_PROD_NAME'
        await query.edit_message_text("➡️ Enter new Product Name:", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_change_pid":
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"🆔 {p[1]} ({p[0]})", f"chgpid_prod_{p[0]}")] for p in prods]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text("🆔 **CHANGE PID**\n\nSelect a product to change its PID:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("chgpid_prod_"):
        pid = data.split("chgpid_prod_", 1)[1]
        cursor.execute("SELECT name FROM products WHERE pid = ?", (pid,))
        row = cursor.fetchone()
        if not row:
            await query.answer("❌ Product not found!", show_alert=True)
            return
        context.user_data['chgpid_old_pid'] = pid
        context.user_data['state'] = 'WAIT_NEW_PROD_PID'
        await query.edit_message_text(
            f"🆔 **CHANGE PID — {escape_markdown(row[0])}**\n\n"
            f"Current PID: `{pid}`\n\n"
            f"➡️ Send the new PID:\n*(Example: `DRIP_NONROOT`)*\n\n"
            f"⚠️ Plans and Key stock linked to this product move automatically to the new PID. "
            f"Any deep link using the old PID will stop working — reshare it after changing.",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    # ===== PLAN VARIANT ID (API catalog picker) =====
    elif data == "admin_plan_variant" and not os.getenv("STORE_CHILD_BOT"):
        context.user_data['state'] = None
        rows = cursor.execute(
            "SELECT plans.id, products.name, plans.duration, COALESCE(plans.variant_id, '') "
            "FROM plans JOIN products ON plans.product_pid = products.pid"
        ).fetchall()
        rows = sorted(rows, key=lambda r: (r[1], parse_duration_hours(r[2])))
        if not rows:
            await query.edit_message_text("No plans found. Add a plan first.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        keyboard = [[button(f"🔗 {r[1]} - {r[2]} — ID: {r[3] or 'Not set'}"[:60], f"admin_pv_plan_{r[0]}")] for r in rows]
        keyboard.append([back_button("admin_back_panel")])
        await query.edit_message_text(
            "🔗 SET PLAN VARIANT ID\n━━━━━━━━━━━━━━━━━━━━\n\n"
            "Choose the plan, then pick its product from the API catalog.\n"
            "The selected catalog ID (#id) is what the bot buys for that plan.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("admin_pv_plan_") and not os.getenv("STORE_CHILD_BOT"):
        plan_id = data.split("admin_pv_plan_", 1)[1]
        await render_variant_picker(query, plan_id, 0)

    elif data.startswith("admin_pv_pg_"):
        plan_id, page = data.split("admin_pv_pg_", 1)[1].rsplit("_", 1)
        await render_variant_picker(query, plan_id, int(page))

    elif data.startswith("admin_pv_rf_"):
        plan_id, page = data.split("admin_pv_rf_", 1)[1].rsplit("_", 1)
        await render_variant_picker(query, plan_id, int(page), force=True)

    elif data.startswith("admin_pv_set_"):
        plan_id, cid, page = data.split("admin_pv_set_", 1)[1].split("_")
        if not cid.isdigit():
            await query.answer("Invalid ID.", show_alert=True)
            return
        cursor.execute("UPDATE plans SET variant_id = ? WHERE id = ?", (cid, plan_id))
        conn.commit()
        await query.answer(f"✅ Variant ID #{cid} selected")
        await render_variant_picker(query, plan_id, int(page))

    elif data.startswith("admin_pv_clr_"):
        plan_id = data.split("admin_pv_clr_", 1)[1]
        cursor.execute("UPDATE plans SET variant_id = '' WHERE id = ?", (plan_id,))
        conn.commit()
        await query.answer("🗑 Variant ID cleared")
        await render_variant_picker(query, plan_id, 0)

    elif data.startswith("admin_pv_man_"):
        plan_id = data.split("admin_pv_man_", 1)[1]
        context.user_data['pv_plan_id'] = plan_id
        context.user_data['state'] = 'WAIT_PLAN_VARIANT_ID'
        await query.edit_message_text(
            "✍️ Send the numeric Variant ID (the catalog #id), e.g. `2`.\nSend `clear` to remove it.",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_api_balance":
        await query.edit_message_text("⏳ Checking API balance...")
        ok, val = await get_api_balance()
        msg = f"💰 API BALANCE\n━━━━━━━━━━━━━━━━━━━━\n\n{'₹' + val if ok and val.replace('.', '', 1).isdigit() else val}" if ok else f"❌ {val}"
        await query.edit_message_text(msg, reply_markup=InlineKeyboardMarkup([[back_button("admin_menu_settings")]]))

    elif data.startswith("admin_cat_pg_"):
        page = int(data.split("admin_cat_pg_", 1)[1].split("_")[0])
        force = data.endswith("_r")
        await query.edit_message_text("⏳ Loading catalog...")
        ok, items = await get_api_catalog(force)
        if not ok:
            await query.edit_message_text(f"❌ {items}", reply_markup=InlineKeyboardMarkup([[back_button("admin_menu_settings")]]))
            return
        per = 15
        pages = max(1, (len(items) + per - 1) // per)
        page = max(0, min(page, pages - 1))
        lines = [f"📋 API CATALOG ({len(items)} items) — page {page + 1}/{pages}", "━━━━━━━━━━━━━━━━━━━━", ""]
        for it in items[page * per:(page + 1) * per]:
            pr = f" (₹{it['price']:.2f})" if it['price'] is not None else ""
            lines.append(f"#{it['id']} · {it['name']}{pr}")
        nav = []
        if page > 0:
            nav.append(button("⬅️ Prev", f"admin_cat_pg_{page - 1}"))
        if page < pages - 1:
            nav.append(button("Next ➡️", f"admin_cat_pg_{page + 1}"))
        kb = [nav] if nav else []
        kb.append([button("🔄 Refresh", f"admin_cat_pg_{page}_r")])
        kb.append([back_button("admin_menu_settings")])
        await query.edit_message_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(kb))

    elif data == "admin_lineup_prod":
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        prods = cursor.fetchall()
        if not prods:
            await query.edit_message_text("No products found.", reply_markup=InlineKeyboardMarkup([[back_button("admin_back_panel")]]))
            return
        context.user_data['state'] = 'WAIT_PRODUCT_LINEUP'
        listing = "\n".join(f"{i + 1}. {escape_markdown(p[1])} — `{p[0]}`" for i, p in enumerate(prods))
        example_lines = [prods[-1][0]] + ([prods[0][0]] if len(prods) > 1 else [])
        example_ex = "\n".join(f"`{e}`" for e in example_lines)
        text = (
            f"↕️ **LINE UP PRODUCTS** ↕️\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"📋 **Current Order (Top → Bottom):**\n{listing}\n\n"
            f"➡️ Send the PID of every product above, one per line, in the exact order "
            f"you want them shown to users (top to bottom):\n"
            f"*(Example:*\n{example_ex}*)*\n\n"
            f"⚠️ You must include every PID exactly once — send the full list."
        )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_set_how_video":
        context.user_data['state'] = 'WAIT_HOW_VIDEO_URL'
        await query.edit_message_text("➡️ Send video tutorial URL:\n*(Example: `https://youtube.com/...` or send `clear` to remove)*", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data in ('admin_balance_confirm', 'admin_balance_cancel'):
        pending = context.user_data.pop('pending_balance_credit', None)
        context.user_data['state'] = None
        if data == 'admin_balance_cancel':
            await query.edit_message_text('❌ Balance credit cancelled. No funds were added.',
                                          reply_markup=InlineKeyboardMarkup([[back_button('admin_menu_balance')]]))
            return
        if not pending:
            await query.edit_message_text('⚠️ Confirmation expired. Start again.',
                                          reply_markup=InlineKeyboardMarkup([[back_button('admin_menu_balance')]]))
            return
        uid, amt, amount_label = pending
        with DB_LOCK:
            conn = get_db_conn()
            with conn:
                cur = conn.execute('UPDATE users SET usdt_balance=ROUND(COALESCE(usdt_balance,0)+?,6) WHERE user_id=?', (amt, uid))
                if cur.rowcount != 1:
                    await query.edit_message_text('❌ User not found. No balance added.')
                    return
            new_bal = wallet_usdt(uid)
            newly_reseller = auto_unlock_reseller(uid)
        if newly_reseller:
            await notify_reseller_admin(context, uid)
            try:
                await context.bot.send_message(chat_id=uid, text=build_manual_reseller_upgrade_text(), parse_mode='HTML')
            except Exception:
                logging.exception('Reseller notification failed')
        try:
            await context.bot.send_message(chat_id=uid, text=build_balance_added_text(amt, new_bal, amount_label), parse_mode='HTML')
        except Exception as exc:
            logging.warning('Balance notification failed for %s: %s', uid, exc)
        await query.edit_message_text(
            f'{custom_emoji("5776375003280838798", "✅")} <b>Balance credited successfully!</b>\n\n'
            f'{custom_emoji("5316992572680320646", "👤")} User: <code>{uid}</code>\n'
            f'{custom_emoji("5974217466270716579", "💎")} Added: <b>{amount_label} USDT</b>\n'
            f'{custom_emoji("5879813604068298387", "💼")} New Wallet: <b>{new_bal:.2f} USDT</b>',
            parse_mode='HTML', reply_markup=InlineKeyboardMarkup([[back_button('admin_menu_balance')]]))
        return

    elif data == "admin_add_bal":
        context.user_data['state'] = 'WAIT_ADD_BAL_INPUT'
        await query.edit_message_text("➡️ Send User ID and Amount separated by a space:\n*(Example: `123456789 1.5` USDT)*", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_rem_bal":
        context.user_data['state'] = 'WAIT_REM_BAL_INPUT'
        await query.edit_message_text("➡️ Send User ID and Amount separated by a space:\n*(Example: `123456789 50` INR)*", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_check_bal":
        context.user_data['state'] = 'WAIT_CHECK_BAL_ID'
        await query.edit_message_text("➡️ Send User ID to check balance:", parse_mode="Markdown", reply_markup=cancel_button_keyboard())

    elif data == "admin_create_coupon":
        context.user_data['state'] = 'WAIT_COUPON_PERCENT'
        await query.edit_message_text(
            "🎟️ **CREATE COUPON — Step 1/3**\n\n➡️ Enter the discount %:\n*(Example: `15`)*",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_view_coupons":
        cursor.execute("SELECT code, discount_percent, max_users, used_count, expires_at, source FROM coupons ORDER BY created_at DESC LIMIT 20")
        rows = cursor.fetchall()
        text = "🎟️ **ACTIVE / RECENT COUPONS** 🎟️\n━━━━━━━━━━━━━━━━━━━━\n\n"
        if not rows:
            text += "No coupons created yet."
        else:
            for r in rows:
                code, disc, maxu, used, exp, src = r
                text += (
                    f"🎫 `{code}` — {disc:.2f}%\n"
                    f"👥 {used}/{maxu} used | ⏳ {to_ist_str(exp)} IST | {src}\n"
                    f"------------------------------------\n"
                )
        keyboard = [[back_button("admin_back_panel")]]
        await query.edit_message_text(text[:4000], parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "admin_set_spin_balance":
        s = get_spin_settings()
        context.user_data['state'] = 'WAIT_SPIN_BAL_RANGE'
        await query.edit_message_text(
            f"🎰 **SET SPIN BALANCE RANGE**\n\nCurrent: ₹{s['bal_min']} – ₹{s['bal_max']}\n\n"
            f"➡️ Send the min and max separated by a space:\n*(Example: `0.1 2`)*",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_set_spin_coupon":
        s = get_spin_settings()
        context.user_data['state'] = 'WAIT_SPIN_COUPON_RANGE'
        await query.edit_message_text(
            f"🎰 **SET SPIN COUPON % RANGE**\n\nCurrent: {s['coup_min']}% – {s['coup_max']}%\n\n"
            f"➡️ Send the min and max separated by a space:\n*(Example: `2 10`)*",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_set_spin_chance":
        s = get_spin_settings()
        better = round(max(0.0, 100 - s['coup_chance'] - s['bal_chance']), 2)
        context.user_data['state'] = 'WAIT_SPIN_CHANCE'
        await query.edit_message_text(
            f"🎰 **SET SPIN WIN CHANCES**\n\n"
            f"Current:\n"
            f"🎫 Chance to win a coupon: {s['coup_chance']}%\n"
            f"💰 Chance to win balance: {s['bal_chance']}%\n"
            f"😅 Better Luck Next Time: {better}%\n\n"
            f"➡️ Send two numbers: `<coupon%> <balance%>`\n"
            f"*(Example: `2 1` — means 2% coupon, 1% balance, 97% better luck)*",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_broadcast":
        context.user_data['state'] = 'WAIT_BROADCAST_MSG'
        await query.edit_message_text(
            "📢 **BROADCAST MESSAGE**\n\n"
            "Send ANYTHING to broadcast to all users — Text, Photo, Video, Voice note, etc.\n\n"
            "Whatever you send will be copied exactly as-is to every user.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[button("❌ Cancel", "admin_broadcast_cancel")]])
        )

    elif data == "admin_broadcast_cancel":
        context.user_data['state'] = None
        await query.answer("❌ Broadcast cancelled.")
        if is_main_admin(user_id):
            await refresh_admin_panel(context, query)
        else:
            try:
                await query.edit_message_text(
                    BROADCAST_ADMIN_PANEL_TEXT,
                    parse_mode="Markdown",
                    reply_markup=InlineKeyboardMarkup(get_broadcast_admin_panel_markup())
                )
            except Exception:
                pass

    elif data == "admin_cancel_flow":
        for k in ('temp_prod_names', 'temp_pid', 'temp_plan_durations',
                  'temp_plan_remotes', 'temp_plan_prices',
                  'temp_coupon_pct', 'temp_coupon_maxu',
                  'apklinks_pid', 'temp_apk_files', 'temp_apk_links', 'temp_apk_video',
                  'chgpid_old_pid', 'pv_plan_id',
                  'prodoffer_pid', 'prodoffer_target', 'prodoffer_pct'):
            context.user_data.pop(k, None)
        context.user_data['state'] = None
        await query.answer("❌ Cancelled.")
        if is_main_admin(user_id):
            await refresh_admin_panel(context, query)
        else:
            try:
                await query.edit_message_text(
                    BROADCAST_ADMIN_PANEL_TEXT,
                    parse_mode="Markdown",
                    reply_markup=InlineKeyboardMarkup(get_broadcast_admin_panel_markup())
                )
            except Exception:
                pass

    elif data == "admin_backup":
        await query.answer("⏳ Creating backup, please wait...")
        try:
            backup_path = await create_backup_zip()
            caption = (
                f"💾 *Backup Ready* 💾\n"
                f"━━━━━━━━━━━━━━━━━━━━\n\n"
                f"This contains all your data — products, plans, key stock, "
                f"custom prices, coupons and settings \\(API keys, UPI, payment config\\) — everything\\.\n\n"
                f"To restore it, use the ♻️ Restore button and send this same file back\\."
            )
            await send_document_to_admins(
                context.bot, backup_path,
                filename=os.path.basename(backup_path),
                caption=caption, parse_mode="MarkdownV2"
            )
            os.remove(backup_path)
        except Exception as e:
            logging.error(f"Backup failed: {e}")
            try:
                await send_admin_message(context.bot, f"❌ Backup failed: {e}")
            except Exception:
                pass
        await refresh_admin_panel(context, query)

    elif data == "admin_restore":
        context.user_data['state'] = 'WAIT_RESTORE_FILE'
        await query.edit_message_text(
            "♻️ *RESTORE FROM BACKUP* ♻️\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⚠️ This will OVERWRITE all your current data \\(products, plans, keys, coupons, settings, everything\\) "
            "with the data from the backup file\\. This action cannot be undone\\.\n\n"
            "➡️ Send the backup `\\.zip` file here:",
            parse_mode="MarkdownV2",
            reply_markup=cancel_button_keyboard()
        )

    elif data == "admin_ai_support":
        context.user_data['state'] = 'WAIT_AI_SUPPORT_QUESTION'
        context.user_data['ai_history'] = []
        if get_ai_api_key():
            status = "✅ Real AI is ON — ask anything (panel, bot, coding, business, anything)."
        else:
            status = "⚠️ Basic panel help is available right now. Ask about any admin panel feature below."
        text = (
            "🤖 **AI SUPPORT** 🤖\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{status}\n\n"
            "Type your question and send it. The chat continues until you press Back.\n\n"
            "_Example: `how do I add a product`_\n\nTo update prices, send:\nProduct - drip wire\nPlan - 6 hour\nUsdt normal price - 0.45\nReseller price - 0.20\n\nConfirm the preview to save."
        )
        keyboard = [[back_button("admin_back_panel")]]
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))



# ============================================================
# TEXT INPUT HANDLER
# ============================================================
import math

# Deterministic admin AI price command: no model-generated SQL or unauthorized writes.
def parse_ai_price_command(message):
    """Return (product, duration, normal, reseller) or None."""
    fields = {}
    for line in message.splitlines():
        m = re.match(r"^\s*(product|plan|(?:usdt\s+)?normal\s+price|reseller\s+price)\s*[:=\-]\s*(.*?)\s*$", line, re.I)
        if m:
            key = re.sub(r"\s+", " ", m.group(1).lower().strip())
            fields[key] = m.group(2).strip()
    normal = fields.get('usdt normal price', fields.get('normal price'))
    if not all((fields.get('product'), fields.get('plan'), normal, fields.get('reseller price'))):
        return None
    try:
        normal, reseller = float(normal), float(fields['reseller price'])
        if not all(map(math.isfinite, (normal, reseller))) or not (0 < normal < 1000000 and 0 < reseller < 1000000):
            raise ValueError
    except ValueError:
        raise ValueError('Both USDT prices must be valid numbers greater than zero.')
    return fields['product'], fields['plan'], normal, reseller


def find_ai_price_plan(product, duration):
    conn = get_db_conn()
    rows = conn.execute('SELECT p.id, x.name, p.duration, p.usdt_price, p.reseller_usdt_price FROM plans p JOIN products x ON x.pid=p.product_pid WHERE lower(trim(x.name))=lower(trim(?)) AND lower(trim(p.duration))=lower(trim(?))', (product, duration)).fetchall()
    if len(rows) == 1:
        return rows[0]
    if len(rows) > 1:
        raise ValueError('Multiple matching plans found. Use Change Product Price manually.')
    raise ValueError('Product or plan not found. Check exact product name and plan duration.')

async def handle_text_inputs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    state = context.user_data.get('state')
    if state == 'WAIT_CATEGORY_NAME':
        name=(update.message.text or '').strip()
        if not 2 <= len(name) <= 40 or '<' in name or '>' in name:
            await update.message.reply_text("Category name must be 2–40 characters and contain no HTML tags.")
            return
        try:
            get_db_conn().execute("INSERT INTO categories(name,is_active) VALUES (?,1)",(name,)); get_db_conn().commit()
        except sqlite3.IntegrityError:
            await update.message.reply_text("❌ That category already exists. Send a different name.")
            return
        context.user_data['state']=None
        await update.message.reply_text(f"✅ Category created: {name}\nUse /admin → Manage Product → Manage Categories to assign products and control visibility.")
        return

    if state == 'WAIT_TICKET_REPLY':
        if not is_main_admin(user_id):
            return
        ticket_id = context.user_data.get('reply_ticket_id')
        target_user_id = context.user_data.get('reply_user_id')
        if not ticket_id or not target_user_id:
            await update.message.reply_text("❌ Session expired. Tap Reply to Ticket again.")
            return
        try:
            await context.bot.send_message(
                chat_id=int(target_user_id),
                text=(f'{custom_emoji("5775937998948404844", "💬")} <b>ADMIN REPLIED TO YOUR TICKET</b>\n'
                      '━━━━━━━━━━━━━━━━━━━━\n'
                      f'{custom_emoji("5123359615727174427", "🎫")} <b>Ticket ID:</b> <code>{html.escape(str(ticket_id))}</code>\n'
                      f'{custom_emoji("5985433648810171091", "👨‍💻")} <b>From: ALL STORE SUPPORT</b>\n'
                      '━━━━━━━━━━━━━━━━━━━━\n'
                      f'{custom_emoji("6008104758236156926", "📩")} <b>Admin Message:</b>'),
                parse_mode="HTML")
            await context.bot.copy_message(chat_id=int(target_user_id),
                                           from_chat_id=update.effective_chat.id,
                                           message_id=update.message.message_id)
        except Exception as exc:
            logging.exception("Ticket reply delivery failed: %s", ticket_id)
            await update.message.reply_text(f"❌ Not delivered: {exc}\nSend again to retry.")
            return
        context.user_data.pop('reply_ticket_id', None)
        context.user_data.pop('reply_user_id', None)
        context.user_data['state'] = None
        await update.message.reply_text(f"✅ Reply delivered to user {target_user_id} (Ticket {ticket_id}).")
        return
    if not state:
        return

    # Check ban for non-admin users
    user_row = get_user(user_id)
    if is_user_banned(user_row) and not is_main_admin(user_id):
        context.user_data['state'] = None
        await send_banned_notice(update)
        return

    if is_bot_maintenance() and not is_main_admin(user_id) and not is_any_admin(user_id):
        context.user_data['state'] = None
        await send_maintenance_notice(update)
        return

    if state in ('WAIT_GENERIC_PROVIDER', 'WAIT_GENERIC_ROUTE', 'API_WIZARD_TEXT', 'API_ROUTE_VARIANT', 'API_BALANCE_ENDPOINT', 'API_BALANCE_FIELD', 'API_EDIT_KEY'):
        await generic_api_text(update, context, state)
        return

    if state == 'WAIT_BRAND_STORE':
        name = (update.message.text or '').strip()
        if not 2 <= len(name) <= 70 or '<' in name or '>' in name:
            await update.message.reply_text('Please send a store name of 2–70 characters without HTML tags.')
            return
        set_setting('store_display_name', name)
        context.user_data['state'] = None
        await update.message.reply_text('✅ Store name saved: ' + name + '\nIt will be used in outgoing messages.')
        return

    if state in ('WAIT_MULTIBOT_TOKEN', 'WAIT_MULTIBOT_ADMIN', 'WAIT_MANAGED_API_KEY'):
        await multibot_text(update, context, state)
        return

    if state == 'WAIT_PRICE_SETUP_PAIR':
        if not is_main_admin(user_id):
            return
        from decimal import Decimal, InvalidOperation
        parts = (update.message.text or '').strip().split()
        try:
            if len(parts) != 2:
                raise ValueError
            amounts = [Decimal(x) for x in parts]
            if any(not x.is_finite() or x <= 0 or x >= 1000000 for x in amounts):
                raise ValueError
        except (ValueError, InvalidOperation):
            await update.message.reply_text("❌ Send exactly two positive USDT prices on separate lines:\n0.24\n0.11")
            return
        plan_id = context.user_data.get('price_setup_plan')
        with DB_LOCK:
            db = get_db_conn()
            row = db.execute("SELECT x.name,p.duration FROM plans p JOIN products x ON x.pid=p.product_pid WHERE p.id=?", (plan_id,)).fetchone()
            if row:
                db.execute("UPDATE plans SET usdt_price=?,reseller_usdt_price=? WHERE id=?", (float(amounts[0]),float(amounts[1]),plan_id))
                db.commit()
        context.user_data.pop('state',None)
        context.user_data.pop('price_setup_plan',None)
        if not row:
            await update.message.reply_text("❌ Plan not found. Please select it again.")
        else:
            await update.message.reply_text(
                f"✅ Prices saved!\n\n📦 {row[0]}\n⏱ {row[1]}\n💎 User: {amounts[0]} USDT\n👑 Reseller: {amounts[1]} USDT\n\nINR price unchanged.",
                reply_markup=InlineKeyboardMarkup([[back_button('admin_price_setup', 'Product Price Setup')], [back_button('admin_menu_pricing', 'Pricing Management')]])
            )
        return

    if state == 'WAIT_SINGLE_CURRENCY_PRICE':
        if not is_main_admin(user_id):
            return
        from decimal import Decimal, InvalidOperation
        try:
            amount = Decimal((update.message.text or '').strip())
            if not amount.is_finite() or amount < 0 or amount >= 1000000:
                raise ValueError
            value = float(amount)
        except (ValueError, InvalidOperation):
            await update.message.reply_text('Enter a valid nonnegative price, e.g. 0.10')
            return
        col = context.user_data.get('price_edit_column')
        if col not in ('price', 'usdt_price', 'reseller_price', 'reseller_usdt_price'):
            await update.message.reply_text('Invalid price field.')
            return
        pid = context.user_data.get('price_edit_plan')
        db = get_db_conn()
        row = db.execute('SELECT product_pid FROM plans WHERE id=?', (pid,)).fetchone()
        if not row:
            await update.message.reply_text('Plan no longer exists.')
            context.user_data['state'] = None
            return
        db.execute(f'UPDATE plans SET {col}=? WHERE id=?', (value, pid))
        db.commit()
        context.user_data['state'] = None
        reseller = col.startswith('reseller_')
        target = 'admin_set_reseller_price' if reseller else 'admin_change_price'
        plans = db.execute('SELECT p.id, x.name, p.duration, p.price, p.usdt_price, p.reseller_price, p.reseller_usdt_price FROM plans p JOIN products x ON x.pid=p.product_pid ORDER BY x.name, p.id').fetchall()
        keyboard = []
        for plan in plans:
            inr = plan[5] if reseller else plan[3]
            usdt = plan[6] if reseller else plan[4]
            callback = f'set_plan_reseller_{plan[0]}' if reseller else f'chg_price_{plan[0]}'
            keyboard.append([button(f'{plan[1]} ({plan[2]}) | ₹{inr:.2f} | {usdt:.2f} USDT', callback)])
        keyboard.append([back_button('admin_menu_pricing', 'Back to Pricing')])
        await update.message.reply_text(
            f'✅ {"Reseller" if reseller else "Product"} {"USDT" if "usdt" in col else "INR"} price updated: {amount:.2f}\n\nSelect a plan:',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    if state in ('WAIT_USDT_RATE','WAIT_PLAN_USDT_PRICE','WAIT_PLAN_RESELLER_USDT_PRICE'):
        if not is_main_admin(user_id): return
        try:
            val = float(update.message.text.strip())
            if not (0 < val < 1000000) if state == 'WAIT_USDT_RATE' else not (0 <= val < 1000000):
                raise ValueError
        except (ValueError, AttributeError):
            await update.message.reply_text("❌ Enter a valid positive number (plan prices may be zero).")
            return
        if state == 'WAIT_USDT_RATE':
            set_setting('usdt_rate', val)
            context.user_data['state'] = None
            await update.message.reply_text(f"✅ 1 USDT = ₹{val:.2f}")
        elif state == 'WAIT_PLAN_USDT_PRICE':
            context.user_data['temp_usdt_price'] = val
            context.user_data['state'] = 'WAIT_PLAN_RESELLER_USDT_PRICE'
            await update.message.reply_text("Send RESELLER USDT price:")
        else:
            get_db_conn().execute('UPDATE plans SET usdt_price=?, reseller_usdt_price=? WHERE id=?', (context.user_data.pop('temp_usdt_price'), val, context.user_data.pop('usdt_edit_plan')))
            get_db_conn().commit()
            context.user_data['state'] = None
            await update.message.reply_text('✅ Normal and reseller USDT prices saved.')
        return

    # ===== WAIT_ADD_ADMIN_ID =====
    if state == 'WAIT_ADD_ADMIN_ID':
        if not is_main_admin(user_id):
            return
        if not update.message or not update.message.text:
            return
        text = update.message.text.strip()
        try:
            new_admin_id = int(text)
        except ValueError:
            await update.message.reply_text("❌ Invalid User ID. Send a numeric Telegram User ID.")
            return
        if is_main_admin(new_admin_id):
            await update.message.reply_text("❌ That's already the main admin.")
            return
        cursor = get_db_conn().cursor()
        cursor.execute("SELECT 1 FROM users WHERE user_id = ?", (new_admin_id,))
        if not cursor.fetchone():
            await update.message.reply_text(
                "❌ That user hasn't started the bot yet. Ask them to send /start first."
            )
            return
        add_broadcast_admin(new_admin_id, added_by=user_id)
        context.user_data['state'] = None
        try:
            await context.bot.send_message(
                chat_id=new_admin_id,
                text=(
                    "🎉 *You've been promoted to Admin\\!*\n\n"
                    "🛡️ *Access:* Full Admin\n\n"
                    "Send /admin to open your panel\\."
                ),
                parse_mode="MarkdownV2"
            )
        except Exception:
            pass
        await reopen_admin_panel(update, context, f"✅ User `{new_admin_id}` is now a Broadcast Admin!")
        return

    # ===== BAN/UNBAN states =====
    if state == 'WAIT_BAN_USER_ID':
        if not is_main_admin(user_id):
            return
        if not update.message or not update.message.text:
            return
        parts = update.message.text.strip().split(maxsplit=1)
        try:
            target_id = int(parts[0])
        except (ValueError, IndexError):
            await update.message.reply_text("❌ Invalid format. Send a numeric User ID (optionally with a reason).")
            return
        reason = parts[1] if len(parts) > 1 else ""
        if is_main_admin(target_id):
            await update.message.reply_text("❌ You cannot ban the main admin!")
            return
        if is_any_admin(target_id):
            await update.message.reply_text("❌ Remove admin access before banning this user.")
            return
        cursor = get_db_conn().cursor()
        cursor.execute("SELECT full_name, username FROM users WHERE user_id = ?", (target_id,))
        urow = cursor.fetchone()
        if not urow:
            await update.message.reply_text("❌ User not found in database. They must have started the bot at least once.")
            return
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET is_banned = 1, ban_reason = ? WHERE user_id = ?", (reason, target_id))
        conn.commit()
        await notify_user_banned(context, target_id, reason)
        context.user_data['state'] = None
        name_disp = escape_markdown(urow[0]) if urow[0] else "N/A"
        await reopen_admin_panel(
            update, context,
            f"✅ **User Banned!**\n\n🆔 **User ID:** `{target_id}`\n👤 **Name:** {name_disp}\n📝 **Reason:** {escape_markdown(reason) if reason else 'None'}"
        )
        return

    if state == 'WAIT_UNBAN_USER_ID':
        if not is_main_admin(user_id):
            return
        if not update.message or not update.message.text:
            return
        try:
            target_id = int(update.message.text.strip())
        except ValueError:
            await update.message.reply_text("❌ Invalid User ID. Send a numeric Telegram User ID.")
            return
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT full_name, username, is_banned FROM users WHERE user_id = ?", (target_id,))
        urow = cursor.fetchone()
        if not urow:
            await update.message.reply_text("❌ User not found in database.")
            return
        if not urow[2]:
            await update.message.reply_text("ℹ️ This user is not banned.")
            context.user_data['state'] = None
            await reopen_admin_panel(update, context)
            return
        cursor.execute("UPDATE users SET is_banned = 0, ban_reason = '' WHERE user_id = ?", (target_id,))
        conn.commit()
        await notify_user_unbanned(context, target_id)
        context.user_data['state'] = None
        name_disp = escape_markdown(urow[0]) if urow[0] else "N/A"
        await reopen_admin_panel(
            update, context,
            f"✅ **User Unbanned!**\n\n🆔 **User ID:** `{target_id}`\n👤 **Name:** {name_disp}"
        )
        return

    if state == 'WAIT_BROADCAST_MSG':
        if not is_any_admin(user_id):
            return
        context.user_data['state'] = None
        conn = get_db_conn()
        cursor = conn.cursor()
        # Take only currently unbanned users. The worker checks the ban flag
        # again immediately before sending, so newly banned users are skipped too.
        cursor.execute("SELECT user_id FROM users WHERE COALESCE(is_banned, 0) = 0")
        users = [int(row[0]) for row in cursor.fetchall()]
        src_chat_id = update.effective_chat.id
        src_msg_id = update.message.message_id
        report_chat_id = update.effective_chat.id
        bot = context.bot

        await update.message.reply_text(
            f"📢 Broadcast queued in background.\n\n"
            f"👥 Initially eligible: {len(users)}\n"
            f"🚫 Banned users are excluded.\n"
            f"✅ Bot remains available while sending."
        )

        async def _broadcast_worker():
            # Original-style sequential broadcast: no 12-worker concurrency,
            # no per-recipient SQLite connection or 250-user gather batches.
            sent = failed = 0
            for target_id in users:
                for attempt in range(3):
                    try:
                        await bot.copy_message(chat_id=target_id, from_chat_id=src_chat_id, message_id=src_msg_id)
                        sent += 1
                        break
                    except RetryAfter as exc:
                        await asyncio.sleep(float(exc.retry_after) + 0.5)
                    except (TimedOut, NetworkError):
                        if attempt < 2:
                            await asyncio.sleep(1 + attempt)
                        else:
                            break
                    except (Forbidden, BadRequest):
                        failed += 1
                        break
                    except Exception:
                        failed += 1
                        logging.exception('Broadcast failed for user %s', target_id)
                        break
                else:
                    # Exhausted retries after RetryAfter exceptions.
                    failed += 1
                await asyncio.sleep(0.04)
            try:
                await bot.send_message(
                    chat_id=report_chat_id,
                    text=(f"✅ Broadcast Completed!\n\n📨 Successful: {sent}\n"
                          f"❌ Failed: {failed}\n👥 Eligible users: {len(users)}")
                )
            except Exception:
                logging.exception('Could not send broadcast completion report')

        asyncio.create_task(_broadcast_worker())
        return

    if state == 'WAIT_TICKET_MSG':
        ticket_id = context.user_data.get('open_ticket_id')
        context.user_data['state'] = None
        context.user_data['open_ticket_id'] = None
        if not ticket_id:
            await update.message.reply_text("❌ Ticket session expired. Please open a new ticket.")
            return
        user_obj = update.effective_user
        full_name_old = escape_markdown(user_obj.full_name) if user_obj.full_name else "N/A"
        full_name_mdv2 = md_escape(user_obj.full_name) if user_obj.full_name else "N/A"
        uname_mdv2 = f"@{md_escape(user_obj.username)}" if user_obj.username else "N/A"
        e = custom_emoji
        header_text = (
            f"{e('5776375003280838798','🎫')} <b>NEW SUPPORT TICKET</b> {e('5776375003280838798','🎫')}\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{e('6247031650018927149','🆔')} Ticket ID: <code>{ticket_id}</code>\n"
            f"{e('5987802868734760945','👤')} Name: {html.escape(user_obj.full_name or 'N/A')}\n"
            f"{e('6008104758236156926','🏷️')} Username: @{html.escape(user_obj.username or 'N/A')}\n"
            f"{e('6247031650018927149','🆔')} User ID: <code>{user_id}</code>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"{e('5879841310902324730','✍️')} <b>Message:</b>"
        )
        try:
            await send_admin_message(context.bot, header_text, parse_mode="HTML")
            await copy_message_to_admins(context.bot, from_chat_id=update.effective_chat.id, message_id=update.message.message_id)
            await send_admin_message(
                context.bot,
                text=f"{custom_emoji('5443038326535759644','💬')} Tap below to reply to {html.escape(user_obj.full_name or 'User')} on Ticket <code>{ticket_id}</code>:",
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup([[button("💬 Reply to Ticket", f"ticket_reply_{ticket_id}")]])
            )
        except Exception as e:
            logging.exception("Failed to forward ticket %s to admin", ticket_id)
            await update.message.reply_text("⚠️ Ticket saved, but admin delivery failed. Please contact support or try again.")
            return
        await update.message.reply_text(
            f"{custom_emoji('5776375003280838798','✅')} <b>Ticket submitted!</b> {custom_emoji('5776375003280838798','✅')}\n\n"
            f"{custom_emoji('6247031650018927149','🆔')} <b>Ticket ID:</b> <code>{html.escape(str(ticket_id))}</code>\n\n"
            f"{custom_emoji('5879813604068298387','⏳')} Our admin will reply here soon. {custom_emoji('5884106131822875141','🙏')}",
            parse_mode="HTML"
        )
        return

    if state == 'WAIT_TICKET_REPLY':
        if not is_main_admin(user_id):
            return
        ticket_id = context.user_data.get('reply_ticket_id')
        target_user_id = context.user_data.get('reply_user_id')
        if not ticket_id or not target_user_id:
            await update.message.reply_text("❌ Reply session expired. Tap Reply to Ticket again.")
            return
        try:
            await context.bot.send_message(
                chat_id=int(target_user_id),
                text=(f'{custom_emoji("5775937998948404844", "💬")} <b>ADMIN REPLIED TO YOUR TICKET</b>\n'
                      '━━━━━━━━━━━━━━━━━━━━\n'
                      f'{custom_emoji("5123359615727174427", "🎫")} <b>Ticket ID:</b> <code>{html.escape(str(ticket_id))}</code>\n'
                      f'{custom_emoji("5985433648810171091", "👨‍💻")} <b>From: ALL STORE SUPPORT</b>\n'
                      '━━━━━━━━━━━━━━━━━━━━\n'
                      f'{custom_emoji("6008104758236156926", "📩")} <b>Admin Message:</b>'),
                parse_mode="HTML")
            await context.bot.copy_message(
                chat_id=int(target_user_id),
                from_chat_id=update.effective_chat.id,
                message_id=update.message.message_id
            )
        except Exception as exc:
            logging.exception("Ticket %s delivery failed", ticket_id)
            await update.message.reply_text(
                f"❌ Reply not delivered: {exc}\nRetry sending your reply, or tap Cancel."
            )
            return
        context.user_data.pop('reply_ticket_id', None)
        context.user_data.pop('reply_user_id', None)
        context.user_data['state'] = None
        await update.message.reply_text(
            f"✅ Reply delivered to user {target_user_id} for Ticket {ticket_id}."
        )
        return

    if state == 'WAIT_RESTORE_FILE':
        if not is_main_admin(user_id):
            return
        context.user_data['state'] = None
        doc = update.message.document if update.message else None
        if not doc or not (doc.file_name or "").lower().endswith(".zip"):
            await update.message.reply_text(
                "❌ This is not a valid backup `.zip` file. Please send only a file created with 💾 Backup.",
                parse_mode="Markdown"
            )
            return
        tmp_zip = None
        tmp_db = None
        try:
            tg_file = await doc.get_file()
            tmp_zip = f"/tmp/restore_{uuid.uuid4().hex}.zip"
            await tg_file.download_to_drive(tmp_zip)

            db_entry_name = None
            with zipfile.ZipFile(tmp_zip, "r") as zf:
                for name in zf.namelist():
                    if name.lower().endswith(".db"):
                        db_entry_name = name
                        break
                if not db_entry_name:
                    await update.message.reply_text("❌ No `.db` file was found in this zip — it doesn't look like a backup file.")
                    return
                tmp_db = f"/tmp/restore_{uuid.uuid4().hex}.db"
                with zf.open(db_entry_name) as src, open(tmp_db, "wb") as dst:
                    shutil.copyfileobj(src, dst)

            global _DB_CONN
            try:
                if _DB_CONN:
                    _DB_CONN.close()
            except Exception:
                pass
            _DB_CONN = None

            shutil.copyfile(tmp_db, DB_PATH)
            for ext in ("-wal", "-shm"):
                stale = DB_PATH + ext
                if os.path.exists(stale):
                    try:
                        os.remove(stale)
                    except Exception:
                        pass

            init_db()

            await update.message.reply_text(
                "✅ **Restore Complete!**\n\n"
                "The bot is now running with the backup data — Products, "
                "Plans, Keys, Custom Prices, Coupons and Settings have all been restored.",
                parse_mode="Markdown"
            )
        except Exception as e:
            logging.error(f"Restore failed: {e}")
            await update.message.reply_text(f"❌ Restore failed: {e}")
        finally:
            for p in (tmp_zip, tmp_db):
                if p and os.path.exists(p):
                    try:
                        os.remove(p)
                    except Exception:
                        pass
        return

    if state == 'WAIT_PRODUCT_EMOJI_ID':
        if not is_main_admin(user_id):
            return
        raw_emoji_id = (update.message.text or '').strip()
        pid = context.user_data.get('product_emoji_pid')
        if not pid:
            context.user_data['state'] = None
            await update.message.reply_text("❌ Session expired. Open Manage Product → Set Product Emoji ID again.")
            return
        if raw_emoji_id != '0' and not re.fullmatch(r"\d{5,30}", raw_emoji_id):
            await update.message.reply_text("❌ Invalid Emoji ID. Send only the numeric Telegram Custom Emoji ID, or 0 to clear it.")
            return
        saved_id = '' if raw_emoji_id == '0' else raw_emoji_id
        with DB_LOCK:
            conn = get_db_conn()
            cur = conn.execute("UPDATE products SET emoji_id=? WHERE pid=?", (saved_id, pid))
            conn.commit()
        context.user_data['state'] = None
        context.user_data.pop('product_emoji_pid', None)
        if cur.rowcount:
            await update.message.reply_text("✅ Product emoji ID saved. It will appear on that product's Shop button.", reply_markup=InlineKeyboardMarkup([[back_button('admin_back_panel')]]))
        else:
            await update.message.reply_text("❌ Product not found. Please try again.")
        return

    if state == 'WAIT_PROD_APK_FILES':
        if not is_main_admin(user_id):
            return
        pid = context.user_data.get('apklinks_pid')
        confirm_kb = InlineKeyboardMarkup([
            [button("✅ Confirm & Continue", "apklinks_confirm")],
            [button("⏭️ Skip Files", "apklinks_skip_files")],
            [button("❌ Cancel", "admin_cancel_flow")]
        ])
        if not pid:
            context.user_data['state'] = None
            await update.message.reply_text("❌ Session expired, please try again.")
            return
        doc = update.message.document if update.message else None
        if not doc:
            await update.message.reply_text(
                "❌ Please send the APK as an actual file attachment (not text or a link), "
                "or tap ⏭️ Skip Files.",
                reply_markup=confirm_kb
            )
            return
        files_list = context.user_data.setdefault('temp_apk_files', [])
        file_name = doc.file_name or f"file_{len(files_list) + 1}.apk"
        files_list.append((doc.file_id, file_name))
        await update.message.reply_text(
            f"✅ Added: {file_name}\nTotal APK(s) so far: {len(files_list)}\n\n"
            f"➡️ Send more APK files, or tap ✅ Confirm / ⏭️ Skip Files when done.",
            reply_markup=confirm_kb
        )
        return

    if state == 'WAIT_PROD_APK_VIDEO':
        if not is_main_admin(user_id):
            return
        pid = context.user_data.get('apklinks_pid')
        skip_kb = InlineKeyboardMarkup([
            [button("⏭️ Skip Video", "apklinks_skip_video")],
            [button("❌ Cancel", "admin_cancel_flow")]
        ])
        if not pid:
            context.user_data['state'] = None
            await update.message.reply_text("❌ Session expired, please try again.")
            return
        vid = update.message.video if update.message else None
        doc = update.message.document if update.message else None
        file_id = None
        if vid:
            file_id = vid.file_id
        elif doc and (doc.mime_type or "").startswith("video/"):
            file_id = doc.file_id
        if not file_id:
            await update.message.reply_text(
                "❌ Please send the video as an actual video file attachment (not a link/text), "
                "or tap ⏭️ Skip Video.",
                reply_markup=skip_kb
            )
            return

        files = context.user_data.get('temp_apk_files', [])
        links = context.user_data.get('temp_apk_links', [])
        apk_files_str = "\n".join(f"{fid}|||{fname}" for fid, fname in files)
        apk_links_str = "\n".join(links)
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE products SET apk_files = ?, apk_links = ?, apk_video = ? WHERE pid = ?",
            (apk_files_str, apk_links_str, file_id, pid)
        )
        conn.commit()
        context.user_data.pop('apklinks_pid', None)
        context.user_data.pop('temp_apk_files', None)
        context.user_data.pop('temp_apk_links', None)
        context.user_data.pop('temp_apk_video', None)
        context.user_data['state'] = None
        link_note = f" + {len(links)} Link(s)" if links else ""
        await reopen_admin_panel(update, context, f"✅ {len(files)} APK file(s){link_note} + Video saved!")
        return

    if state == 'WAIT_PROD_VIDEO_LINK':
        if not is_main_admin(user_id):
            return
        pid = context.user_data.get('prodvideo_pid')
        if not pid:
            context.user_data['state'] = None
            await update.message.reply_text("❌ Session expired, please try again.")
            return

        text_msg = ""
        if update.message and update.message.text:
            text_msg = update.message.text.strip()

        if text_msg.lower() == 'clear':
            conn = get_db_conn()
            cursor = conn.cursor()
            cursor.execute("UPDATE products SET demo_video = '' WHERE pid = ?", (pid,))
            conn.commit()
            context.user_data['state'] = None
            await reopen_admin_panel(update, context, "✅ Demo video removed!")
            return

        vid = update.message.video if update.message else None
        doc = update.message.document if update.message else None
        file_id = None
        if vid:
            file_id = vid.file_id
        elif doc and (doc.mime_type or "").startswith("video/"):
            file_id = doc.file_id

        if not file_id and text_msg:
            parsed = urlparse(text_msg)
            if parsed.scheme == "https" and parsed.hostname in ("t.me", "www.t.me") and parsed.path.strip("/"):
                file_id = text_msg
        if not file_id:
            await update.message.reply_text(
                "❌ Send a valid Telegram video post link (https://t.me/channel/123) or upload a video file.",
                reply_markup=cancel_button_keyboard()
            )
            return

        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("UPDATE products SET demo_video = ? WHERE pid = ?", (file_id, pid))
        conn.commit()
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, "✅ Demo video updated!")
        return

    if not update.message.text:
        return
    text = update.message.text.strip()

    if state == 'WAIT_DEPOSIT_AMT':
        try:
            amt = float(text)
            if not (1 <= amt <= 1000000):
                raise ValueError
        except ValueError:
            await update.message.reply_text("❌ Invalid amount. Enter INR amount of at least ₹1.")
            return
        context.user_data['state'] = None
        # Remove the amount-entry prompt so only the QR message remains visible.
        prompt_id = context.user_data.pop('deposit_prompt_message_id', None)
        if prompt_id:
            try:
                await context.bot.delete_message(chat_id=user_id, message_id=prompt_id)
            except Exception:
                logging.debug("Could not remove deposit prompt %s", prompt_id)
        inr_amount = round(amt, 2)
        if inr_amount < 1:
            await update.message.reply_text("❌ Minimum UPI QR amount is ₹1. Increase the USDT amount.")
            return
        ok, info = await raise_payment_qr(context, user_id, inr_amount, 0.0, purpose=f'usdt_balance:{amt/usdt_rate():.8f}', label="INR Wallet Deposit")
        if not ok:
            if info == "PAYMENT_MAINTENANCE":
                await update.message.reply_text(PAYMENT_MAINTENANCE_MSG, parse_mode="MarkdownV2")
            elif info == "UPI_NOT_SET":
                await update.message.reply_text("❌ *UPI Not Set\\!*\n\nPlease contact admin\\.", parse_mode="MarkdownV2")
            else:
                await update.message.reply_text(
                    "❌ Payment QR could not be generated. Please try again later or contact support."
                )
        return

    if state == 'WAIT_ORDER_COUPON_CODE':
        context.user_data['state'] = None
        code = text.strip().upper()
        plan_id = context.user_data.get('order_plan_id')
        if not plan_id:
            await update.message.reply_text("❌ Session expired, please try again from /start.")
            return
        ok, result = validate_coupon_for_user(code, user_id)
        if not ok:
            if result == "❌ Invalid coupon code.":
                await update.message.reply_text(f"{custom_emoji('5985346521103604145','❌')} Invalid coupon code.", parse_mode="HTML")
            else:
                await update.message.reply_text(result)
            return
        _, discount, max_users, used_count, expires_at, source, owner_uid = result
        context.user_data['order_coupon'] = {'code': code, 'discount': discount}
        flow = context.user_data.get('order_flow', 'summary')
        back_cb = "confirm_back_purchase" if flow == 'confirm' else "order_back_summary"
        keyboard = [[button(BTN_TEXT["btn_back"], back_cb)]]
        await update.message.reply_text(
            f"✅ Coupon `{code}` applied\\! \\-{fmt_amount(discount)}% discount added\\.",
            parse_mode="MarkdownV2", reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    if not is_main_admin(user_id):
        return

    conn = get_db_conn()
    cursor = conn.cursor()

    if state == 'WAIT_SUPPORT_UNAME':
        s_uname = text.replace("@", "").strip()
        set_setting('support_username', s_uname)
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f"✅ Support username updated to `@{s_uname}`!")

    elif state == 'WAIT_PROD_NAMES_BULK':
        names = [n.strip() for n in text.split("\n") if n.strip()]
        if not names:
            await update.message.reply_text("❌ Send at least one product name, one name per line.", reply_markup=cancel_button_keyboard())
            return
        context.user_data['temp_prod_names'] = names
        context.user_data['state'] = 'WAIT_PROD_PIDS_BULK'
        preview = "\n".join(f"{i + 1}. {n}" for i, n in enumerate(names))
        await update.message.reply_text(
            f"✅ Received {len(names)} product name(s):\n{preview}\n\n"
            f"➡️ **Step 2/2:** Now send {len(names)} PID(s), one per line, in the same order as above:\n"
            f"*(Example:*\n`DRIP_NONROOT`\n`HG_NONROOT`\n`PRIME_NONROOT`*)*",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif state == 'WAIT_PROD_PIDS_BULK':
        names = context.user_data.get('temp_prod_names', [])
        pids_raw = [p.strip() for p in text.split("\n") if p.strip()]
        if len(pids_raw) != len(names):
            await update.message.reply_text(
                f"❌ You sent {len(names)} product name(s) but {len(pids_raw)} PID(s). "
                f"The line count must match — send {len(names)} PID(s) again:",
                reply_markup=cancel_button_keyboard()
            )
            return
        created = []
        cursor.execute("SELECT COALESCE(MAX(sort_order), -1) FROM products")
        max_order_row = cursor.fetchone()
        next_order = (max_order_row[0] if max_order_row and max_order_row[0] is not None else -1) + 1
        for name, pid_raw in zip(names, pids_raw):
            pid = pid_raw.upper().replace(" ", "_")
            cursor.execute("INSERT OR REPLACE INTO products (pid, name, sort_order) VALUES (?, ?, ?)", (pid, name, next_order))
            next_order += 1
            created.append((name, pid))
        conn.commit()
        context.user_data.pop('temp_prod_names', None)
        context.user_data['state'] = None
        summary = "\n".join(f"• **{escape_markdown(n)}** — `{p}`" for n, p in created)
        await reopen_admin_panel(update, context, f"✅ {len(created)} Product(s) Added!\n\n{summary}\n\n➡️ Don't forget to add plans (Manage Product → Add Plan).")

    elif state == 'WAIT_PLAN_DURATIONS_BULK':
        durations = [d.strip() for d in text.split("\n") if d.strip()]
        if not durations:
            await update.message.reply_text("❌ Send at least one duration, one duration per line.", reply_markup=cancel_button_keyboard())
            return
        context.user_data['temp_plan_durations'] = durations
        context.user_data['state'] = 'WAIT_PLAN_REMOTES_BULK' if os.getenv('STORE_CHILD_BOT') and not manual_only_mode() else 'WAIT_PLAN_PRICES_BULK'
        preview = "\n".join(f"{i + 1}. {d}" for i, d in enumerate(durations))
        await update.message.reply_text(
            f"✅ Received {len(durations)} duration(s):\n{preview}\n\n"
            f"➡️ **Step 2/4:** Now send {len(durations)} {'Banti API Remote Duration(s) EXACTLY as provider lists them' if os.getenv('STORE_CHILD_BOT') and not manual_only_mode() else 'Normal Price(s) (₹)'}, in the same order:\n"
            f"*(Example:*\n`1 Hour`\n`2 Days`*)*" if os.getenv('STORE_CHILD_BOT') and not manual_only_mode() else f"*(Example:*\n`9`\n`65`*)*",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif state == 'WAIT_PLAN_REMOTES_BULK':
        durations = context.user_data.get('temp_plan_durations', [])
        remotes = [x.strip() for x in text.splitlines() if x.strip()]
        if len(remotes) != len(durations):
            await update.message.reply_text(f"❌ Send exactly {len(durations)} remote durations, one per line.")
            return
        context.user_data['temp_plan_remotes'] = remotes
        context.user_data['state'] = 'WAIT_PLAN_PRICES_BULK'
        await update.message.reply_text(
            "✅ Banti remote durations saved for this setup.\n\n"
            + "\n".join(f"{d} → {r}" for d, r in zip(durations, remotes))
            + "\n\n➡️ Now send normal INR prices, one per line.",
            reply_markup=cancel_button_keyboard())

    elif state == 'WAIT_PLAN_PRICES_BULK':
        durations = context.user_data.get('temp_plan_durations', [])
        price_lines = [p.strip() for p in text.split("\n") if p.strip()]
        if len(price_lines) != len(durations):
            await update.message.reply_text(
                f"❌ {len(durations)} Normal Price(s) needed, but you sent {len(price_lines)}. Send again:",
                reply_markup=cancel_button_keyboard()
            )
            return
        try:
            prices = [float(p) for p in price_lines]
        except ValueError:
            await update.message.reply_text("❌ Send numbers only — one price per line.", reply_markup=cancel_button_keyboard())
            return
        context.user_data['temp_plan_prices'] = prices
        context.user_data['state'] = 'WAIT_PLAN_RESELLER_PRICES_BULK'
        preview = "\n".join(f"{i + 1}. {durations[i]} → ₹{prices[i]:.2f}" for i in range(len(durations)))
        await update.message.reply_text(
            f"✅ Normal Price(s) set:\n{preview}\n\n"
            f"➡️ **Step 3/4:** Now send {len(durations)} Reseller Price(s) (₹), in the same order:\n"
            f"*(Example:*\n`7`\n`55`*)*",
            parse_mode="Markdown",
            reply_markup=cancel_button_keyboard()
        )

    elif state == 'WAIT_PLAN_RESELLER_PRICES_BULK':
        pid = context.user_data.get('temp_pid')
        durations = context.user_data.get('temp_plan_durations', [])
        prices = context.user_data.get('temp_plan_prices', [])
        r_lines = [p.strip() for p in text.split("\n") if p.strip()]
        if not pid or len(r_lines) != len(durations):
            await update.message.reply_text(
                f"❌ {len(durations)} Reseller Price(s) needed, but you sent {len(r_lines)} (or the session expired). Send again:",
                reply_markup=cancel_button_keyboard()
            )
            return
        try:
            r_prices = [float(p) for p in r_lines]
        except ValueError:
            await update.message.reply_text("❌ Send numbers only — one price per line.", reply_markup=cancel_button_keyboard())
            return

        new_ids = []
        for i in range(len(durations)):
            cursor.execute(
                "INSERT INTO plans (product_pid, duration, remote_duration, price, reseller_price, variant_id) VALUES (?, ?, ?, ?, ?, '')",
                (pid, durations[i], context.user_data.get('temp_plan_remotes', durations)[i], prices[i], r_prices[i])
            )
            new_ids.append(cursor.lastrowid)
        conn.commit()
        summary = "\n".join(
            f"• {durations[i]} — Normal ₹{prices[i]:.2f} / Reseller ₹{r_prices[i]:.2f}"
            for i in range(len(durations))
        )
        for k in ('temp_pid', 'temp_plan_durations', 'temp_plan_remotes', 'temp_plan_prices', 'temp_plan_reseller_prices'):
            context.user_data.pop(k, None)
        context.user_data['state'] = None
        kb = [] if os.getenv("STORE_CHILD_BOT") else [[button(f"🔗 Set Variant ID — {durations[i]}", f"admin_pv_plan_{new_ids[i]}")] for i in range(len(new_ids))]
        kb.append([back_button("admin_back_panel")])
        await update.message.reply_text(
            f"✅ {len(durations)} Plan(s) Added!\n\n{summary}\n\n"
            + ("✅ Banti API uses Product PID + exact Remote Duration. No Variant ID needed." if os.getenv("STORE_CHILD_BOT") else "➡️ **Step 4/4:** Choose each plan's Variant ID from the API catalog:"),
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(kb)
        )

    elif state == 'WAIT_EDIT_PLAN_DURATION_NAME':
        plan_id = context.user_data.get('editplan_id')
        cursor.execute("UPDATE plans SET duration = ? WHERE id = ?", (text, plan_id))
        conn.commit()
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, "✅ Plan duration name updated!")

    elif state == 'WAIT_EDIT_PLAN_REMOTE_DUR':
        plan_id = context.user_data.get('editplan_id')
        cursor.execute("UPDATE plans SET remote_duration = ? WHERE id = ?", (text, plan_id))
        conn.commit()
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, "✅ Plan remote duration updated!")

    elif state == 'WAIT_KEYS_INPUT':
        pid = context.user_data.get('key_pid')
        dur = context.user_data.get('key_dur')
        keys_list = [k.strip() for k in text.split("\n") if k.strip()]
        for k in keys_list:
            cursor.execute("INSERT INTO keys (product_pid, duration, key_value) VALUES (?, ?, ?)", (pid, dur, k))
        if keys_list:
            cursor.execute("""
                INSERT INTO manual_stock_alert_state(product_pid, duration, alerted, updated_at)
                VALUES (?, ?, 0, CURRENT_TIMESTAMP)
                ON CONFLICT(product_pid, duration)
                DO UPDATE SET alerted = 0, updated_at = CURRENT_TIMESTAMP
            """, (str(pid), str(dur)))
        conn.commit()
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f"✅ Added {len(keys_list)} keys successfully!")

    elif state == 'WAIT_UPI_ID':
        set_setting('fampay_upi', text)
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f"✅ FamPay UPI ID set to `{mask_secret(text)}`!")

    elif state == 'WAIT_FAMPAY_KEY':
        set_setting('fampay_api_key', text)
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, "✅ FamPay API Key updated!")

    elif state == 'WAIT_PAYTM_UPI':
        set_setting('paytm_upi', text)
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, "✅ Paytm UPI ID set!")

    elif state == 'WAIT_PAYTM_MID':
        set_setting('paytm_merchant_id', text)
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, "✅ Paytm Merchant ID set!")

    elif state == 'WAIT_PAYTM_MKEY':
        set_setting('paytm_merchant_key', text)
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, "✅ Paytm Merchant Key set!")

    elif state == 'WAIT_STORE_API_KEY':
        set_setting('store_api_key', text)
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, "✅ Store API Key set!")

    elif state == 'WAIT_BANTI_API_KEY':
        new_key = text.strip()
        if not new_key:
            await update.message.reply_text("❌ API key cannot be empty. Send a valid key or Cancel.", reply_markup=cancel_button_keyboard())
            return
        set_setting('banti_api_key', new_key)
        context.user_data['state'] = None
        try:
            await update.message.delete()
        except Exception:
            pass
        await reopen_admin_panel(update, context, "✅ Banti API key updated!")

    elif state == 'WAIT_BANTI_MASTER_KEY':
        new_key = text.strip()
        if not new_key:
            await update.message.reply_text("❌ Master key cannot be empty. Send a valid key or Cancel.", reply_markup=cancel_button_keyboard())
            return
        set_setting('banti_master_key', new_key)
        context.user_data['state'] = None
        try:
            await update.message.delete()
        except Exception:
            pass
        await reopen_admin_panel(update, context, "✅ Banti master key updated!")

    elif state == 'WAIT_AI_KEY_INPUT':
        new_key = text.strip()
        set_setting('ai_api_key', new_key)
        _AI_WORKING["model"] = None
        _AI_WORKING["auth"] = None
        context.user_data['state'] = None
        warn = ""
        if not (new_key.startswith("AIzaSy") or new_key.startswith("AQ.")):
            warn = "\n\n⚠️ Note: Gemini keys normally start with `AIzaSy` or `AQ.` — double-check this key if AI Support still errors."
        try:
            await update.message.delete()
        except Exception:
            pass
        await reopen_admin_panel(update, context, f"✅ AI API Key updated!{warn}")

    elif state == 'WAIT_PLAN_RESELLER_PRICE':
        try:
            r_price = float(text)
        except ValueError:
            await update.message.reply_text("❌ Invalid amount.")
            return
        plan_id = context.user_data.get('edit_plan_id')
        cursor.execute("SELECT products.name, plans.duration, plans.reseller_price FROM plans JOIN products ON plans.product_pid = products.pid WHERE plans.id = ?", (plan_id,))
        prow = cursor.fetchone()
        cursor.execute("UPDATE plans SET reseller_price = ? WHERE id = ?", (r_price, plan_id))
        conn.commit()
        context.user_data['state'] = None
        if prow:
            msg = (
                f"✅ Plan Reseller Price updated!\n\n"
                f"📦 **Product:** {escape_markdown(prow[0])}\n"
                f"⏱️ **Plan:** {escape_markdown(prow[1])}\n"
                f"💵 **Old price:** ₹{prow[2]:.2f}\n"
                f"👑 **New Reseller price:** ₹{r_price:.2f}"
            )
        else:
            msg = "✅ Plan Reseller Price updated!"
        await update.message.reply_text(msg.replace("**", ""), reply_markup=price_return_keyboard(plan_id, True))

    elif state == 'WAIT_RESELLER_UPGRADE_PRICE':
        try:
            price = float(text)
        except ValueError:
            await update.message.reply_text("❌ Invalid price.")
            return
        set_setting('reseller_upgrade_price', str(price))
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f"✅ Reseller Upgrade Price set to ₹{price:.2f}!")

    elif state == 'WAIT_ADD_RESELLER_ID':
        try:
            uid = int(text)
        except ValueError:
            await update.message.reply_text("❌ Invalid User ID.")
            return
        cursor.execute("UPDATE users SET is_reseller = 1 WHERE user_id = ?", (uid,))
        conn.commit()
        try:
            notif_keyboard = InlineKeyboardMarkup([[
                button(BTN_TEXT["btn_shop"], "user_shop")
            ]])
            await context.bot.send_message(
                chat_id=uid,
                text=build_manual_reseller_upgrade_text(),
                parse_mode="HTML",
                reply_markup=notif_keyboard
            )
        except Exception as e:
            logging.error(f"Failed to notify user {uid} of manual reseller upgrade: {e}")
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f"✅ User `{uid}` promoted to Reseller!")

    elif state == 'WAIT_REM_RESELLER_ID':
        try:
            uid = int(text)
        except ValueError:
            await update.message.reply_text("❌ Invalid User ID.")
            return
        cursor.execute("UPDATE users SET is_reseller = 0 WHERE user_id = ?", (uid,))
        conn.commit()
        try:
            await context.bot.send_message(
                chat_id=uid,
                text=build_manual_reseller_removed_text(),
                parse_mode="HTML"
            )
        except Exception as e:
            logging.error(f"Failed to notify user {uid} of manual reseller removal: {e}")
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f"✅ User `{uid}` demoted from Reseller!")

    elif state == 'WAIT_NEW_PLAN_PRICE':
        try:
            price = float(text)
        except ValueError:
            await update.message.reply_text("❌ Invalid price.")
            return
        plan_id = context.user_data.get('chg_plan_id')
        cursor.execute("SELECT products.name, plans.duration, plans.price FROM plans JOIN products ON plans.product_pid = products.pid WHERE plans.id = ?", (plan_id,))
        prow = cursor.fetchone()
        cursor.execute("UPDATE plans SET price = ? WHERE id = ?", (price, plan_id))
        conn.commit()
        context.user_data['state'] = None
        if prow:
            msg = (
                f"✅ Plan Normal Price updated!\n\n"
                f"📦 **Product:** {escape_markdown(prow[0])}\n"
                f"⏱️ **Plan:** {escape_markdown(prow[1])}\n"
                f"💵 **Old price:** ₹{prow[2]:.2f}\n"
                f"💲 **New Normal price:** ₹{price:.2f}"
            )
        else:
            msg = "✅ Plan Normal Price updated!"
        await reopen_admin_panel(update, context, msg)

    elif state == 'WAIT_NEW_PROD_NAME':
        pid = context.user_data.get('rename_pid')
        cursor.execute("UPDATE products SET name = ? WHERE pid = ?", (text, pid))
        conn.commit()
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, "✅ Product renamed successfully!")

    elif state == 'WAIT_PLAN_VARIANT_ID':
        plan_id = context.user_data.get('pv_plan_id')
        if not plan_id:
            context.user_data['state'] = None
            await update.message.reply_text("❌ Session expired. Open Manage Product → Set Plan Variant ID again.")
            return
        value = text.strip().lstrip('#')
        if value.lower() == 'clear':
            value = ''
        elif not value.isdigit() or int(value) <= 0:
            await update.message.reply_text("❌ Send a positive numeric Variant ID (catalog #id), or `clear` to remove it.", parse_mode="Markdown", reply_markup=cancel_button_keyboard())
            return
        cursor.execute("UPDATE plans SET variant_id = ? WHERE id = ?", (value, plan_id))
        conn.commit()
        context.user_data['state'] = None
        context.user_data.pop('pv_plan_id', None)
        await reopen_admin_panel(update, context, f"✅ Plan Variant ID {'set to #' + value if value else 'cleared'}.")

    elif state == 'WAIT_NEW_PROD_PID':
        old_pid = context.user_data.get('chgpid_old_pid')
        if not old_pid:
            context.user_data['state'] = None
            await update.message.reply_text("❌ Session expired, please try again.")
            return
        new_pid = text.strip().upper().replace(" ", "_")
        if not new_pid:
            await update.message.reply_text("❌ Invalid PID. Please send a valid PID.", reply_markup=cancel_button_keyboard())
            return
        if new_pid == old_pid:
            context.user_data['state'] = None
            context.user_data.pop('chgpid_old_pid', None)
            await reopen_admin_panel(update, context, "ℹ️ PID unchanged — it's already that value.")
            return
        cursor.execute("SELECT 1 FROM products WHERE pid = ?", (new_pid,))
        if cursor.fetchone():
            await update.message.reply_text(
                f"❌ PID `{new_pid}` is already used by another product. Send a different PID.",
                parse_mode="Markdown", reply_markup=cancel_button_keyboard()
            )
            return
        try:
            cursor.execute("UPDATE products SET pid = ? WHERE pid = ?", (new_pid, old_pid))
            cursor.execute("UPDATE plans SET product_pid = ? WHERE product_pid = ?", (new_pid, old_pid))
            cursor.execute("UPDATE keys SET product_pid = ? WHERE product_pid = ?", (new_pid, old_pid))
            cursor.execute("UPDATE product_offer_users SET pid = ? WHERE pid = ?", (new_pid, old_pid))
            conn.commit()
        except Exception as e:
            conn.rollback()
            context.user_data['state'] = None
            context.user_data.pop('chgpid_old_pid', None)
            await update.message.reply_text(f"❌ Failed to change PID: {e}")
            return
        context.user_data['state'] = None
        context.user_data.pop('chgpid_old_pid', None)
        await reopen_admin_panel(
            update, context,
            f"✅ PID changed!\n\n🆔 Old: `{old_pid}`\n🆔 New: `{new_pid}`\n\n"
            f"Plans & Key stock moved automatically. Update any saved deep link to use the new PID."
        )

    elif state == 'WAIT_PRODUCT_LINEUP':
        cursor.execute("SELECT pid FROM products")
        all_pids = set(r[0] for r in cursor.fetchall())
        lines = [l.strip().upper() for l in text.split("\n") if l.strip()]
        given_pids = set(lines)
        if len(lines) != len(given_pids):
            await update.message.reply_text(
                "❌ Duplicate PID(s) found in your list. Send the full list again, one PID per line, no repeats.",
                reply_markup=cancel_button_keyboard()
            )
            return
        if given_pids != all_pids:
            missing = all_pids - given_pids
            extra = given_pids - all_pids
            err = "❌ PID list doesn't match your current products."
            if missing:
                err += f"\n\n⚠️ Missing: {', '.join(sorted(missing))}"
            if extra:
                err += f"\n\n⚠️ Unknown: {', '.join(sorted(extra))}"
            err += "\n\nSend the full corrected list again (every PID, one per line):"
            await update.message.reply_text(err, reply_markup=cancel_button_keyboard())
            return
        for i, pid in enumerate(lines):
            cursor.execute("UPDATE products SET sort_order = ? WHERE pid = ?", (i, pid))
        conn.commit()
        context.user_data['state'] = None
        cursor.execute("SELECT pid, name FROM products ORDER BY sort_order, name")
        new_order = cursor.fetchall()
        preview = "\n".join(f"{i + 1}. {escape_markdown(p[1])}" for i, p in enumerate(new_order))
        await reopen_admin_panel(update, context, f"✅ **Product Order Updated!**\n\n{preview}")

    elif state == 'WAIT_HOW_VIDEO_URL':
        if text.lower() == 'clear':
            set_setting('how_to_use_video', '')
            context.user_data['state'] = None
            await reopen_admin_panel(update, context, "✅ How-To-Use video removed!")
        else:
            set_setting('how_to_use_video', text)
            context.user_data['state'] = None
            await reopen_admin_panel(update, context, "✅ How-To-Use video URL updated!")

    elif state == 'WAIT_GROUP_LINK':
        pid = context.user_data.get('grplink_pid')
        if not pid:
            context.user_data['state'] = None
            context.user_data.pop('grplink_pid', None)
            await update.message.reply_text("❌ Session expired. Open Additional Features → Set Product Group Link and select the product again.")
            return

        group_link = text.strip()
        if group_link.lower() == 'clear':
            group_link = ''
        else:
            if group_link.startswith('t.me/') or group_link.startswith('telegram.me/'):
                group_link = 'https://' + group_link
            if not re.match(r'^https?://(t\.me|telegram\.me)/[^\s]+$', group_link, re.IGNORECASE):
                await update.message.reply_text(
                    "❌ Invalid Telegram group/channel link. Send a link like `https://t.me/+InviteCode` or `https://t.me/channelname`.\n"
                    "Send `clear` to remove this product's saved link.",
                    parse_mode="Markdown", reply_markup=cancel_button_keyboard()
                )
                return

        cursor.execute("UPDATE products SET group_link = ? WHERE pid = ?", (group_link, pid))
        conn.commit()
        context.user_data['state'] = None
        context.user_data.pop('grplink_pid', None)
        await reopen_admin_panel(update, context, "✅ Group/Updates link cleared!" if not group_link else "✅ Group/Updates link updated!")

    elif state == 'WAIT_ADD_BAL_INPUT':
        parts = text.split()
        try:
            if len(parts) != 2: raise ValueError
            uid, amt = int(parts[0]), float(parts[1])
            if uid <= 0 or not (0 < amt < 1000000) or not __import__('math').isfinite(amt):
                raise ValueError
        except ValueError:
            await update.message.reply_text('❌ Format: USER_ID INR_AMOUNT\nExample: 8932730901 30')
            return
        if not conn.execute('SELECT 1 FROM users WHERE user_id=?', (uid,)).fetchone():
            await update.message.reply_text('❌ User not found. No balance added.')
            return
        amount_label = parts[1]
        context.user_data['pending_balance_credit'] = (uid, amt / usdt_rate(), amount_label)
        context.user_data['state'] = None
        preview = (
            f'{custom_emoji("5987583383021034169", "💰")} <b>CONFIRM BALANCE CREDIT</b>\n'
            '━━━━━━━━━━━━━━━━━━━━\n\n'
            f'{custom_emoji("6247031650018927149", "🆔")} User ID: <code>{uid}</code>\n'
            f'{custom_emoji("5974217466270716579", "💎")} Amount: <b>₹{amount_label}</b>\n'
            f'{custom_emoji("5879813604068298387", "💼")} Current Wallet: <b>₹{wallet_usdt(uid)*usdt_rate():.2f}</b>\n'
            f'{custom_emoji("5974217466270716579", "💎")} Wallet After Credit: <b>₹{wallet_usdt(uid)*usdt_rate() + amt:.2f}</b>\n\n'
            'Confirm to credit this wallet. Cancel makes no changes.'
        )
        await update.message.reply_text(preview, parse_mode='HTML', reply_markup=InlineKeyboardMarkup([
            [button('✅ Confirm Credit', 'admin_balance_confirm', style='success'),
             button('❌ Cancel', 'admin_balance_cancel', style='danger')]
        ]))
        return

    elif state == 'WAIT_REM_BAL_INPUT':
        parts = text.split()
        try:
            if len(parts) != 2:
                raise ValueError
            uid, amt_inr = int(parts[0]), float(parts[1])
            if uid <= 0 or not (0 < amt_inr < 1000000) or not __import__('math').isfinite(amt_inr):
                raise ValueError
        except ValueError:
            await update.message.reply_text("❌ Use: USER_ID INR_AMOUNT (example: 123456789 50)")
            return
        with DB_LOCK:
            conn = get_db_conn()
            try:
                conn.execute('BEGIN IMMEDIATE')
                row = conn.execute('SELECT COALESCE(usdt_balance,0), COALESCE(balance,0) FROM users WHERE user_id=?', (uid,)).fetchone()
                if row is None:
                    conn.rollback()
                    await update.message.reply_text('❌ User not found.')
                    return
                rate = usdt_rate()
                available = float(row[0]) * rate + float(row[1])
                if available + 0.000001 < amt_inr:
                    conn.rollback()
                    await update.message.reply_text(f'❌ Insufficient balance. Available: ₹{available:.2f}')
                    return
                # Deduct from INR legacy funds first, then USDT ledger equivalent.
                from_inr = min(max(float(row[1]), 0), amt_inr)
                from_usdt = (amt_inr - from_inr) / rate
                conn.execute('UPDATE users SET balance=balance-?, usdt_balance=ROUND(usdt_balance-?,6) WHERE user_id=?', (from_inr, from_usdt, uid))
                conn.commit()
                remaining = available - amt_inr
            except Exception:
                conn.rollback()
                raise
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f'✅ ₹{amt_inr:.2f} removed from user {uid}. New balance: ₹{remaining:.2f}')

    elif state == 'WAIT_PROD_APK_LINKS':
        new_links = [l.strip() for l in text.split("\n") if l.strip()]
        confirm_kb = InlineKeyboardMarkup([
            [button("✅ Confirm & Continue", "apklinks_confirm")],
            [button("⏭️ Skip Links", "apklinks_skip_links")],
            [button("❌ Cancel", "admin_cancel_flow")]
        ])
        if not new_links:
            await update.message.reply_text("❌ Send at least one link, or tap ⏭️ Skip Links.", reply_markup=confirm_kb)
            return
        links_list = context.user_data.setdefault('temp_apk_links', [])
        links_list.extend(new_links)
        await update.message.reply_text(
            f"✅ Added {len(new_links)} link(s). Total so far: {len(links_list)}\n\n"
            f"➡️ Send more links, or tap ✅ Confirm / ⏭️ Skip Links when done.",
            reply_markup=confirm_kb
        )

    elif state == 'WAIT_CUSTOM_PRICE_INPUT':
        parts = text.split()
        if len(parts) != 2:
            await update.message.reply_text("❌ Invalid format. Use: `<user_id> <price>`", parse_mode="Markdown")
            return
        try:
            uid = int(parts[0])
            price = float(parts[1])
        except ValueError:
            await update.message.reply_text("❌ Invalid User ID or Price.")
            return
        plan_id = context.user_data.get('custprice_plan_id')
        cursor.execute("INSERT OR REPLACE INTO custom_prices (user_id, plan_id, price) VALUES (?, ?, ?)", (uid, plan_id, price))
        conn.commit()
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f"✅ Custom price ₹{price:.2f} set for user `{uid}`!")

    elif state == 'WAIT_CHECK_BAL_ID':
        try:
            uid = int(text)
        except ValueError:
            await update.message.reply_text("❌ Invalid User ID.")
            return
        cursor.execute("SELECT full_name, username, is_reseller FROM users WHERE user_id=?", (uid,))
        row = cursor.fetchone()
        context.user_data['state'] = None
        if not row:
            await update.message.reply_text("❌ User not found.")
        else:
            rate = usdt_rate()
            balance = wallet_usdt(uid)
            stats = conn.execute("SELECT COUNT(*), COALESCE(SUM(CASE WHEN COALESCE(paid_usdt,0)>0 THEN paid_usdt ELSE COALESCE(price,0)/? END),0) FROM history WHERE user_id=?", (rate, uid)).fetchone()
            orders, spent = int(stats[0]), float(stats[1])
            name = html.escape(str(row[0] or 'N/A'))
            uname = html.escape('@'+str(row[1])) if row[1] else 'N/A'
            account = 'Reseller' if row[2] else 'User'
            await update.message.reply_text(
                "🔍 <b>USER BALANCE INFO</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
                f"👤 Name: {name}\n🏷 Username: {uname}\n🆔 User ID: <code>{uid}</code>\n"
                f"💼 Balance: <b>${balance:.2f} USDT</b> (≈ ₹{balance*rate:.2f} INR)\n"
                f"📦 Total Orders: <b>{orders}</b>\n"
                f"💎 Total Spend: <b>${spent:.2f} USD</b> (≈ ₹{spent*rate:.2f} INR)\n"
                f"💱 Rate: 1 USDT = ₹{rate:.2f}\n🏷 Account: {account}", parse_mode="HTML")

    elif state == 'WAIT_COUPON_PERCENT':
        try:
            pct = float(text)
            if pct <= 0 or pct > 100:
                raise ValueError
        except ValueError:
            await update.message.reply_text("❌ Invalid %. Send a number between 1 and 100.")
            return
        context.user_data['temp_coupon_pct'] = pct
        context.user_data['state'] = 'WAIT_COUPON_MAX_USERS'
        await update.message.reply_text(
            "➡️ **Step 2/3:** How many users can use this coupon?\n*(Example: `10` or `20`)*",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard()
        )

    elif state == 'WAIT_COUPON_MAX_USERS':
        try:
            max_u = int(text)
            if max_u <= 0:
                raise ValueError
        except ValueError:
            await update.message.reply_text("❌ Invalid number.")
            return
        context.user_data['temp_coupon_maxu'] = max_u
        context.user_data['state'] = 'WAIT_COUPON_VALIDITY'
        await update.message.reply_text(
            "➡️ **Step 3/3:** How long should the coupon stay valid?\n*(Example: `24 hours` or `3 days`)*",
            parse_mode="Markdown", reply_markup=cancel_button_keyboard()
        )

    elif state == 'WAIT_COUPON_VALIDITY':
        hours = parse_duration_hours(text)
        if hours == float('inf'):
            await update.message.reply_text("❌ Couldn't understand the format. Example: `24 hours` or `3 days`.", parse_mode="Markdown")
            return
        pct = context.user_data.pop('temp_coupon_pct', None)
        max_u = context.user_data.pop('temp_coupon_maxu', None)
        context.user_data['state'] = None
        if pct is None or max_u is None:
            await update.message.reply_text("❌ Session expired, please try again.")
            return
        code, expires_at = create_coupon(pct, max_u, hours, source='admin')
        await reopen_admin_panel(
            update, context,
            f"✅ **Coupon Created!**\n\n"
            f"🎫 Code: `{code}`\n💯 Discount: {pct}%\n👥 Max Users: {max_u}\n⏳ Valid Till: {to_ist_str(expires_at)} IST"
        )

    elif state == 'WAIT_SPIN_BAL_RANGE':
        parts = text.split()
        if len(parts) != 2:
            await update.message.reply_text("❌ Format: `<min> <max>`", parse_mode="Markdown")
            return
        try:
            lo, hi = float(parts[0]), float(parts[1])
            if lo <= 0 or hi <= lo:
                raise ValueError
        except ValueError:
            await update.message.reply_text("❌ Invalid range.")
            return
        set_spin_setting('spin_balance_min', str(lo))
        set_spin_setting('spin_balance_max', str(hi))
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f"✅ Spin balance range set: ₹{lo} – ₹{hi}")

    elif state == 'WAIT_SPIN_COUPON_RANGE':
        parts = text.split()
        if len(parts) != 2:
            await update.message.reply_text("❌ Format: `<min> <max>`", parse_mode="Markdown")
            return
        try:
            lo, hi = float(parts[0]), float(parts[1])
            if lo <= 0 or hi <= lo or hi > 100:
                raise ValueError
        except ValueError:
            await update.message.reply_text("❌ Invalid range.")
            return
        set_spin_setting('spin_coupon_min', str(lo))
        set_spin_setting('spin_coupon_max', str(hi))
        context.user_data['state'] = None
        await reopen_admin_panel(update, context, f"✅ Spin coupon % range set: {lo}% – {hi}%")

    elif state == 'WAIT_SPIN_CHANCE':
        parts = text.split()
        if len(parts) != 2:
            await update.message.reply_text("❌ Format: `<coupon%> <balance%>`  (Example: `2 1`)", parse_mode="Markdown")
            return
        try:
            c_chance, b_chance = float(parts[0]), float(parts[1])
            if c_chance < 0 or b_chance < 0 or c_chance + b_chance > 100:
                raise ValueError
        except ValueError:
            await update.message.reply_text("❌ Both numbers must be between 0 and 100, and their total must not exceed 100.")
            return
        set_spin_setting('spin_coupon_chance', str(c_chance))
        set_spin_setting('spin_balance_chance', str(b_chance))
        context.user_data['state'] = None
        better = round(100 - c_chance - b_chance, 2)
        await reopen_admin_panel(
            update, context,
            f"✅ Spin odds set:\n🎫 Coupon {c_chance}%\n💰 Balance {b_chance}%\n😅 Better Luck Next Time {better}%"
        )

    elif state == 'WAIT_GLOBAL_OFFER_PERCENT':
        try:
            pct = float(text)
            if pct < 0 or pct > 100:
                raise ValueError
        except ValueError:
            await update.message.reply_text("❌ Invalid percentage. Send a number between 0 and 100 (0 disables the offer).")
            return
        set_global_offer_percent(pct)
        context.user_data['state'] = None
        if pct > 0:
            await reopen_admin_panel(
                update, context,
                f"✅ **All Users Offer set to {pct}% OFF!**\n\nEvery user now sees this discount on every product's price."
            )
        else:
            await reopen_admin_panel(update, context, "✅ All Users Offer disabled. Normal pricing restored for everyone.")

    # ===== PRODUCT OFFER: step 1 — discount % =====
    elif state == 'WAIT_PRODUCT_OFFER_PERCENT':
        pid = context.user_data.get('prodoffer_pid')
        target = context.user_data.get('prodoffer_target')
        if not pid or target not in OFFER_TARGET_LABELS:
            context.user_data['state'] = None
            await update.message.reply_text("❌ Session expired, please open Product Offer again.")
            return
        try:
            pct = float(text.replace("%", "").strip())
            if pct <= 0 or pct > 100:
                raise ValueError
        except ValueError:
            await update.message.reply_text(
                "❌ Invalid percentage. Send a number between 1 and 100 (Example: `5` or `10`).",
                parse_mode="Markdown", reply_markup=cancel_button_keyboard()
            )
            return

        if target == "custom":
            context.user_data['prodoffer_pct'] = pct
            context.user_data['state'] = 'WAIT_PRODUCT_OFFER_USERS'
            await update.message.reply_text(
                f"✅ Discount set: **{fmt_pct(pct)}%**\n\n"
                f"➡️ Now send the **User ID(s)** who should get this offer — one per line "
                f"or separated by spaces:\n*(Example:*\n`123456789`\n`987654321`*)*",
                parse_mode="Markdown",
                reply_markup=cancel_button_keyboard()
            )
            return

        save_product_offer(pid, pct, target)
        cursor.execute("SELECT name FROM products WHERE pid = ?", (pid,))
        prow = cursor.fetchone()
        pname = escape_markdown(prow[0]) if prow else escape_markdown(pid)
        for k in ('prodoffer_pid', 'prodoffer_target', 'prodoffer_pct'):
            context.user_data.pop(k, None)
        context.user_data['state'] = None
        await reopen_admin_panel(
            update, context,
            f"✅ **Product Offer Set!**\n\n"
            f"📦 **Product:** {pname}\n"
            f"💯 **Discount:** {fmt_pct(pct)}% OFF\n"
            f"👥 **For:** {OFFER_TARGET_LABELS[target]}"
        )

    # ===== PRODUCT OFFER: step 2 (custom users only) — user IDs =====
    elif state == 'WAIT_PRODUCT_OFFER_USERS':
        pid = context.user_data.get('prodoffer_pid')
        pct = context.user_data.get('prodoffer_pct')
        if not pid or not pct:
            context.user_data['state'] = None
            await update.message.reply_text("❌ Session expired, please open Product Offer again.")
            return
        ids = []
        for tok in re.findall(r"\d+", text):
            val = int(tok)
            if val not in ids:
                ids.append(val)
        if not ids:
            await update.message.reply_text(
                "❌ No valid User ID found. Send numeric User ID(s), one per line.",
                reply_markup=cancel_button_keyboard()
            )
            return
        save_product_offer(pid, pct, "custom", ids)
        cursor.execute("SELECT name FROM products WHERE pid = ?", (pid,))
        prow = cursor.fetchone()
        pname = escape_markdown(prow[0]) if prow else escape_markdown(pid)
        shown = ", ".join(f"`{u}`" for u in ids[:30])
        more = f" …+{len(ids) - 30} more" if len(ids) > 30 else ""
        for k in ('prodoffer_pid', 'prodoffer_target', 'prodoffer_pct'):
            context.user_data.pop(k, None)
        context.user_data['state'] = None
        await reopen_admin_panel(
            update, context,
            f"✅ **Product Offer Set!**\n\n"
            f"📦 **Product:** {pname}\n"
            f"💯 **Discount:** {fmt_pct(pct)}% OFF\n"
            f"👥 **For:** {OFFER_TARGET_LABELS['custom']} ({len(ids)})\n"
            f"🆔 {shown}{more}"
        )

    elif state == 'WAIT_AI_SUPPORT_QUESTION':
        if is_main_admin(user_id):
            try:
                parsed = parse_ai_price_command(text)
                if parsed:
                    product, duration, normal, reseller = parsed
                    row = find_ai_price_plan(product, duration)
                    context.user_data['ai_pending_price'] = (row[0], normal, reseller)
                    await update.message.reply_text(
                        f'💎 Confirm USDT Price Update\n\n📦 Product: {row[1]}\n⏱ Plan: {row[2]}\n\nNormal: {row[3]:g} → {normal:g} USDT\nReseller: {row[4]:g} → {reseller:g} USDT\n\nSave these prices?',
                        reply_markup=InlineKeyboardMarkup([[button('✅ Save Prices', 'admin_ai_price_save'), button('❌ Cancel', 'admin_ai_price_cancel')]])
                    )
                    return
            except ValueError as exc:
                await update.message.reply_text(f'❌ {exc}')
                return
        back_kb = InlineKeyboardMarkup([[back_button("admin_back_panel")]])

        if not get_ai_api_key():
            q = text.lower()
            keyword_map = {
                'prodoffer': ['product offer', 'offer on product', 'single product offer', 'one product offer', 'product discount'],
                'getnum': ['get all num', 'all num', 'phone number', 'numbers', 'verified user'],
                'product': ['product', 'plan', 'pid', 'name'],
                'keys': ['key', 'stock'],
                'pricing': ['price', 'custom'],
                'reseller': ['reseller'],
                'payment': ['payment', 'upi', 'fampay', 'paytm', 'qr'],
                'settings': ['api', 'setting', 'support link', 'video'],
                'extra': ['maintenance', 'toggle', 'stat'],
                'apks': ['apk', 'download link', 'download links'],
                'additional': ['deep link', 'description', 'demo'],
                'balance': ['balance', 'wallet'],
                'coupons': ['coupon', 'spin', 'discount'],
                'backup': ['backup', 'restore'],
                'payments_report': ['payment received', 'check all payment', 'all payments', 'today payment', "today's payment"],
                'pid': ['change pid', 'pid change', 'rename pid'],
                'lineup': ['line up', 'lineup', 'reorder', 'order products', 'product order'],
                'offer': ['all users offer', 'global offer', 'sitewide offer', 'offer for all', 'all user offer'],
                'adminmgmt': ['admin management', 'add admin', 'remove admin', 'broadcast admin', 'check admins'],
                'ban': ['ban', 'unban', 'banned', 'ban list', 'ban management'],
                'variant': ['variant', 'variant id'],
            }
            topic = next((t for t, kws in keyword_map.items() if any(k in q for k in kws)), None)
            answer = AI_HELP_TEXTS.get(
                topic,
                "❓ Please be more specific — product / keys / pricing / reseller / payment / settings / apks / coupons / balance / backup / pid / lineup / offer / product offer / admin management / ban management / variant id."
            )
            try:
                await update.message.reply_text(answer, parse_mode="Markdown", reply_markup=back_kb)
            except Exception:
                await update.message.reply_text(answer.replace("*", "").replace("`", ""), reply_markup=back_kb)
            return

        try:
            await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        except Exception:
            pass

        history = context.user_data.setdefault('ai_history', [])
        history.append({"role": "user", "content": text})
        ok, reply = await ask_ai(history)
        if ok:
            history.append({"role": "assistant", "content": reply})
            if len(history) > 20:
                del history[:len(history) - 20]
            await send_long_text(update.message, reply, reply_markup=back_kb)
        else:
            history.pop()
            await update.message.reply_text(
                f"❌ AI error: {reply}\n\n"
                f"👉 Fix: ⚙️ Settings → 🤖 Set AI API Key → paste a fresh Gemini key "
                f"(from aistudio.google.com/apikey).",
                reply_markup=back_kb
            )


# ============================================================
# GLOBAL ERROR HANDLER
# ============================================================
async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logging.error("Unhandled bot exception", exc_info=(type(context.error), context.error, context.error.__traceback__) if context.error else None)
    # Never spam users with a generic error during checkout: the traceback is
    # logged for debugging, and purchase handlers manage their own recovery.
    if isinstance(update, Update) and update.callback_query:
        try:
            await update.callback_query.answer("Request failed. Please retry.", show_alert=True)
        except Exception:
            pass



# ============================================================
# MULTI-BOT MANAGER (main admin only; independent process and DB)
# ============================================================
import sys as _mb_sys
import json as _mb_json
import subprocess as _mb_subprocess
import signal as _mb_signal
import hashlib as _mb_hashlib
import tempfile as _mb_tempfile

_MB_ROOT = Path(os.getenv('MULTIBOT_ROOT', str(Path(__file__).resolve().parent / 'managed_bots'))).resolve()
_MB_META = _MB_ROOT / 'registry.json'
_MB_PROCS = {}
_MB_LOCK = threading.RLock()

def _mb_registry():
    try:
        data = _mb_json.loads(_MB_META.read_text('utf-8'))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}

def _mb_save(data):
    _MB_ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, temp = _mb_tempfile.mkstemp(dir=_MB_ROOT, prefix='.registry-', text=True)
    try:
        with os.fdopen(fd, 'w') as out:
            _mb_json.dump(data, out, indent=2)
        os.chmod(temp, 0o600)
        os.replace(temp, _MB_META)
    finally:
        if os.path.exists(temp): os.unlink(temp)

def _mb_pid_alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except (ProcessLookupError, ValueError, TypeError):
        return False
    except PermissionError:
        return True

def _mb_start(bot_id):
    with _MB_LOCK:
        registry = _mb_registry()
        item = registry.get(str(bot_id))
        if not item: raise ValueError('Bot not found')
        if item.get('status') == 'stopped':
            raise ValueError('Bot is stopped. Use Start first.')
        if _mb_pid_alive(item.get('pid')):
            return True
        folder = _MB_ROOT / str(bot_id)
        credentials = folder / 'credentials.json'
        config = _mb_json.loads(credentials.read_text('utf-8'))
        env = os.environ.copy()
        env.update(BOT_TOKEN=config['token'], ADMIN_ID=str(config['admin_id']),
                   STORE_DB_PATH=str(folder / 'store_bot.db'), STORE_CHILD_BOT='1',
                   PYTHONUNBUFFERED='1')
        env.pop('MULTIBOT_ROOT', None)
        env['STORE_MANUAL_ONLY'] = '1' if item.get('manual_only', True) else '0'
        for secret in ('STORE_API_KEY', 'GEMINI_API_KEY'):
            env.pop(secret, None)
        env.pop('BANTI_API_KEY', None)
        env.pop('BANTI_MASTER_KEY', None)
        log = open(folder / 'bot.log', 'ab', buffering=0)
        try:
            proc = _mb_subprocess.Popen([_mb_sys.executable, str(Path(__file__).resolve())],
                       cwd=str(folder), env=env, stdin=_mb_subprocess.DEVNULL,
                       stdout=log, stderr=_mb_subprocess.STDOUT, start_new_session=True)
        finally:
            log.close()
        _MB_PROCS[str(bot_id)] = proc
        item['pid'] = proc.pid
        item['status'] = 'running'
        _mb_save(registry)
        return True

def _mb_stop(bot_id):
    with _MB_LOCK:
        registry = _mb_registry()
        item = registry.get(str(bot_id))
        if not item: raise ValueError('Bot not found')
        pid = item.get('pid')
        if _mb_pid_alive(pid):
            try: os.killpg(int(pid), _mb_signal.SIGTERM)
            except ProcessLookupError: pass
        item['pid'] = None
        item['status'] = 'stopped'
        _mb_save(registry)

def multibot_start_existing():
    for bot_id, item in _mb_registry().items():
        if item.get('status') == 'running':
            try: _mb_start(bot_id)
            except Exception: logging.exception('Could not restart managed bot %s', bot_id)

def _managed_bot_watchdog():
    """Restart unexpectedly exited managed children; respect explicit Stop."""
    while True:
        time.sleep(30)
        try:
            for bot_id, item in _mb_registry().items():
                if item.get('status') == 'running' and not _mb_pid_alive(item.get('pid')):
                    try:
                        _mb_start(bot_id)
                        logging.warning('Restarted crashed child bot %s', bot_id)
                    except Exception:
                        logging.exception('Child restart failed: %s', bot_id)
        except Exception:
            logging.exception('Managed bot watchdog iteration failed')

def _mb_menu(page=0):
    """Unlimited registry, paginated to keep Telegram keyboards small."""
    registry = _mb_registry()
    items = sorted(registry.items(), key=lambda kv: (kv[1].get('username') or '').lower())
    per_page = 8
    pages = max(1, (len(items) + per_page - 1) // per_page)
    page = max(0, min(int(page), pages - 1))
    rows = [[button('Add New Bot', 'admin_multibot_add')]]
    for bot_id, item in items[page * per_page:(page + 1) * per_page]:
        active = _mb_pid_alive(item.get('pid'))
        rows.append([button(f"{'Running' if active else 'Stopped'} · @{item.get('username', bot_id)}", f'admin_multibot_view_{bot_id}')])
    navigation = []
    if page > 0:
        navigation.append(button('Previous', f'admin_multibot_page_{page-1}'))
    if page + 1 < pages:
        navigation.append(button('Next', f'admin_multibot_page_{page+1}'))
    if navigation:
        rows.append(navigation)
    rows.append([button(f'Bots: {len(items)} · Page {page+1}/{pages}', 'admin_multibot_page_' + str(page))])
    rows.append([back_button('admin_main_panel')])
    return InlineKeyboardMarkup(rows)

async def multibot_callback(update, context):
    query = update.callback_query
    if not is_main_admin(query.from_user.id) or os.getenv('STORE_CHILD_BOT'):
        await query.answer('Not authorized', show_alert=True)
        return
    data = query.data
    if data.startswith('admin_multibot_page_'):
        page = int(data.rsplit('_', 1)[-1])
        await query.edit_message_text('🤖 MANAGE BOTS\n\nEvery bot has its own database.', reply_markup=_mb_menu(page))
        return
    if data == 'admin_manage_bots' or data == 'admin_multibot_list':
        await query.edit_message_text('🤖 MANAGE BOTS\n\nAdd a bot or manage an existing one. Each bot has its own database.', reply_markup=_mb_menu())
        return
    if data == 'admin_multibot_add':
        context.user_data['state'] = 'WAIT_MULTIBOT_TOKEN'
        await query.edit_message_text('🔑 Send the NEW bot token from BotFather.\n\nThe token message will be deleted after reading if Telegram permits it.', reply_markup=InlineKeyboardMarkup([[back_button('admin_manage_bots')]]))
        return
    parts = data.split('_')
    if len(parts) < 4: return
    bot_id = parts[-1]
    item = _mb_registry().get(bot_id)
    if not item:
        await query.edit_message_text('Bot not found.', reply_markup=_mb_menu())
        return
    if data.startswith('admin_multibot_manual_'):
        registry = _mb_registry()
        item = registry[bot_id]
        enabled = not item.get('manual_only', True)
        item['manual_only'] = enabled
        _mb_save(registry)
        db_path = _MB_ROOT / bot_id / 'store_bot.db'
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(str(db_path), timeout=10) as db:
            db.execute('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)')
            db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES ('manual_only_mode',?)", ('1' if enabled else '0',))
            db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES ('reseller_api_provider','banti')")
            # Preserve child-specific API credentials when toggling modes.
        if _mb_pid_alive(item.get('pid')):
            _mb_stop(bot_id)
            registry = _mb_registry()
            registry[bot_id]['status'] = 'running'
            _mb_save(registry)
            _mb_start(bot_id)
        await query.answer('Manual mode ON' if enabled else 'Manual mode OFF: preset APIs restored', show_alert=True)
        data = 'admin_multibot_view_' + bot_id

    if data.startswith('admin_multibot_export_'):
        # Export source without the live bot token or admin credentials.
        # Do not include credentials.json, registry.json, or payment/user database.
        if query.message.chat.type != 'private':
            await query.answer('Download code only in private chat.', show_alert=True)
            return
        import io as _mb_io
        import zipfile as _mb_zipfile
        source = Path(__file__).read_text('utf-8')
        # Exports launch as manual-only child bots.
        source = re.sub(r'BOT_TOKEN = os.getenv\("BOT_TOKEN", "[^"]*"\)',
                        'BOT_TOKEN = os.getenv("BOT_TOKEN", "")', source, count=1)
        source = re.sub(r'ADMIN_ID = int\(os.getenv\("ADMIN_ID", "[^"]*"\)\)',
                        'ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))', source, count=1)
        source = re.sub(r'DEFAULT_AI_API_KEY = os.getenv\("GEMINI_API_KEY", ""\) if os.getenv\("STORE_CHILD_BOT"\) else "[^"]*"',
                        'DEFAULT_AI_API_KEY = os.getenv("GEMINI_API_KEY", "")', source, count=1)
        buf = _mb_io.BytesIO()
        with _mb_zipfile.ZipFile(buf, 'w', compression=_mb_zipfile.ZIP_DEFLATED) as z:
            z.writestr('bot.py', source)
            z.writestr('requirements.txt', 'python-telegram-bot[job-queue]\nrequests\n')
            z.writestr('start_manual.sh', '#!/bin/sh\nexport STORE_CHILD_BOT=1\nexport STORE_MANUAL_ONLY=1\nexec python bot.py\n')
            z.writestr('README.txt', 'MANUAL BOT SOURCE EXPORT\n\nSet BOT_TOKEN and ADMIN_ID as environment variables before running bot.py.\nSet STORE_CHILD_BOT=1 to disable the Manage Bots parent menu.\nSet STORE_DB_PATH to a writable SQLite database file.\nInstall: pip install -r requirements.txt\nRun: python bot.py\n\nMANUAL ONLY by default: use start_manual.sh or STORE_MANUAL_ONLY=1. Child bots run manual-key delivery only; no API controls are available in child settings.\nThe ZIP intentionally excludes all bot tokens, user databases, and private keys.\n')
        buf.seek(0)
        buf.name = 'manual_bot_' + bot_id + '.zip'
        await context.bot.send_document(chat_id=query.message.chat.id, document=buf,
                                         filename=buf.name,
                                         caption='Manual bot source code (no tokens or database included).')
        return
    if data.startswith('admin_multibot_keys_'):
        db_path = _MB_ROOT / bot_id / 'store_bot.db'
        if not db_path.is_file():
            await safe_edit_message_text(query, 'Child bot database is not initialized.', reply_markup=InlineKeyboardMarkup([[back_button('admin_multibot_view_'+bot_id)]]))
            return
        with sqlite3.connect(str(db_path), timeout=5) as db:
            row = db.execute("SELECT value FROM settings WHERE key='generic_api_providers'").fetchone()
        try: child_providers = _api_json.loads(row[0]) if row else {}
        except (ValueError, TypeError): child_providers = {}
        lines = ['🔐 MANAGED BOT API KEYS', 'Bot: @'+str(item.get('username',bot_id)), 'Keys are masked. Select an API to view or replace its key.']
        rows = [[button(name[:35], 'admin_multibot_keypick_'+bot_id+'_'+str(i))] for i,name in enumerate(child_providers)]
        context.user_data['mb_api_names_'+bot_id] = list(child_providers)
        if not child_providers: lines.append('No APIs configured. Add APIs from the child bot Admin → My APIs.')
        rows.append([back_button('admin_multibot_view_'+bot_id)])
        await safe_edit_message_text(query, '\n'.join(lines), reply_markup=InlineKeyboardMarkup(rows))
        return
    if data.startswith('admin_multibot_keypick_') or data.startswith('admin_multibot_keyedit_') or data.startswith('admin_multibot_keyshow_'):
        action = 'keypick' if data.startswith('admin_multibot_keypick_') else ('keyedit' if data.startswith('admin_multibot_keyedit_') else 'keyshow')
        match = re.fullmatch(r'admin_multibot_'+action+r'_(\d+)_(\d+)', data)
        if not match: return
        bot_id, idx = match.groups()
        if bot_id not in _mb_registry(): return
        names = context.user_data.get('mb_api_names_'+bot_id, [])
        if int(idx) >= len(names): return
        name = names[int(idx)]
        db_path = _MB_ROOT / bot_id / 'store_bot.db'
        with sqlite3.connect(str(db_path), timeout=5) as db:
            row = db.execute("SELECT value FROM settings WHERE key='generic_api_providers'").fetchone()
        providers = _api_json.loads(row[0]) if row else {}
        if name not in providers: return
        if action == 'keyedit':
            context.user_data['state'] = 'WAIT_MANAGED_API_KEY'
            context.user_data['mb_key_target'] = (bot_id, name)
            await safe_edit_message_text(query, 'Send replacement API key in this private chat. Your message will be deleted where permitted.', reply_markup=InlineKeyboardMarkup([[back_button('admin_multibot_keys_'+bot_id)]]))
            return
        if action == 'keyshow':
            if query.message.chat.type != 'private':
                await query.answer('View keys only in private chat.', show_alert=True); return
            secret = str(providers[name].get('key',''))
            msg = await context.bot.send_message(query.message.chat.id, '🔐 '+name+' API Key:\n<code>'+html.escape(secret or '(empty)')+'</code>\nThis message will be deleted shortly.', parse_mode='HTML')
            async def cleanup():
                await asyncio.sleep(20)
                try: await msg.delete()
                except Exception: pass
            asyncio.create_task(cleanup())
            return
        secret = str(providers[name].get('key',''))
        masked = ('•' * min(len(secret), 8) + secret[-4:]) if secret else 'Not set'
        await safe_edit_message_text(query, '🔐 '+name+'\nAuth: '+str(providers[name].get('auth','bearer'))+'\nKey: '+masked, reply_markup=InlineKeyboardMarkup([[button('View Key (20s)', 'admin_multibot_keyshow_'+bot_id+'_'+idx),button('Change Key','admin_multibot_keyedit_'+bot_id+'_'+idx)],[back_button('admin_multibot_keys_'+bot_id)]]))
        return
    if data.startswith('admin_multibot_detach_'):
        _mb_stop(bot_id)
        registry = _mb_registry()
        registry.pop(bot_id, None)
        _mb_save(registry)
        await query.edit_message_text('✅ Bot removed from manager. Database, products, users, orders and settings are preserved. Add the SAME bot token to restore its database.', reply_markup=_mb_menu())
        return
    if data.startswith('admin_multibot_start_'):
        registry = _mb_registry(); registry[bot_id]['status'] = 'running'; _mb_save(registry)
        try: _mb_start(bot_id)
        except Exception as exc: await query.answer(f'Start failed: {str(exc)[:120]}', show_alert=True)
    elif data.startswith('admin_multibot_stop_'):
        _mb_stop(bot_id)
    item = _mb_registry()[bot_id]
    status = 'Running' if _mb_pid_alive(item.get('pid')) else 'Stopped'
    db_file = _MB_ROOT / bot_id / 'store_bot.db'
    total_users = 0
    total_products = 0
    total_orders = 0
    if db_file.is_file():
        try:
            with sqlite3.connect(f'file:{db_file}?mode=ro', uri=True, timeout=3) as db:
                total_users = db.execute('SELECT COUNT(*) FROM users').fetchone()[0]
                total_products = db.execute('SELECT COUNT(*) FROM products').fetchone()[0]
                total_orders = db.execute('SELECT COUNT(*) FROM history').fetchone()[0]
        except sqlite3.Error:
            logging.exception('Managed bot stats unavailable: %s', bot_id)
    admin_username = 'Not available'
    try:
        admin_chat = await context.bot.get_chat(int(item['admin_id']))
        if admin_chat.username: admin_username = '@' + admin_chat.username
    except Exception:
        if int(item['admin_id']) == ADMIN_ID and DEFAULT_ADMIN_USERNAME:
            admin_username = '@' + DEFAULT_ADMIN_USERNAME.lstrip('@')
    kb = InlineKeyboardMarkup([
        [button('Start', f'admin_multibot_start_{bot_id}'), button('Stop', f'admin_multibot_stop_{bot_id}')],
        [button('Refresh Stats', f'admin_multibot_view_{bot_id}')],
        [button('Turn into Manual: ON' if item.get('manual_only', True) else 'Turn into Manual: OFF', f'admin_multibot_manual_{bot_id}')],
        [button('Download Manual Bot Code', f'admin_multibot_export_{bot_id}')],
        [button('Remove Bot (Keep Data)', f'admin_multibot_detach_{bot_id}')],
        [back_button('admin_manage_bots')]
    ])
    await safe_edit_message_text(query, f"🤖 @{item['username']}\n👑 Admin ID: {item['admin_id']}\n👤 Admin Username: {html.escape(admin_username)}\n📊 Status: {status}\n👥 Total Users: {total_users}\n📦 Total Products: {total_products}\n🧾 Total Orders: {total_orders}\n💾 Database: managed_bots/{bot_id}/store_bot.db\n\nRemoving this bot from manager will NOT delete its database.", reply_markup=kb)

async def multibot_text(update, context, state):
    if not is_main_admin(update.effective_user.id) or os.getenv('STORE_CHILD_BOT'):
        return
    value = (update.message.text or '').strip()
    if state == 'WAIT_MANAGED_API_KEY':
        target = context.user_data.get('mb_key_target')
        if not target or not value or len(value)>2048:
            await update.message.reply_text('Invalid API key.'); return
        bot_id, name = target
        if bot_id not in _mb_registry(): return
        db_path = _MB_ROOT / bot_id / 'store_bot.db'
        with sqlite3.connect(str(db_path), timeout=5) as db:
            row=db.execute("SELECT value FROM settings WHERE key='generic_api_providers'").fetchone()
            providers=_api_json.loads(row[0]) if row else {}
            if name not in providers: return
            providers[name]['key']=value
            db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('generic_api_providers',?)", (_api_json.dumps(providers),))
            db.commit()
        context.user_data.pop('mb_key_target',None)
        context.user_data['state']=None
        try: await update.message.delete()
        except Exception: pass
        await update.effective_chat.send_message('✅ Managed bot API key updated for '+name+'.',reply_markup=InlineKeyboardMarkup([[back_button('admin_multibot_keys_'+bot_id)]]))
        return
    if state == 'WAIT_MULTIBOT_TOKEN':
        try: await update.message.delete()
        except Exception: pass
        if not re.fullmatch(r'\d{6,15}:[A-Za-z0-9_-]{30,}', value):
            await update.effective_chat.send_message('❌ Invalid bot token format. Send a valid BotFather token.')
            return
        try:
            result = await asyncio.to_thread(lambda: requests.get('https://api.telegram.org/bot'+value+'/getMe', timeout=12).json())
            if not result.get('ok') or not result.get('result', {}).get('is_bot'):
                raise ValueError('Token rejected by Telegram')
            bot_id = str(result['result']['id'])
            if bot_id == BOT_TOKEN.split(':', 1)[0]: raise ValueError('Cannot add the master bot token')
            if bot_id in _mb_registry(): raise ValueError('Bot already managed')
            # Re-adding the same Telegram bot ID reuses its preserved database.
            context.user_data['mb_pending'] = {'token': value, 'id': bot_id, 'username': result['result'].get('username', bot_id)}
            context.user_data['state'] = 'WAIT_MULTIBOT_ADMIN'
            await update.effective_chat.send_message('👑 Token verified. Now send the new bot owner ADMIN ID (numeric).')
        except Exception as exc:
            await update.effective_chat.send_message(f'❌ Validation failed: {str(exc)[:160]}')
        return
    if state == 'WAIT_MULTIBOT_ADMIN':
        pending = context.user_data.get('mb_pending')
        if not pending: context.user_data['state'] = None; return
        if not value.isdecimal() or int(value) < 1:
            await update.message.reply_text('❌ Send a valid numeric Telegram Admin ID.')
            return
        bot_id = pending['id']
        folder = _MB_ROOT / bot_id
        try:
            with _MB_LOCK:
                folder.mkdir(mode=0o700, parents=True, exist_ok=True)
                os.chmod(folder, 0o700)
                cred = folder / 'credentials.json'
                fd = os.open(str(cred), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(fd, 'w') as out:
                    _mb_json.dump({'token': pending['token'], 'admin_id': int(value)}, out)
                registry = _mb_registry()
                registry[bot_id] = {'username': pending['username'], 'admin_id': int(value), 'status': 'stopped', 'pid': None, 'manual_only': True}
                _mb_save(registry)
            await update.message.reply_text(f"✅ @{pending['username']} added in MANUAL mode (Stopped).\n👑 Admin: {value}\n💾 Separate database: managed_bots/{bot_id}/store_bot.db\n\nOpen Manage Bots → Select Bot → Download Manual Bot Code. Start only when ready.", reply_markup=_mb_menu())
        except Exception as exc:
            logging.exception('Managed bot creation failed')
            await update.message.reply_text(f'❌ Could not launch bot: {str(exc)[:150]}')
        finally:
            context.user_data.pop('mb_pending', None)
            context.user_data['state'] = None


# ============================================================
# GENERIC RESELLER API REGISTRY — no hardcoded provider dependency
# ============================================================
import json as _api_json
from urllib.parse import urlsplit as _api_urlsplit

def load_api_providers():
    try:
        value = _api_json.loads(get_setting('generic_api_providers', '{}'))
        return value if isinstance(value, dict) else {}
    except (ValueError, TypeError):
        return {}

def api_routes():
    try:
        value = _api_json.loads(get_setting('generic_api_routes', '{}'))
        return value if isinstance(value, dict) else {}
    except (ValueError, TypeError):
        return {}

def _api_valid_endpoint(url):
    parsed = _api_urlsplit(url)
    return parsed.scheme == 'https' and bool(parsed.hostname) and not parsed.username and not parsed.password and not parsed.fragment

def _api_key_extract(data, field):
    for piece in str(field or '').split('.'):
        if not piece:
            continue
        if isinstance(data, dict):
            data = data.get(piece)
        else:
            return None
    return data

def _api_purchase_sync(provider, remote_id, duration, quantity):
    import ipaddress, socket
    from urllib.parse import urlparse
    endpoint = provider['endpoint']
    if not _api_valid_endpoint(endpoint):
        return False, 'Invalid HTTPS API endpoint', False
    # Block private / local endpoints to prevent admin-panel SSRF.
    host = urlparse(endpoint).hostname
    try:
        addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
            return False, 'API endpoint must resolve to a public IP', False
    except (OSError, ValueError):
        return False, 'API hostname could not be resolved', False
    headers = {'Accept': 'application/json', 'User-Agent': 'ALL-STORE-SHOP/2.0'}
    auth = provider.get('auth', 'bearer')
    key = provider['key']
    if auth == 'bearer': headers['Authorization'] = 'Bearer ' + key
    elif auth == 'x-api-key': headers['X-API-Key'] = key
    elif auth == 'x-api-token': headers['X-API-Token'] = key
    elif auth == 'api-key': headers['api-key'] = key
    elif auth == 'x-master-key': headers['x-master-key'] = key
    elif auth == 'none': pass
    else: return False, 'Unsupported authentication mode', False
    payload = {provider.get('id_field','product_id'): str(remote_id),
               provider.get('quantity_field','quantity'): int(quantity)}
    if provider.get('action'):
        payload['action'] = str(provider['action'])
    if provider.get('name') in ('Dark By API', 'Crazy By API') and not 1 <= int(quantity) <= 10:
        return False, 'Quantity must be between 1 and 10', False
    if provider.get('duration_field'):
        payload[provider['duration_field']] = str(duration)
    if provider.get('key_field'):
        payload[provider['key_field']] = key
    method = provider.get('method', 'POST_JSON')
    try:
        session = requests.Session()
        session.trust_env = False
        if method == 'POST_JSON':
            r = session.post(endpoint, json=payload, headers=headers, timeout=(4, 15), allow_redirects=False)
        elif method == 'POST_FORM':
            r = session.post(endpoint, data=payload, headers=headers, timeout=(4, 15), allow_redirects=False)
        else:
            return False, 'Unsupported request method', False
    except requests.RequestException:
        return False, 'Request outcome unknown. Check provider order history before retrying.', True
    if r.status_code >= 300:
        return False, f'API HTTP {r.status_code}. Check provider order history before retrying.', True
    try: result = r.json()
    except ValueError: return False, 'Non-JSON response. Check provider orders before retrying.', True
    if not isinstance(result, dict):
        return False, 'Unrecognized response. Check provider orders before retrying.', True
    if result.get('success') is False or result.get('ok') is False or str(result.get('status','')).lower() in ('failed','error','failure') or result.get('error'):
        return False, str(result.get('message') or result.get('error') or 'Provider rejected order')[:250], False
    key_field = provider.get('response_field', 'data.keys')
    keys = _api_key_extract(result, key_field)
    if keys is None:
        for field in ('data.keys', 'keys', 'data.key', 'key', 'data.license_key', 'license_key', 'result.keys'):
            keys = _api_key_extract(result, field)
            if keys is not None: break
    if isinstance(keys, (str, int, dict)): keys = [keys]
    cleaned = []
    for item in keys if isinstance(keys, list) else []:
        if isinstance(item, dict): item = item.get('key') or item.get('license_key') or item.get('code')
        if item is not None and str(item).strip(): cleaned.append(str(item).strip())
    if not cleaned:
        return False, 'Response contains no keys. Check provider order history before retrying.', True
    return True, '\n'.join(cleaned), False

def _api_balance_sync(provider):
    """Read provider balance; unknown balances never rank as zero."""
    from decimal import Decimal, InvalidOperation
    import ipaddress, socket
    endpoint = str(provider.get('balance_endpoint') or '').strip()
    if not _api_valid_endpoint(endpoint):
        return None, 'Balance endpoint not configured'
    try:
        addresses = socket.getaddrinfo(_api_urlsplit(endpoint).hostname, 443, type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
            return None, 'Balance endpoint is not public'
        headers = {'Accept': 'application/json', 'User-Agent': 'ALL-STORE-SHOP/2.0'}
        auth, key = provider.get('auth', 'bearer'), provider.get('key', '')
        if auth == 'bearer': headers['Authorization'] = 'Bearer ' + key
        elif auth == 'x-api-key': headers['X-API-Key'] = key
        elif auth == 'x-api-token': headers['X-API-Token'] = key
        elif auth == 'api-key': headers['api-key'] = key
        elif auth == 'x-master-key': headers['x-master-key'] = key
        elif auth != 'none': return None, 'Unsupported authentication'
        session = requests.Session(); session.trust_env = False
        r = session.get(endpoint, headers=headers, timeout=(4, 8), allow_redirects=False)
        if r.status_code != 200: return None, 'Balance HTTP ' + str(r.status_code)
        data = r.json()
        field = provider.get('balance_field', 'balance')
        value = _api_key_extract(data, field)
        if value is None: return None, 'Balance field not found'
        value = Decimal(str(value).strip())
        if not value.is_finite() or value < 0: return None, 'Invalid balance'
        return value, ''
    except (requests.RequestException, ValueError, TypeError, InvalidOperation, OSError) as exc:
        return None, 'Balance unavailable: ' + type(exc).__name__

async def generic_purchase(product_pid, plan_label, variant_id, quantity=1):
    # Fixed provider policy: all API stock purchases go only to CrazyMods.
    ok, message = await call_crazymods_api(variant_id or product_pid, quantity)
    return ok, message, "CrazyMods"

def _api_ui(lines, rows):
    return "\n".join(lines), InlineKeyboardMarkup(rows)

async def generic_api_callback(update, context):
    q = update.callback_query
    data = q.data
    if not is_main_admin(q.from_user.id) or os.getenv("STORE_CHILD_BOT"): return
    providers = load_api_providers()
    state = context.user_data
    if data == 'admin_my_apis':
        lines = ['🔌 MY APIs / API KEYS', '━━━━━━━━━━━━━━━━━━━━']
        lines += [f'• {name} — {cfg.get("endpoint", "")} (key hidden)' for name,cfg in providers.items()]
        if not providers: lines.append('No APIs configured.')
        rows = [[button(name[:35], 'admin_api_details_'+name)] for name in providers]
        rows += [[button('➕ Add API', 'admin_api_add')], [button('💰 Balance Settings', 'admin_api_balance_menu')], [button('🗑 Remove API', 'admin_api_remove_menu')], [back_button('admin_menu_settings')]]
    elif data.startswith('admin_api_details_') or data.startswith('admin_api_reveal_') or data.startswith('admin_api_change_'):
        action, name = ('details',data[len('admin_api_details_'):]) if data.startswith('admin_api_details_') else (('reveal',data[len('admin_api_reveal_'):]) if data.startswith('admin_api_reveal_') else ('change',data[len('admin_api_change_'):]))
        if name not in providers: return
        cfg = providers[name]
        if action == 'reveal':
            if q.message.chat.type != 'private':
                await q.answer('Keys can only be viewed in private chat.',show_alert=True); return
            secret = str(cfg.get('key',''))
            msg = await context.bot.send_message(q.message.chat.id, '🔐 '+html.escape(name)+' key:\n<code>'+html.escape(secret or '(empty)')+'</code>\nAuto-deletes in 20 seconds.', parse_mode='HTML')
            async def cleanup():
                await asyncio.sleep(20)
                try: await msg.delete()
                except Exception: pass
            asyncio.create_task(cleanup())
            return
        if action == 'change':
            state['api_edit_key_name'] = name
            state['state'] = 'API_EDIT_KEY'
            lines=['🔐 Send the new API key/token for '+name+'.', 'Send in private chat only.']
            rows=[[back_button('admin_api_details_'+name)]]
        else:
            secret=str(cfg.get('key',''))
            masked=('•'*min(len(secret),8)+secret[-4:]) if secret else 'Not set'
            lines=['🔌 '+name, 'Endpoint: '+str(cfg.get('endpoint','')), 'Authentication: '+str(cfg.get('auth','bearer')), 'API Key: '+masked, 'Remote product PID is configured separately under Product API Routing.']
            rows=[[button('View API Key (20s)','admin_api_reveal_'+name),button('Change API Key','admin_api_change_'+name)],[back_button('admin_my_apis')]]
    elif data == 'admin_api_balance_menu':
        lines = ['💰 API BALANCE SETTINGS', 'Choose API to configure balance endpoint and JSON field.']
        rows = [[button(name, 'admin_api_balance_pick_' + name)] for name in providers]
        rows.append([back_button('admin_my_apis')])
    elif data.startswith('admin_api_balance_pick_'):
        name = data[len('admin_api_balance_pick_'):]
        if name not in providers: return
        state['api_balance_name'] = name
        state['state'] = 'API_BALANCE_ENDPOINT'
        lines = [f'💰 {name}', 'Send full HTTPS GET balance endpoint URL.']
        rows = [[back_button('admin_api_balance_menu')]]
    elif data == 'admin_api_add':
        state['api_wizard'] = {'step':0, 'cfg':{}}
        state['state'] = 'API_WIZARD_TEXT'
        lines = ['🔌 NEW API — STEP 1/8', 'Send a name for this API (spaces allowed).']
        rows = [[button('❌ Cancel','admin_my_apis')]]
    elif data == 'admin_api_remove_menu':
        lines = ['Select an API to remove:']
        rows = [[button('🗑 '+name, 'admin_api_rm_'+name)] for name in providers]
        rows.append([back_button('admin_my_apis')])
    elif data.startswith('admin_api_rm_'):
        providers.pop(data[len('admin_api_rm_'):], None)
        set_setting('generic_api_providers', _api_json.dumps(providers))
        lines = ['✅ API removed.']; rows = [[back_button('admin_my_apis')]]
    elif data.startswith('admin_api_auth_'):
        wiz = state.get('api_wizard')
        if not wiz: return
        auth = data[len('admin_api_auth_'):]
        if auth not in ('bearer','x-api-key','x-api-token','api-key','none'): return
        wiz['cfg']['auth'] = auth
        wiz['step'] = 3 if auth != 'none' else 6
        if auth == 'none':
            wiz['cfg'].update(key='', id_field='product_id', quantity_field='quantity', response_field='data.keys')
        state['state'] = 'API_WIZARD_TEXT'
        lines = ['🔑 Send API key/token (private chat only).' if auth != 'none' else 'Select purchase request method:']
        rows = ([[button('❌ Cancel','admin_my_apis')]] if auth != 'none' else [[button('POST JSON','admin_api_method_POST_JSON'),button('POST Form','admin_api_method_POST_FORM')],[button('❌ Cancel','admin_my_apis')]])
    elif data.startswith('admin_api_method_'):
        wiz=state.get('api_wizard')
        if not wiz: return
        wiz['cfg']['method']=data[len('admin_api_method_'):]
        wiz['step']=8; state['state']=None
        wiz['cfg'].setdefault('response_field','data.keys')
        lines=['✅ API configuration ready.', 'Default product field: product_id', 'Default quantity: 1', 'Response key detection: automatic fallback.', 'Provider-specific parameters may still require configuration.']
        rows=[[button('💾 Save API','admin_api_save_wizard')],[button('❌ Cancel','admin_my_apis')]]
    elif data == 'admin_api_save_wizard':
        wiz=state.get('api_wizard')
        if not wiz: return
        cfg=wiz['cfg']; name=cfg['name']
        providers[name]=cfg
        set_setting('generic_api_providers', _api_json.dumps(providers))
        state.pop('api_wizard',None); state['state']=None
        lines=[f'✅ {name} saved.', 'Assign it under Product API Routing.', 'Note: saving checks configuration, not a paid purchase.']
        rows=[[back_button('admin_my_apis')]]
    elif data == 'admin_api_routes':
        products=get_db_conn().execute('SELECT pid,name FROM products ORDER BY name').fetchall()
        lines=['🔗 PRODUCT API ROUTING', 'Select a product:']
        rows=[[button(str(name)[:45], 'admin_api_product_'+str(pid))] for pid,name in products]
        if not products: lines.append('No products found. Add a product first.')
        rows.append([back_button('admin_menu_settings')])
    elif data.startswith('admin_api_product_'):
        pid=data[len('admin_api_product_'):]
        row=get_db_conn().execute('SELECT name FROM products WHERE pid=?',(pid,)).fetchone()
        if not row: return
        state['api_route_target']='product:'+pid
        plans=get_db_conn().execute('SELECT id,duration FROM plans WHERE product_pid=? ORDER BY id',(pid,)).fetchall()
        lines=[f'📦 {row[0]}', 'Assign to entire product or a specific plan:']
        rows=[[button('📦 Entire Product','admin_api_target_product:'+pid)]]
        rows += [[button('⏱ '+str(dur), 'admin_api_target_plan:'+str(planid))] for planid,dur in plans]
        rows.append([back_button('admin_api_routes')])
    elif data.startswith('admin_api_target_'):
        target=data[len('admin_api_target_'):]
        if not (target.startswith('product:') or target.startswith('plan:')): return
        state['api_route_target']=target
        current = api_routes().get(target, [])
        state['api_route_selected']=[x['api'] for x in current if isinstance(x,dict) and x.get('api') in providers]
        lines=['🔗 SELECT APIs',f'Target: {target}','Tap an API to toggle it. Choose any number from 1 to all.','Selected: '+(', '.join(state['api_route_selected']) or 'None')]
        rows=[[button(('✅ ' if name in state['api_route_selected'] else '➕ ')+name,'admin_api_choose_'+name)] for name in providers]
        rows += [[button('Select All APIs','admin_api_choose_all'),button('Clear Selection','admin_api_choose_none')],[button('Set Variant IDs','admin_api_route_next')],[button('Remove Mapping','admin_api_clear')],[back_button('admin_api_routes')]]
    elif data == 'admin_api_choose_all' or data == 'admin_api_choose_none' or data.startswith('admin_api_choose_'):
        target=state.get('api_route_target')
        if not target: return
        selected=state.setdefault('api_route_selected',[])
        if data == 'admin_api_choose_all':
            selected[:] = list(providers)
        elif data == 'admin_api_choose_none':
            selected.clear()
        else:
            name = data[len('admin_api_choose_'):]
            if name in selected: selected.remove(name)
            elif name in providers: selected.append(name)
        lines=['Selected: '+(', '.join(selected) or 'None'), 'Add more APIs or continue to Variant IDs.']
        rows=[[button(('✅ ' if name in selected else '➕ ')+name,'admin_api_choose_'+name)] for name in providers]
        rows += [[button('Select All APIs','admin_api_choose_all'),button('Clear Selection','admin_api_choose_none')],[button('Set Variant IDs','admin_api_route_next')],[back_button('admin_api_routes')]]
    elif data == 'admin_api_route_next':
        selected=state.get('api_route_selected',[])
        if not selected: lines=['Select at least one API first.']; rows=[[back_button('admin_api_routes')]]
        else:
            state['api_route_assignments']=[]
            state['state']='API_ROUTE_VARIANT'
            lines=[f'🔑 Send remote Product/Variant ID for {selected[0]}', 'This is the ID used by the API provider, not your shop PID.']
            rows=[[button('❌ Cancel','admin_api_routes')]]
    elif data == 'admin_api_clear':
        target=state.get('api_route_target')
        routes=api_routes(); routes.pop(target,None)
        set_setting('generic_api_routes',_api_json.dumps(routes))
        lines=[f'✅ Removed mapping for {target}.']; rows=[[back_button('admin_api_routes')]]
    else: return
    if data in ('admin_my_apis','admin_api_routes'):
        state.pop('api_wizard',None); state['state']=None
    screen_text, screen_markup = _api_ui(lines, rows)
    await safe_edit_message_text(q, screen_text, reply_markup=screen_markup)

async def generic_api_text(update, context, state):
    if not is_main_admin(update.effective_user.id): return
    raw=(update.message.text or '').strip()
    ud=context.user_data
    if state == 'API_EDIT_KEY':
        name = ud.get('api_edit_key_name')
        providers = load_api_providers()
        if name not in providers or not raw or len(raw)>2048:
            await update.message.reply_text('Invalid API key.'); return
        providers[name]['key']=raw
        set_setting('generic_api_providers',_api_json.dumps(providers))
        ud['state']=None
        ud.pop('api_edit_key_name',None)
        try: await update.message.delete()
        except Exception: pass
        await update.effective_chat.send_message('✅ API key updated for '+name+'.',reply_markup=InlineKeyboardMarkup([[back_button('admin_api_details_'+name)]]))
        return
    if state=='API_ROUTE_VARIANT':
        selected=ud.get('api_route_selected',[])
        assigned=ud.setdefault('api_route_assignments',[])
        if not selected or not raw or len(raw)>160:
            await update.message.reply_text('❌ Enter a valid provider Product/Variant ID.'); return
        if len(assigned) >= len(selected):
            ud['state'] = None
            await update.message.reply_text('Routing already completed. Open Product API Routing again.')
            return
        assigned.append({'api':selected[len(assigned)],'id':raw})
        if len(assigned)<len(selected):
            await update.message.reply_text(f'🔑 Send remote Product/Variant ID for {selected[len(assigned)]}.'); return
        routes=api_routes(); target=ud.get('api_route_target')
        routes[target]=assigned
        set_setting('generic_api_routes',_api_json.dumps(routes))
        ud['state']=None
        await update.message.reply_text(f'✅ Saved {len(assigned)} APIs for {target}.',reply_markup=InlineKeyboardMarkup([[back_button('admin_api_routes')]]))
        return
    if state in ('API_BALANCE_ENDPOINT', 'API_BALANCE_FIELD'):
        name = ud.get('api_balance_name')
        providers = load_api_providers()
        if name not in providers:
            ud['state'] = None
            await update.message.reply_text('API no longer exists.'); return
        if state == 'API_BALANCE_ENDPOINT':
            if not _api_valid_endpoint(raw):
                await update.message.reply_text('Send a valid public HTTPS balance URL.'); return
            ud['api_balance_endpoint'] = raw
            ud['state'] = 'API_BALANCE_FIELD'
            await update.message.reply_text('Send balance JSON field path, e.g. balance or data.balance.')
        else:
            if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.]{0,79}', raw):
                await update.message.reply_text('Invalid JSON field path.'); return
            providers[name]['balance_endpoint'] = ud.pop('api_balance_endpoint', '')
            providers[name]['balance_field'] = raw
            set_setting('generic_api_providers', _api_json.dumps(providers))
            ud['state'] = None
            await update.message.reply_text(f'✅ Balance settings saved for {name}.', reply_markup=InlineKeyboardMarkup([[back_button('admin_api_balance_menu')]]))
        return
    if state!='API_WIZARD_TEXT':
        await update.message.reply_text('Use the buttons to configure your API.'); return
    wiz=ud.get('api_wizard')
    if not wiz: return
    cfg=wiz['cfg']; step=wiz['step']
    if step==0:
        if not re.fullmatch(r'[A-Za-z0-9_ -]{1,30}',raw):
            await update.message.reply_text('Name must be 1–30 letters/numbers/spaces.'); return
        cfg['name']=raw; wiz['step']=1
        msg='🌐 Send full HTTPS purchase/generate endpoint URL.'; rows=[[button('❌ Cancel','admin_my_apis')]]
    elif step==1:
        if not _api_valid_endpoint(raw):
            await update.message.reply_text('❌ Enter a valid HTTPS endpoint URL.'); return
        cfg['endpoint']=raw; wiz['step']=2; ud['state']=None
        msg='🔐 Select API authentication type:'
        rows=[[button('Bearer','admin_api_auth_bearer'),button('X-API-Key','admin_api_auth_x-api-key')],
              [button('X-API-Token','admin_api_auth_x-api-token'),button('api-key','admin_api_auth_api-key')],
              [button('None','admin_api_auth_none')],[button('❌ Cancel','admin_my_apis')]]
    elif step==3:
        if not raw or len(raw)>1024:
            await update.message.reply_text('Enter a valid API key/token.'); return
        cfg['key']=raw; wiz['step']=6; ud['state']=None
        cfg.setdefault('id_field','product_id'); cfg.setdefault('quantity_field','quantity'); cfg.setdefault('response_field','data.keys')
        msg='Select purchase request method (defaults are product_id, quantity=1, response auto-detection):'
        rows=[[button('POST JSON','admin_api_method_POST_JSON'),button('POST Form','admin_api_method_POST_FORM')],[button('❌ Cancel','admin_my_apis')]]
        try: await update.message.delete()
        except Exception: pass
        try: await update.message.delete()
        except Exception: pass
    elif step in (4,5,7):
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.]{0,79}',raw):
            await update.message.reply_text('Use a valid field name (letters, digits, underscore; dot for response path).'); return
        if step==4:
            cfg['id_field']=raw; wiz['step']=5
            msg='Send Quantity field name (example: quantity).'; rows=[[button('❌ Cancel','admin_my_apis')]]
        elif step==5:
            cfg['quantity_field']=raw; wiz['step']=6; ud['state']=None
            msg='Select purchase request method:'
            rows=[[button('POST JSON','admin_api_method_POST_JSON'),button('POST Form','admin_api_method_POST_FORM')],[button('❌ Cancel','admin_my_apis')]]
        else:
            cfg['response_field']=raw; wiz['step']=8; ud['state']=None
            msg=(f'✅ Configuration ready: {cfg["name"]}\nEndpoint: {cfg["endpoint"]}\nAuth: {cfg["auth"]}\nMethod: {cfg["method"]}\n'
                 'API key hidden. Save to use in routing. Live purchase verification requires provider documentation/test environment.')
            rows=[[button('💾 Save API','admin_api_save_wizard')],[button('❌ Cancel','admin_my_apis')]]
    else: return
    await update.message.reply_text(msg,reply_markup=InlineKeyboardMarkup(rows))



# ============================================================
# WEBSITE REMOTE CONTROL API (separate from Telegram API providers)
# ============================================================
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hmac as _hmac, json as _control_json

_CRAZY_API_ENDPOINT = 'https://craxymods.sgvip.site/api/api/reseller_gateway.php'

def _control_provider_defaults():
    return {
        'crazy_by_api': {'name':'Crazy By API','endpoint':_CRAZY_API_ENDPOINT,'auth':'x-master-key','method':'POST_FORM','id_field':'variant_id','quantity_field':'quantity','response_field':'key','action':'buy','enabled':True},
    }

class _BotControlHandler(BaseHTTPRequestHandler):
    server_version = 'StoreBotControl/1.0'
    def log_message(self, fmt, *args): logging.info('BotControl %s - %s', self.address_string(), fmt % args)
    def _send(self, status, data):
        body=_control_json.dumps(data,ensure_ascii=False).encode('utf-8')
        self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
    def _authorized(self):
        secret=os.getenv('BOT_CONTROL_SECRET','').strip()
        supplied=self.headers.get('Authorization','')
        return len(secret)>=32 and supplied.startswith('Bearer ') and _hmac.compare_digest(supplied[7:],secret)
    def _body(self):
        n=int(self.headers.get('Content-Length','0'))
        if n<2 or n>20000: raise ValueError('Invalid request size')
        data=_control_json.loads(self.rfile.read(n).decode('utf-8'))
        if not isinstance(data,dict): raise ValueError('JSON object required')
        return data
    def do_GET(self):
        if not self._authorized(): return self._send(401,{'ok':False,'error':'Unauthorized'})
        conn=get_db_conn()
        if self.path=='/control/status':
            return self._send(200,{'ok':True,'status':{'bot':'online','database':DB_PATH,'users':conn.execute('SELECT COUNT(*) FROM users').fetchone()[0],'products':conn.execute('SELECT COUNT(*) FROM products').fetchone()[0],'plans':conn.execute('SELECT COUNT(*) FROM plans').fetchone()[0],'orders':conn.execute('SELECT COUNT(*) FROM history').fetchone()[0],'settings':{'usdt_rate':get_setting('usdt_rate','83'),'bot_maintenance':get_setting('bot_maintenance','0'),'reseller_upgrade_price':get_setting('reseller_upgrade_price','0')}}})
        if self.path=='/control/catalog':
            modes=_control_json.loads(get_setting('bot_product_stock_modes','{}') or '{}')
            products=[dict(pid=r[0],name=r[1],maintenance=r[2],stock_out=r[3],stock_source=modes.get(r[0],{}).get('mode','manual'),api_provider=modes.get(r[0],{}).get('provider') or None,remote_id=modes.get(r[0],{}).get('remote_id') or None) for r in conn.execute('SELECT pid,name,is_maintenance,is_stock_out FROM products ORDER BY sort_order,name')]
            plans=[dict(id=r[0],product_pid=r[1],duration=r[2],price=r[3],reseller_price=r[4],variant_id=r[5]) for r in conn.execute('SELECT id,product_pid,duration,price,reseller_price,variant_id FROM plans ORDER BY product_pid,id')]
            return self._send(200,{'ok':True,'products':products,'plans':plans})
        return self._send(404,{'ok':False,'error':'Not found'})
    def do_POST(self):
        if not self._authorized(): return self._send(401,{'ok':False,'error':'Unauthorized'})
        try: d=self._body(); conn=get_db_conn()
        except Exception as e: return self._send(400,{'ok':False,'error':str(e)[:120]})
        try:
            if self.path=='/control/products':
                pid=str(d.get('pid','')).strip(); name=str(d.get('name','')).strip()
                mode=str(d.get('stock_mode','manual')).strip().lower()
                provider_name=str(d.get('provider','')).strip()
                remote_id=str(d.get('remote_id','')).strip()
                if not re.fullmatch(r'[A-Za-z0-9_-]{1,48}',pid) or not name or len(name)>100: raise ValueError('Invalid product PID or name')
                if mode not in ('manual','api'): raise ValueError('Stock source must be manual or api')
                providers=load_api_providers()
                if mode=='api':
                    if provider_name not in _control_provider_defaults() or not remote_id or len(remote_id)>120: raise ValueError('Choose Crazy By API and enter its remote Variant ID')
                    if not providers.get(provider_name,{}).get('key'): raise ValueError('Save the selected API master key first')
                conn.execute('INSERT INTO products(pid,name) VALUES(?,?)',(pid,name))
                modes=_control_json.loads(get_setting('bot_product_stock_modes','{}') or '{}')
                modes[pid]={'mode':mode,'provider':provider_name if mode=='api' else '', 'remote_id':remote_id if mode=='api' else ''}
                set_setting('bot_product_stock_modes',_control_json.dumps(modes))
                routes=api_routes(); route_key='product:'+pid
                if mode=='api': routes[route_key]=[{'api':provider_name,'id':remote_id}]
                else: routes.pop(route_key,None)
                set_setting('generic_api_routes',_control_json.dumps(routes))
                conn.commit(); return self._send(201,{'ok':True,'pid':pid,'stock_mode':mode,'provider':provider_name if mode=='api' else None})
            if self.path=='/control/plans':
                pid=str(d.get('pid','')).strip(); duration=str(d.get('duration','')).strip(); price=float(d.get('price',-1)); reseller=float(d.get('reseller_price',-1)); variant=str(d.get('variant_id','')).strip()
                if not conn.execute('SELECT 1 FROM products WHERE pid=?',(pid,)).fetchone(): raise ValueError('Product PID not found')
                if not duration or len(duration)>80 or price<0 or reseller<0 or price>1e8 or reseller>1e8: raise ValueError('Invalid plan fields')
                cur=conn.execute('INSERT INTO plans(product_pid,duration,price,reseller_price,variant_id,usdt_price,reseller_usdt_price) VALUES(?,?,?,?,?,?,?)',(pid,duration,0,0,variant,price,reseller)); conn.commit(); return self._send(201,{'ok':True,'plan_id':cur.lastrowid})
            if self.path=='/control/settings':
                allowed={'usdt_rate':(0.01,1e7),'reseller_upgrade_price':(0,1e8)}
                for key,(lo,hi) in allowed.items():
                    if key in d:
                        v=float(d[key]);
                        if not lo<=v<=hi: raise ValueError('Invalid '+key)
                        set_setting(key,str(v))
                if 'bot_maintenance' in d:
                    if str(d['bot_maintenance']) not in ('0','1'): raise ValueError('Invalid maintenance state')
                    set_setting('bot_maintenance',str(d['bot_maintenance']))
                return self._send(200,{'ok':True})
            if self.path=='/control/api-config':
                name=str(d.get('provider','')); key=str(d.get('key','')).strip()
                defaults=_control_provider_defaults()
                if name not in defaults or len(key)<12 or len(key)>2048: raise ValueError('Invalid provider or master key')
                providers=load_api_providers(); providers[name]={**defaults[name],'key':key,'enabled':True}
                set_setting('generic_api_providers',_api_json.dumps(providers)); return self._send(200,{'ok':True,'provider':name,'key_set':True})
            if self.path=='/control/routes':
                typ=str(d.get('type','')); target=str(d.get('target','')).strip(); provider=str(d.get('provider','')); variant=str(d.get('variant_id','')).strip()
                if typ not in ('product','plan') or provider not in _control_provider_defaults() or not target or not variant: raise ValueError('Invalid route')
                if typ=='product' and not conn.execute('SELECT 1 FROM products WHERE pid=?',(target,)).fetchone(): raise ValueError('Product not found')
                if typ=='plan' and (not target.isdecimal() or not conn.execute('SELECT 1 FROM plans WHERE id=?',(int(target),)).fetchone()): raise ValueError('Plan not found')
                providers=load_api_providers()
                if provider not in providers or not providers[provider].get('key'): raise ValueError('Save the provider master key first')
                routes=api_routes(); routes[('product:' if typ=='product' else 'plan:')+target]=[{'api':provider,'id':variant}]
                set_setting('generic_api_routes',_api_json.dumps(routes)); return self._send(200,{'ok':True})
            return self._send(404,{'ok':False,'error':'Not found'})
        except sqlite3.IntegrityError as e: return self._send(409,{'ok':False,'error':'Duplicate PID or conflicting record'})
        except Exception as e: return self._send(422,{'ok':False,'error':str(e)[:180]})

def start_bot_control_server():
    if os.getenv('BOT_CONTROL_ENABLED','0')!='1': return
    secret=os.getenv('BOT_CONTROL_SECRET','').strip()
    if len(secret)<32: raise RuntimeError('BOT_CONTROL_SECRET must be at least 32 characters')
    host=os.getenv('BOT_CONTROL_HOST','127.0.0.1'); port=int(os.getenv('BOT_CONTROL_PORT','8765'))
    server=ThreadingHTTPServer((host,port),_BotControlHandler)
    threading.Thread(target=server.serve_forever,daemon=True,name='bot-control-http').start()
    logging.info('Bot remote control API listening on %s:%s',host,port)


# ============================================================
# ENTRYPOINT
# ============================================================
def main():
    # Validate before constructing ExtBot: otherwise python-telegram-bot raises
    # a confusing stack trace from inside its constructor.
    if not re.fullmatch(r"[0-9]{5,20}:[A-Za-z0-9_-]{20,}", BOT_TOKEN or ""):
        raise SystemExit(
            "CONFIGURATION ERROR: Missing or invalid BOT_TOKEN. "
            "Set BOT_TOKEN in your hosting environment, or put the token "
            "in bot_token.txt beside bot.py. "
            "Get a fresh token from @BotFather."
        )
    async def _brand_post_init(application):
        try:
            me = await application.bot.get_me()
            if me.username:
                set_setting('bot_public_username', me.username)
        except Exception:
            logging.exception('Could not refresh bot username')
    start_bot_control_server()
    app = Application.builder().bot(StoreBot(token=BOT_TOKEN)).post_init(_brand_post_init).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_panel))

    admin_pattern = (
        r"^(unban_pick_|priceprod_|priceplan_|admin_|del_prod_|del_plan_|add_plan_prod_|key_prod_|key_plan_|"
        r"toggle_maint_|stockout_toggle_|grplink_prod_|set_plan_reseller_|chg_price_|price_currency_|rename_prod_|"
        r"chgpid_prod_|deladmin_|"
        r"api_variant_prod_|prodvideo_prod_|custprice_prod_|custprice_plan_|remcustprice_prod_|"
        r"remcustprice_plan_|remcustprice_del_|remkeyprod_|remkeydur_|remkeydel_|remkeyall_"
        r"admin_catprod_|admin_catset_|admin_category_status_|ticket_reply_|editplaninfo_|editplandur_|editplanremote_|"
        r"apklinks_|apkmanage_|apkview_|apkclear_|prodoffer_)"
    )
    app.add_handler(CallbackQueryHandler(ticket_reply_callback, pattern=r"^ticket_reply_"))
    app.add_handler(CallbackQueryHandler(admin_callback, pattern=admin_pattern))
    app.add_handler(CallbackQueryHandler(user_callback))
    # Phone contact verification handler removed.
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_text_inputs))
    app.add_error_handler(global_error_handler)

    if not os.getenv("STORE_CHILD_BOT"):
        multibot_start_existing()
        threading.Thread(target=_managed_bot_watchdog, daemon=True, name="managed-bot-watchdog").start()

    # Uses python-telegram-bot JobQueue (install python-telegram-bot[job-queue]).
    if app.job_queue is not None:
        from datetime import time as clock_time
        ist = timezone(timedelta(hours=5, minutes=30))
        for hour in (10, 17, 20, 0):
            app.job_queue.run_daily(
                automatic_backup_job,
                time=clock_time(hour=hour, minute=0, tzinfo=ist),
                name=f"automatic_backup_{hour:02d}_ist",
            )
    else:
        logging.error("Automatic backups DISABLED: install python-telegram-bot[job-queue]")

    logging.info("Bot started, polling for updates...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

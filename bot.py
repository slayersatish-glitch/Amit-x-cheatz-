import sqlite3
from datetime import datetime

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# =========================================================
# CONFIG
# =========================================================

BOT_TOKEN = "8848945038:AAHLv9CojnYH3xof0dQ_s3-m4jMftYSqClo"

ADMIN_ID = 8187601070
ADMIN_USERNAME = "@FFH4X4MIT"

SUPPORT_1 = "@FFH4X4MIT"
SUPPORT_2 = "@satish_singh510"

ADMIN_NAMES = "Amit & Satish"
WHATSAPP = "6390401253"

UPI_ID = "vkverma1@fam"

# IMPORTANT:
# Do NOT put a real private API key here.
# Keep it in an environment variable when you later connect
# an authorised service.
DASHBOARD_API_KEY = "6e84458257d6139ef52f4ae69d95c224"
DASHBOARD_URL = "https://xyzcheats.com/api/reseller_v1.php"

DB = "rapidcore.db"


# =========================================================
# DATABASE
# =========================================================

def init_db():
    conn = sqlite3.connect(DB)

    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            product TEXT,
            plan TEXT,
            amount INTEGER,
            status TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_user(user):
    conn = sqlite3.connect(DB)

    conn.execute("""
        INSERT OR REPLACE INTO users
        (user_id, username, first_name, created_at)
        VALUES (?, ?, ?, COALESCE(
            (SELECT created_at FROM users WHERE user_id = ?),
            ?
        ))
    """, (
        user.id,
        user.username or "",
        user.first_name or "",
        user.id,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    ))

    conn.commit()
    conn.close()


def create_order(user, product, plan, amount):
    conn = sqlite3.connect(DB)

    cur = conn.cursor()

    cur.execute("""
        INSERT INTO orders
        (user_id, username, product, plan, amount, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user.id,
        user.username or "",
        product,
        plan,
        amount,
        "pending",
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    ))

    order_id = cur.lastrowid

    conn.commit()
    conn.close()

    return order_id


def get_orders(user_id):
    conn = sqlite3.connect(DB)

    cur = conn.cursor()

    cur.execute("""
        SELECT id, product, plan, amount, status, created_at
        FROM orders
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 10
    """, (user_id,))

    rows = cur.fetchall()

    conn.close()

    return rows


# =========================================================
# KEYBOARDS
# =========================================================

def main_keyboard():

    keyboard = [
        [
            InlineKeyboardButton("🛒 Shop", callback_data="shop")
        ],
        [
            InlineKeyboardButton(
                "💰 Add Balance",
                callback_data="balance"
            ),
            InlineKeyboardButton(
                "📋 My Orders",
                callback_data="orders"
            ),
        ],
        [
            InlineKeyboardButton(
                "👤 My Profile",
                callback_data="profile"
            ),
            InlineKeyboardButton(
                "🎁 Referral",
                callback_data="referral"
            ),
        ],
        [
            InlineKeyboardButton(
                "🔴 How To",
                callback_data="howto"
            ),
            InlineKeyboardButton(
                "🎡 Lucky",
                callback_data="lucky"
            ),
        ],
        [
            InlineKeyboardButton(
                "💶 Share",
                callback_data="share"
            ),
            InlineKeyboardButton(
                "👑 Reseller",
                callback_data="reseller"
            ),
        ],
        [
            InlineKeyboardButton(
                "💬 Support",
                callback_data="support"
            )
        ],
    ]

    return InlineKeyboardMarkup(keyboard)


def back_keyboard():

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "⬅️ Back",
                callback_data="home"
            ),
            InlineKeyboardButton(
                "❌ Cancel",
                callback_data="home"
            ),
        ]
    ])


def shop_keyboard():

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "🛍️ Digital Product",
                callback_data="product"
            )
        ],
        [
            InlineKeyboardButton(
                "⬅️ Back",
                callback_data="home"
            )
        ],
    ])


def product_keyboard():

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "1 Day - ₹89",
                callback_data="buy_1"
            )
        ],
        [
            InlineKeyboardButton(
                "3 Days - ₹269",
                callback_data="buy_3"
            )
        ],
        [
            InlineKeyboardButton(
                "7 Days - ₹500",
                callback_data="buy_7"
            )
        ],
        [
            InlineKeyboardButton(
                "15 Days - ₹999",
                callback_data="buy_15"
            )
        ],
        [
            InlineKeyboardButton(
                "30 Days - ₹1500",
                callback_data="buy_30"
            )
        ],
        [
            InlineKeyboardButton(
                "⬅️ Back",
                callback_data="shop"
            ),
            InlineKeyboardButton(
                "❌ Cancel",
                callback_data="home"
            ),
        ],
    ])


# =========================================================
# START
# =========================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    save_user(user)

    text = f"""
🏪 — RAPIDCORE SHOP — 🏪

🎉 Hello, {user.first_name}!

🔑 Welcome to our digital shop.

━ Wide product catalog
━ Simple ordering
━ Order tracking
━ Multiple payment options
━ Referral system
━ Admin support

👇 Select an option below.
"""

    await update.message.reply_text(
        text,
        reply_markup=main_keyboard()
    )


# =========================================================
# SHOP
# =========================================================

async def show_shop(query):

    await query.edit_message_text(
        "🛒 SHOP\n\n"
        "Select a product category:",
        reply_markup=shop_keyboard()
    )


async def show_product(query):

    await query.edit_message_text(
        "🛍️ DIGITAL PRODUCT\n\n"
        "Select your plan:",
        reply_markup=product_keyboard()
    )


# =========================================================
# PAYMENT
# =========================================================

async def payment(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = f"""
💳 PAYMENT

UPI ID:
{UPI_ID}

Please make payment only for an authorised
purchase and keep your transaction reference.

For payment assistance:
{SUPPORT_1}
{SUPPORT_2}
"""

    await update.message.reply_text(
        text,
        reply_markup=back_keyboard()
    )


# =========================================================
# BUY
# =========================================================

async def buy_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "🛒 BUY\n\nSelect a plan:",
        reply_markup=product_keyboard()
    )


async def process_buy(query, plan, amount):

    user = query.from_user

    order_id = create_order(
        user,
        "Digital Product",
        plan,
        amount
    )

    text = f"""
🧾 ORDER CREATED

Order ID: #{order_id}

📦 Product:
Digital Product

📅 Plan:
{plan}

💰 Amount:
₹{amount}

📌 Status:
Pending

Please use /payment for payment instructions.
"""

    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "💳 Payment",
                    callback_data="balance"
                )
            ],
            [
                InlineKeyboardButton(
                    "📋 My Orders",
                    callback_data="orders"
                )
            ],
            [
                InlineKeyboardButton(
                    "❌ Cancel",
                    callback_data="home"
                )
            ],
        ])
    )

    # Admin notification
    try:
        await query.get_bot().send_message(
            chat_id=ADMIN_ID,
            text=(
                "🔔 NEW ORDER\n\n"
                f"Order: #{order_id}\n"
                f"User ID: {user.id}\n"
                f"Username: @{user.username or 'None'}\n"
                f"Plan: {plan}\n"
                f"Amount: ₹{amount}\n"
                "Status: pending"
            )
        )
    except Exception as e:
        print("Admin notification error:", e)


# =========================================================
# ORDERS
# =========================================================

async def show_orders(query):

    rows = get_orders(query.from_user.id)

    if not rows:

        text = "📋 MY ORDERS\n\nNo orders found."

    else:

        text = "📋 MY ORDERS\n\n"

        for row in rows:

            order_id, product, plan, amount, status, created = row

            text += (
                f"🧾 #{order_id}\n"
                f"📦 {product}\n"
                f"📅 {plan}\n"
                f"💰 ₹{amount}\n"
                f"📌 {status}\n"
                f"🕐 {created}\n\n"
            )

    await query.edit_message_text(
        text,
        reply_markup=back_keyboard()
    )


async def order_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    rows = get_orders(update.effective_user.id)

    if not rows:

        text = "📋 MY ORDERS\n\nNo orders found."

    else:

        text = "📋 MY ORDERS\n\n"

        for row in rows:

            order_id, product, plan, amount, status, created = row

            text += (
                f"🧾 #{order_id}\n"
                f"📦 {product}\n"
                f"📅 {plan}\n"
                f"💰 ₹{amount}\n"
                f"📌 {status}\n\n"
            )

    await update.message.reply_text(
        text,
        reply_markup=back_keyboard()
    )


# =========================================================
# SUPPORT
# =========================================================

async def support(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        f"""
💬 SUPPORT

Admin:
{SUPPORT_1}

Support:
{SUPPORT_2}

👑 Admin:
{ADMIN_NAMES}

📱 WhatsApp:
{WHATSAPP}
""",
        reply_markup=back_keyboard()
    )


# =========================================================
# PANEL
# =========================================================

async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        """
🎛️ PANEL

Your account panel is available
through the buttons below.

Use /order to check orders.
Use /buy to create a new order.
Use /payment for payment instructions.
""",
        reply_markup=main_keyboard()
    )


# =========================================================
# BUTTON HANDLER
# =========================================================

async def button_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    data = query.data

    if data == "home":

        user = query.from_user

        text = f"""
🏪 — RAPIDCORE SHOP — 🏪

🎉 Hello, {user.first_name}!

👇 Select an option below.
"""

        await query.edit_message_text(
            text,
            reply_markup=main_keyboard()
        )

    elif data == "shop":
        await show_shop(query)

    elif data == "product":
        await show_product(query)

    elif data == "balance":

        await query.edit_message_text(
            f"""
💰 ADD BALANCE

UPI ID:
{UPI_ID}

For payment help:
{SUPPORT_1}
{SUPPORT_2}
""",
            reply_markup=back_keyboard()
        )

    elif data == "orders":
        await show_orders(query)

    elif data == "profile":

        user = query.from_user

        await query.edit_message_text(
            f"""
👤 MY PROFILE

Name:
{user.first_name}

User ID:
{user.id}

Username:
@{user.username or 'None'}
""",
            reply_markup=back_keyboard()
        )

    elif data == "referral":

        await query.edit_message_text(
            """
🎁 REFERRAL

Referral system placeholder.

Your referral rewards can be
configured here.
""",
            reply_markup=back_keyboard()
        )

    elif data == "howto":

        await query.edit_message_text(
            """
🔴 HOW TO

1. Open Shop
2. Select a plan
3. Create an order
4. Follow payment instructions
5. Contact support if you need help
""",
            reply_markup=back_keyboard()
        )

    elif data == "lucky":

        await query.edit_message_text(
            """
🎡 LUCKY

Lucky feature is currently
coming soon.
""",
            reply_markup=back_keyboard()
        )

    elif data == "share":

        await query.edit_message_text(
            """
💶 SHARE

Share this bot with your friends
and community.
""",
            reply_markup=back_keyboard()
        )

    elif data == "reseller":

        await query.edit_message_text(
            f"""
👑 RESELLER

For reseller information,
contact:

{SUPPORT_1}
{SUPPORT_2}
""",
            reply_markup=back_keyboard()
        )

    elif data == "support":

        await query.edit_message_text(
            f"""
💬 SUPPORT

{SUPPORT_1}
{SUPPORT_2}

Admin:
{ADMIN_NAMES}

WhatsApp:
{WHATSAPP}
""",
            reply_markup=back_keyboard()
        )

    elif data == "buy_1":
        await process_buy(query, "1 Day", 89)

    elif data == "buy_3":
        await process_buy(query, "3 Days", 269)

    elif data == "buy_7":
        await process_buy(query, "7 Days", 500)

    elif data == "buy_15":
        await process_buy(query, "15 Days", 999)

    elif data == "buy_30":
        await process_buy(query, "30 Days", 1500)


# =========================================================
# MAIN
# =========================================================

def main():

    init_db()

    app = (
        Application
        .builder()
        .token(BOT_TOKEN)
        .build()
    )

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("buy", buy_command)
    )

    app.add_handler(
        CommandHandler("panel", panel)
    )

    app.add_handler(
        CommandHandler("order", order_command)
    )

    app.add_handler(
        CommandHandler("support", support)
    )

    app.add_handler(
        CommandHandler("payment", payment)
    )

    app.add_handler(
        CallbackQueryHandler(button_handler)
    )

    print("🔥 RAPIDCORE BOT STARTED")

    app.run_polling()


if __name__ == "__main__":
    main()

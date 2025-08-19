import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackContext, MessageHandler, Filters, CallbackQueryHandler

# ---- CONFIG ----
TOKEN = "8351118580:AAGIZTm031KpFIIahjpiPIIMjI9q0BB424o"
ADMIN_ID = 7231280025   # thay bằng Telegram ID admin

# Lưu data đơn giản bằng dictionary
users = {}   # user_id: {"refs": [], "balance": 0}
tasks = ["Tham gia kênh @yourchannel", "Follow Twitter ..."]


# ---- LOGGING ----
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ---- MENU ----
def start(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if user_id not in users:
        users[user_id] = {"refs": [], "balance": 0}

    keyboard = [
        ["👤 Tài khoản", "👥 Mời bạn bè"],
        ["📝 Nhiệm vụ", "💸 Rút tiền"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    ref_link = f"https://t.me/{context.bot.username}?start={user_id}"

    update.message.reply_text(
        f"Xin chào {update.effective_user.first_name}!\n"
        f"Đây là bot ref.\n"
        f"Link ref của bạn: {ref_link}",
        reply_markup=reply_markup
    )


# ---- HANDLE REF ----
def ref_system(update: Update, context: CallbackContext):
    args = context.args
    if args:
        ref_id = int(args[0])
        user_id = update.effective_user.id
        if user_id != ref_id and user_id not in users.get(ref_id, {}).get("refs", []):
            users.setdefault(ref_id, {"refs": [], "balance": 0})
            users[ref_id]["refs"].append(user_id)
            users[ref_id]["balance"] += 1000   # thưởng ref
            context.bot.send_message(ref_id, f"Bạn có 1 ref mới! +1000đ")


# ---- USER MENU ----
def message_handler(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    text = update.message.text

    if text == "👤 Tài khoản":
        balance = users[user_id]["balance"]
        refs = len(users[user_id]["refs"])
        update.message.reply_text(f"Số dư: {balance}đ\nSố ref: {refs}")

    elif text == "👥 Mời bạn bè":
        ref_link = f"https://t.me/{context.bot.username}?start={user_id}"
        update.message.reply_text(f"Link ref của bạn:\n{ref_link}")

    elif text == "📝 Nhiệm vụ":
        msg = "📌 Danh sách nhiệm vụ:\n"
        for i, task in enumerate(tasks, 1):
            msg += f"{i}. {task}\n"
        update.message.reply_text(msg)

    elif text == "💸 Rút tiền":
        update.message.reply_text("📤 Yêu cầu rút tiền đã gửi admin.")
        context.bot.send_message(ADMIN_ID, f"🔔 User {user_id} vừa yêu cầu rút tiền!")


# ---- ADMIN ----
def admin(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        update.message.reply_text("Bạn không có quyền.")
        return

    keyboard = [
        [InlineKeyboardButton("👥 Danh sách user", callback_data="list_user")],
        [InlineKeyboardButton("📝 Thêm nhiệm vụ", callback_data="add_task")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text("Admin menu:", reply_markup=reply_markup)


def button_handler(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()

    if query.data == "list_user":
        msg = "👥 Danh sách user:\n"
        for uid, data in users.items():
            msg += f"{uid} | Ref: {len(data['refs'])} | Balance: {data['balance']}đ\n"
        query.edit_message_text(msg)

    elif query.data == "add_task":
        tasks.append("Nhiệm vụ mới demo")
        query.edit_message_text("✅ Đã thêm nhiệm vụ mới.")


# ---- MAIN ----
def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start, pass_args=True))
    dp.add_handler(CommandHandler("admin", admin))
    dp.add_handler(CallbackQueryHandler(button_handler))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, message_handler))

    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()

import telebot
from telebot import types
import yt_dlp
import os

# SOZLAMALAR
TOKEN = '8549655364:AAFdSwQeJzXylvP4-jy40KDa5PCb0vR3K6w'
ADMIN_ID = 8549655364
BOT_USERNAME = "saloh_save_bot" # O'zingizni botingiz username'ini @ siz yozing

bot = telebot.TeleBot(TOKEN)

# ASOSIY MENU (REPLY)
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton("🔍 Musiqa qidirish")
    btn2 = types.KeyboardButton("📞 Murojaat qilish")
    markup.add(btn1, btn2)
    return markup

# INLINE MENU (GURUH VA KANAL UCHUN)
def inline_options():
    markup = types.InlineKeyboardMarkup(row_width=1)
    group_url = f"https://t.me/{BOT_USERNAME}?startgroup=true"
    channel_url = f"https://t.me/{BOT_USERNAME}?startchanneladmin=true"
    
    markup.add(
        types.InlineKeyboardButton("➕ Guruhga qo'shish", url=group_url),
        types.InlineKeyboardButton("📢 Kanalda admin qilish", url=channel_url)
    )
    return markup

# START BUYRUG'I
@bot.message_handler(commands=['start'])
def start(message):
    if message.chat.type == 'private':
        text = "👋 Salom! TikTok va Instagram videolarini yuklovchi botga xush kelibsiz.\n\n🔗 Menga link yuboring (guruhda ham ishlayman!):"
        bot.send_message(message.chat.id, text, reply_markup=main_menu())
        bot.send_message(message.chat.id, "Bot imkoniyatlari:", reply_markup=inline_options())

# GURUHGA QO'SHILGANDA SALOM BERISH
@bot.message_handler(content_types=['new_chat_members'])
def welcome_group(message):
    for member in message.new_chat_members:
        if member.id == bot.get_me().id:
            bot.send_message(message.chat.id, "Salom! Men instagram va boshqa video linki orqali yuklovchiman.")

# ADMIN PANEL
@bot.message_handler(commands=['admin'])
def admin_command(message):
    if message.from_user.id == ADMIN_ID:
        bot.reply_to(message, "👑 **Admin Panel**\n\nFaqat siz ko'ra oladigan maxsus bo'lim.")
    else:
        bot.reply_to(message, "❌ Kechirasiz, bu buyruq faqat bot egasi uchun.")

# MUROJAAT TUGMASI
@bot.message_handler(func=lambda message: message.text == "📞 Murojaat qilish")
def contact_admin(message):
    bot.send_message(message.chat.id, f"🆘 Savol va takliflar uchun: @salokhiddindev")

# AVTOMATIK YUKLASH (GURUH VA LICHKA UCHUN)
@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    url = message.text
    if not url: return

    # TikTok yoki Instagram linki ekanligini tekshirish
    if "tiktok.com" in url or "instagram.com" in url:
        # Xabar lichkada yoki guruhda bo'lishidan qat'iy nazar ishlaydi
        status_msg = bot.send_message(message.chat.id, "⏳", reply_to_message_id=message.message_id)
        
        # Fayl nomi (unique bo'lishi uchun message_id ishlatamiz)
        file_path = f"video_{message.message_id}.mp4"
        
        ydl_opts = {
            'format': 'best',
            'outtmpl': file_path,
            'quiet': True,
            'no_warnings': True
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Telegramga yuborish
            with open(file_path, 'rb') as video:
                bot.send_video(message.chat.id, video, caption="")
            
            # KOMPYUTERDAN O'CHIRISH (Juda muhim!)
            if os.path.exists(file_path):
                os.remove(file_path)
            
            bot.delete_message(message.chat.id, status_msg.message_id)

        except Exception as e:
            bot.edit_message_text("❌ Xatolik! Link noto'g'ri yoki video yopiq profilda.", message.chat.id, status_msg.message_id)
            if os.path.exists(file_path):
                os.remove(file_path)

print("Bot 24/7 rejimda ishga tushdi...")
bot.infinity_polling()
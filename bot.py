import asyncio
from threading import Thread
from flask import Flask
from pyrogram import Client, filters, idle
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ==========================================
# 1. إعدادات الاتصال السري (المفتاح الطويل)
# ==========================================
API_ID = 37862650  
API_HASH = "2bd8b8f3a2e159d480d339acc03acf09" 
BOT_TOKEN = "8561063043:AAHtVFEGxYdexEZtBx-_wRctsHaZuLajXrU" 
SESSION_STRING = "BAJBvPoAOPifxG4iowoVVC7kadlTY5SF5SCXP_qH1T7BW21QFiIhJ2FQFhWsF9TDEvftykIpItolFtUSxnImE9a1Zc-Ywwfxne4Iq0d31v5fkB_-z9jeki7KVW6YuhvFBxUc--okA38uWXj54Q5Vmef-ILEIAteoBIskzasyWF7Fdm7GJEMhsoDnSJhGjyqcoZsAV8DswrRdtMD4v08bG283cz69c5-SYKHU91QyGqhqCkL4hW3iNtGAPotG9G5VqbYrtlagBcUAJjNaEdv_tllPONi_kVa6-7ZmSRmp-a8s2I5SqqbS40k9ssepzjtFjg6glijZFjhob5OSPNhtDgNFUsk3KgAAAAHu9KxKAA" # <--- الصق الكود الطويل جداً هنا بين علامتي التنصيص

# إنشاء البوتات باستخدام الجلسة النصية (لكي لا يفقد الذاكرة أبداً)
userbot = Client("my_userbot", api_id=API_ID, api_hash=API_HASH, session_string=SESSION_STRING)
control_bot = Client("control_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# ==========================================
# 2. السيرفر الوهمي (الخطة السحرية لـ Render)
# ==========================================
app = Flask(__name__)

@app.route('/')
def home():
    return "✅ البوت يعمل بنجاح 24/7!"

def run_server():
    # يعمل على البورت 8080 لكي يقبله موقع Render
    app.run(host="0.0.0.0", port=8080)

# ==========================================
# 3. المتغيرات والقوائم (نفس الكود السابق المعتمد)
# ==========================================
keywords = ["تليجرام", "برمجة"] 
notification_channel_id = None 
bot_is_running = False 
user_steps = {} 

def main_menu_keyboard():
    start_text = "🟢 تشغيل ✅" if bot_is_running else "🟢 تشغيل"
    stop_text = "🔴 إيقاف" if bot_is_running else "🔴 إيقاف ✅"
    
    buttons = [
        [InlineKeyboardButton(start_text, callback_data="start_bot"),
         InlineKeyboardButton(stop_text, callback_data="stop_bot")],
        [InlineKeyboardButton("➕ إضافة كلمة", callback_data="add_word"),
         InlineKeyboardButton("🗑️ حذف كلمة", callback_data="delete_word")],
        [InlineKeyboardButton("👁️ عرض الكلمات", callback_data="show_words"),
         InlineKeyboardButton("🗑️ حذف الكل", callback_data="delete_all")]
    ]
    
    if notification_channel_id is None:
        buttons.append([InlineKeyboardButton("📢 إضافة قناة الإشعارات", callback_data="set_channel")])
    else:
        buttons.append([
            InlineKeyboardButton("📢 تغيير القناة", callback_data="set_channel"),
            InlineKeyboardButton("🗑️ حذف القناة", callback_data="delete_channel")
        ])
    return InlineKeyboardMarkup(buttons)

def confirm_delete_all_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("نعم، أنا متأكد ✅", callback_data="confirm_delete")],
        [InlineKeyboardButton("إلغاء ❌", callback_data="back_to_main")]
    ])

# ==========================================
# 4. لوحة التحكم 
# ==========================================
@control_bot.on_message(filters.command("start") & filters.private)
async def start_panel(client, message):
    user_steps[message.from_user.id] = None 
    await message.reply_text("**أهلاً بك في لوحة تحكم اليوزر بوت 🤖**\n\nاختر من القائمة أدناه:", reply_markup=main_menu_keyboard())

@control_bot.on_message(filters.text & filters.private & ~filters.command("start"))
async def handle_text(client, message):
    user_id = message.from_user.id
    step = user_steps.get(user_id)
    
    if step == "waiting_for_word":
        new_word = message.text.strip()
        if new_word not in keywords:
            keywords.append(new_word)
            await message.reply_text(f"✅ تم إضافة الكلمة بنجاح: **{new_word}**", reply_markup=main_menu_keyboard())
        else:
            await message.reply_text("⚠️ هذه الكلمة موجودة مسبقاً!", reply_markup=main_menu_keyboard())
        user_steps[user_id] = None 
        
    elif step == "waiting_for_channel":
        global notification_channel_id
        user_input = message.text.strip()
        if user_input.isdigit():
            notification_channel_id = f"-100{user_input}"
        else:
            notification_channel_id = user_input
        await message.reply_text(f"✅ **تم إضافة القناة بنجاح!**\nالمعرف: `{notification_channel_id}`", reply_markup=main_menu_keyboard())
        user_steps[user_id] = None

@control_bot.on_callback_query()
async def callback_handler(client, callback_query):
    data = callback_query.data
    global bot_is_running, notification_channel_id
    user_id = callback_query.from_user.id
    
    if data == "back_to_main":
        user_steps[user_id] = None
        await callback_query.edit_message_text("**لوحة التحكم 🤖**", reply_markup=main_menu_keyboard())
    elif data == "start_bot":
        if not bot_is_running:
            bot_is_running = True
            await callback_query.edit_message_reply_markup(reply_markup=main_menu_keyboard())
            await callback_query.answer("✅ تم التشغيل!", show_alert=True)
    elif data == "stop_bot":
        if bot_is_running:
            bot_is_running = False
            await callback_query.edit_message_reply_markup(reply_markup=main_menu_keyboard())
            await callback_query.answer("🛑 تم الإيقاف!", show_alert=True)
    elif data == "show_words":
        text = "**الكلمات المضافة:**\n\n" + "\n".join([f"- {w}" for w in keywords]) if keywords else "فارغة."
        await callback_query.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("رجوع 🔙", callback_data="back_to_main")]]))
    elif data == "add_word":
        user_steps[user_id] = "waiting_for_word"
        await callback_query.edit_message_text("✏️ **أرسل الكلمة:**", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("رجوع 🔙", callback_data="back_to_main")]]))
    elif data == "delete_word":
        if not keywords: return await callback_query.answer("لا توجد كلمات!", show_alert=True)
        buttons = [[InlineKeyboardButton(f"❌ {w}", callback_data=f"del_{w}")] for w in keywords]
        buttons.append([InlineKeyboardButton("رجوع 🔙", callback_data="back_to_main")])
        await callback_query.edit_message_text("اختر الكلمة لحذفها:", reply_markup=InlineKeyboardMarkup(buttons))
    elif data.startswith("del_"):
        w = data.split("_", 1)[1]
        if w in keywords: keywords.remove(w)
        buttons = [[InlineKeyboardButton(f"❌ {x}", callback_data=f"del_{x}")] for x in keywords]
        buttons.append([InlineKeyboardButton("رجوع 🔙", callback_data="back_to_main")])
        await callback_query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(buttons))
    elif data == "delete_all":
        await callback_query.edit_message_text("⚠️ **متأكد من الحذف؟**", reply_markup=confirm_delete_all_keyboard())
    elif data == "confirm_delete":
        keywords.clear()
        await callback_query.edit_message_text("**لوحة التحكم 🤖**", reply_markup=main_menu_keyboard())
    elif data == "set_channel":
        user_steps[user_id] = "waiting_for_channel"
        await callback_query.edit_message_text("📢 **أرسل معرف القناة:**", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("رجوع 🔙", callback_data="back_to_main")]]))
    elif data == "delete_channel":
        notification_channel_id = None
        await callback_query.edit_message_reply_markup(reply_markup=main_menu_keyboard())

# ==========================================
# 5. اليوزر بوت (صائد الرسائل)
# ==========================================
@userbot.on_message(filters.group & filters.text)
async def message_hunter(client, message):
    global bot_is_running, notification_channel_id
    if not bot_is_running or not notification_channel_id: return

    text = message.text
    for word in keywords:
        if word in text:
            chat_title = message.chat.title or "مجموعة غير معروفة"
            sender_id = message.from_user.id if message.from_user else 0
            sender_name = message.from_user.first_name if message.from_user else "مخفي"
            
            msg_link = message.link if message.link else f"https://t.me/c/{str(message.chat.id)[4:]}/{message.id}"
            chat_link = f"https://t.me/{message.chat.username}" if message.chat.username else msg_link

            common_count = "غير معروف"
            if sender_id != 0:
                try:
                    common_chats = await userbot.get_common_chats(sender_id)
                    common_count = str(len(common_chats))
                except Exception:
                    common_count = "مخفي"

            safe_text = text.replace("[", "").replace("]", "")

            final_message = (
                f"🎯 **تم اصطياد رسالة جديدة!**\n\n"
                f"🔑 **الكلمة المفتاحية:** [{word}]({msg_link})\n"
                f"👥 **المجموعة:** [{chat_title}]({chat_link})\n"
                f"🤝 **القروبات المشتركة:** {common_count}\n"
                f"👤 **المرسل:** [{sender_name}](tg://user?id={sender_id})\n\n"
                f"📝 **الرسالة:**\n**[{safe_text}]({msg_link})**"
            )

            try:
                await control_bot.send_message(chat_id=notification_channel_id, text=final_message, disable_web_page_preview=True)
            except Exception: pass
            break 

# ==========================================
# 6. التشغيل النهائي 
# ==========================================
async def main():
    print("🚀 جاري الاتصال بالاستضافة...")
    await userbot.start()
    await control_bot.start()
    print("✅ البوتات جاهزة للاستضافة وتعمل 24/7!")
    await idle()
    await userbot.stop()
    await control_bot.stop()

if __name__ == "__main__":
    # تشغيل السيرفر الوهمي في الخلفية
    Thread(target=run_server).start()
    
    # حل مشكلة اللوب في بايثون
    try: loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    loop.run_until_complete(main())


# import asyncio
# import aiohttp
# from decouple import config

# from aiogram import Bot, Dispatcher, types
# from aiogram.types import (
#     ReplyKeyboardMarkup,
#     KeyboardButton,
#     ReplyKeyboardRemove,
#     InlineKeyboardMarkup,
#     InlineKeyboardButton
# )
# from aiogram.filters import Command
# from aiogram.fsm.state import StatesGroup, State
# from aiogram.fsm.context import FSMContext
# from aiogram.fsm.storage.memory import MemoryStorage


# TOKEN = config("TG_BOT")
# API_URL = config("API_URL")

# bot = Bot(token=TOKEN)
# dp = Dispatcher(storage=MemoryStorage())


# from aiogram.types import BotCommand

# async def set_commands(bot: Bot):
#     commands = [
#         BotCommand(command="start", description="Botni ishga tushirish"),
#         BotCommand(command="help", description="Yordam"),
#     ]
#     await bot.set_my_commands(commands)

# # ================= STATES =================

# class RegisterState(StatesGroup):
#     phone = State()
#     status = State()
#     age = State()
#     day_type = State()
#     time_type = State()


# # ================= START =================

# @dp.message(Command("start"))
# async def start(message: types.Message, state: FSMContext):
#     kb = ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)]
#         ],
#         resize_keyboard=True,
#         one_time_keyboard=True
#     )

#     await state.set_state(RegisterState.phone)
#     await message.answer("Telefon raqamingizni yuboring:", reply_markup=kb)


# # ================= PHONE =================

# @dp.message(RegisterState.phone, lambda m: m.contact)
# async def get_phone(message: types.Message, state: FSMContext):

#     if message.contact.user_id != message.from_user.id:
#         await message.answer("Iltimos o'z raqamingizni yuboring")
#         return

#     await state.update_data(
#         telegram_id=message.from_user.id,
#         full_name=message.from_user.full_name,
#         username=message.from_user.username,
#         phone=message.contact.phone_number
#     )

#     kb = ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="Maktab o'quvchisi")],
#             [KeyboardButton(text="Talaba")],
#             [KeyboardButton(text="Ishlayman")],
#             [KeyboardButton(text="Ishlamayman")],
#         ],
#         resize_keyboard=True
#     )

#     await state.set_state(RegisterState.status)
#     await message.answer("Statusingizni tanlang:", reply_markup=kb)


# # ================= STATUS =================

# @dp.message(RegisterState.status)
# async def get_status(message: types.Message, state: FSMContext):

#     if message.text not in ["Maktab o'quvchisi", "Talaba", "Ishlayman", "Ishlamayman"]:
#         await message.answer("Iltimos tugmalardan birini tanlang")
#         return

#     await state.update_data(status=message.text)

#     await state.set_state(RegisterState.age)
#     await message.answer("Yoshingizni kiriting:")


# # ================= AGE =================

# @dp.message(RegisterState.age)
# async def get_age(message: types.Message, state: FSMContext):

#     if not message.text.isdigit():
#         await message.answer("Iltimos yoshni raqam bilan kiriting")
#         return

#     await state.update_data(age=int(message.text))

#     kb = ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="Juft kunlar")],
#             [KeyboardButton(text="Toq kunlar")],
#             [KeyboardButton(text="Farqi yo'q")]
#         ],
#         resize_keyboard=True
#     )

#     await state.set_state(RegisterState.day_type)
#     await message.answer("Qaysi kunlar mos:", reply_markup=kb)


# # ================= DAY TYPE =================

# @dp.message(RegisterState.day_type)
# async def get_day(message: types.Message, state: FSMContext):

#     await state.update_data(day_type=message.text)

#     kb = ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="Tushgacha")],
#             [KeyboardButton(text="Tushdan keyin")],
#             [KeyboardButton(text="Farqi yo'q")]
#         ],
#         resize_keyboard=True
#     )

#     await state.set_state(RegisterState.time_type)
#     await message.answer("Qaysi vaqt qulay:", reply_markup=kb)


# # ================= TIME + REGISTER =================

# @dp.message(RegisterState.time_type)
# async def finish_register(message: types.Message, state: FSMContext):

#     await state.update_data(time_type=message.text)
#     data = await state.get_data()

#     async with aiohttp.ClientSession() as session:

#         # ✅ Faqat Student fieldlar
#         register_response = await session.post(
#             f"{API_URL}/register/",
#             json={
#                 "telegram_id": data["telegram_id"],
#                 "full_name": data["full_name"],
#                 "username": data["username"],
#                 "phone": data["phone"],
#                 "job_status": data["status"],
#                 "age": data["age"],
#             }
#         )

#         # print("REGISTER STATUS:", register_response.status)
#         # print(await register_response.text())

#         # Kurslarni olish
#         async with session.get(f"{API_URL}/courses/") as response:
#             courses = await response.json()

#     # ❗ state.clear() BU YERDA QILMAYMIZ
#     # Chunki enroll vaqtida day_type va time_type kerak bo‘ladi

#     kb = InlineKeyboardMarkup(
#         inline_keyboard=[
#             [
#                 InlineKeyboardButton(
#                     text=course["name"],
#                     callback_data=f"course_{course['id']}"
#                 )
#             ] for course in courses
#         ]
#     )

#     await message.answer("Kursni tanlang:", reply_markup=kb)


# # ================= ENROLL =================

# @dp.callback_query(lambda c: c.data.startswith("course_"))
# async def enroll(callback: types.CallbackQuery, state: FSMContext):

#     course_id = callback.data.split("_")[1]
#     data = await state.get_data()

#     async with aiohttp.ClientSession() as session:
#         enroll_response = await session.post(
#             f"{API_URL}/enroll/",
#             json={
#                 "telegram_id": data["telegram_id"],
#                 "course_id": course_id,
#                 "day_preference": data["day_type"],
#                 "time_preference": data["time_type"],
#             }
#         )

#         # print("ENROLL STATUS:", enroll_response.status)
#         # print(await enroll_response.text())

#     await state.clear()  # ✅ endi tozalaymiz

#     await callback.message.answer("✅ Siz kursga yozildingiz!")
#     await callback.answer()


# # ================= MAIN =================

# async def main():
#     await set_commands(bot)
#     await dp.start_polling(bot)


# if __name__ == "__main__":
#     asyncio.run(main())

# aiofiles==25.1.0
# aiogram==3.25.0
# aiohappyeyeballs==2.6.1
# aiohttp==3.13.3
# aiosignal==1.4.0
# annotated-types==0.7.0
# asgiref==3.11.1
# attrs==25.4.0
# certifi==2026.2.25
# charset-normalizer==3.4.4
# Django==5.2.11
# djangorestframework==3.16.1
# frozenlist==1.8.0
# idna==3.11
# magic-filter==1.0.12
# multidict==6.7.1
# ngrok==1.4.0
# propcache==0.4.1
# psycopg2-binary==2.9.11
# pydantic==2.12.5
# pydantic_core==2.41.5
# python-decouple==3.8
# requests==2.32.5
# sqlparse==0.5.5
# typing-inspection==0.4.2
# typing_extensions==4.15.0
# tzdata==2025.3
# urllib3==2.6.3
# yarl==1.22.0


import asyncio
import logging
import aiohttp
from decouple import config

from aiogram import Bot, Dispatcher, types, F
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    BotCommand,
)
from aiogram.filters import Command, CommandStart
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

# ================= LOGGING =================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
    ]
)
logger = logging.getLogger(__name__)

# ================= CONFIG =================

TOKEN        = config("TG_BOT")
API_URL      = config("API_URL")               # https://your-django.onrender.com/api
WEBHOOK_HOST = config("WEBHOOK_HOST")          # https://your-bot.onrender.com
ADMIN_IDS    = [
    int(x.strip())
    for x in config("ADMIN_IDS", default="").split(",")
    if x.strip().isdigit()
]

WEBHOOK_PATH = f"/webhook/{TOKEN}"
# WEBHOOK_URL  = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"
WEB_HOST     = "0.0.0.0"
WEB_PORT     = int(config("PORT", default=8080))

bot = Bot(token=TOKEN)
dp  = Dispatcher(storage=MemoryStorage())


# ================= STATES =================

class RegisterState(StatesGroup):
    full_name = State()
    age       = State()
    phone     = State()
    status    = State()
    day_type  = State()
    time_type = State()


# ================= HELPERS =================

# async def notify_admins(text: str):
#     """Barcha adminlarga xabar yuboradi."""
#     for admin_id in ADMIN_IDS:
#         try:
#             await bot.send_message(admin_id, text, parse_mode="HTML")
#         except Exception as e:
#             logger.warning(f"Admin {admin_id} ga xabar yuborishda xato: {e}")
# async def notify_admins(text: str):
#     """Barcha adminlarga xabar yuboradi."""
#     for admin_id in ADMIN_IDS:
#         try:
#             await bot.send_message(admin_id, text, parse_mode="HTML")
#         except Exception as e:
#             logger.warning(f"Admin {admin_id} ga xabar yuborishda xato: {e}")

# async def check_duplicate(telegram_id: int) -> bool:
#     """Foydalanuvchi avval ro'yxatdan o'tganini tekshiradi."""
#     try:
#         async with aiohttp.ClientSession() as session:
#             async with session.get(f"{API_URL}/students/{telegram_id}/") as resp:
#                 return resp.status == 200
#     except Exception as e:
#         logger.error(f"Duplicate check xatosi: {e}")
#         return False


# ================= KEYBOARDS =================

STATUS_KB = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Maktab o'quvchisi"), KeyboardButton(text="Talaba")],
        [KeyboardButton(text="Ishlayman"),          KeyboardButton(text="Ishlamayman")],
    ],
    resize_keyboard=True,
)

DAY_KB = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Juft kunlar"), KeyboardButton(text="Toq kunlar")],
        [KeyboardButton(text="Farqi yo'q")],
    ],
    resize_keyboard=True,
)

TIME_KB = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Tushgacha"), KeyboardButton(text="Tushdan keyin")],
        [KeyboardButton(text="Farqi yo'q")],
    ],
    resize_keyboard=True,
)

PHONE_KB = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)]],
    resize_keyboard=True,
    one_time_keyboard=True,
)

VALID_STATUSES  = ["Maktab o'quvchisi", "Talaba", "Ishlayman", "Ishlamayman"]
VALID_DAYS      = ["Juft kunlar", "Toq kunlar", "Farqi yo'q"]
VALID_TIMES     = ["Tushgacha", "Tushdan keyin", "Farqi yo'q"]


# ================= STARTUP / SHUTDOWN =================

async def on_startup(bot: Bot):
    await bot.set_webhook(WEBHOOK_URL, drop_pending_updates=True)
    await bot.set_my_commands([
        BotCommand(command="start", description="Ro'yxatdan o'tish"),
    ])
    logger.info(f"Webhook o'rnatildi: {WEBHOOK_URL}")


async def on_shutdown(bot: Bot):
    await bot.delete_webhook()
    logger.info("Webhook o'chirildi.")


# ================= /start =================

@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()

    # Duplicate tekshiruvi
    # if await check_duplicate(message.from_user.id):
    #     await message.answer(
    #         "✅ Siz avval ro'yxatdan o'tgansiz!\n\n"
    #         "Muammo bo'lsa admin bilan bog'laning.",
    #         reply_markup=ReplyKeyboardRemove(),
    #     )
    #     return

    await state.set_state(RegisterState.full_name)
    await message.answer(
        "👋 <b>IT Klasterga xush kelibsiz!</b>\n\n"
        "Ro'yxatdan o'tish uchun bir necha savollarga javob bering.\n\n"
        "Ism va familiyangizni kiriting:",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="HTML",
    )


# ================= FULL NAME =================

@dp.message(RegisterState.full_name)
async def get_full_name(message: types.Message, state: FSMContext):
    if not message.text:
        await message.answer("Iltimos matn kiriting.")
        return

    parts = message.text.strip().split()
    if len(parts) < 2:
        await message.answer("❗ Iltimos ism <b>va</b> familiyangizni to'liq kiriting.\nMasalan: <i>Ali Valiyev</i>", parse_mode="HTML")
        return

    await state.update_data(
        telegram_id=message.from_user.id,
        full_name=message.text.strip(),
        username=message.from_user.username or "",
    )
    await state.set_state(RegisterState.age)
    await message.answer("Yoshingizni kiriting (raqamda):")


# ================= AGE =================

@dp.message(RegisterState.age)
async def get_age(message: types.Message, state: FSMContext):
    if not message.text or not message.text.strip().isdigit():
        await message.answer("❗ Iltimos yoshni faqat raqam bilan kiriting. Masalan: <i>22</i>", parse_mode="HTML")
        return

    age = int(message.text.strip())
    if age < 10 or age > 70:
        await message.answer("❗ Yosh 10 va 70 orasida bo'lishi kerak.")
        return

    await state.update_data(age=age)
    await state.set_state(RegisterState.phone)
    await message.answer("Telefon raqamingizni yuboring:", reply_markup=PHONE_KB)


# ================= PHONE =================

@dp.message(RegisterState.phone, F.contact)
async def get_phone(message: types.Message, state: FSMContext):
    if message.contact.user_id != message.from_user.id:
        await message.answer("❗ Iltimos <b>o'z</b> raqamingizni yuboring.", parse_mode="HTML")
        return

    await state.update_data(phone=message.contact.phone_number)
    await state.set_state(RegisterState.status)
    await message.answer("Statusingizni tanlang:", reply_markup=STATUS_KB)


@dp.message(RegisterState.phone)
async def get_phone_wrong(message: types.Message):
    await message.answer("❗ Iltimos tugmani bosib raqamingizni yuboring.", reply_markup=PHONE_KB)


# ================= STATUS =================

@dp.message(RegisterState.status)
async def get_status(message: types.Message, state: FSMContext):
    if message.text not in VALID_STATUSES:
        await message.answer("❗ Iltimos tugmalardan birini tanlang.", reply_markup=STATUS_KB)
        return

    await state.update_data(status=message.text)
    await state.set_state(RegisterState.day_type)
    await message.answer("Qaysi kunlar mos?", reply_markup=DAY_KB)


# ================= DAY TYPE =================

@dp.message(RegisterState.day_type)
async def get_day(message: types.Message, state: FSMContext):
    if message.text not in VALID_DAYS:
        await message.answer("❗ Iltimos tugmalardan birini tanlang.", reply_markup=DAY_KB)
        return

    await state.update_data(day_type=message.text)
    await state.set_state(RegisterState.time_type)
    await message.answer("Qaysi vaqt qulay?", reply_markup=TIME_KB)


# ================= TIME TYPE + REGISTER =================

@dp.message(RegisterState.time_type)
async def finish_register(message: types.Message, state: FSMContext):
    if message.text not in VALID_TIMES:
        await message.answer("❗ Iltimos tugmalardan birini tanlang.", reply_markup=TIME_KB)
        return

    await state.update_data(time_type=message.text)
    data = await state.get_data()

    await message.answer("⏳ Ma'lumotlar saqlanmoqda...", reply_markup=ReplyKeyboardRemove())

    try:
        async with aiohttp.ClientSession() as session:

            # --- REGISTER ---
            register_resp = await session.post(
                f"{API_URL}/register/",
                json={
                    "telegram_id": data["telegram_id"],
                    "full_name":   data["full_name"],
                    "username":    data.get("username", ""),
                    "phone":       data["phone"],
                    "job_status":  data["status"],
                    "age":         data["age"],
                },
                timeout=aiohttp.ClientTimeout(total=10),
            )

            if register_resp.status not in (200, 201):
                err = await register_resp.text()
                logger.error(f"Register xatosi ({register_resp.status}): {err}")
                await message.answer(
                    "❌ Ro'yxatdan o'tishda xatolik yuz berdi.\n"
                    "Iltimos /start bosib qayta urinib ko'ring."
                )
                await state.clear()
                return

            # --- COURSES ---
            async with session.get(
                f"{API_URL}/courses/",
                timeout=aiohttp.ClientTimeout(total=10),
            ) as courses_resp:

                if courses_resp.status != 200:
                    logger.error(f"Kurslar yuklanmadi: {courses_resp.status}")
                    await message.answer(
                        "✅ Ro'yxatdan o'tdingiz!\n\n"
                        "❌ Lekin kurslarni yuklashda xatolik. Admin bilan bog'laning."
                    )
                    await state.clear()
                    return

                courses = await courses_resp.json()

    except aiohttp.ClientConnectorError:
        logger.error("API ga ulanib bo'lmadi (ClientConnectorError)")
        await message.answer("❌ Server bilan bog'lanib bo'lmadi. Keyinroq urinib ko'ring.")
        await state.clear()
        return
    except asyncio.TimeoutError:
        logger.error("API so'rovi vaqti tugadi (Timeout)")
        await message.answer("❌ Server javob bermadi. Keyinroq urinib ko'ring.")
        await state.clear()
        return
    except Exception as e:
        logger.exception(f"Kutilmagan xato (finish_register): {e}")
        await message.answer("❌ Noma'lum xatolik yuz berdi. Admin bilan bog'laning.")
        await state.clear()
        return


# async def notify_admins(text: str):
#     """Barcha adminlarga xabar yuboradi."""
#     for admin_id in ADMIN_IDS:
#         try:
#             await bot.send_message(admin_id, text, parse_mode="HTML")
#         except Exception as e:
#             logger.warning(f"Admin {admin_id} ga xabar yuborishda xato: {e}")


    # --- ADMIN NOTIFICATION ---
    # await notify_admins(
    #     f"🆕 <b>Yangi ro'yxat!</b>\n\n"
    #     f"👤 Ism: {data['full_name']}\n"
    #     f"📞 Tel: {data['phone']}\n"
    #     f"🎂 Yosh: {data['age']}\n"
    #     f"💼 Status: {data['status']}\n"
    #     f"📅 Kunlar: {data['day_type']}\n"
    #     f"⏰ Vaqt: {data['time_type']}\n"
    #     f"🔗 Username: @{data.get('username') or 'yo‘q'}\n"
    #     f"🆔 Telegram ID: <code>{data['telegram_id']}</code>",
    #     parse_mode="HTML"
    # )

    if not courses:
        await message.answer(
            "✅ Ro'yxatdan muvaffaqiyatli o'tdingiz!\n\n"
            "Hozircha faol kurslar mavjud emas. Tez orada qo'shiladi."
        )
        await state.clear()
        return

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=course["name"], callback_data=f"course_{course['id']}")]
            for course in courses
        ]
    )

    await message.answer(
        "✅ <b>Ro'yxatdan o'tdingiz!</b>\n\nQaysi kursga yozilmoqchisiz?",
        reply_markup=kb,
        parse_mode="HTML",
    )


# ================= ENROLL =================

@dp.callback_query(F.data.startswith("course_"))
async def enroll(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()

    course_id = callback.data.split("_")[1]
    data = await state.get_data()

    if not data.get("telegram_id"):
        await callback.message.answer(
            "❗ Sessiya tugadi. Iltimos /start bosib qayta boshlang."
        )
        return

    try:
        async with aiohttp.ClientSession() as session:
            enroll_resp = await session.post(
                f"{API_URL}/enroll/",
                json={
                    "telegram_id":    data["telegram_id"],
                    "course_id":      course_id,
                    "day_preference":  data["day_type"],
                    "time_preference": data["time_type"],
                },
                timeout=aiohttp.ClientTimeout(total=10),
            )

            if enroll_resp.status != 201:
                err = await enroll_resp.text()
                logger.error(f"Enroll xatosi ({enroll_resp.status}): {err}")
                await callback.message.answer(
                    "❌ Kursga yozilishda xatolik yuz berdi. Admin bilan bog'laning."
                )
                return

            enroll_data = await enroll_resp.json()

    except asyncio.TimeoutError:
        await callback.message.answer("❌ Server javob bermadi. Qayta urinib ko'ring.")
        return
    except Exception as e:
        logger.exception(f"Enroll xatosi: {e}")
        await callback.message.answer("❌ Noma'lum xatolik. Admin bilan bog'laning.")
        return

    await state.clear()

    course_name = enroll_data.get("course_name", "kursga")
    await callback.message.answer(
        f"🎉 <b>Tabriklaymiz!</b>\n\n"
        f"Siz <b>{course_name}</b> ga muvaffaqiyatli yozildingiz!\n\n"
        f"Tez orada admin siz bilan bog'lanadi.",
        parse_mode="HTML",
    )

    # Adminlarga enroll xabari
    # await notify_admins(
    #     f"📚 <b>Yangi yozilish!</b>\n\n"
    #     f"👤 {data['full_name']}\n"
    #     f"📞 {data['phone']}\n"
    #     f"📖 Kurs: {course_name}\n"
    #     f"🆔 <code>{data['telegram_id']}</code>"
    # )


# ================= UNKNOWN MESSAGES =================

@dp.message()
async def unknown_message(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        await message.answer(
            "Ro'yxatdan o'tish uchun /start bosing.",
            reply_markup=ReplyKeyboardRemove(),
        )


# ================= MAIN =================

async def main():
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    app = web.Application()
    webhook_handler = SimpleRequestHandler(dispatcher=dp, bot=bot)
    webhook_handler.register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host=WEB_HOST, port=WEB_PORT)
    await site.start()

    logger.info(f"Bot ishga tushdi. Port: {WEB_PORT}")
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
import os
import asyncio
import logging
import requests
from aiogram import Bot, Dispatcher, types
from aiogram.fsm.storage.memory import MemoryStorage
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY")

bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
groq_client = Groq(api_key=GROQ_API_KEY)

def get_company_knowledge(lang: str) -> str:
    filename = f"data/company_base_{lang}.md"
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Информация временно недоступна."

def detect_language(text: str) -> str:
    text_lower = text.lower()
    
    # Қазақша кілт сөздер
    kz_words = ["баға", "қанша", "бар ма", "қай", "қала", "сәлем", "рахмет", "бояу", "краскасы"]
    # Ағылшынша кілт сөздер
    en_words = ["price", "how much", "hello", "hi", "where", "available", "shop", "address", "is there"]
    
    if any(word in text_lower for word in kz_words):
        return "kz"
    if any(word in text_lower for word in en_words):
        return "en"
    return "ru"

def search_product_on_site(query: str) -> str:
    url = f"https://centr-krasok.kz/api/search?q={query}"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            products_list = response.json()
            if not products_list or len(products_list) == 0:
                return "NOT_FOUND"
            
            top_products = products_list[:3]
            clean_result = []
            for prod in top_products:
                name = prod.get('name', 'Product')
                price = prod.get('price', 'Уточняйте')
                slug = prod.get('slug', prod.get('id', ''))
                link = f"https://centr-krasok.kz/catalog/{slug}" if slug else url
                clean_result.append(f"- {name} | Price: {price} | Link: {link}")
            return "\n".join(clean_result)
        return "NOT_FOUND"
    except Exception:
        return "NOT_FOUND"

USER_CONTEXTS = {}

@dp.message()
async def handle_user_message(message: types.Message):
    user_id = message.from_user.id
    user_text = message.text

    if not user_text:
        return

    lang = detect_language(user_text)
    if user_text.lower() == "/start":
        intros = {
            "kz": "🎨 **\"Центр Красок №1\" онлайн-кеңесшісіне қош келдіңіз!**\n\nМаған тауар атауын жазыңыз немесе дүкен мекенжайларын сұраңыз.👇",
            "ru": "🎨 **Добро пожаловать в онлайн-консультант \"Центр Красок №1\"!**\n\nНапишите мне название товара или спросите адреса магазинов.👇",
            "en": "🎨 **Welcome to \"Centr Krasok #1\" online assistant!**\n\nType a product name or ask for store locations.👇"
        }
        await message.answer(intros[lang], parse_mode="Markdown")
        return

    await bot.send_chat_action(chat_id=message.chat.id, action="typing")

    # Сайттан іздеу
    trigger_words = ["краска", "бояу", "штукатурка", "баға", "цена", "бар ма", "есть", "dulux", "oikos", "anza", "price"]
    product_data = ""
    if any(word in user_text.lower() for word in trigger_words):
        product_data = search_product_on_site(user_text)

    knowledge = get_company_knowledge(lang)
    
    prompts = {
        "kz": f"Сіз ресми ИИ-көмекшісіз. Жауапты ТЕК ҚАНА ҚАЗАҚША, өте қысқа қайтарыңыз. База: {knowledge}. Егер тауар табылмаса ('NOT_FOUND'), 'Бұл тауар сайтта табылған жоқ, менеджерге хабарласыңыз: +7 (778) 061-50-00' деп жазыңыз.",
        "ru": f"Вы официальный ИИ-ассистент. Отвечайте СТРОГО НА РУССКОМ, очень кратко. База: {knowledge}. Если товар не найден ('NOT_FOUND'), напишите: 'Данного товара нет на сайте, свяжитесь с менеджером: +7 (778) 061-50-00'.",
        "en": f"You are an official AI assistant. Answer STROGO IN ENGLISH, very briefly. Base: {knowledge}. If product is 'NOT_FOUND', reply: 'This product is not found on the website, please contact manager: +7 (778) 061-50-00'."
    }

    current_prompt = user_text
    if product_data:
        current_prompt += f"\n[Search results: {product_data}]"

    if user_id not in USER_CONTEXTS:
        USER_CONTEXTS[user_id] = []

    messages_payload = [{"role": "system", "content": prompts[lang]}]
    for msg in USER_CONTEXTS[user_id]:
        messages_payload.append(msg)
    messages_payload.append({"role": "user", "content": current_prompt})

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages_payload,
            temperature=0.1,
            max_tokens=400
        )
        
        ai_answer = response.choices[0].message.content
        
        USER_CONTEXTS[user_id].append({"role": "user", "content": user_text})
        USER_CONTEXTS[user_id].append({"role": "assistant", "content": ai_answer})
        
        if len(USER_CONTEXTS[user_id]) > 4:
            USER_CONTEXTS[user_id] = USER_CONTEXTS[user_id][-4:]
            
        await message.answer(ai_answer, parse_mode="Markdown")

    except Exception as e:
        logging.error(f"Error: {e}")
        error_msgs = {
            "kz": "Байланыс арнасы бос емес. Менеджер: +7 (778) 061-50-00",
            "ru": "Линия занята. Менеджер: +7 (778) 061-50-00",
            "en": "Line is busy. Manager: +7 (778) 061-50-00"
        }
        await message.answer(error_msgs[lang])

async def main():
    logging.info("3 тілде таза сөйлейтін Groq боты қосылды!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
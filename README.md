# 🎨 Telegram AI-Assistant | "Центр Красок №1"

Халықаралық деңгейдегі **Groq API (Llama 3.1)** моделі негізінде жасалған, 3 тілде (Қазақша, Орысша, Ағылшынша) еркін сөйлейтін ақылды Telegram бот-консультант. Бот компанияның ішкі мәліметтер базасымен жұмыс істейді және нақты уақытта (Real-time) сайттың іздеу API жүйесінен тауарларды сүзіп таба алады.

---

## 🔥 Негізгі ерекшеліктері (Features)

*   **🌐 Көптілділік (Multi-language):** Клиенттің жазған тілін (`KZ`, `RU`, `EN`) автоматты түрде таниды және тек сол тілде жауап береді.
*   **🧠 Clean Architecture & Токен үнемдеу:** Компания базасы тілдерге бөлініп `data/` папкасында сақталады. ИИ-ге тек сұралған тілдегі қысқа база жіберіледі, бұл токен шығынын 3 есе азайтады.
*   **🛒 Динамикалық тауар іздеу:** `api/search?q=...` сұранысы арқылы сайт деректерін өңдейді. Үлкен JSON деректерді Python деңгейінде сүзгіден өткізіп, тек ең маңызды 3 тауарды сілтемесімен (`[Название](ссылка)`) ұсынады.
*   **🔒 Жоғары қауіпсіздік:** Құпия кілттер (`Telegram Token`, `Groq API Key`) `.env` файлында жасырылған және `.gitignore` арқылы толық қорғалған.

---

## 📁 Жобаның папка құрылымы (Project Structure)

```text
├── data/
│   ├── company_base_en.md   # Ағылшынша мәліметтер базасы
│   ├── company_base_kz.md   # Қазақша мәліметтер базасы
│   └── company_base_ru.md   # Орысша мәліметтер базасы
├── .env                     # Құпия кілттер (GitHub-қа жүктелмейді)
├── .env.example             # Кілттер шаблоны
├── .gitignore               # Жасыру ережелері
├── bot.py                   # Боттың негізгі коды (aiogram 3.x)
├── README.md                # Жоба сипаттамасы
└── requirements.txt         # Қажетті кітапханалар тізімі
```
## 🛠 Жобаны іске қосу нұсқаулығы (Installation)

**1. Репозиторийді көшіру**
git clone [https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git](https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git)
cd YOUR_REPOSITORY

**3. Қажетті кітапханаларды орнату**
pip install -r requirements.txt

**4. Экологиялық айнымалыларды баптау**
.env.example файлының атын .env деп өзгертіп, өз кілттеріңізді жазыңыз:
TELEGRAM_BOT_TOKEN=8874949510:AAEgVZZAKNyx...
GROQ_API_KEY=gsk_yc0ZRswi1bYvShiEmG5...

**5. Ботты іске қосу**
python bot.py

## 🛠 Технологиялық стек (Tech Stack)

Language: Python 3.10+

Framework: Aiogram 3.x (Asyncio Telegram bot framework)

AI Engine: Groq SDK & Llama 3.1 (8B Instant)

Data Format: Markdown / JSON

Libraries: requests, python-dotenv
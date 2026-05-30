import os
import telebot
from google import genai
from google.genai import types
from flask import Flask

# Запуск фонового веб-сервера для хостингу Render
app = Flask('')

@app.route('/')
def home():
    return "Бот працює стабільно!"

# === НАЛАШТУВАННЯ ТОКЕНІВ ===
TELEGRAM_TOKEN = "СЮДИ_ВСТАВ_ТОКЕН_ВІД_BOTFATHER"
GEMINI_KEY = "СЮДИ_ВСТАВ_СВІЙ_КЛЮЧ_GEMINI"
# ============================

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = genai.Client(api_key=GEMINI_KEY)

def ask_gemini(user_task, file_content=""):
    # Складаємо чітке завдання для моделі
    full_prompt = f"Завдання користувача: {user_task}\n"
    if file_content:
        full_prompt += f"Вміст наявного файлу для обробки або виправлення:\n{file_content}\n"

    try:
        # Використовуємо системну інструкцію (system_instruction) — це найсуворіший спосіб керування ШІ
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=full_prompt,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Ти — закритий програмний компилятор та робот-кодер. "
                    "Твоя єдина функція — повертати робочий та чистий код. "
                    "КРИТИЧНЕ ПРАВИЛО: Тобі суворо заборонено писати будь-які пояснення, коментарі, "
                    "вступи, висновки, людські слова чи зауваження. Не пиши нічого, крім коду програми. "
                    "Якщо ти не розумієш завдання або вхідні дані занадто заплутані, "
                    "виведи рівно один рядок тексту: # Помилка: Не вдалося згенерувати код за цим запитом."
                ),
                temperature=0.1 # Знижуємо температуру до мінімуму, щоб ШІ не фантазував і писав чітко
            )
        )
        
        text = response.text
        
        # Видаляємо випадкові маркдаун-теги оформлення коду, якщо ШІ їх все одно додав
        clean_text = text.replace("```python", "").replace("```html", "").replace("```js", "").replace("```css", "").replace("```", "")
        
        # Перевірка на пусту відповідь
        if not clean_text.strip():
            return "# Помилка: ШІ повернув порожній результат. Спробуйте змінити опис завдання."
            
        return clean_text.strip()
        
    except Exception as e:
        # Якщо впав сам запит до API Gemini, бот не надішле сміття, а акуратно повідомить
        return f"# Внутрішня помилка ШІ сервісу. Спробуйте пізніше.\n# Деталі: {str(e)}"

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "🤖 AI Code-Only Bot активовано.\nНадішли завдання або файл — отримаєш виключно чистий код.")

@bot.message_handler(content_types=['document'])
def handle_docs(message):
    task = message.caption if message.caption else "Оптимізуй або виправ цей код"
    try:
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        file_content = downloaded_file.decode('utf-8')
        
        ai_code = ask_gemini(task, file_content)
        bot.reply_to(message, f"```\n{ai_code}\n```", parse_mode="Markdown")
    except Exception:
        bot.reply_to(message, "
http://googleusercontent.com/immersive_entry_chip/0

### Що тепер змінилося в логіці?
1. **`system_instruction`:** Ми додали жорстку системну вказівку. Вона має вищий пріоритет, ніж звичайний текст, тому Gemini тепер знає, що за будь-яких умов розмовляти людською мовою заборонено.
2. **`temperature=0.1`:** Ми «прикрутили» творчість нейромережі. Чим нижче цей параметр, тим більш передбачуваним, точним і сухим стає код.
3. **Захисний текст:** Якщо Gemini все одно заплутається в завданні, він не почне писати дивні тексти, а просто видасть один стандартний рядок: `# Помилка: Не вдалося згенерувати код...`.

Просто онови цей файл у себе на GitHub, і Render автоматично перезапустить твого бота вже з новими виправленнями!
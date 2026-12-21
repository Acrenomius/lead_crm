# FastAPI Lead CRM + Telegram Integration

Veb-saytdagi ariza shaklidan (forma) kelgan mijoz ma'lumotlarini **SQLite** bazasiga saqlaydigan va darhol **Telegram** kanal/guruh yoki shaxsiy akkauntga xabar yuboradigan yengil CRM tizimi.

## Xususiyatlari
- Dark frosted-glassmorphism dizayndagi HTML ariza formasi
- Arizalarni `SQLite` (`leads.db`) bazasiga avtomatik saqlash
- Telegram Bot API orqali darhol bildirishnoma yuborish
- `/api/leads` endpoint orqali saqlangan arizalar ro'yxatini JSON ko'rinishida olish

## Texnologiyalar
- **Backend:** FastAPI, Uvicorn, HTTPX
- **Frontend:** HTML5, CSS3, Jinja2
- **Database:** SQLite
- **Integration:** Telegram Bot API

## Ishga tushirish

```bash
git clone [https://github.com/Acrenomius/lead_crm.git](https://github.com/Acrenomius/lead_crm.git)
cd lead_crm
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# .env ichiga BOT_TOKEN va CHAT_ID yozing
uvicorn main:app --reload

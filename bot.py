import os
import logging
import asyncio
from datetime import date, timedelta
from telegram import Bot
from telegram.ext import Application
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID   = int(os.environ.get("CHAT_ID"))
RACUN     = os.environ.get("RACUN")

# Lista clanova — godina nije bitna, koristi se samo mesec i dan
MEMBERS = [
    {"name": "Uroš Jovičić",        "date": (1, 5)},
    {"name": "Marko Stanković",      "date": (1, 28)},
    {"name": "Ognjen Josifov",       "date": (2, 15)},
    {"name": "Aleksa Jovanović",     "date": (3, 9)},
    {"name": "Aleksandar Topalović", "date": (5, 10)},
    {"name": "Aleksa Nikolić",       "date": (5, 30)},
    {"name": "Viktor Bioračić",      "date": (6, 7)},
    {"name": "Aleksa Juranovič",     "date": (6, 12)},
    {"name": "Igor Mitić",           "date": (7, 8)},
    {"name": "Nemanja Jovičić",      "date": (7, 10)},
    {"name": "Bojan Bjelogrlić",     "date": (9, 12)},
    {"name": "Đorđije Eraković",     "date": (12, 11)},
]

def get_birthday_this_year(month: int, day: int) -> date:
    today = date.today()
    try:
        bd = date(today.year, month, day)
    except ValueError:
        bd = date(today.year, month, 28)
    if bd < today:
        bd = date(today.year + 1, month, day)
    return bd

def days_until(month: int, day: int) -> int:
    return (get_birthday_this_year(month, day) - date.today()).days

async def daily_check(bot: Bot):
    today = date.today()
    logger.info(f"Daily check: {today}")

    for m in MEMBERS:
        name = m["name"]
        month, day = m["date"]
        days = days_until(month, day)
        bd = get_birthday_this_year(month, day)

        # Pocetak meseca — najava ko ima rodjendan taj mesec
        if today.day == 1:
            for member in MEMBERS:
                mm, dd = member["date"]
                if mm == today.month:
                    msg = (
                        f"🎂 Ovog meseca je rođendan: *{member['name']}* "
                        f"({dd:02d}.{mm:02d}.)\n\n"
                        f"Počnite sa organizacijom! 🎁"
                    )
                    await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")
                    await asyncio.sleep(1)
            break  # Pošalji sve odjednom na početku meseca, ne ponavljaj po petlji

        # T-7: prvi podsetnik sa brojem racuna
        if days == 7:
            msg = (
                f"⏰ Za 7 dana je rođendan: *{name}* ({day:02d}.{month:02d}.)\n\n"
                f"Vreme je da organizujete poklon! 🎁\n\n"
                f"💳 Uplatite na:\n`{RACUN}`\n\n"
                f"Dogovorite se oko iznosa i poklona."
            )
            await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")

        # T-3: drugi podsetnik sa brojem racuna
        elif days == 3:
            msg = (
                f"⚠️ Još samo 3 dana do rođendana: *{name}* ({day:02d}.{month:02d}.)\n\n"
                f"Ko još nije uplatio — poslednji poziv! 💸\n\n"
                f"💳 Broj računa:\n`{RACUN}`"
            )
            await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")

        # T=0: srecan rodjendan
        elif days == 0:
            msg = (
                f"🎉🎂 Danas je rođendan *{name}*! 🎂🎉\n\n"
                f"Srećan rođendan! 🥳🎊\n\n"
                f"Predajte poklon danas!"
            )
            await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")

async def main():
    app = Application.builder().token(BOT_TOKEN).build()

    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        daily_check,
        trigger=CronTrigger(hour=9, minute=0),
        args=[app.bot],
        id="daily_birthday_check",
        replace_existing=True
    )
    scheduler.start()
    logger.info("Bot pokrenut — daily check u 09:00 svakog dana")

    # Drzi bota aktivnim
    await app.initialize()
    await app.start()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())

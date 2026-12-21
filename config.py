from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite://app.db')
    
    BOT_TOKEN = os.getenv('BOT_TOKEN', '')
    # BotFatherdagi Web App manzili, masalan https://domen.uz/play
    WEBAPP_URL = os.getenv('WEBAPP_URL', '').rstrip('/')
    # t.me/username/shortname?startapp=... guruh va inline xabarda mini ilovani ochadi
    BOT_USERNAME = os.getenv('BOT_USERNAME', '').lstrip('@')
    WEBAPP_SHORT_NAME = os.getenv('WEBAPP_SHORT_NAME', '')

    @staticmethod
    def admin_ids() -> set[int]:
        ids = set()
        for part in os.getenv('CHESS_ADMIN_IDS', '').split(','):
            part = part.strip()
            if part.isdigit():
                ids.add(int(part))
        return ids

class ShaxmatEmojies:
    WHITE_PIYODA = 5276021646988171521
    BLACK_PIYODA = 5278611318994132225
    WHITE_OT = 5276210621254229229
    BLACK_OT = 5278578041587522206
    WHITE_FIL = 5276149237581632691
    BLACK_FIL = 5276024984177760096
    WHITE_RUH = 5278575125304728303
    BLACK_RUH = 5278381237596085307
    WHITE_FARZIN = 5278691506033548358
    BLACK_FARZIN = 5278554170159289937
    WHITE_QIROL = 5278437450128055019
    BLACK_QIROL = 5276461516063790966

    

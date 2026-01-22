import os
from typing import List


def get_admin_ids() -> List[int]:
    """Get list of admin Telegram user IDs from environment"""
    admin_ids_str = os.getenv("ADMIN_TELEGRAM_IDS", "")
    
    if not admin_ids_str:
        return []
    
    admin_ids = []
    for aid in admin_ids_str.split(","):
        aid = aid.strip()
        if aid.isdigit():
            admin_ids.append(int(aid))
    
    return admin_ids


def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    return user_id in get_admin_ids()


WEB_APP_URL = os.getenv("WEB_APP_URL", "https://your-cloudflare-tunnel.trycloudflare.com")

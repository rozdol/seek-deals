import os
from dotenv import load_dotenv

load_dotenv()

# Provider configurations
PROVIDERS = {
    "Blue Guardian": {
        "website": "https://www.blueguardian.com",
        "instagram": "https://www.instagram.com/blueguardiancom",
        "twitter": "https://x.com/blueguardiancom"
    },
    "E8 Markets": {
        "website": "https://e8markets.com",
        "instagram": "https://www.instagram.com/e8marketscom",
        "twitter": "https://x.com/E8Markets"
    },
    "FundingPips": {
        "website": "https://fundingpips.com",
        "instagram": "https://www.instagram.com/fundingpips",
        "twitter": "https://x.com/fundingpips"
    }
}

# API Keys (set in .env file)
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
TWITTER_API_KEY = os.getenv("TWITTER_API_KEY")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET")
TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN")
TWITTER_ACCESS_TOKEN_SECRET = os.getenv("TWITTER_ACCESS_TOKEN_SECRET")

# Database
DATABASE_PATH = "deals_monitor.db"

# Monitoring settings
SCREENSHOT_DIR = "screenshots"
MONITORING_INTERVAL = 30  # minutes
MAX_RETRIES = 3
REQUEST_TIMEOUT = 30

# Offer keywords to look for
OFFER_KEYWORDS = [
    "discount", "offer", "deal", "promotion", "sale", "coupon", "code",
    "bonus", "cashback", "rebate", "free", "save", "reduced", "special",
    "limited time", "flash sale", "clearance", "markdown"
]

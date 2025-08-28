import logging
import requests
import tweepy
from bs4 import BeautifulSoup
import re
from datetime import datetime, timedelta
from config import (
    PROVIDERS, OFFER_KEYWORDS, TWITTER_API_KEY, TWITTER_API_SECRET,
    TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET, REQUEST_TIMEOUT
)

logger = logging.getLogger(__name__)

class WebsiteMonitor:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def check_for_offers(self, url, provider_name):
        """Check website for offers and return relevant content"""
        try:
            logger.info(f"Checking website: {url}")
            response = self.session.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            text = soup.get_text()
            
            # Look for offer keywords
            offers_found = []
            for keyword in OFFER_KEYWORDS:
                if keyword.lower() in text.lower():
                    # Extract context around keyword
                    pattern = rf'.{{0,100}}{re.escape(keyword)}.{{0,100}}'
                    matches = re.findall(pattern, text, re.IGNORECASE)
                    offers_found.extend(matches[:3])  # Limit to 3 matches per keyword
            
            if offers_found:
                logger.info(f"Found potential offers on {url}")
                return {
                    'url': url,
                    'content': ' '.join(offers_found),
                    'has_offers': True
                }
            else:
                logger.info(f"No offers found on {url}")
                return {
                    'url': url,
                    'content': None,
                    'has_offers': False
                }
                
        except Exception as e:
            logger.error(f"Error checking website {url}: {e}")
            return {
                'url': url,
                'content': None,
                'has_offers': False,
                'error': str(e)
            }

class TwitterMonitor:
    def __init__(self):
        self.api = None
        self.setup_api()
    
    def setup_api(self):
        """Setup Twitter API client"""
        if all([TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET]):
            try:
                auth = tweepy.OAuthHandler(TWITTER_API_KEY, TWITTER_API_SECRET)
                auth.set_access_token(TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET)
                self.api = tweepy.API(auth, wait_on_rate_limit=True)
                logger.info("Twitter API initialized successfully")
            except Exception as e:
                logger.error(f"Failed to setup Twitter API: {e}")
        else:
            logger.warning("Twitter API credentials not provided")
    
    def extract_username_from_url(self, url):
        """Extract username from Twitter URL"""
        match = re.search(r'x\.com/([^/]+)', url)
        return match.group(1) if match else None
    
    def check_for_offers(self, url, provider_name):
        """Check Twitter account for recent offers"""
        if not self.api:
            logger.warning("Twitter API not available")
            return {
                'url': url,
                'content': None,
                'has_offers': False,
                'error': 'API not available'
            }
        
        try:
            username = self.extract_username_from_url(url)
            if not username:
                return {
                    'url': url,
                    'content': None,
                    'has_offers': False,
                    'error': 'Invalid Twitter URL'
                }
            
            logger.info(f"Checking Twitter account: @{username}")
            
            # Try to get recent tweets (last 20)
            try:
                tweets = self.api.user_timeline(screen_name=username, count=20, tweet_mode="extended")
                
                offers_found = []
                for tweet in tweets:
                    tweet_text = tweet.full_text.lower()
                    
                    # Check for offer keywords
                    for keyword in OFFER_KEYWORDS:
                        if keyword.lower() in tweet_text:
                            offers_found.append({
                                'text': tweet.full_text,
                                'id': tweet.id,
                                'created_at': tweet.created_at,
                                'url': f"https://x.com/{username}/status/{tweet.id}"
                            })
                            break  # Only count each tweet once
                
                if offers_found:
                    logger.info(f"Found {len(offers_found)} tweets with offers from @{username}")
                    return {
                        'url': url,
                        'content': offers_found,
                        'has_offers': True
                    }
                else:
                    logger.info(f"No offers found in recent tweets from @{username}")
                    return {
                        'url': url,
                        'content': None,
                        'has_offers': False
                    }
                    
            except Exception as e:
                error_str = str(e)
                if "403" in error_str or "401" in error_str or "Forbidden" in error_str:
                    logger.warning(f"Twitter API access limited for @{username}: {e}")
                    return {
                        'url': url,
                        'content': None,
                        'has_offers': False,
                        'error': 'API access limited - requires elevated access'
                    }
                else:
                    logger.error(f"Twitter API error for @{username}: {e}")
                    return {
                        'url': url,
                        'content': None,
                        'has_offers': False,
                        'error': str(e)
                    }
                
        except Exception as e:
            logger.error(f"Error checking Twitter {url}: {e}")
            return {
                'url': url,
                'content': None,
                'has_offers': False,
                'error': str(e)
            }

class InstagramMonitor:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def extract_username_from_url(self, url):
        """Extract username from Instagram URL"""
        match = re.search(r'instagram\.com/([^/]+)', url)
        return match.group(1) if match else None
    
    def check_for_offers(self, url, provider_name):
        """Check Instagram profile for offers (basic implementation)"""
        try:
            username = self.extract_username_from_url(url)
            if not username:
                return {
                    'url': url,
                    'content': None,
                    'has_offers': False,
                    'error': 'Invalid Instagram URL'
                }
            
            logger.info(f"Checking Instagram profile: @{username}")
            
            # Instagram has strict anti-scraping measures
            # This is a basic implementation that may not work reliably
            profile_url = f"https://www.instagram.com/{username}/"
            
            response = self.session.get(profile_url, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                # Look for offer-related content in the page
                soup = BeautifulSoup(response.content, 'html.parser')
                text = soup.get_text()
                
                offers_found = []
                for keyword in OFFER_KEYWORDS:
                    if keyword.lower() in text.lower():
                        pattern = rf'.{{0,100}}{re.escape(keyword)}.{{0,100}}'
                        matches = re.findall(pattern, text, re.IGNORECASE)
                        offers_found.extend(matches[:2])
                
                if offers_found:
                    logger.info(f"Found potential offers on Instagram @{username}")
                    return {
                        'url': url,
                        'content': ' '.join(offers_found),
                        'has_offers': True
                    }
            
            logger.info(f"No offers found on Instagram @{username}")
            return {
                'url': url,
                'content': None,
                'has_offers': False
            }
            
        except Exception as e:
            logger.error(f"Error checking Instagram {url}: {e}")
            return {
                'url': url,
                'content': None,
                'has_offers': False,
                'error': str(e)
            }

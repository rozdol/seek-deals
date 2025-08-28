import logging
import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
from config import OFFER_KEYWORDS, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

class TwitterScraper:
    """Alternative Twitter monitoring using web scraping when API access is limited"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def extract_username_from_url(self, url):
        """Extract username from Twitter URL"""
        match = re.search(r'x\.com/([^/]+)', url)
        return match.group(1) if match else None
    
    def check_for_offers(self, url, provider_name):
        """Check Twitter profile for offers using web scraping"""
        try:
            username = self.extract_username_from_url(url)
            if not username:
                return {
                    'url': url,
                    'content': None,
                    'has_offers': False,
                    'error': 'Invalid Twitter URL'
                }
            
            logger.info(f"Checking Twitter profile via web scraping: @{username}")
            
            # Try to access the Twitter profile page
            profile_url = f"https://x.com/{username}"
            
            try:
                response = self.session.get(profile_url, timeout=REQUEST_TIMEOUT)
                
                if response.status_code == 200:
                    # Parse the page content
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Extract text content
                    text = soup.get_text()
                    
                    # Look for offer keywords
                    offers_found = []
                    for keyword in OFFER_KEYWORDS:
                        if keyword.lower() in text.lower():
                            # Extract context around keyword
                            pattern = rf'.{{0,100}}{re.escape(keyword)}.{{0,100}}'
                            matches = re.findall(pattern, text, re.IGNORECASE)
                            offers_found.extend(matches[:3])
                    
                    if offers_found:
                        logger.info(f"Found potential offers on Twitter @{username} via web scraping")
                        return {
                            'url': url,
                            'content': ' '.join(offers_found),
                            'has_offers': True,
                            'method': 'web_scraping'
                        }
                    else:
                        logger.info(f"No offers found on Twitter @{username} via web scraping")
                        return {
                            'url': url,
                            'content': None,
                            'has_offers': False,
                            'method': 'web_scraping'
                        }
                else:
                    logger.warning(f"Failed to access Twitter profile @{username}: HTTP {response.status_code}")
                    return {
                        'url': url,
                        'content': None,
                        'has_offers': False,
                        'error': f'HTTP {response.status_code}',
                        'method': 'web_scraping'
                    }
                    
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed for Twitter @{username}: {e}")
                return {
                    'url': url,
                    'content': None,
                    'has_offers': False,
                    'error': str(e),
                    'method': 'web_scraping'
                }
                
        except Exception as e:
            logger.error(f"Error checking Twitter {url}: {e}")
            return {
                'url': url,
                'content': None,
                'has_offers': False,
                'error': str(e),
                'method': 'web_scraping'
            }
    
    def check_specific_tweet(self, tweet_url):
        """Check a specific tweet for offers"""
        try:
            logger.info(f"Checking specific tweet: {tweet_url}")
            
            response = self.session.get(tweet_url, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                text = soup.get_text()
                
                # Look for offer keywords
                offers_found = []
                for keyword in OFFER_KEYWORDS:
                    if keyword.lower() in text.lower():
                        pattern = rf'.{{0,100}}{re.escape(keyword)}.{{0,100}}'
                        matches = re.findall(pattern, text, re.IGNORECASE)
                        offers_found.extend(matches[:2])
                
                if offers_found:
                    logger.info(f"Found offers in tweet: {tweet_url}")
                    return {
                        'url': tweet_url,
                        'content': ' '.join(offers_found),
                        'has_offers': True,
                        'method': 'web_scraping'
                    }
                else:
                    logger.info(f"No offers found in tweet: {tweet_url}")
                    return {
                        'url': tweet_url,
                        'content': None,
                        'has_offers': False,
                        'method': 'web_scraping'
                    }
            else:
                logger.warning(f"Failed to access tweet: HTTP {response.status_code}")
                return {
                    'url': tweet_url,
                    'content': None,
                    'has_offers': False,
                    'error': f'HTTP {response.status_code}',
                    'method': 'web_scraping'
                }
                
        except Exception as e:
            logger.error(f"Error checking tweet {tweet_url}: {e}")
            return {
                'url': tweet_url,
                'content': None,
                'has_offers': False,
                'error': str(e),
                'method': 'web_scraping'
            }

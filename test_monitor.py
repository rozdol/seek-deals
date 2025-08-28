#!/usr/bin/env python3
"""
Test script for Deals Monitor - tests basic functionality without screenshots
"""

import logging
from config import PROVIDERS
from database import DatabaseManager
from monitors import WebsiteMonitor, TwitterMonitor, InstagramMonitor
from twitter_scraper import TwitterScraper

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_monitoring():
    """Test the monitoring system without screenshots"""
    print("Testing Deals Monitor System...")
    print("=" * 50)
    
    # Initialize components
    db = DatabaseManager()
    website_monitor = WebsiteMonitor()
    twitter_monitor = TwitterMonitor()
    twitter_scraper = TwitterScraper()
    instagram_monitor = InstagramMonitor()
    
    # Initialize providers
    for name, urls in PROVIDERS.items():
        db.add_provider(name, urls.get('website'), urls.get('instagram'), urls.get('twitter'))
    
    print(f"Testing {len(PROVIDERS)} providers...")
    
    for provider_name, provider_urls in PROVIDERS.items():
        print(f"\n--- Testing {provider_name} ---")
        
        # Test website monitoring
        if provider_urls.get('website'):
            print(f"  Website: {provider_urls['website']}")
            try:
                result = website_monitor.check_for_offers(provider_urls['website'], provider_name)
                if result['has_offers']:
                    print(f"    ✅ Found offers: {len(result['content'].split())} words")
                else:
                    print(f"    ❌ No offers found")
            except Exception as e:
                print(f"    ❌ Error: {e}")
        
        # Test Twitter monitoring
        if provider_urls.get('twitter'):
            print(f"  Twitter: {provider_urls['twitter']}")
            try:
                # Try API first
                result = twitter_monitor.check_for_offers(provider_urls['twitter'], provider_name)
                
                if result['has_offers']:
                    print(f"    ✅ Found {len(result['content'])} tweets with offers (API)")
                elif result.get('error') and 'API access limited' in result.get('error', ''):
                    print(f"    ⚠️  API limited, trying web scraping...")
                    # Try web scraping as fallback
                    scraper_result = twitter_scraper.check_for_offers(provider_urls['twitter'], provider_name)
                    if scraper_result['has_offers']:
                        print(f"    ✅ Found offers via web scraping: {len(scraper_result['content'].split())} words")
                    else:
                        print(f"    ❌ No offers found (web scraping)")
                else:
                    print(f"    ❌ No offers found (API)")
            except Exception as e:
                print(f"    ❌ Error: {e}")
        
        # Test Instagram monitoring
        if provider_urls.get('instagram'):
            print(f"  Instagram: {provider_urls['instagram']}")
            try:
                result = instagram_monitor.check_for_offers(provider_urls['instagram'], provider_name)
                if result['has_offers']:
                    print(f"    ✅ Found offers: {len(result['content'].split())} words")
                else:
                    print(f"    ❌ No offers found")
            except Exception as e:
                print(f"    ❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("Test completed!")
    
    # Show database status
    offers = db.get_all_offers()
    print(f"Total offers in database: {len(offers)}")

if __name__ == "__main__":
    test_monitoring()

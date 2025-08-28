#!/usr/bin/env python3
"""
Deals Monitor - Main Script
Monitors websites, Twitter/X, and Instagram for deals and offers
"""

import logging
import schedule
import time
import os
from datetime import datetime
from config import PROVIDERS, MONITORING_INTERVAL
from database import DatabaseManager
from screenshot_manager import ScreenshotManager
from ai_ocr import AIOCRProcessor
from monitors import WebsiteMonitor, TwitterMonitor, InstagramMonitor
from twitter_scraper import TwitterScraper

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('deals_monitor.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class DealsMonitor:
    def __init__(self):
        self.db = DatabaseManager()
        self.screenshot_manager = ScreenshotManager()
        self.ai_processor = AIOCRProcessor()
        self.website_monitor = WebsiteMonitor()
        self.twitter_monitor = TwitterMonitor()
        self.twitter_scraper = TwitterScraper()
        self.instagram_monitor = InstagramMonitor()
        
        # Initialize providers in database
        self.init_providers()
    
    def init_providers(self):
        """Initialize providers in the database"""
        for name, urls in PROVIDERS.items():
            self.db.add_provider(
                name=name,
                website=urls.get('website'),
                instagram=urls.get('instagram'),
                twitter=urls.get('twitter')
            )
        logger.info("Providers initialized in database")
    
    def monitor_provider(self, provider_name, provider_urls):
        """Monitor a single provider across all platforms"""
        logger.info(f"Starting monitoring for {provider_name}")
        
        # Monitor website
        if provider_urls.get('website'):
            self.monitor_website(provider_name, provider_urls['website'])
        
        # Monitor Twitter
        if provider_urls.get('twitter'):
            self.monitor_twitter(provider_name, provider_urls['twitter'])
        
        # Monitor Instagram
        if provider_urls.get('instagram'):
            self.monitor_instagram(provider_name, provider_urls['instagram'])
    
    def monitor_website(self, provider_name, url):
        """Monitor website for offers"""
        try:
            result = self.website_monitor.check_for_offers(url, provider_name)
            
            if result['has_offers'] and result['content']:
                # Take screenshot
                screenshot_path = self.screenshot_manager.take_screenshot(
                    url, provider_name, 'website'
                )
                
                if screenshot_path:
                    # Process with AI OCR
                    offer_data = self.ai_processor.extract_offer_data(
                        screenshot_path, provider_name, 'website'
                    )
                    
                    if offer_data and self.ai_processor.validate_offer_data(offer_data):
                        # Save to database
                        provider_id = self.db.get_provider_id(provider_name)
                        if provider_id:
                            # Check for duplicates
                            if not self.db.offer_exists(provider_id, 'website', url, result['content']):
                                self.db.add_offer(
                                    provider_id=provider_id,
                                    source_type='website',
                                    source_url=url,
                                    offer_data=offer_data,
                                    screenshot_path=screenshot_path,
                                    raw_text=result['content']
                                )
                                logger.info(f"New offer found on {provider_name} website")
                            else:
                                logger.info(f"Offer already exists for {provider_name} website")
                    
        except Exception as e:
            logger.error(f"Error monitoring website for {provider_name}: {e}")
    
    def monitor_twitter(self, provider_name, url):
        """Monitor Twitter for offers with fallback to web scraping"""
        try:
            # First try API-based monitoring
            result = self.twitter_monitor.check_for_offers(url, provider_name)
            
            # If API fails due to access limitations, try web scraping
            if result.get('error') and 'API access limited' in result.get('error', ''):
                logger.info(f"API access limited for {provider_name}, trying web scraping...")
                result = self.twitter_scraper.check_for_offers(url, provider_name)
            
            if result['has_offers'] and result['content']:
                provider_id = self.db.get_provider_id(provider_name)
                if not provider_id:
                    return
                
                # Handle different content formats
                if isinstance(result['content'], list):
                    # API response format
                    for tweet in result['content']:
                        # Check for duplicates
                        if not self.db.offer_exists(provider_id, 'twitter', tweet['url'], tweet['text']):
                            # Take screenshot of the tweet
                            screenshot_path = self.screenshot_manager.take_screenshot(
                                tweet['url'], provider_name, 'twitter'
                            )
                            
                            if screenshot_path:
                                # Process with AI OCR
                                offer_data = self.ai_processor.extract_offer_data(
                                    screenshot_path, provider_name, 'twitter'
                                )
                                
                                if offer_data and self.ai_processor.validate_offer_data(offer_data):
                                    self.db.add_offer(
                                        provider_id=provider_id,
                                        source_type='twitter',
                                        source_url=tweet['url'],
                                        offer_data=offer_data,
                                        screenshot_path=screenshot_path,
                                        raw_text=tweet['text']
                                    )
                                    logger.info(f"New offer found on {provider_name} Twitter")
                else:
                    # Web scraping response format
                    if not self.db.offer_exists(provider_id, 'twitter', url, result['content']):
                        # Take screenshot
                        screenshot_path = self.screenshot_manager.take_screenshot(
                            url, provider_name, 'twitter'
                        )
                        
                        if screenshot_path:
                            # Process with AI OCR
                            offer_data = self.ai_processor.extract_offer_data(
                                screenshot_path, provider_name, 'twitter'
                            )
                            
                            if offer_data and self.ai_processor.validate_offer_data(offer_data):
                                self.db.add_offer(
                                    provider_id=provider_id,
                                    source_type='twitter',
                                    source_url=url,
                                    offer_data=offer_data,
                                    screenshot_path=screenshot_path,
                                    raw_text=result['content']
                                )
                                logger.info(f"New offer found on {provider_name} Twitter (web scraping)")
                
        except Exception as e:
            logger.error(f"Error monitoring Twitter for {provider_name}: {e}")
    
    def monitor_instagram(self, provider_name, url):
        """Monitor Instagram for offers"""
        try:
            result = self.instagram_monitor.check_for_offers(url, provider_name)
            
            if result['has_offers'] and result['content']:
                # Take screenshot
                screenshot_path = self.screenshot_manager.take_screenshot(
                    url, provider_name, 'instagram'
                )
                
                if screenshot_path:
                    # Process with AI OCR
                    offer_data = self.ai_processor.extract_offer_data(
                        screenshot_path, provider_name, 'instagram'
                    )
                    
                    if offer_data and self.ai_processor.validate_offer_data(offer_data):
                        provider_id = self.db.get_provider_id(provider_name)
                        if provider_id and not self.db.offer_exists(provider_id, 'instagram', url, result['content']):
                            self.db.add_offer(
                                provider_id=provider_id,
                                source_type='instagram',
                                source_url=url,
                                offer_data=offer_data,
                                screenshot_path=screenshot_path,
                                raw_text=result['content']
                            )
                            logger.info(f"New offer found on {provider_name} Instagram")
                
        except Exception as e:
            logger.error(f"Error monitoring Instagram for {provider_name}: {e}")
    
    def run_monitoring_cycle(self):
        """Run one complete monitoring cycle for all providers"""
        logger.info("Starting monitoring cycle")
        start_time = datetime.now()
        
        for provider_name, provider_urls in PROVIDERS.items():
            try:
                self.monitor_provider(provider_name, provider_urls)
                time.sleep(2)  # Small delay between providers
            except Exception as e:
                logger.error(f"Error monitoring {provider_name}: {e}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        logger.info(f"Monitoring cycle completed in {duration:.2f} seconds")
    
    def start_scheduled_monitoring(self):
        """Start scheduled monitoring"""
        logger.info(f"Starting scheduled monitoring every {MONITORING_INTERVAL} minutes")
        
        # Schedule monitoring
        schedule.every(MONITORING_INTERVAL).minutes.do(self.run_monitoring_cycle)
        
        # Run initial cycle
        self.run_monitoring_cycle()
        
        # Keep running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def cleanup(self):
        """Cleanup resources"""
        self.screenshot_manager.close_driver()
        logger.info("Cleanup completed")

def main():
    """Main function"""
    monitor = DealsMonitor()
    
    try:
        # Check if running as scheduled or one-time
        import sys
        if len(sys.argv) > 1 and sys.argv[1] == '--once':
            logger.info("Running one-time monitoring cycle")
            monitor.run_monitoring_cycle()
        else:
            logger.info("Starting scheduled monitoring")
            monitor.start_scheduled_monitoring()
    
    except KeyboardInterrupt:
        logger.info("Monitoring stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        monitor.cleanup()

if __name__ == "__main__":
    main()

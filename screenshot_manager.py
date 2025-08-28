import os
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from PIL import Image
import time
from config import SCREENSHOT_DIR, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

class ScreenshotManager:
    def __init__(self):
        self.screenshot_dir = SCREENSHOT_DIR
        self.driver = None
        self.setup_directories()
        self.setup_driver()
    
    def setup_directories(self):
        """Create screenshot directory if it doesn't exist"""
        if not os.path.exists(self.screenshot_dir):
            os.makedirs(self.screenshot_dir)
            logger.info(f"Created screenshot directory: {self.screenshot_dir}")
    
    def setup_driver(self):
        """Setup Chrome WebDriver with headless options"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            chrome_options.add_argument("--remote-debugging-port=9222")
            
            # Try to use system Chrome first, fallback to webdriver-manager
            try:
                # Check if Chrome is available in system PATH
                import subprocess
                result = subprocess.run(['which', 'google-chrome'], capture_output=True, text=True)
                if result.returncode == 0:
                    chrome_path = result.stdout.strip()
                    chrome_options.binary_location = chrome_path
                    logger.info(f"Using system Chrome: {chrome_path}")
                
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                logger.info("Chrome WebDriver initialized successfully")
                
            except Exception as e:
                logger.warning(f"Failed to setup Chrome WebDriver: {e}")
                logger.info("Screenshot functionality will be disabled")
                self.driver = None
                
        except Exception as e:
            logger.error(f"Failed to setup Chrome WebDriver: {e}")
            self.driver = None
    
    def take_screenshot(self, url, provider_name, source_type):
        """Take screenshot of a webpage"""
        if not self.driver:
            logger.warning("WebDriver not initialized - skipping screenshot")
            return None
        
        try:
            logger.info(f"Taking screenshot of {url}")
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, REQUEST_TIMEOUT).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Additional wait for dynamic content
            time.sleep(3)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{provider_name}_{source_type}_{timestamp}.png"
            filepath = os.path.join(self.screenshot_dir, filename)
            
            # Take screenshot
            self.driver.save_screenshot(filepath)
            
            # Optimize image
            self.optimize_image(filepath)
            
            logger.info(f"Screenshot saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to take screenshot of {url}: {e}")
            return None
    
    def optimize_image(self, filepath):
        """Optimize screenshot for OCR processing"""
        try:
            with Image.open(filepath) as img:
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Resize if too large (max 2000px width)
                if img.width > 2000:
                    ratio = 2000 / img.width
                    new_height = int(img.height * ratio)
                    img = img.resize((2000, new_height), Image.Resampling.LANCZOS)
                
                img.save(filepath, 'PNG', optimize=True)
                
        except Exception as e:
            logger.error(f"Failed to optimize image {filepath}: {e}")
    
    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("WebDriver closed")
            except Exception as e:
                logger.error(f"Error closing WebDriver: {e}")
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.close_driver()

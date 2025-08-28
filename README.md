# Deals Monitor

A Python script to monitor websites, Twitter/X, and Instagram for deals and offers. When offers are found, the system takes screenshots and uses AI OCR to extract structured data including offer provider, coupon codes, offer type, and value.

## Features

- **Multi-platform monitoring**: Websites, Twitter/X, and Instagram
- **AI-powered OCR**: Uses Anthropic Claude API to extract structured offer data
- **Screenshot capture**: Automatic screenshot capture when offers are detected
- **Duplicate detection**: Prevents processing the same offers multiple times
- **SQLite database**: Stores all offer data and screenshots
- **Scheduled monitoring**: Configurable monitoring intervals
- **Comprehensive logging**: Detailed logs for debugging and monitoring

## Supported Providers

Currently configured to monitor:
- **Blue Guardian**: Website, Instagram, Twitter/X
- **E8 Markets**: Website, Instagram, Twitter/X  
- **FundingPips**: Website, Instagram, Twitter/X

## Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd seek-deals
```

2. **Create and activate virtual environment**:
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Or use the provided script:
./activate.sh
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Install Chrome/Chromium** (required for screenshots):
   - macOS: `brew install --cask google-chrome`
   - Ubuntu: `sudo apt-get install chromium-browser`
   - Windows: Download from https://www.google.com/chrome/

5. **Set up environment variables**:
```bash
cp env_example.txt .env
# Edit .env with your API keys
```

## Configuration

### Required API Keys

1. **Anthropic API Key** (required for OCR):
   - Get from: https://console.anthropic.com/
   - Add to `.env`: `ANTHROPIC_API_KEY=your_key_here`

2. **Twitter API Credentials** (optional):
   - Get from: https://developer.twitter.com/
   - Add to `.env`:
     ```
     TWITTER_API_KEY=your_key_here
     TWITTER_API_SECRET=your_secret_here
     TWITTER_ACCESS_TOKEN=your_token_here
     TWITTER_ACCESS_TOKEN_SECRET=your_token_secret_here
     ```

### Configuration Options

Edit `config.py` to customize:
- Monitoring interval (default: 30 minutes)
- Offer keywords to search for
- Request timeouts
- Screenshot directory

## Usage

### Run Once
```bash
python main.py --once
```

### Run Scheduled Monitoring
```bash
python main.py
```

### View Results
The system creates a SQLite database (`deals_monitor.db`) with all detected offers. You can query it directly:

```bash
sqlite3 deals_monitor.db
```

Example queries:
```sql
-- View all offers
SELECT * FROM offers;

-- View offers by provider
SELECT p.name, o.* FROM offers o 
JOIN providers p ON o.provider_id = p.id;

-- View recent offers
SELECT * FROM offers 
ORDER BY detected_at DESC 
LIMIT 10;
```

## Database Schema

### Providers Table
- `id`: Primary key
- `name`: Provider name
- `website`: Website URL
- `instagram`: Instagram URL
- `twitter`: Twitter/X URL
- `created_at`: Timestamp

### Offers Table
- `id`: Primary key
- `provider_id`: Foreign key to providers
- `source_type`: website/twitter/instagram
- `source_url`: Original URL where offer was found
- `offer_provider`: Company providing the offer
- `coupon_code`: Coupon/promo code
- `offer_type`: Type of offer (discount, bonus, etc.)
- `offer_value`: Value of the offer ($ or %)
- `screenshot_path`: Path to screenshot file
- `raw_text`: Original text content
- `detected_at`: Timestamp when offer was detected

### Screenshots Table
- `id`: Primary key
- `offer_id`: Foreign key to offers
- `file_path`: Path to screenshot file
- `taken_at`: Timestamp

## File Structure

```
seek-deals/
├── main.py                 # Main monitoring script
├── config.py              # Configuration settings
├── database.py            # Database management
├── screenshot_manager.py  # Screenshot capture
├── ai_ocr.py             # AI OCR processing
├── monitors.py           # Platform-specific monitors
├── requirements.txt      # Python dependencies
├── env_example.txt       # Environment variables template
├── activate.sh           # Virtual environment activation script
├── .gitignore           # Git ignore file
├── README.md            # This file
├── venv/                # Virtual environment (created automatically)
├── deals_monitor.db     # SQLite database (created automatically)
├── screenshots/         # Screenshot storage (created automatically)
└── deals_monitor.log    # Log file (created automatically)
```

## Monitoring Process

1. **Content Detection**: Scans websites/social media for offer keywords
2. **Screenshot Capture**: Takes screenshots when offers are detected
3. **AI OCR Processing**: Uses Anthropic Claude API to extract structured data
4. **Data Storage**: Saves offer data and screenshots to database
5. **Duplicate Prevention**: Checks for existing offers to avoid duplicates

## Limitations

- **Instagram**: Limited by anti-scraping measures
- **Twitter API**: Requires API credentials and has rate limits
- **AI OCR**: Requires Anthropic API key and has usage costs
- **Screenshots**: Requires Chrome/Chromium browser

## Troubleshooting

### Common Issues

1. **Chrome not found**: Install Chrome/Chromium browser
2. **API rate limits**: Increase monitoring interval in config.py
3. **Screenshot failures**: Check internet connection and website accessibility
4. **Database errors**: Ensure write permissions in project directory

### Logs

Check `deals_monitor.log` for detailed error messages and monitoring activity.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

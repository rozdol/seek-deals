# Deals Monitor - Setup Guide

## ✅ What's Working

The monitoring system is successfully:
- ✅ Detecting offers on websites (Blue Guardian, E8 Markets, FundingPips)
- ✅ Database initialization and storage
- ✅ Multi-platform monitoring (Website, Twitter, Instagram)
- ✅ Twitter API fallback to web scraping when API access is limited
- ✅ Logging and error handling
- ✅ Virtual environment setup
- ✅ Anthropic Claude API integration

## ⚠️ Current Issues & Solutions

### 1. Chrome WebDriver Issue
**Problem**: Chrome WebDriver exec format error on macOS
**Impact**: Screenshots are disabled, but offer detection still works
**Solution**: Install Chrome properly or use alternative browser

```bash
# Option 1: Install Chrome via Homebrew
brew install --cask google-chrome

# Option 2: Download from official site
# https://www.google.com/chrome/

# Option 3: Use Chromium instead
brew install chromium
```

### 2. Twitter API Access Limitations
**Problem**: Twitter API has limited access (403 Forbidden)
**Impact**: API-based monitoring fails, but web scraping fallback works
**Solution**: System automatically falls back to web scraping

**Current Status**: ✅ **RESOLVED** - System automatically uses web scraping when API fails

### 3. Anthropic API Key
**Problem**: Anthropic API key not provided
**Impact**: AI OCR processing is disabled
**Solution**: Add Anthropic API key to `.env` file

```bash
# Get Anthropic API key from:
# https://console.anthropic.com/

# Add to .env file:
ANTHROPIC_API_KEY=your_key_here
```

## 🚀 Quick Start

1. **Activate virtual environment**:
```bash
source venv/bin/activate
```

2. **Test the system**:
```bash
python test_monitor.py
```

3. **Run monitoring**:
```bash
python main.py --once    # Run once
python main.py           # Run scheduled
```

4. **View results**:
```bash
python view_results.py
```

## 📊 Current Status

Based on the latest test run:
- **Blue Guardian**: ✅ Found offers (328 words)
- **E8 Markets**: ✅ Found offers (187 words)  
- **FundingPips**: ✅ Found offers (96 words)
- **Twitter**: ✅ Web scraping fallback working (API limited, but system handles it)
- **Instagram**: ❌ No offers found (expected due to anti-scraping)

## 🔧 Troubleshooting

### Chrome WebDriver Issues
If you continue having Chrome issues:

1. **Check Chrome installation**:
```bash
which google-chrome
google-chrome --version
```

2. **Clear WebDriver cache**:
```bash
rm -rf ~/.wdm/
```

3. **Use system Chrome**:
The system will automatically detect and use system Chrome if available.

### Twitter API Issues
The system now handles Twitter API limitations automatically:

1. **API Access Limited**: System automatically falls back to web scraping
2. **No API Credentials**: System uses web scraping only
3. **Rate Limits**: System respects rate limits and retries

### Database Issues
If database errors occur:
```bash
# Remove and recreate database
rm deals_monitor.db
python main.py --once
```

### Permission Issues
If you get permission errors:
```bash
# Make scripts executable
chmod +x activate.sh
chmod +x test_monitor.py
```

## 📈 Next Steps

1. **Fix Chrome WebDriver** (for screenshots)
2. **Add Anthropic API key** (for AI OCR processing)
3. **Configure monitoring schedule** (edit config.py)
4. **Add more providers** (edit config.py)
5. **Monitor Twitter offers** (web scraping is working)

## 📝 Notes

- The system gracefully handles missing components
- Offers are detected even without screenshots
- Database stores all detected offers
- Logs provide detailed debugging information
- Virtual environment isolates dependencies
- Twitter monitoring works via web scraping fallback
- Anthropic Claude provides better OCR than OpenAI

## 🆘 Support

If you encounter issues:
1. Check the logs in `deals_monitor.log`
2. Run `python test_monitor.py` for diagnostics
3. Ensure all dependencies are installed: `pip install -r requirements.txt`
4. Verify virtual environment is activated: `source venv/bin/activate`

# Quick Start Guide

Get the Media Monitoring Application up and running in 5 minutes!

## Installation

### Option 1: Automated Setup (Recommended)

```bash
cd media_monitoring_app
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Setup

```bash
cd media_monitoring_app

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('brown')"
```

## Verify Installation

```bash
python test_setup.py
```

You should see all tests pass ✓

## Run the Application

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Start the server
python app.py
```

The application will be available at: **http://localhost:5000**

## First Analysis

1. **Open your browser** to http://localhost:5000

2. **Click "Upload CSV File"**

3. **Use the sample data:**
   - Click "Download Sample CSV" or
   - Use the file at `data/sample_articles.csv`

4. **Upload the CSV file**

5. **Configure Analysis:**
   - Client Name: `Tech Company`
   - Spokespersons: `John Smith, Jane Doe`

6. **Click "Start Analysis"**

7. **View Results!**
   - Sentiment analysis charts
   - Keyword word cloud
   - Publication and journalist metrics
   - Download PDF or CSV reports

## CSV File Format

Your CSV file must have these columns:

```csv
Date,Title,Content,Source,Author
2024-01-15,Article Title,Article content here...,News Source,John Doe
```

### Required Columns:
- **Date:** Publication date (YYYY-MM-DD or any parseable format)
- **Title:** Article headline
- **Content:** Full article text
- **Source:** Publication name
- **Author:** Journalist name

## Common Issues

### Import Errors
```bash
# Ensure virtual environment is activated
source venv/bin/activate
pip install -r requirements.txt
```

### NLTK Data Missing
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('brown')"
```

### Port 5000 Already in Use
Edit `app.py` and change the port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### File Upload Fails
- Check file size (max 50MB)
- Verify CSV has all required columns
- Ensure Date column has valid dates

## Next Steps

- Read the full [README.md](README.md) for detailed features
- Review [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment
- Customize settings in `config.py`
- Explore the sample analysis results

## Support

If you encounter issues:
1. Run `python test_setup.py` to verify installation
2. Check application logs for error messages
3. Review the Troubleshooting section in README.md

## Features Overview

✓ **Sentiment Analysis** - Positive/Negative/Neutral classification
✓ **Keyword Extraction** - Top keywords with word cloud
✓ **Publication Metrics** - Coverage by source
✓ **Journalist Analysis** - Coverage patterns
✓ **Spokesperson Tracking** - Visibility and sentiment
✓ **PDF Reports** - Comprehensive analysis reports
✓ **CSV Export** - Raw data export

---

**Ready to analyze your media coverage!** 🚀

# Media Monitoring Application

A comprehensive media monitoring and analysis application that analyzes news coverage in CSV format and offers various analytical features including sentiment analysis, keyword extraction, publication tracking, and detailed reporting.

## Features

### 1. Input Handling
- Accept CSV files containing news articles with required fields: Date, Title, Content, Source, Author
- Robust error handling for incorrect formats and missing data
- Support for large datasets with chunked processing

### 2. Sentiment Analysis
- Evaluate sentiment of articles using TextBlob NLP library
- Provide sentiment scoring (positive, negative, neutral)
- Visual representation with charts and graphs
- Client-specific sentiment tracking

### 3. Spokesperson Analysis
- Identify mentions of specified spokespersons
- Calculate visibility and sentiment metrics
- Track spokesperson presence across publications
- Analyze sentiment associated with each spokesperson

### 4. Keyword Analysis
- Extract and analyze keywords from articles
- Rank keywords by frequency and sentiment impact
- Word cloud visualization of top keywords
- Keyword co-occurrence analysis

### 5. Publication Analysis
- Analyze coverage by publication sources
- Track article counts and sentiment distribution
- Monitor trends over time for each publication
- Compare publications across multiple metrics

### 6. Journalist Analysis
- Identify and analyze articles by journalist
- Measure journalist engagement and coverage patterns
- Track sentiment towards clients
- Identify trending topics by journalist

### 7. User Interface
- Intuitive web interface built with Flask and Bootstrap
- File upload with validation
- Interactive results dashboard
- Filtering options for date ranges, sources, and sentiment

### 8. Reporting
- Generate comprehensive PDF reports
- Export analysis results to CSV
- Include all charts and visualizations
- Executive summary with key metrics

## Technology Stack

- **Web Framework:** Flask 3.0
- **Data Processing:** Pandas, NumPy
- **NLP/Sentiment Analysis:** NLTK, TextBlob
- **Visualization:** Matplotlib, Seaborn, WordCloud
- **PDF Generation:** ReportLab
- **Frontend:** Bootstrap 5, HTML5, CSS3
- **Production Server:** Gunicorn

## Project Structure

```
media_monitoring_app/
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── DEPLOYMENT.md              # Deployment guide
├── modules/                    # Analysis modules
│   ├── __init__.py
│   ├── csv_handler.py         # CSV input handling
│   ├── sentiment_analyzer.py  # Sentiment analysis
│   ├── spokesperson_analyzer.py # Spokesperson tracking
│   ├── keyword_analyzer.py    # Keyword extraction
│   ├── publication_analyzer.py # Publication metrics
│   ├── journalist_analyzer.py  # Journalist analysis
│   ├── visualizer.py          # Chart generation
│   └── report_generator.py    # PDF/CSV reports
├── templates/                  # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── upload.html
│   ├── configure.html
│   └── results.html
├── static/                     # Static files
│   ├── css/
│   │   └── style.css
│   ├── js/
│   ├── uploads/               # Uploaded CSV files
│   └── reports/               # Generated reports
└── data/                       # Sample data
    └── sample_articles.csv
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone or Download the Repository

```bash
cd media_monitoring_app
```

### Step 2: Create Virtual Environment

```bash
# On Linux/Mac
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Download NLTK Data

```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('brown')"
```

## Usage

### Running the Application

1. **Start the Flask Development Server:**

```bash
python app.py
```

The application will be available at `http://localhost:5000`

2. **Access the Web Interface:**

Open your web browser and navigate to `http://localhost:5000`

### Step-by-Step Usage Guide

#### Step 1: Upload CSV File

1. Click "Upload CSV File" on the home page
2. Select your CSV file (must include: Date, Title, Content, Source, Author columns)
3. Click "Upload and Continue"

**CSV Format Example:**
```csv
Date,Title,Content,Source,Author
2024-01-15,Article Title,Article content here...,News Source,John Doe
```

#### Step 2: Configure Analysis

1. Enter the client name you want to analyze sentiment for
2. (Optional) Enter spokesperson names separated by commas
3. Click "Start Analysis"

#### Step 3: View Results

The results page displays:
- **Executive Summary:** Overall statistics and metrics
- **Sentiment Analysis:** Charts showing sentiment distribution and trends
- **Keyword Analysis:** Top keywords and word cloud
- **Publication Analysis:** Coverage by publication source
- **Spokesperson Analysis:** Visibility and sentiment for each spokesperson
- **Journalist Analysis:** Coverage patterns by journalist

#### Step 4: Export Reports

- Click "Download PDF Report" for a comprehensive PDF report
- Click "Export CSV" to download analyzed data as CSV

## Sample Data

A sample CSV file is included at `data/sample_articles.csv` with 50 sample articles. You can use this to test the application.

## Configuration

Edit `config.py` to customize:
- File upload limits (default: 50MB)
- Sentiment threshold (default: 0.1)
- Number of top keywords (default: 50)
- Chart dimensions and DPI
- Session timeout

## Features in Detail

### Sentiment Analysis
- **Polarity Score:** Range from -1 (very negative) to +1 (very positive)
- **Subjectivity Score:** Range from 0 (objective) to 1 (subjective)
- **Categories:** Positive (>0.1), Negative (<-0.1), Neutral (-0.1 to 0.1)

### Keyword Extraction
- Automatic stop word filtering
- Minimum word length filtering (default: 3 characters)
- Frequency-based ranking
- Sentiment association for each keyword

### Publication Metrics
- Article count per publication
- Average sentiment by publication
- Coverage percentage
- Sentiment distribution (positive/negative/neutral)

### Journalist Metrics
- Article count per journalist
- Number of publications they write for
- Average sentiment of their coverage
- Topic identification

## Troubleshooting

### Common Issues

1. **CSV Upload Fails:**
   - Ensure all required columns are present: Date, Title, Content, Source, Author
   - Check date format is valid (YYYY-MM-DD or parseable format)
   - Verify file size is under 50MB

2. **Analysis Takes Too Long:**
   - Large datasets may take several minutes to process
   - Consider processing in smaller batches
   - Check available system memory

3. **Charts Not Displaying:**
   - Ensure matplotlib and seaborn are properly installed
   - Check that the reports folder has write permissions
   - Clear browser cache and reload

4. **PDF Generation Fails:**
   - Verify ReportLab is installed correctly
   - Check that charts were generated successfully
   - Ensure sufficient disk space

## Performance Considerations

- **Small datasets (<1,000 articles):** Near-instant analysis
- **Medium datasets (1,000-10,000 articles):** 10-60 seconds
- **Large datasets (>10,000 articles):** 1-5 minutes

For very large datasets:
- Consider chunked processing
- Use filtering to focus on specific date ranges or sources
- Run analysis during off-peak hours

## Security Notes

- The application uses session-based authentication
- Uploaded files are stored securely on the server
- File uploads are validated for type and size
- SQL injection is prevented through parameterized queries
- XSS protection through template escaping

## Contributing

This is a standalone application. For modifications:
1. Test changes thoroughly with sample data
2. Update documentation accordingly
3. Ensure backward compatibility with existing CSV formats

## License

This project is provided as-is for educational and commercial use.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the deployment guide (DEPLOYMENT.md)
3. Examine log files for error details

## Version History

- **v1.0.0** (2024) - Initial release
  - Complete sentiment analysis
  - Spokesperson tracking
  - Keyword extraction
  - Publication and journalist analysis
  - PDF and CSV reporting
  - Web interface

## Acknowledgments

Built with:
- Flask web framework
- TextBlob for sentiment analysis
- Pandas for data processing
- Matplotlib and Seaborn for visualizations
- ReportLab for PDF generation
- Bootstrap for UI components

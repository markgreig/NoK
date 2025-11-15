# Media Monitoring Application - Architecture Documentation

## Overview

The Media Monitoring Application is a web-based Python application built with Flask that analyzes news articles from CSV files and provides comprehensive analytics including sentiment analysis, keyword extraction, and various reporting features.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Web Browser                              │
│                     (User Interface)                             │
└───────────────────────────┬─────────────────────────────────────┘
                            │ HTTP/HTTPS
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Flask Web Server                            │
│                         (app.py)                                 │
├─────────────────────────────────────────────────────────────────┤
│  Routes:                                                         │
│  • /              - Home page                                    │
│  • /upload        - CSV file upload                             │
│  • /configure     - Analysis configuration                      │
│  • /analyze       - Run analysis                                │
│  • /download/pdf  - Generate PDF report                         │
│  • /download/csv  - Export CSV data                             │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Analysis Modules                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────┐  ┌──────────────────┐  ┌─────────────────┐│
│  │  CSVHandler    │  │ SentimentAnalyzer│  │ KeywordAnalyzer ││
│  │                │  │                  │  │                 ││
│  │ • Validation   │  │ • TextBlob       │  │ • Extraction    ││
│  │ • Parsing      │  │ • Scoring        │  │ • Ranking       ││
│  │ • Filtering    │  │ • Classification │  │ • Co-occurrence ││
│  └────────────────┘  └──────────────────┘  └─────────────────┘│
│                                                                  │
│  ┌────────────────┐  ┌──────────────────┐  ┌─────────────────┐│
│  │ Spokesperson   │  │ Publication      │  │ Journalist      ││
│  │ Analyzer       │  │ Analyzer         │  │ Analyzer        ││
│  │                │  │                  │  │                 ││
│  │ • Mentions     │  │ • Coverage       │  │ • Engagement    ││
│  │ • Visibility   │  │ • Trends         │  │ • Topics        ││
│  │ • Sentiment    │  │ • Comparison     │  │ • Sentiment     ││
│  └────────────────┘  └──────────────────┘  └─────────────────┘│
│                                                                  │
│  ┌────────────────┐  ┌──────────────────┐                      │
│  │  Visualizer    │  │ ReportGenerator  │                      │
│  │                │  │                  │                      │
│  │ • Charts       │  │ • PDF Reports    │                      │
│  │ • Graphs       │  │ • CSV Export     │                      │
│  │ • Word Cloud   │  │ • Summaries      │                      │
│  └────────────────┘  └──────────────────┘                      │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Data Processing                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  Pandas  │  │  NumPy   │  │   NLTK   │  │ TextBlob │       │
│  │          │  │          │  │          │  │          │       │
│  │ DataFr.. │  │ Numeric  │  │ NLP      │  │ Sentiment│       │
│  │ Manip..  │  │ Ops      │  │ Tasks    │  │ Analysis │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      File System                                 │
├─────────────────────────────────────────────────────────────────┤
│  • static/uploads/  - Uploaded CSV files                        │
│  • static/reports/  - Generated charts and reports              │
│  • data/           - Sample data                                │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Web Layer (Flask Application)

**File:** `app.py`

**Responsibilities:**
- Handle HTTP requests and responses
- Manage user sessions
- Route requests to appropriate handlers
- Serve static files and templates
- Handle file uploads and downloads

**Key Routes:**
- `GET /` - Home page
- `GET/POST /upload` - CSV file upload
- `GET/POST /configure` - Configure analysis parameters
- `GET /analyze` - Perform analysis and display results
- `GET /download/pdf` - Generate and download PDF report
- `GET /download/csv` - Export analyzed data
- `GET /reset` - Reset session

### 2. Configuration Layer

**File:** `config.py`

**Responsibilities:**
- Application settings
- File upload configuration
- Analysis parameters
- Visualization settings
- Security settings

### 3. Analysis Modules

#### CSV Handler (`modules/csv_handler.py`)

**Purpose:** Handle CSV file operations with robust error handling

**Key Methods:**
- `validate_csv()` - Validate file structure and columns
- `load_csv()` - Load and preprocess CSV data
- `filter_dataframe()` - Filter data by criteria
- `get_date_range()` - Extract date range
- `get_sources()` - Get unique sources

**Error Handling:**
- Missing columns detection
- Invalid date handling
- Empty file handling
- Duplicate removal

#### Sentiment Analyzer (`modules/sentiment_analyzer.py`)

**Purpose:** Perform sentiment analysis using TextBlob

**Key Methods:**
- `analyze_dataframe()` - Analyze entire dataset
- `get_sentiment_summary()` - Generate summary statistics
- `get_sentiment_over_time()` - Calculate trends
- `get_sentiment_by_source()` - Source-specific sentiment

**Features:**
- Polarity scoring (-1 to +1)
- Subjectivity scoring (0 to 1)
- Category classification (Positive/Negative/Neutral)
- Client-specific sentiment tracking

#### Spokesperson Analyzer (`modules/spokesperson_analyzer.py`)

**Purpose:** Track and analyze spokesperson mentions

**Key Methods:**
- `analyze_dataframe()` - Detect mentions
- `get_spokesperson_summary()` - Generate metrics
- `get_spokesperson_trends()` - Track over time
- `get_spokesperson_comparison()` - Compare spokespersons

**Metrics:**
- Total mentions
- Article count
- Visibility percentage
- Associated sentiment
- Top sources

#### Keyword Analyzer (`modules/keyword_analyzer.py`)

**Purpose:** Extract and analyze keywords

**Key Methods:**
- `extract_keywords()` - Extract top keywords
- `get_keyword_trends()` - Track keyword trends
- `get_keyword_cooccurrence()` - Find related keywords
- `prepare_wordcloud_data()` - Prepare for visualization

**Features:**
- Stop word filtering
- Frequency ranking
- Sentiment association
- Co-occurrence analysis

#### Publication Analyzer (`modules/publication_analyzer.py`)

**Purpose:** Analyze coverage by publication source

**Key Methods:**
- `get_publication_summary()` - Source statistics
- `get_publication_trends()` - Track over time
- `get_top_publications()` - Rank sources
- `get_publication_details()` - Detailed metrics

**Metrics:**
- Article count
- Average sentiment
- Coverage percentage
- Sentiment distribution
- Trends over time

#### Journalist Analyzer (`modules/journalist_analyzer.py`)

**Purpose:** Analyze journalist coverage patterns

**Key Methods:**
- `get_journalist_summary()` - Journalist statistics
- `get_journalist_trends()` - Track over time
- `get_journalist_details()` - Detailed metrics
- `get_journalist_topics()` - Identify topics

**Metrics:**
- Article count
- Publication diversity
- Average sentiment
- Client-specific sentiment
- Topic coverage

#### Visualizer (`modules/visualizer.py`)

**Purpose:** Generate charts and visualizations

**Key Methods:**
- `create_sentiment_distribution_chart()` - Pie chart
- `create_sentiment_trend_chart()` - Line chart
- `create_publication_chart()` - Bar chart
- `create_keyword_chart()` - Bar chart
- `create_wordcloud()` - Word cloud
- `create_spokesperson_chart()` - Grouped bar chart

**Technologies:**
- Matplotlib for charts
- Seaborn for styling
- WordCloud for word clouds

#### Report Generator (`modules/report_generator.py`)

**Purpose:** Generate PDF and CSV reports

**Key Methods:**
- `generate_pdf_report()` - Create PDF report
- `export_to_csv()` - Export analyzed data
- `export_summary_to_csv()` - Export summary

**Features:**
- Professional PDF formatting
- Charts and graphs inclusion
- Executive summary
- Detailed metrics
- CSV data export

### 4. Frontend Layer

#### Templates

**Base Template** (`templates/base.html`)
- Navigation bar
- Flash messages
- Footer
- Bootstrap integration

**Index** (`templates/index.html`)
- Feature overview
- Getting started guide
- Call to action

**Upload** (`templates/upload.html`)
- File upload form
- CSV requirements
- Sample data link

**Configure** (`templates/configure.html`)
- Client name input
- Spokesperson configuration
- Analysis parameters

**Results** (`templates/results.html`)
- Executive summary
- Sentiment analysis section
- Keyword analysis section
- Publication analysis section
- Spokesperson analysis section
- Journalist analysis section
- Download buttons

#### Static Files

**CSS** (`static/css/style.css`)
- Custom styling
- Responsive design
- Animation effects
- Color schemes

### 5. Data Flow

```
1. User uploads CSV file
   ↓
2. CSV validation and parsing (CSVHandler)
   ↓
3. Data preprocessing and cleaning
   ↓
4. Sentiment analysis (SentimentAnalyzer)
   ↓
5. Spokesperson analysis (SpokespersonAnalyzer) - if configured
   ↓
6. Keyword extraction (KeywordAnalyzer)
   ↓
7. Publication analysis (PublicationAnalyzer)
   ↓
8. Journalist analysis (JournalistAnalyzer)
   ↓
9. Visualization generation (Visualizer)
   ↓
10. Results display and report generation
```

## Technology Stack

### Backend
- **Flask 3.0** - Web framework
- **Python 3.8+** - Programming language
- **Pandas** - Data manipulation
- **NumPy** - Numerical operations

### NLP & Analysis
- **NLTK** - Natural language processing
- **TextBlob** - Sentiment analysis
- **RegEx** - Pattern matching

### Visualization
- **Matplotlib** - Chart generation
- **Seaborn** - Statistical visualizations
- **WordCloud** - Word cloud generation

### Reporting
- **ReportLab** - PDF generation
- **Pillow** - Image processing

### Frontend
- **Bootstrap 5** - UI framework
- **HTML5** - Markup
- **CSS3** - Styling
- **JavaScript** - Interactivity

## Design Patterns

### 1. Modular Architecture
Each analysis component is a separate module with clear responsibilities.

### 2. Single Responsibility Principle
Each class has one specific purpose (e.g., SentimentAnalyzer only handles sentiment).

### 3. Factory Pattern
Report generator creates different types of reports (PDF, CSV).

### 4. Strategy Pattern
Different analyzers implement similar interfaces with different strategies.

### 5. Template Pattern
Visualizer uses templates for consistent chart generation.

## Security Considerations

1. **File Upload Validation**
   - File type checking
   - Size limits (50MB)
   - CSV structure validation

2. **Session Management**
   - Secure session cookies
   - Session timeout
   - CSRF protection

3. **Input Sanitization**
   - SQL injection prevention
   - XSS protection through template escaping
   - Path traversal prevention

4. **Error Handling**
   - Graceful error messages
   - Logging without exposing sensitive data
   - User-friendly error pages

## Performance Optimization

1. **Chunked Processing**
   - Large CSV files processed in chunks
   - Memory-efficient data handling

2. **Caching**
   - Session-based result caching
   - Static file caching

3. **Lazy Loading**
   - On-demand chart generation
   - Progressive data processing

4. **Efficient Algorithms**
   - Vectorized operations with NumPy/Pandas
   - Optimized regex patterns
   - Batch processing

## Scalability

### Horizontal Scaling
- Stateless application design
- External session storage (Redis)
- Shared file storage (S3, NFS)
- Load balancer compatibility

### Vertical Scaling
- Configurable worker processes
- Memory optimization
- CPU-intensive task optimization

## Testing Strategy

1. **Unit Tests** - Test individual modules
2. **Integration Tests** - Test module interactions
3. **End-to-End Tests** - Test complete workflows
4. **Load Tests** - Test with large datasets
5. **Security Tests** - Validate security measures

## Future Enhancements

1. **Database Integration**
   - Store historical analyses
   - User accounts and authentication
   - Analysis history tracking

2. **Real-time Analysis**
   - Live data feeds
   - Streaming data processing
   - WebSocket updates

3. **Advanced NLP**
   - Entity recognition
   - Topic modeling
   - Custom sentiment models

4. **API**
   - RESTful API
   - Programmatic access
   - Third-party integrations

5. **Collaboration Features**
   - Multi-user support
   - Shared workspaces
   - Comments and annotations

## Maintenance

1. **Dependency Updates**
   - Regular security updates
   - Version compatibility checks
   - Testing after updates

2. **Monitoring**
   - Application logs
   - Error tracking
   - Performance metrics

3. **Backup**
   - Regular data backups
   - Configuration backups
   - Disaster recovery plan

---

**Document Version:** 1.0
**Last Updated:** 2024
**Maintained By:** Development Team

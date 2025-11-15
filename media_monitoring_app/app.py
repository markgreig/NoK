"""
Media Monitoring Application - Main Flask Application
Provides web interface for media monitoring and analysis
"""
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, session, jsonify
from werkzeug.utils import secure_filename
import os
import pandas as pd
from datetime import datetime
import logging

from config import Config
from modules.csv_handler import CSVHandler
from modules.sentiment_analyzer import SentimentAnalyzer
from modules.spokesperson_analyzer import SpokespersonAnalyzer
from modules.keyword_analyzer import KeywordAnalyzer
from modules.publication_analyzer import PublicationAnalyzer
from modules.journalist_analyzer import JournalistAnalyzer
from modules.visualizer import Visualizer
from modules.report_generator import ReportGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
Config.init_app(app)

# Initialize CSV handler
csv_handler = CSVHandler()


def allowed_file(filename):
    """Check if uploaded file has allowed extension"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/upload', methods=['GET', 'POST'])
def upload():
    """Handle CSV file upload"""
    if request.method == 'POST':
        # Check if file is present
        if 'csv_file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)

        file = request.files['csv_file']

        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            # Save uploaded file
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Validate CSV
            is_valid, message = csv_handler.validate_csv(filepath)

            if not is_valid:
                flash(f'Invalid CSV file: {message}', 'error')
                os.remove(filepath)
                return redirect(request.url)

            # Store file info in session
            session['uploaded_file'] = filepath
            session['filename'] = file.filename

            flash('File uploaded successfully!', 'success')
            return redirect(url_for('configure_analysis'))
        else:
            flash('Invalid file type. Please upload a CSV file.', 'error')
            return redirect(request.url)

    return render_template('upload.html')


@app.route('/configure', methods=['GET', 'POST'])
def configure_analysis():
    """Configure analysis parameters"""
    if 'uploaded_file' not in session:
        flash('Please upload a CSV file first', 'error')
        return redirect(url_for('upload'))

    if request.method == 'POST':
        # Get configuration parameters
        client_name = request.form.get('client_name', 'Client')
        spokespersons = request.form.get('spokespersons', '')
        spokespersons_list = [sp.strip() for sp in spokespersons.split(',') if sp.strip()]

        # Store in session
        session['client_name'] = client_name
        session['spokespersons'] = spokespersons_list

        flash('Configuration saved!', 'success')
        return redirect(url_for('analyze'))

    return render_template('configure.html')


@app.route('/analyze')
def analyze():
    """Perform analysis on uploaded data"""
    if 'uploaded_file' not in session:
        flash('Please upload a CSV file first', 'error')
        return redirect(url_for('upload'))

    try:
        filepath = session['uploaded_file']
        client_name = session.get('client_name', 'Client')
        spokespersons = session.get('spokespersons', [])

        # Load data
        logger.info(f"Loading CSV file: {filepath}")
        df = csv_handler.load_csv(filepath)

        # Perform sentiment analysis
        logger.info("Performing sentiment analysis...")
        sentiment_analyzer = SentimentAnalyzer(client_name=client_name)
        df = sentiment_analyzer.analyze_dataframe(df)

        # Perform spokesperson analysis
        if spokespersons:
            logger.info("Performing spokesperson analysis...")
            spokesperson_analyzer = SpokespersonAnalyzer(spokespersons)
            df = spokesperson_analyzer.analyze_dataframe(df)
            spokesperson_summary = spokesperson_analyzer.get_spokesperson_summary(df)
        else:
            spokesperson_summary = []

        # Extract keywords
        logger.info("Extracting keywords...")
        keyword_analyzer = KeywordAnalyzer(top_n=50)
        keywords_df = keyword_analyzer.extract_keywords(df)
        wordcloud_data = keyword_analyzer.prepare_wordcloud_data(df)

        # Analyze publications
        logger.info("Analyzing publications...")
        publication_analyzer = PublicationAnalyzer()
        publication_summary = publication_analyzer.get_publication_summary(df)
        top_publications = publication_analyzer.get_top_publications(df, n=10)

        # Analyze journalists
        logger.info("Analyzing journalists...")
        journalist_analyzer = JournalistAnalyzer()
        journalist_summary = journalist_analyzer.get_journalist_summary(df)
        top_journalists = journalist_analyzer.get_top_journalists(df, n=10)

        # Generate visualizations
        logger.info("Generating visualizations...")
        visualizer = Visualizer(app.config['REPORTS_FOLDER'])

        sentiment_summary = sentiment_analyzer.get_sentiment_summary(df)

        charts = {}

        # Sentiment distribution chart
        charts['sentiment_distribution'] = visualizer.create_sentiment_distribution_chart(
            sentiment_summary['sentiment_counts']
        )

        # Sentiment trend chart
        sentiment_trends = sentiment_analyzer.get_sentiment_over_time(df, period='M')
        if len(sentiment_trends) > 0:
            charts['sentiment_trend'] = visualizer.create_sentiment_trend_chart(sentiment_trends)

        # Publication chart
        charts['publications'] = visualizer.create_publication_chart(publication_summary)

        # Keyword chart
        charts['keywords'] = visualizer.create_keyword_chart(keywords_df)

        # Word cloud
        charts['wordcloud'] = visualizer.create_wordcloud(wordcloud_data)

        # Spokesperson chart
        if spokesperson_summary:
            charts['spokespersons'] = visualizer.create_spokesperson_chart(spokesperson_summary)

        # Journalist chart
        charts['journalists'] = visualizer.create_journalist_chart(journalist_summary)

        # Prepare analysis data
        analysis_data = {
            'summary': {
                'total_articles': len(df),
                'date_range': {
                    'start': df['Date'].min().strftime('%Y-%m-%d'),
                    'end': df['Date'].max().strftime('%Y-%m-%d')
                }
            },
            'sentiment_summary': sentiment_summary,
            'top_keywords': keywords_df.head(20).to_dict('records'),
            'top_publications': top_publications,
            'spokesperson_summary': spokesperson_summary,
            'top_journalists': top_journalists
        }

        # Store in session for report generation
        session['analysis_complete'] = True

        # Convert DataFrame to dict for storage (simplified)
        session['charts'] = {k: os.path.basename(v) for k, v in charts.items() if v}

        # Store analyzed dataframe path
        analyzed_file = os.path.join(app.config['UPLOAD_FOLDER'], f"analyzed_{os.path.basename(filepath)}")
        df.to_csv(analyzed_file, index=False)
        session['analyzed_file'] = analyzed_file

        return render_template(
            'results.html',
            analysis_data=analysis_data,
            charts=charts,
            client_name=client_name,
            spokespersons=spokespersons
        )

    except Exception as e:
        logger.error(f"Analysis error: {str(e)}", exc_info=True)
        flash(f'Error during analysis: {str(e)}', 'error')
        return redirect(url_for('upload'))


@app.route('/filter', methods=['POST'])
def filter_results():
    """Filter analysis results based on user criteria"""
    if 'analyzed_file' not in session:
        return jsonify({'error': 'No analysis data available'}), 400

    try:
        # Get filter parameters
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        sources = request.form.getlist('sources')
        sentiment = request.form.get('sentiment')

        # Load analyzed data
        df = pd.read_csv(session['analyzed_file'])
        df['Date'] = pd.to_datetime(df['Date'])

        # Apply filters
        filtered_df = csv_handler.filter_dataframe(
            df,
            start_date=start_date,
            end_date=end_date,
            sources=sources if sources else None,
            sentiment=sentiment if sentiment else None
        )

        # Return filtered statistics
        result = {
            'total_articles': len(filtered_df),
            'sentiment_distribution': filtered_df['Sentiment_Category'].value_counts().to_dict()
        }

        return jsonify(result)

    except Exception as e:
        logger.error(f"Filter error: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/download/pdf')
def download_pdf():
    """Generate and download PDF report"""
    if not session.get('analysis_complete'):
        flash('Please complete analysis first', 'error')
        return redirect(url_for('upload'))

    try:
        # Load analyzed data
        df = pd.read_csv(session['analyzed_file'])
        df['Date'] = pd.to_datetime(df['Date'])

        client_name = session.get('client_name', 'Client')
        spokespersons = session.get('spokespersons', [])

        # Recreate analysis data
        sentiment_analyzer = SentimentAnalyzer(client_name=client_name)
        keyword_analyzer = KeywordAnalyzer()
        publication_analyzer = PublicationAnalyzer()

        sentiment_summary = sentiment_analyzer.get_sentiment_summary(df)
        keywords_df = keyword_analyzer.extract_keywords(df)
        top_publications = publication_analyzer.get_top_publications(df)

        spokesperson_summary = []
        if spokespersons:
            spokesperson_analyzer = SpokespersonAnalyzer(spokespersons)
            spokesperson_summary = spokesperson_analyzer.get_spokesperson_summary(df)

        analysis_data = {
            'summary': {
                'total_articles': len(df),
                'date_range': {
                    'start': df['Date'].min().strftime('%Y-%m-%d'),
                    'end': df['Date'].max().strftime('%Y-%m-%d')
                }
            },
            'sentiment_summary': sentiment_summary,
            'top_keywords': keywords_df.head(20).to_dict('records'),
            'top_publications': top_publications,
            'spokesperson_summary': spokesperson_summary
        }

        # Prepare chart paths
        charts = {}
        for chart_name, chart_file in session.get('charts', {}).items():
            charts[chart_name] = os.path.join(app.config['REPORTS_FOLDER'], chart_file)

        # Generate PDF report
        report_generator = ReportGenerator(app.config['REPORTS_FOLDER'])
        pdf_path = report_generator.generate_pdf_report(analysis_data, charts)

        return send_file(pdf_path, as_attachment=True)

    except Exception as e:
        logger.error(f"PDF generation error: {str(e)}", exc_info=True)
        flash(f'Error generating PDF: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/download/csv')
def download_csv():
    """Download analyzed data as CSV"""
    if 'analyzed_file' not in session:
        flash('Please complete analysis first', 'error')
        return redirect(url_for('upload'))

    try:
        df = pd.read_csv(session['analyzed_file'])

        # Generate CSV export
        report_generator = ReportGenerator(app.config['REPORTS_FOLDER'])
        csv_path = report_generator.export_to_csv(df)

        return send_file(csv_path, as_attachment=True)

    except Exception as e:
        logger.error(f"CSV export error: {str(e)}", exc_info=True)
        flash(f'Error exporting CSV: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/reset')
def reset():
    """Reset session and start new analysis"""
    session.clear()
    flash('Session reset. You can upload a new file.', 'info')
    return redirect(url_for('index'))


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    flash('File is too large. Maximum size is 50MB.', 'error')
    return redirect(url_for('upload'))


@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors"""
    logger.error(f"Internal error: {str(error)}", exc_info=True)
    flash('An internal error occurred. Please try again.', 'error')
    return redirect(url_for('index'))


if __name__ == '__main__':
    # Download required NLTK data
    import nltk
    try:
        nltk.download('punkt', quiet=True)
        nltk.download('brown', quiet=True)
    except Exception as e:
        logger.warning(f"Could not download NLTK data: {e}")

    # Run app
    app.run(debug=True, host='0.0.0.0', port=5000)

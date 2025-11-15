#!/usr/bin/env python3
"""
Test Setup Script
Verifies that all components are properly installed and configured
"""

import sys
import os

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing module imports...")

    try:
        import flask
        print("  ✓ Flask")
    except ImportError as e:
        print(f"  ✗ Flask: {e}")
        return False

    try:
        import pandas
        print("  ✓ Pandas")
    except ImportError as e:
        print(f"  ✗ Pandas: {e}")
        return False

    try:
        import numpy
        print("  ✓ NumPy")
    except ImportError as e:
        print(f"  ✗ NumPy: {e}")
        return False

    try:
        import nltk
        print("  ✓ NLTK")
    except ImportError as e:
        print(f"  ✗ NLTK: {e}")
        return False

    try:
        import textblob
        print("  ✓ TextBlob")
    except ImportError as e:
        print(f"  ✗ TextBlob: {e}")
        return False

    try:
        import matplotlib
        print("  ✓ Matplotlib")
    except ImportError as e:
        print(f"  ✗ Matplotlib: {e}")
        return False

    try:
        import seaborn
        print("  ✓ Seaborn")
    except ImportError as e:
        print(f"  ✗ Seaborn: {e}")
        return False

    try:
        import wordcloud
        print("  ✓ WordCloud")
    except ImportError as e:
        print(f"  ✗ WordCloud: {e}")
        return False

    try:
        import reportlab
        print("  ✓ ReportLab")
    except ImportError as e:
        print(f"  ✗ ReportLab: {e}")
        return False

    print()
    return True


def test_modules():
    """Test that application modules can be imported"""
    print("Testing application modules...")

    try:
        from modules.csv_handler import CSVHandler
        print("  ✓ CSVHandler")
    except ImportError as e:
        print(f"  ✗ CSVHandler: {e}")
        return False

    try:
        from modules.sentiment_analyzer import SentimentAnalyzer
        print("  ✓ SentimentAnalyzer")
    except ImportError as e:
        print(f"  ✗ SentimentAnalyzer: {e}")
        return False

    try:
        from modules.spokesperson_analyzer import SpokespersonAnalyzer
        print("  ✓ SpokespersonAnalyzer")
    except ImportError as e:
        print(f"  ✗ SpokespersonAnalyzer: {e}")
        return False

    try:
        from modules.keyword_analyzer import KeywordAnalyzer
        print("  ✓ KeywordAnalyzer")
    except ImportError as e:
        print(f"  ✗ KeywordAnalyzer: {e}")
        return False

    try:
        from modules.publication_analyzer import PublicationAnalyzer
        print("  ✓ PublicationAnalyzer")
    except ImportError as e:
        print(f"  ✗ PublicationAnalyzer: {e}")
        return False

    try:
        from modules.journalist_analyzer import JournalistAnalyzer
        print("  ✓ JournalistAnalyzer")
    except ImportError as e:
        print(f"  ✗ JournalistAnalyzer: {e}")
        return False

    try:
        from modules.visualizer import Visualizer
        print("  ✓ Visualizer")
    except ImportError as e:
        print(f"  ✗ Visualizer: {e}")
        return False

    try:
        from modules.report_generator import ReportGenerator
        print("  ✓ ReportGenerator")
    except ImportError as e:
        print(f"  ✗ ReportGenerator: {e}")
        return False

    print()
    return True


def test_directories():
    """Test that all required directories exist"""
    print("Testing directory structure...")

    required_dirs = [
        'static',
        'static/css',
        'static/js',
        'static/uploads',
        'static/reports',
        'templates',
        'modules',
        'data'
    ]

    all_exist = True
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"  ✓ {directory}")
        else:
            print(f"  ✗ {directory} (missing)")
            all_exist = False

    print()
    return all_exist


def test_files():
    """Test that all required files exist"""
    print("Testing required files...")

    required_files = [
        'app.py',
        'config.py',
        'requirements.txt',
        'README.md',
        'DEPLOYMENT.md',
        'templates/base.html',
        'templates/index.html',
        'templates/upload.html',
        'templates/configure.html',
        'templates/results.html',
        'static/css/style.css',
        'data/sample_articles.csv'
    ]

    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file} (missing)")
            all_exist = False

    print()
    return all_exist


def test_nltk_data():
    """Test that NLTK data is downloaded"""
    print("Testing NLTK data...")

    try:
        import nltk

        # Test punkt tokenizer
        try:
            nltk.data.find('tokenizers/punkt')
            print("  ✓ punkt tokenizer")
        except LookupError:
            print("  ✗ punkt tokenizer (not downloaded)")
            print("    Run: python -c \"import nltk; nltk.download('punkt')\"")
            return False

        # Test brown corpus
        try:
            nltk.data.find('corpora/brown')
            print("  ✓ brown corpus")
        except LookupError:
            print("  ⚠ brown corpus (not required but recommended)")

        print()
        return True

    except Exception as e:
        print(f"  ✗ Error testing NLTK data: {e}")
        print()
        return False


def test_sample_data():
    """Test that sample data can be loaded"""
    print("Testing sample data...")

    try:
        import pandas as pd

        sample_file = 'data/sample_articles.csv'
        if not os.path.exists(sample_file):
            print(f"  ✗ Sample file not found: {sample_file}")
            return False

        df = pd.read_csv(sample_file)

        required_columns = ['Date', 'Title', 'Content', 'Source', 'Author']
        missing_columns = set(required_columns) - set(df.columns)

        if missing_columns:
            print(f"  ✗ Sample data missing columns: {missing_columns}")
            return False

        print(f"  ✓ Sample data loaded ({len(df)} articles)")
        print(f"  ✓ All required columns present")
        print()
        return True

    except Exception as e:
        print(f"  ✗ Error loading sample data: {e}")
        print()
        return False


def main():
    """Run all tests"""
    print("=" * 50)
    print("Media Monitoring Application - Setup Verification")
    print("=" * 50)
    print()

    results = []

    results.append(("Python Imports", test_imports()))
    results.append(("Application Modules", test_modules()))
    results.append(("Directory Structure", test_directories()))
    results.append(("Required Files", test_files()))
    results.append(("NLTK Data", test_nltk_data()))
    results.append(("Sample Data", test_sample_data()))

    print("=" * 50)
    print("Test Summary")
    print("=" * 50)
    print()

    all_passed = True
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False

    print()

    if all_passed:
        print("✓ All tests passed! The application is ready to use.")
        print()
        print("To start the application:")
        print("  python app.py")
        print()
        print("Then open your browser to: http://localhost:5000")
        return 0
    else:
        print("✗ Some tests failed. Please review the errors above.")
        print()
        print("To fix issues:")
        print("  1. Ensure virtual environment is activated")
        print("  2. Run: pip install -r requirements.txt")
        print("  3. Run: python -c \"import nltk; nltk.download('punkt')\"")
        return 1


if __name__ == '__main__':
    sys.exit(main())

"""
Report Generator Module
Generates comprehensive PDF and CSV reports
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import pandas as pd
from datetime import datetime
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates comprehensive analysis reports in PDF and CSV formats"""

    def __init__(self, output_dir: str):
        """
        Initialize report generator

        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()

    def _create_custom_styles(self):
        """Create custom paragraph styles for the report"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))

        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12,
            spaceBefore=12
        ))

        self.styles.add(ParagraphStyle(
            name='SubHeading',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#7f8c8d'),
            spaceAfter=6
        ))

    def generate_pdf_report(self, analysis_data: dict, charts: dict,
                          filename: str = 'media_monitoring_report.pdf') -> str:
        """
        Generate comprehensive PDF report

        Args:
            analysis_data: Dictionary containing all analysis results
            charts: Dictionary mapping chart names to file paths
            filename: Output filename

        Returns:
            Path to generated PDF report
        """
        output_path = os.path.join(self.output_dir, filename)
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []

        # Title Page
        story.append(Paragraph("Media Monitoring Analysis Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph(
            f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
            self.styles['Normal']
        ))
        story.append(Spacer(1, 0.5 * inch))

        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['SectionHeading']))
        summary_data = analysis_data.get('summary', {})

        summary_text = f"""
        This report analyzes {summary_data.get('total_articles', 0)} news articles
        covering the period from {summary_data.get('date_range', {}).get('start', 'N/A')}
        to {summary_data.get('date_range', {}).get('end', 'N/A')}.
        """
        story.append(Paragraph(summary_text, self.styles['Normal']))
        story.append(Spacer(1, 0.3 * inch))

        # Sentiment Analysis Section
        story.append(Paragraph("Sentiment Analysis", self.styles['SectionHeading']))

        sentiment_summary = analysis_data.get('sentiment_summary', {})
        sentiment_text = f"""
        <b>Overall Sentiment:</b><br/>
        - Average Sentiment Score: {sentiment_summary.get('avg_sentiment_score', 0):.3f}<br/>
        - Positive Articles: {sentiment_summary.get('sentiment_counts', {}).get('Positive', 0)}
        ({sentiment_summary.get('sentiment_percentages', {}).get('Positive', 0):.1f}%)<br/>
        - Negative Articles: {sentiment_summary.get('sentiment_counts', {}).get('Negative', 0)}
        ({sentiment_summary.get('sentiment_percentages', {}).get('Negative', 0):.1f}%)<br/>
        - Neutral Articles: {sentiment_summary.get('sentiment_counts', {}).get('Neutral', 0)}
        ({sentiment_summary.get('sentiment_percentages', {}).get('Neutral', 0):.1f}%)<br/>
        """
        story.append(Paragraph(sentiment_text, self.styles['Normal']))
        story.append(Spacer(1, 0.2 * inch))

        # Add sentiment distribution chart
        if 'sentiment_distribution' in charts and os.path.exists(charts['sentiment_distribution']):
            img = Image(charts['sentiment_distribution'], width=4*inch, height=4*inch)
            story.append(img)
            story.append(Spacer(1, 0.3 * inch))

        # Add sentiment trend chart
        if 'sentiment_trend' in charts and os.path.exists(charts['sentiment_trend']):
            img = Image(charts['sentiment_trend'], width=6*inch, height=3*inch)
            story.append(img)
            story.append(Spacer(1, 0.3 * inch))

        story.append(PageBreak())

        # Keywords Section
        story.append(Paragraph("Keyword Analysis", self.styles['SectionHeading']))

        keywords_data = analysis_data.get('top_keywords', [])
        if keywords_data:
            story.append(Paragraph(
                f"Top {len(keywords_data)} keywords identified in the coverage:",
                self.styles['Normal']
            ))
            story.append(Spacer(1, 0.1 * inch))

            # Create keyword table
            keyword_table_data = [['Rank', 'Keyword', 'Frequency', 'Avg Sentiment']]
            for idx, kw in enumerate(keywords_data[:10], 1):
                keyword_table_data.append([
                    str(idx),
                    kw.get('Keyword', ''),
                    str(kw.get('Frequency', 0)),
                    f"{kw.get('Avg_Sentiment', 0):.3f}"
                ])

            keyword_table = Table(keyword_table_data)
            keyword_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(keyword_table)
            story.append(Spacer(1, 0.2 * inch))

        # Add word cloud
        if 'wordcloud' in charts and os.path.exists(charts['wordcloud']):
            img = Image(charts['wordcloud'], width=6*inch, height=3*inch)
            story.append(img)
            story.append(Spacer(1, 0.3 * inch))

        story.append(PageBreak())

        # Publication Analysis Section
        story.append(Paragraph("Publication Analysis", self.styles['SectionHeading']))

        top_publications = analysis_data.get('top_publications', [])
        if top_publications:
            pub_table_data = [['Publication', 'Articles', 'Avg Sentiment', 'Coverage %']]
            for pub in top_publications[:10]:
                pub_table_data.append([
                    pub.get('source', ''),
                    str(pub.get('article_count', 0)),
                    f"{pub.get('avg_sentiment', 0):.3f}",
                    f"{pub.get('coverage_percentage', 0):.1f}%"
                ])

            pub_table = Table(pub_table_data)
            pub_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(pub_table)
            story.append(Spacer(1, 0.2 * inch))

        # Add publication chart
        if 'publications' in charts and os.path.exists(charts['publications']):
            img = Image(charts['publications'], width=6*inch, height=3*inch)
            story.append(img)
            story.append(Spacer(1, 0.3 * inch))

        story.append(PageBreak())

        # Spokesperson Section
        spokesperson_summary = analysis_data.get('spokesperson_summary', [])
        if spokesperson_summary:
            story.append(Paragraph("Spokesperson Analysis", self.styles['SectionHeading']))

            for sp in spokesperson_summary[:5]:
                story.append(Paragraph(
                    f"<b>{sp.get('spokesperson', '')}</b>",
                    self.styles['SubHeading']
                ))

                sp_text = f"""
                - Total Mentions: {sp.get('total_mentions', 0)}<br/>
                - Articles Mentioned: {sp.get('articles_mentioned', 0)}<br/>
                - Average Sentiment: {sp.get('avg_sentiment', 0):.3f}<br/>
                - Visibility: {sp.get('visibility_percentage', 0):.1f}%<br/>
                """
                story.append(Paragraph(sp_text, self.styles['Normal']))
                story.append(Spacer(1, 0.2 * inch))

            # Add spokesperson chart
            if 'spokespersons' in charts and os.path.exists(charts['spokespersons']):
                img = Image(charts['spokespersons'], width=6*inch, height=3*inch)
                story.append(img)
                story.append(Spacer(1, 0.3 * inch))

            story.append(PageBreak())

        # Build PDF
        doc.build(story)

        logger.info(f"Generated PDF report: {output_path}")
        return output_path

    def export_to_csv(self, df: pd.DataFrame, filename: str = 'analysis_export.csv') -> str:
        """
        Export analyzed data to CSV

        Args:
            df: DataFrame to export
            filename: Output filename

        Returns:
            Path to exported CSV file
        """
        output_path = os.path.join(self.output_dir, filename)

        # Select relevant columns for export
        export_columns = [
            'Date', 'Title', 'Source', 'Author',
            'Sentiment_Score', 'Sentiment_Category',
            'Sentiment_Subjectivity'
        ]

        # Add optional columns if they exist
        optional_columns = ['Client_Mentioned', 'Client_Sentiment']
        for col in optional_columns:
            if col in df.columns:
                export_columns.append(col)

        export_df = df[export_columns].copy()

        # Format date
        export_df['Date'] = export_df['Date'].dt.strftime('%Y-%m-%d')

        # Export to CSV
        export_df.to_csv(output_path, index=False)

        logger.info(f"Exported data to CSV: {output_path}")
        return output_path

    def export_summary_to_csv(self, analysis_data: dict, filename: str = 'summary_export.csv') -> str:
        """
        Export summary statistics to CSV

        Args:
            analysis_data: Dictionary containing analysis results
            filename: Output filename

        Returns:
            Path to exported CSV file
        """
        output_path = os.path.join(self.output_dir, filename)

        summary_rows = []

        # Overall summary
        summary = analysis_data.get('summary', {})
        summary_rows.append(['Metric', 'Value'])
        summary_rows.append(['Total Articles', summary.get('total_articles', 0)])
        summary_rows.append(['Date Range Start', summary.get('date_range', {}).get('start', 'N/A')])
        summary_rows.append(['Date Range End', summary.get('date_range', {}).get('end', 'N/A')])

        # Sentiment summary
        sentiment = analysis_data.get('sentiment_summary', {})
        summary_rows.append(['', ''])
        summary_rows.append(['Avg Sentiment Score', f"{sentiment.get('avg_sentiment_score', 0):.3f}"])
        summary_rows.append(['Positive Articles', sentiment.get('sentiment_counts', {}).get('Positive', 0)])
        summary_rows.append(['Negative Articles', sentiment.get('sentiment_counts', {}).get('Negative', 0)])
        summary_rows.append(['Neutral Articles', sentiment.get('sentiment_counts', {}).get('Neutral', 0)])

        # Create DataFrame and export
        summary_df = pd.DataFrame(summary_rows)
        summary_df.to_csv(output_path, index=False, header=False)

        logger.info(f"Exported summary to CSV: {output_path}")
        return output_path

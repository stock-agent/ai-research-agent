import logging
import time
import sys
import io
from discovery import DiscoveryEngine
from video_analyzer import VideoAnalyzer
from analyzer import ToolAnalyzer
from email_notifier import EmailNotifier
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_research_cycle(mock=False):
    # Fix for Windows terminal UTF-8 issues
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    except:
        pass
        
    logger.info(f"Starting AI Research Cycle{' (MOCK MODE)' if mock else ''}...")
    
    if mock:
        tools = [
            {'name': 'SuperCoder AI', 'tagline': 'Auto-generates full apps', 'votes': 500, 'source': 'Mock Discovery', 'url': 'https://example.com'},
            {'name': 'VoiceFlow 2.0', 'tagline': 'Human-like voice agent', 'votes': 350, 'source': 'Mock Discovery', 'url': 'https://example.com'}
        ]
    else:
        discovery = DiscoveryEngine()
        tools = discovery.discover_all()

    if not tools:
        logger.warning("No new tools discovered today.")
        return

    video_engine = VideoAnalyzer()
    analyzer = ToolAnalyzer()

    date_str = datetime.now().strftime('%B %d, %Y')
    full_report = f"AI Tool Report - {date_str}\n\n"
    
    for tool in tools:
        logger.info(f"Processing tool: {tool['name']}")
        
        if mock:
            video_data = {"video_title": "Demo", "video_url": "https://yt.com", "transcript_snippet": "This tool is amazing for developers..."}
        else:
            video_data = video_engine.analyze_tool_video(tool['name'])
        
        insights = analyzer.generate_insights(tool, video_data)
        full_report += insights + "\n" + ("-"*20) + "\n\n"
        
        if not mock:
            time.sleep(2)

    logger.info("Sending final report via email...")
    subject = f"AI Tool Report - {date_str}"
    EmailNotifier.send_report(subject, full_report)
    logger.info("Research cycle complete.")

if __name__ == "__main__":
    is_mock = "--mock" in sys.argv
    run_research_cycle(mock=is_mock)

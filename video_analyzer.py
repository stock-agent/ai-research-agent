from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi
import logging
import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoAnalyzer:
    def __init__(self):
        self.youtube = None
        if config.YOUTUBE_API_KEY:
            self.youtube = build("youtube", "v3", developerKey=config.YOUTUBE_API_KEY)

    def search_video(self, tool_name):
        """Searches for a demo/review video of the tool."""
        if not self.youtube:
            logger.warning("YouTube API Key missing.")
            return None

        try:
            query = f"{tool_name} AI tool demo review"
            request = self.youtube.search().list(
                q=query,
                part="snippet",
                type="video",
                maxResults=1
            )
            response = request.execute()
            
            if response['items']:
                video_id = response['items'][0]['id']['videoId']
                video_title = response['items'][0]['snippet']['title']
                return {"id": video_id, "title": video_title}
        except Exception as e:
            logger.error(f"Error searching YouTube for {tool_name}: {e}")
        return None

    def get_transcript(self, video_id):
        """Retrieves transcript for a given video ID."""
        try:
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
            full_text = " ".join([t['text'] for t in transcript_list])
            return full_text
        except Exception as e:
            logger.error(f"Could not get transcript for {video_id}: {e}")
        return ""

    def analyze_tool_video(self, tool_name):
        logger.info(f"Analyzing video for {tool_name}...")
        video = self.search_video(tool_name)
        if video:
            transcript = self.get_transcript(video['id'])
            if transcript:
                return {
                    "video_title": video['title'],
                    "video_url": f"https://youtube.com/watch?v={video['id']}",
                    "transcript_snippet": transcript[:2000] # Pass first 2k chars to LLM
                }
        return None

if __name__ == "__main__":
    analyzer = VideoAnalyzer()
    res = analyzer.analyze_tool_video("ChatGPT")
    if res:
        print(f"Found video: {res['video_title']}")

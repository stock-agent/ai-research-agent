import google.generativeai as genai
import logging
import config
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ToolAnalyzer:
    def __init__(self):
        if config.GEMINI_API_KEY:
            genai.configure(api_key=config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
        else:
            self.model = None

    def generate_insights(self, tool_data, video_data=None):
        """Uses LLM to generate structured insights for a tool."""
        if not self.model:
            logger.warning("Gemini API Key missing. Returning basic data.")
            return f"""
1️⃣ Tool Name: {tool_data['name']}
Category: AI Tool
What It Does: {tool_data['tagline']}
Why It Matters: Trending in the AI community.
Key Features: N/A (Get Gemini API Key for detailed insights)
Video Insights: N/A
Adoption Potential Score (1–10): 7
"""

        prompt = f"""
        Analyze the following AI tool and demo transcript to generate structured insights.
        
        TOOL DATA:
        Name: {tool_data['name']}
        Tagline: {tool_data['tagline']}
        Source: {tool_data['source']}
        
        VIDEO TRANSCRIPT SNIPPET:
        {video_data['transcript_snippet'] if video_data else "No video available."}
        
        OUTPUT FORMAT (WhatsApp Ready):
        1️⃣ Tool Name: {tool_data['name']}
        Category: [Predict Category]
        What It Does: [Short Description]
        Why It Matters: [Value Proposition]
        Key Features: [Bullet Points]
        Video Insights: [Summary from transcript]
        Adoption Potential Score (1–10): [Score]
        
        Keep it concise and punchy for WhatsApp.
        """
        
        # Retry up to 3 times with backoff for rate limits
        for attempt in range(3):
            try:
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                if "429" in str(e) and attempt < 2:
                    wait = 30 * (attempt + 1)
                    logger.warning(f"Rate limited. Retrying in {wait}s... (attempt {attempt+1}/3)")
                    time.sleep(wait)
                else:
                    logger.error(f"Error calling Gemini: {e}")
                    return f"""
1️⃣ Tool Name: {tool_data['name']}
Category: AI Tool
What It Does: {tool_data['tagline']}
Why It Matters: Trending in the AI community.
Key Features: Could not generate (API rate limit)
Video Insights: N/A
Adoption Potential Score (1–10): 7
"""

if __name__ == "__main__":
    analyzer = ToolAnalyzer()
    print(analyzer.generate_insights({"name": "TestAI", "tagline": "AI for testing", "source": "Reddit"}))

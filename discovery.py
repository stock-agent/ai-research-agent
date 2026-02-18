import requests
import praw
import logging
import config
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DiscoveryEngine:
    def __init__(self):
        self.ph_api_url = "https://api.producthunt.com/v2/api/graphql"
        self.reddit = None
        if config.REDDIT_CLIENT_ID:
            self.reddit = praw.Reddit(
                client_id=config.REDDIT_CLIENT_ID,
                client_secret=config.REDDIT_CLIENT_SECRET,
                user_agent=config.REDDIT_USER_AGENT
            )

    def fetch_product_hunt_launches(self):
        """Fetches AI launches from Product Hunt using GraphQL."""
        if not config.PH_API_KEY:
            logger.warning("Product Hunt API Key missing.")
            return []

        headers = {"Authorization": f"Bearer {config.PH_API_KEY}"}
        query = """
        query {
          posts(topic: "artificial-intelligence", first: 10, order: VOTES) {
            edges {
              node {
                name
                tagline
                votesCount
                website
                createdAt
              }
            }
          }
        }
        """
        try:
            response = requests.post(self.ph_api_url, json={'query': query}, headers=headers)
            if response.status_code == 200:
                data = response.json()
                posts = data['data']['posts']['edges']
                results = []
                for post in posts:
                    node = post['node']
                    # Filter for last 7 days
                    created_at = datetime.fromisoformat(node['createdAt'].replace('Z', '+00:00'))
                    if created_at > datetime.now(created_at.tzinfo) - timedelta(days=7):
                        results.append({
                            'name': node['name'],
                            'tagline': node['tagline'],
                            'votes': node['votesCount'],
                            'url': node['website'],
                            'source': 'Product Hunt'
                        })
                return results
        except Exception as e:
            logger.error(f"Error fetching from Product Hunt: {e}")
        return []

    def fetch_reddit_trending(self):
        """Fetches trending products mentioned in AI subreddits."""
        if not self.reddit:
            logger.warning("Reddit API credentials missing.")
            return []

        results = []
        try:
            for sub_name in config.REDDIT_SUBREDDITS:
                subreddit = self.reddit.subreddit(sub_name)
                # Look at top posts of the week
                for submission in subreddit.top(time_filter="week", limit=5):
                    if any(kw in submission.title.lower() for kw in ["launch", "tool", "ai", "app"]):
                        results.append({
                            'name': submission.title[:50] + "...",
                            'tagline': submission.selftext[:100] + "...",
                            'votes': submission.score,
                            'url': f"https://reddit.com{submission.permalink}",
                            'source': f"r/{sub_name}"
                        })
        except Exception as e:
            logger.error(f"Error fetching from Reddit: {e}")
        return results

    def fetch_hacker_news_ai(self):
        """Fetches 'Show HN' AI posts using Algolia API (no key needed)."""
        logger.info("Fetching from Hacker News...")
        url = "https://hn.algolia.com/api/v1/search?query=Show%20HN%20AI&tags=story&numericFilters=created_at_i>"+str(int((datetime.now() - timedelta(days=7)).timestamp()))
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                hits = response.json().get('hits', [])
                results = []
                for hit in hits:
                    results.append({
                        'name': hit['title'].replace('Show HN: ', ''),
                        'tagline': f"Trending on Hacker News: {hit['title']}",
                        'votes': hit['points'],
                        'url': hit.get('url', f"https://news.ycombinator.com/item?id={hit['objectID']}"),
                        'source': 'Hacker News'
                    })
                return results
        except Exception as e:
            logger.error(f"Error fetching from Hacker News: {e}")
        return []

    def discover_all(self):
        logger.info("Starting AI tool discovery...")
        ph_tools = self.fetch_product_hunt_launches()
        reddit_tools = self.fetch_reddit_trending()
        hn_tools = self.fetch_hacker_news_ai()
        
        all_tools = ph_tools + reddit_tools + hn_tools
        # Simple ranking by votes/score
        sorted_tools = sorted(all_tools, key=lambda x: x['votes'], reverse=True)
        
        logger.info(f"Discovered {len(sorted_tools)} potential tools.")
        return sorted_tools[:config.MAX_TOOLS_DAILY]

if __name__ == "__main__":
    engine = DiscoveryEngine()
    tools = engine.discover_all()
    for t in tools:
        print(f"[{t['source']}] {t['name']} - {t['votes']} votes")

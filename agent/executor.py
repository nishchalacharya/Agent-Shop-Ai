import logging
from typing import List, Dict
from agent.tools.amazon import AmazonScraper
from agent.tools.flipkart import FlipkartScraper

class TaskExecutor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.scrapers = {
            'amazon': AmazonScraper(),
            'flipkart': FlipkartScraper()
        }

    def execute_search(self, platform: str, filters: Dict) -> List[Dict]:
        """Execute search with error handling"""
        try:
            self.logger.info(f"Searching {platform} with {filters}")
            return self.scrapers[platform].search(filters)
        except KeyError:
            self.logger.warning(f"Unsupported platform: {platform}")
            return []
        except Exception as e:
            self.logger.error(f"{platform} search failed: {str(e)}")
            return []

    def filter_results(self, products: List[Dict], filters: Dict) -> List[Dict]:
        """Apply all filters with validation"""
        if not products:
            return []
            
        filtered = products
        if filters.get('max_price'):
            filtered = [p for p in filtered if p['price'] <= filters['max_price']]
        if filters.get('color'):
            filtered = [p for p in filtered 
                      if filters['color'].lower() in p['title'].lower()]
        return filtered

    def recommend_products(self, products: List[Dict], n: int = 3) -> List[Dict]:
        """Advanced recommendation algorithm"""
        return sorted(
            products,
            key=lambda x: (-x['rating'], x['price'], len(x['title']))
        )[:n]
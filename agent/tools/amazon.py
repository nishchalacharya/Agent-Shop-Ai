import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from urllib.parse import quote
import re
import random
import time

class AmazonScraper:
    def __init__(self):
        self.base_url = "https://www.amazon.in"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://www.amazon.in/'
        }
        self.session = requests.Session()
        self.retry_count = 3
        self.delay_range = (1, 3)  # Random delay between requests

    def _clean_price(self, price_str: str) -> float:
        """Extract numerical value from price string"""
        if not price_str:
            return 0.0
        return float(re.sub(r'[^\d.]', '', price_str))

    def _extract_product_data(self, item) -> Dict:
        """Extract structured data from single product item"""
        title_elem = item.find('span', {'class': 'a-text-normal'})
        price_elem = item.find('span', {'class': 'a-price-whole'})
        rating_elem = item.find('span', {'class': 'a-icon-alt'})
        url_elem = item.find('a', {'class': 'a-link-normal'})

        return {
            'title': title_elem.text.strip() if title_elem else 'N/A',
            'price': self._clean_price(price_elem.text) if price_elem else 0.0,
            'rating': float(rating_elem.text.split()[0]) if rating_elem else 0.0,
            'url': f"{self.base_url}{url_elem['href']}" if url_elem else None,
            'platform': 'amazon'
        }

    def _get_random_delay(self):
        """Return random delay within specified range"""
        return random.uniform(*self.delay_range)

    def search(self, filters: Dict) -> List[Dict]:
        """
        Search Amazon for products matching given filters
        
        Args:
            filters: Dictionary containing:
                - keywords: Search query
                - max_price: Maximum price filter
                - color: Color filter (if applicable)
        
        Returns:
            List of product dictionaries
        """
        for attempt in range(self.retry_count):
            try:
                # Random delay to prevent bot detection
                time.sleep(self._get_random_delay())
                
                # Build search URL
                search_query = quote(filters.get('keywords', ''))
                search_url = f"{self.base_url}/s?k={search_query}"
                
                if filters.get('max_price'):
                    search_url += f"&rh=p_36%3A-{int(filters['max_price'])}00"
                
                # Send request with timeout
                response = self.session.get(
                    search_url,
                    headers=self.headers,
                    timeout=10
                )
                
                # Check for captcha page
                if "api-services-support@amazon.com" in response.text:
                    raise Exception("Amazon CAPTCHA page detected")
                
                response.raise_for_status()
                
                # Parse results
                soup = BeautifulSoup(response.text, 'html.parser')
                items = soup.find_all('div', {'data-component-type': 's-search-result'})
                
                products = []
                for item in items:
                    product = self._extract_product_data(item)
                    
                    # Apply additional filters
                    if filters.get('max_price') and product['price'] > filters['max_price']:
                        continue
                        
                    if filters.get('color') and filters['color'].lower() not in product['title'].lower():
                        continue
                        
                    products.append(product)
                
                return products

            except requests.exceptions.RequestException as e:
                if attempt == self.retry_count - 1:
                    print(f"Amazon search failed after {self.retry_count} attempts: {e}")
                    return []
                time.sleep(2 ** attempt)  # Exponential backoff
                
            except Exception as e:
                print(f"Error processing Amazon results: {e}")
                return []
        
        return []

# Example usage
if __name__ == "__main__":
    scraper = AmazonScraper()
    results = scraper.search({
        'keywords': 'black jeans',
        'max_price': 2000,
        'color': 'black'
    })
    print(f"Found {len(results)} products")
    for product in results[:3]:
        print(f"{product['title']} - ₹{product['price']} ({product['rating']} stars)")
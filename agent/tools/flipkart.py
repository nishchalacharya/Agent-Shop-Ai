import requests
from bs4 import BeautifulSoup
import time
import random
from typing import List, Dict, Optional
from urllib.parse import quote, urljoin
from dataclasses import dataclass
from functools import wraps

def retry(max_retries=3, delay=1, backoff=2):
    """Enhanced retry decorator with header rotation"""
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            retries, current_delay = 0, delay
            while retries < max_retries:
                try:
                    return func(self, *args, **kwargs)
                except Exception as e:
                    retries += 1
                    if retries == max_retries:
                        print(f"Max retries reached for {func.__name__}: {str(e)}")
                        raise
                    time.sleep(current_delay)
                    current_delay *= backoff
                    self._init_session()  # Rotate headers on retry
        return wrapper
    return decorator

@dataclass
class Product:
    """Enhanced product data container with validation"""
    name: str
    price: int
    rating: Optional[float] = None
    url: str = ""
    source: str = "flipkart"
    
    def __post_init__(self):
        self.price = max(0, self.price)  # Ensure non-negative price
        if self.rating is not None:
            self.rating = min(5.0, max(0.0, self.rating))  # Clamp rating 0-5

class FlipkartScraper:
    """
    Robust Flipkart scraper with:
    - Rotating user agents
    - Request retries
    - CAPTCHA detection
    - Comprehensive error handling
    """
    
    DEFAULT_HEADERS = {
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://www.google.com/',
        'Accept': 'text/html,application/xhtml+xml',
        'Accept-Encoding': 'gzip, deflate, br'
    }
    
    SELECTORS = {
        'product_card': ['div._1AtVbE', 'div._4ddWXP', 'div._1xHGtK'],
        'name': ['div._4rR01T', 'a.IRpwTa', 'a.s1Q9rs'],
        'price': ['div._30jeq3', 'div._30jeq3._1_WHN1', 'div._25b18c'],
        'rating': ['div._3LWZlK', 'span._2_R_DZ', 'span._1lRcqv'],
        'link': ['a._1fQZEK', 'a._2UzuFa', 'a._8VNy32']
    }
    
    def __init__(self):
        self.base_url = "https://www.flipkart.com"
        self.session = requests.Session()
        self.user_agents = self._load_user_agents()
        self._init_session()
        
    def _load_user_agents(self) -> List[str]:
        """Load rotating user agents"""
        return [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0',
            'Mozilla/5.0 (Linux; Android 12; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
        ]
        
    def _init_session(self):
        """Initialize session with random headers"""
        self.session.headers.update({
            **self.DEFAULT_HEADERS,
            'User-Agent': random.choice(self.user_agents)
        })
        
    @retry(max_retries=3, delay=2)
    def _get_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch page with retry logic and throttling"""
        try:
            time.sleep(random.uniform(1, 3))  # Random delay
            
            response = self.session.get(
                url,
                timeout=10,
                allow_redirects=True
            )
            
            if response.status_code != 200:
                raise requests.HTTPError(f"Status {response.status_code}")
                
            if any(word in response.text.lower() 
                   for word in ['captcha', 'security check', 'human verification']):
                raise Exception("CAPTCHA detected")
                
            return BeautifulSoup(response.text, 'html.parser')
            
        except Exception as e:
            print(f"Request failed: {str(e)}")
            raise
            
    def _find_element(self, parent, selector_keys: List[str]) -> Optional[BeautifulSoup]:
        """Find first matching element with fallback selectors"""
        for selector in selector_keys:
            if element := parent.select_one(selector):
                return element
        return None
        
    def _parse_price(self, price_str: str) -> int:
        """Robust price string to integer conversion"""
        if not price_str or "not" in price_str.lower():
            return 0
        try:
            return int(''.join(filter(str.isdigit, price_str)))
        except (ValueError, TypeError):
            return 0
            
    def _extract_product(self, item) -> Optional[Product]:
        """Safely extract product data from HTML"""
        try:
            name = self._find_element(item, self.SELECTORS['name'])
            price = self._find_element(item, self.SELECTORS['price'])
            link = self._find_element(item, self.SELECTORS['link'])
            
            if not all([name, price, link]):
                return None
                
            rating = None
            if rating_elem := self._find_element(item, self.SELECTORS['rating']):
                try:
                    rating = float(rating_elem.text)
                except (ValueError, AttributeError):
                    pass
                
            return Product(
                name=name.text.strip(),
                price=self._parse_price(price.text),
                rating=rating,
                url=urljoin(self.base_url, link['href'].split('?')[0])
            )
        except Exception as e:
            print(f"Product extraction failed: {str(e)}")
            return None
            
    def search(self, query: str, filters: Optional[Dict] = None, limit: int = 10) -> List[Product]:
        """
        Search Flipkart with filters
        Args:
            query: Search term
            filters: {'max_price': 1000, 'color': 'blue'}
            limit: Maximum results to return
        Returns:
            List of validated Product objects
        """
        filters = filters or {}
        try:
            search_url = f"{self.base_url}/search?q={quote(query)}"
            if filters.get('max_price'):
                search_url += f"&p%5B%5D=facets.price_range.from=0&p%5B%5D=facets.price_range.to={filters['max_price']}"
                
            soup = self._get_page(search_url)
            if not soup:
                return []
                
            products = []
            for card in soup.select(','.join(self.SELECTORS['product_card'])):
                if product := self._extract_product(card):
                    if filters.get('color') and filters['color'].lower() not in product.name.lower():
                        continue
                    products.append(product)
                    if len(products) >= limit:
                        break
                        
            return products
            
        except Exception as e:
            print(f"Search failed for '{query}': {str(e)}")
            return []
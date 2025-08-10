import pytest
from unittest.mock import patch, Mock
from bs4 import BeautifulSoup
from agent.tools.flipkart import FlipkartScraper, Product

@pytest.fixture
def scraper():
    return FlipkartScraper()

def test_product_extraction(scraper):
    """Test HTML parsing logic"""
    mock_html = """
    <div class="_1AtVbE">
        <div class="_4rR01T">Test Product</div>
        <div class="_30jeq3">₹1,299</div>
        <div class="_3LWZlK">4.2</div>
        <a class="_1fQZEK" href="/test-product/p/abc123"></a>
    </div>
    """
    soup = BeautifulSoup(mock_html, 'html.parser')
    item = soup.select_one('div._1AtVbE')
    
    product = scraper._extract_product(item)
    
    assert product.name == "Test Product"
    assert product.price == 1299
    assert product.rating == 4.2
    assert "flipkart.com/test-product/p/abc123" in product.url

@patch('requests.Session.get')
def test_search_success(mock_get, scraper):
    """Test complete search flow"""
    mock_html = """
    <html>
        <div class="_1AtVbE">
            <div class="_4rR01T">Wireless Earbuds</div>
            <div class="_30jeq3">₹999</div>
            <a class="_1fQZEK" href="/earbuds/p/xyz456"></a>
        </div>
    </html>
    """
    mock_get.return_value = Mock(
        status_code=200,
        text=mock_html
    )
    
    results = scraper.search("earbuds", {"max_price": 1000})
    
    assert len(results) == 1
    assert results[0].name == "Wireless Earbuds"
    assert results[0].price == 999

@patch('requests.Session.get')
def test_search_failure(mock_get, scraper):
    """Test failed request handling"""
    mock_get.return_value = Mock(
        status_code=403,
        text="CAPTCHA page"
    )
    
    results = scraper.search("blocked query")
    assert len(results) == 0

def test_filters(scraper):
    """Test filter application"""
    test_products = [
        Product("Blue Shirt", 500, 4.0, "http://test.com/1"),
        Product("Red Shirt", 1500, None, "http://test.com/2"),
        Product("Blue Jeans", 800, 3.5, "http://test.com/3")
    ]
    
   # Mock the search results
    with patch.object(scraper, '_get_page', return_value=None):
        # Mock _extract_product to return our test products
        with patch.object(scraper, '_extract_product', side_effect=test_products):
            # Test price filter
            results = scraper.search("clothes", {"max_price": 1000})
            assert len(results) == 2  # Blue Shirt (500) and Blue Jeans (800)
            
            # Test color filter
            results = scraper.search("clothes", {"color": "blue"})
            assert len(results) == 2  # Blue Shirt and Blue Jeans
            
            # Test combined filters
            results = scraper.search("clothes", {"max_price": 1000, "color": "blue"})
            assert len(results) == 2
            assert all(p.price <= 1000 and "blue" in p.name.lower() for p in results)
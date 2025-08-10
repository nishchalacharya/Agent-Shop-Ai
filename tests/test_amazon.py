import pytest
from agent.tools.amazon import AmazonScraper
from unittest.mock import patch, Mock
from bs4 import BeautifulSoup

@pytest.fixture
def scraper():
    return AmazonScraper()

def test_clean_price(scraper):
    """Test price cleaning function"""
    assert scraper._clean_price("₹1,299.00") == 1299.0
    assert scraper._clean_price("1,999") == 1999.0
    assert scraper._clean_price("") == 0.0
    assert scraper._clean_price("INR 599.50") == 599.5

def test_extract_product_data(scraper):
    """Test product data extraction"""
    # Create a mock product HTML element
    mock_html = """
    <div data-component-type="s-search-result">
        <span class="a-text-normal">Test Jeans</span>
        <span class="a-price-whole">1,299</span>
        <span class="a-icon-alt">4.2 out of 5 stars</span>
        <a class="a-link-normal" href="/dp/test123"></a>
    </div>
    """
    soup = BeautifulSoup(mock_html, 'html.parser')
    item = soup.find('div')
    
    product = scraper._extract_product_data(item)
    
    assert product['title'] == "Test Jeans"
    assert product['price'] == 1299.0
    assert product['rating'] == 4.2
    assert product['url'] == "https://www.amazon.in/dp/test123"

@patch('requests.get')
def test_search_success(mock_get, scraper):
    """Test successful search"""
    # Create a mock response with sample HTML
    mock_html = """
    <html>
        <div data-component-type="s-search-result">
            <span class="a-text-normal">Black Jeans</span>
            <span class="a-price-whole">1,499</span>
            <span class="a-icon-alt">4.0 out of 5 stars</span>
            <a class="a-link-normal" href="/dp/B123"></a>
        </div>
        <div data-component-type="s-search-result">
            <span class="a-text-normal">Blue Jeans</span>
            <span class="a-price-whole">2,499</span>
            <span class="a-icon-alt">3.5 out of 5 stars</span>
            <a class="a-link-normal" href="/dp/B456"></a>
        </div>
    </html>
    """
    
    mock_response = Mock()
    mock_response.text = mock_html
    mock_get.return_value = mock_response
    
    results = scraper.search({
        'keywords': 'jeans',
        'max_price': 2000
    })
    
    assert len(results) == 1  # Only one item under 2000
    assert results[0]['title'] == "Black Jeans"
    assert results[0]['price'] == 1499.0

def test_search_failure(scraper):
    """Test network failure handling"""
    with patch('requests.get', side_effect=Exception("Network error")):
        results = scraper.search({'keywords': 'test'})
        assert len(results) == 0
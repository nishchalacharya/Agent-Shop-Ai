# parser/query_parser.py
import re
from typing import Dict, Optional

def parse_query(query: str) -> Dict[str, Optional[str|int]]:
    """
    Enhanced parser with:
    - More price patterns (Rs, INR, etc.)
    - Case-insensitive matching
    - Better category/color detection
    - Input validation
    """
    if not query or not isinstance(query, str):
        return {'error': 'Invalid input'}

    query = query.lower().strip()
    
    # Price extraction (supports: under ₹1000, below Rs.500, less than 2000)
    price = None
    price_match = re.search(
        r'(under|below|less than)\s*(₹|rs\.?|inr)?\s*(\d+)', 
        query
    )
    if price_match:
        try:
            price = int(price_match.group(3))
        except (ValueError, IndexError):
            pass
    
    # Expanded categories & colors
    categories = {
        'jeans': ['jeans', 'denim'],
        'shoes': ['shoes', 'sneakers'],
        'tshirt': ['tshirt', 't-shirt', 'tee'],
        'watch': ['watch', 'watches'],
        'jacket': ['jacket', 'hoodie'],
        'shirt': ['shirt', 'formal shirt']
    }
    
    colors = ['black', 'blue', 'red', 'white', 'green', 'grey']
    
    # Find first matching category
    category = next(
        (cat for cat, keywords in categories.items() 
         if any(kw in query for kw in keywords)),
        None
    )
    
    # Color detection (now checks whole words only)
    color = next(
        (c for c in colors if re.search(rf'\b{c}\b', query)),
        None
    )
    
    return {
        'category': category,
        'color': color,
        'price_max': price
    }
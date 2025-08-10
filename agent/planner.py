import logging
from typing import Dict, List

class ShoppingPlanner:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def create_plan(self, parsed_query: Dict) -> Dict:
        """Generate execution plan with fallback logic"""
        try:
            plan = {
                'platforms': self._select_platforms(parsed_query),
                'filters': {
                    'max_price': parsed_query.get('max_price'),
                    'color': parsed_query.get('color'),
                    'keywords': parsed_query.get('keywords', '')
                }
            }
            self.logger.info(f"Generated plan: {plan}")
            return plan
        except Exception as e:
            self.logger.error(f"Planning failed: {str(e)}")
            raise

    def _select_platforms(self, query: Dict) -> List[str]:
        """Smart platform selection (can be extended later)"""
        return ['amazon', 'flipkart']  # Default to both
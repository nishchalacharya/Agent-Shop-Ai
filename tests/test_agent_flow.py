import pytest
from unittest.mock import patch
from main import run_agent

@patch('agent.planner.ShoppingPlanner.create_plan')
@patch('agent.executor.TaskExecutor.execute_search')
def test_full_flow(mock_search, mock_plan):
    # Mock planner response
    mock_plan.return_value = {
        'platforms': ['amazon'],
        'filters': {'max_price': 2000, 'color': 'black', 'keywords': 'jeans'}
    }
    
    # Mock executor response
    mock_search.return_value = [{
        'title': 'Mock Black Jeans',
        'price': 1500,
        'rating': 4.2,
        'url': 'http://test.com',
        'platform': 'amazon'
    }]
    
    results = run_agent("black jeans under 2000")
    
    assert len(results) == 1
    assert results[0]['title'] == 'Mock Black Jeans'
    assert results[0]['price'] <= 2000
from parser.query_parser import parse_query  # This imports a FUNCTION
from agent.planner import ShoppingPlanner
from agent.executor import TaskExecutor

def run_agent(query):
    # Step 1: Parse - DIRECTLY call the function with the query
    parsed = parse_query(query)  # Changed this line
    
    # Rest of your code remains the same
    planner = ShoppingPlanner()
    plan = planner.create_plan(parsed)
    
    executor = TaskExecutor()
    all_products = []
    
    for platform in plan['platforms']:
        products = executor.execute_search(platform, plan['filters'])
        filtered = executor.filter_results(products, plan['filters'])
        all_products.extend(filtered)
    
    recommendations = executor.recommend_products(all_products)
    return recommendations

if __name__ == "__main__":
    query = input("What product are you looking for? ")
    results = run_agent(query)
    
    # Improved output formatting
    print("\nTop recommendations:")
    for idx, product in enumerate(results, 1):
        print(f"{idx}. {product.get('title', 'No title')}")
        print(f"   Price: ₹{product.get('price', 'N/A')}")
        print(f"   Rating: {product.get('rating', 'N/A')}/5")
        print(f"   Platform: {product.get('platform', 'Unknown')}")
        print(f"   URL: {product.get('url', 'Not available')}\n")
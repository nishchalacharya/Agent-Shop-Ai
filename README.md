# 🛍️ ShopSmart Agent - Your AI Shopping Assistant

ShopSmart Agent is an Agentic AI system that helps you find products like:
> "Suggest some black jeans under ₹2000"

It parses your query, searches popular e-commerce sites (like Flipkart/Amazon), filters by your needs, and recommends best options.

---

## 🚀 Features

- ✅ Natural Language Query Understanding
- 🔍 Intelligent Search and Filtering
- 🧠 Modular Agent Planning
- 🔧 Scraping Tools (or API-based search)
- ✅ Unit Testing at Each Step

---

## 🧠 How It Works

1. **Parse**: Understands user's intent and filters (e.g., price, color).
2. **Plan**: Determines steps to complete the task.
3. **Execute**: Uses tools to search products online.
4. **Filter**: Filters products based on constraints.
5. **Recommend**: Returns top relevant results.

---

## 🧱 Project Structure
agentshop-ai/
│
├── agent/
│ ├── planner.py # Agent plans tasks
│ ├── executor.py # Executes steps via tools
│ └── tools/
│ ├── flipkart.py
│ ├── amazon.py
│ └── utils.py
│
├── parser/
│ └── query_parser.py # Extracts category, budget, color, etc.
│
├── tests/
│ ├── test_parser.py
│ ├── test_flipkart.py
│ └── test_agent_flow.py
│
├── main.py # Run the agent here
└── requirements.txt

---

## 🧪 Unit Testing Guide

Run all tests:
```bash
pytest tests/

## Installation
git clone https://github.com/yourusername/agentshop-ai.git
cd agentshop-ai
pip install -r requirements.txt

# Run the project
python main.py





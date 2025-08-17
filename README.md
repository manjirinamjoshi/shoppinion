# Shoppinion 🕸️🛒

AI-powered product comparison tool that transforms customer reviews into actionable insights. Shoppinion uses advanced ML/LLM analysis to automatically extract and quantify product attributes from review text, then visualizes comparisons as interactive spider (radar) plots with "Best For" recommendations.

**Compare products across multiple categories:** soundbars, juicers, running shoes, and more!

## Features
- Load and analyze reviews from `soundbar_reviews.csv`
- Suggests key product attributes using OpenAI GPT-4.1
- Quantifies attribute scores for each product using LLM analysis
- Lets users select up to 5 products for comparison
- Displays review and pageview stats for each product
- Generates an interactive spider plot for selected products
- Uses ChromaDB for vector storage (optional, for advanced search)

## Setup
1. Place `soundbar_reviews.csv` in the project root or specify its path in the app config.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your OpenAI API key as an environment variable:
   ```bash
   export OPENAI_API_KEY=your-key-here
   ```
4. Run the app:
   ```bash
   streamlit run app.py
   ```

## Security & Best Practices
- Sensitive keys are loaded from environment variables.
- All user inputs are validated and sanitized.
- Code follows SRP, DRY, and is modular and well-documented.

## Folder Structure
- `app.py` — Main Streamlit app
- `data_processing.py` — Data loading and preprocessing
- `attribute_extraction.py` — LLM-based attribute suggestion and scoring
- `plotting.py` — Spider plot generation
- `requirements.txt` — Dependencies

## License
MIT 
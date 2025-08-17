import streamlit as st
from dotenv import load_dotenv
from data_processing import get_available_product_categories, load_reviews_by_category, get_top_products_by_review_count, get_product_stats, filter_reviews_by_products
from attribute_extraction import auto_suggest_attributes, score_attributes_for_product, generate_comparison_explanation
from plotting import create_spider_plot

load_dotenv()

st.set_page_config(page_title="Product Review Spider Plot Comparison", layout="wide")
st.title("Product Review Spider Plot Comparison")

# Product category selection
categories = get_available_product_categories()
if not categories:
    st.error("No product review files found in the product_reviews folder.")
    st.stop()

selected_category = st.sidebar.selectbox(
    "Select Product Category",
    options=categories,
    help="Choose the product category you want to compare"
)

# Number of products selection
num_products = st.sidebar.selectbox(
    "Number of Products to Compare",
    options=[3, 5, 7],
    index=1,  # Default to 5 products
    help="Select how many top products (by review count) to include in the comparison"
)

if not selected_category:
    st.warning("Please select a product category.")
    st.stop()

# Load reviews for selected category
try:
    df = load_reviews_by_category(selected_category)
except Exception as e:
    st.error(f"Failed to load reviews for {selected_category}: {e}")
    st.stop()

# Get top N products by review count (based on user selection)
top_products = get_top_products_by_review_count(df, top_n=num_products)
if not top_products:
    st.error(f"No products found for {selected_category}")
    st.stop()

st.sidebar.info(f"Analyzing top {num_products} {selected_category} products by review count")

# Add 'Run comparison' button
run_comparison = st.sidebar.button("Generate Spider Plot Comparison", type="primary")

# Main area: product stats and spider plot side by side
if run_comparison:
    stats = get_product_stats(df)
    filtered_df = filter_reviews_by_products(df, top_products)
    all_reviews = filtered_df['Review Text'].dropna().tolist()
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader(f"Top {num_products} {selected_category.title()} Products")
        for i, pid in enumerate(top_products, 1):
            url = f"https://www.walmart.com/ip/{pid}"
            review_count = stats[pid]['review_count']
            st.markdown(f"**{i}. Product [<span style='color:blue'>{pid}</span>]({url})**<br>Reviews: {review_count}", unsafe_allow_html=True)
    
    with col2:
        st.subheader("Spider Plot Comparison")
        with st.spinner("Analyzing reviews and generating comparison..."):
            # Auto-suggest 8 best attributes based on all reviews
            attributes = auto_suggest_attributes(all_reviews, selected_category)
            
            # Calculate scores for each product
            product_scores = {}
            progress_bar = st.progress(0)
            for i, pid in enumerate(top_products):
                prod_reviews = filtered_df[filtered_df['Item ID'].astype(str) == pid]['Review Text'].dropna().tolist()
                scores = score_attributes_for_product(prod_reviews, attributes, selected_category)
                product_scores[pid] = scores
                progress_bar.progress((i + 1) / len(top_products))
            
            progress_bar.empty()
            
            # Generate and display spider plot
            fig = create_spider_plot(product_scores, attributes)
            st.plotly_chart(fig, use_container_width=True)
            
            # Generate and display auto-generated explanation
            st.subheader("AI-Generated Comparison Summary")
            total_reviews = sum(stats[pid]['review_count'] for pid in top_products)
            with st.spinner("Generating comparison insights..."):
                explanation = generate_comparison_explanation(
                    product_scores, attributes, selected_category, total_reviews
                )
                st.markdown(f"<div style='background-color: #e6f3ff; padding: 15px; border-radius: 5px; border-left: 5px solid #0066cc;'>{explanation}</div>", unsafe_allow_html=True)
            
            # Display the attributes being compared
            st.subheader("Attributes Being Compared")
            st.write(", ".join(attributes))
else:
    st.info("Select a product category and click 'Generate Spider Plot Comparison' to analyze and compare products.")
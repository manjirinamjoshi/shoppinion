import os
import hashlib
import json
import re
from typing import List, Dict
from dotenv import load_dotenv
import openai

load_dotenv()

openai.api_key = os.getenv('OPENAI_API_KEY')

# Global cache for category attributes
_CATEGORY_ATTRIBUTES_CACHE = {}

def clear_attributes_cache():
    """Clear the attributes cache. Useful for testing or forced refresh."""
    global _CATEGORY_ATTRIBUTES_CACHE
    _CATEGORY_ATTRIBUTES_CACHE.clear()

def get_cached_categories():
    """Get list of cached category keys for debugging."""
    return list(_CATEGORY_ATTRIBUTES_CACHE.keys())


def generate_cache_key(reviews: List[str], product_category: str) -> str:
    """Generate a cache key based on product category and reviews content."""
    # Use category as primary key and a hash of reviews for uniqueness
    reviews_text = " ".join(reviews[:10])  # Use first 10 reviews for hash
    reviews_hash = hashlib.md5(reviews_text.encode()).hexdigest()[:8]
    return f"{product_category.lower().strip()}_{reviews_hash}"

def ensure_deterministic_order(attributes: List[str], category: str) -> List[str]:
    """Ensure attributes have a deterministic order for consistent spider plot positions."""
    # Category-specific attribute priorities for consistent ordering
    category_priorities = {
        'running shoes': ['comfort', 'durability', 'fit', 'cushioning', 'breathability', 'support', 'style', 'value'],
        'soundbar': ['sound_quality', 'bass', 'clarity', 'volume', 'connectivity', 'design', 'ease_of_use', 'value'],
        'juicer': ['juice_quality', 'quietness', 'ease_of_cleaning', 'build_quality', 'performance', 'durability', 'ease_of_use', 'value'],
        'default': ['quality', 'comfort', 'durability', 'design', 'value', 'performance', 'usability', 'satisfaction']
    }
    
    # Get priority list for this category (or default)
    priorities = category_priorities.get(category.lower().strip(), category_priorities['default'])
    
    # Sort attributes: prioritized ones first (in priority order), then alphabetical
    prioritized = []
    remaining = []
    
    for attr in attributes:
        attr_lower = attr.lower().replace(' ', '_')
        if attr_lower in priorities:
            prioritized.append((priorities.index(attr_lower), attr))
        else:
            remaining.append(attr)
    
    # Sort prioritized by priority order, remaining alphabetically
    prioritized.sort(key=lambda x: x[0])
    remaining.sort()
    
    # Combine: prioritized first, then remaining
    result = [attr for _, attr in prioritized] + remaining
    
    # Ensure we have exactly 8 attributes
    if len(result) < 8:
        # Add default attributes if needed
        defaults = ['Quality', 'Value', 'Performance', 'Design', 'Usability', 'Durability', 'Comfort', 'Satisfaction']
        for default in defaults:
            if default not in result and len(result) < 8:
                result.append(default)
    
    return result[:8]  # Return exactly 8 attributes

def auto_suggest_attributes(reviews: List[str], product_category: str, model: str = 'gpt-4-1106-preview') -> List[str]:
    """
    Automatically determine the 8 best attributes for product comparison with consistent ordering.
    Uses caching to ensure same attributes for same category and similar review sets.
    
    Args:
        reviews (List[str]): List of all review texts for the product category.
        product_category (str): The product category (e.g., 'soundbar', 'running shoes').
        model (str): OpenAI model name.
    Returns:
        List[str]: List of 8 attribute names in consistent order.
    """
    global _CATEGORY_ATTRIBUTES_CACHE
    
    # Generate cache key
    cache_key = generate_cache_key(reviews, product_category)
    
    # Check if we have cached attributes for this category
    if cache_key in _CATEGORY_ATTRIBUTES_CACHE:
        return _CATEGORY_ATTRIBUTES_CACHE[cache_key]
    
    # If no reviews provided, return category-specific defaults
    if not reviews:
        default_attributes = {
            'running shoes': ['Comfort', 'Durability', 'Fit', 'Cushioning', 'Breathability', 'Support', 'Style', 'Value'],
            'soundbar': ['Sound Quality', 'Bass', 'Clarity', 'Volume', 'Connectivity', 'Design', 'Ease of Use', 'Value'],
            'juicer': ['Juice Quality', 'Quietness', 'Cleaning Ease', 'Build Quality', 'Performance', 'Durability', 'Ease of Use', 'Value']
        }
        attributes = default_attributes.get(product_category.lower().strip(), 
                                          ['Quality', 'Value', 'Performance', 'Design', 'Usability', 'Durability', 'Comfort', 'Satisfaction'])
        _CATEGORY_ATTRIBUTES_CACHE[cache_key] = attributes
        return attributes
    
    # Sample a larger set of reviews to get better attribute suggestions
    sample_reviews = reviews[:50] if len(reviews) > 50 else reviews
    
    prompt = (
        f"Analyze the following customer reviews for {product_category} products. "
        f"Identify exactly 8 key attributes that are most frequently mentioned and important for comparing {product_category} products. "
        f"These should be objective, measurable qualities that customers care about most. "
        f"IMPORTANT: Only suggest POSITIVE attributes where higher scores indicate better performance. "
        f"Do NOT suggest negative attributes like 'noise level', 'loudness', 'vibration', 'heat generation', etc. where lower values would be better. "
        f"Instead, use positive alternatives like 'quietness' instead of 'noise level'. "
        f"Focus on qualities like 'juice quality', 'quietness', 'build quality', 'ease of use', 'performance', etc. where higher ratings mean better products. "
        f"Return ONLY a comma-separated list of exactly 8 positive attribute names, no explanations.\n\n"
        f"Reviews:\n{chr(10).join(sample_reviews)}"
    )
    
    try:
        # Use temperature=0 for more deterministic results
        response = openai.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0  # Reduced from 0.3 for more consistency
        )
        attributes = response.choices[0].message.content.strip()
        attribute_list = [attr.strip() for attr in attributes.split(',') if attr.strip()]
        
        # Ensure we have exactly 8 attributes
        if len(attribute_list) > 8:
            attribute_list = attribute_list[:8]
        elif len(attribute_list) < 8:
            # Add generic attributes if needed
            generic_attrs = ["Value for Money", "Build Quality", "Ease of Use", "Design", "Performance", "Durability", "Features", "Customer Support"]
            for attr in generic_attrs:
                if attr not in attribute_list and len(attribute_list) < 8:
                    attribute_list.append(attr)
        
        # Ensure deterministic ordering
        attribute_list = ensure_deterministic_order(attribute_list, product_category)
        
        # Cache the result
        _CATEGORY_ATTRIBUTES_CACHE[cache_key] = attribute_list
        
        return attribute_list[:8]
        
    except Exception as e:
        print(f"Error generating attributes: {e}")
        # Fallback to category-specific defaults
        default_attributes = {
            'running shoes': ['Comfort', 'Durability', 'Fit', 'Cushioning', 'Breathability', 'Support', 'Style', 'Value'],
            'soundbar': ['Sound Quality', 'Bass', 'Clarity', 'Volume', 'Connectivity', 'Design', 'Ease of Use', 'Value'],
            'juicer': ['Juice Quality', 'Quietness', 'Cleaning Ease', 'Build Quality', 'Performance', 'Durability', 'Ease of Use', 'Value']
        }
        attributes = default_attributes.get(product_category.lower().strip(), 
                                          ['Quality', 'Value', 'Performance', 'Design', 'Usability', 'Durability', 'Comfort', 'Satisfaction'])
        
        # Cache the fallback result
        _CATEGORY_ATTRIBUTES_CACHE[cache_key] = attributes
        return attributes


def suggest_attributes(reviews: List[str], model: str = 'gpt-4-1106-preview', max_attributes: int = 6) -> List[str]:
    """
    Use OpenAI GPT-4 to suggest the most relevant attributes for comparison based on review text.
    Args:
        reviews (List[str]): List of review texts.
        model (str): OpenAI model name.
        max_attributes (int): Max number of attributes to suggest.
    Returns:
        List[str]: List of attribute names.
    """
    prompt = (
        "Given the following product reviews, suggest up to {} key attributes that are most important for comparing soundbars. "
        "Return only a comma-separated list of attribute names.\n\nReviews:\n{}"
    ).format(max_attributes, '\n'.join(reviews[:20]))
    response = openai.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=128,
        temperature=0.3
    )
    attributes = response.choices[0].message.content.strip()
    return [attr.strip() for attr in attributes.split(',') if attr.strip()]


def score_attributes_for_product(reviews: List[str], attributes: List[str], product_category: str, model: str = 'gpt-4') -> Dict[str, float]:
    """
    Use OpenAI GPT-4 to score a product on each attribute based on its reviews.
    Args:
        reviews (List[str]): List of review texts for the product.
        attributes (List[str]): List of attribute names.
        product_category (str): The product category name.
        model (str): OpenAI model name.
    Returns:
        Dict[str, float]: Mapping from attribute to normalized score (0-1).
    """
    prompt = (
        f"Given the following reviews for a {product_category}, score each of these attributes on a scale from 0 (poor) to 1 (excellent). "
        f"Return ONLY a valid JSON object mapping attribute names to scores, with no extra text or explanation.\n\nAttributes: {', '.join(attributes)}\n\nReviews:\n{chr(10).join(reviews[:30])}"
    )
    response = openai.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=256,
        temperature=0.3
    )
    content = response.choices[0].message.content.strip()
    # Try to extract JSON object from response robustly
    try:
        # Find first JSON object in response
        match = re.search(r'\{.*\}', content, re.DOTALL)
        if match:
            scores = json.loads(match.group(0))
        else:
            scores = json.loads(content)
    except Exception:
        scores = {attr: 0.5 for attr in attributes}
    return scores

def generate_comparison_explanation(product_scores: Dict[str, Dict[str, float]], attributes: List[str], product_category: str, total_reviews: int, model: str = 'gpt-4') -> str:
    """
    Generate an auto-generated text explanation for spider plot comparison.
    
    Args:
        product_scores (Dict[str, Dict[str, float]]): Product scores for each attribute
        attributes (List[str]): List of attribute names
        product_category (str): The product category name
        total_reviews (int): Total number of reviews analyzed
        model (str): OpenAI model name
    
    Returns:
        str: Generated comparison explanation
    """
    # Create a summary of the data for the AI
    product_summaries = []
    for product_id, scores in product_scores.items():
        # Find top 2 strengths (highest scores)
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        strengths = [attr for attr, score in sorted_scores[:2]]
        
        # Find weakness (lowest score)
        weakness = sorted_scores[-1][0]
        weakness_score = sorted_scores[-1][1]
        
        product_summaries.append({
            'id': product_id,
            'strengths': strengths,
            'weakness': weakness,
            'weakness_score': weakness_score,
            'avg_score': sum(scores.values()) / len(scores)
        })
    
    # Sort products by average score
    product_summaries.sort(key=lambda x: x['avg_score'], reverse=True)
    
    # Create prompt for AI
    prompt = (
        f"Based on {total_reviews:,} reviews analyzing {len(product_scores)} {product_category} products "
        f"across {len(attributes)} attributes, create 'Best For' recommendations that map each product's "
        f"strengths to specific user needs and use cases.\n\n"
        f"Product Performance Summary:\n"
    )
    
    for i, summary in enumerate(product_summaries, 1):
        product_label = f"Product {chr(64 + i)}"  # A, B, C, etc.
        prompt += (
            f"{product_label} (ID: {summary['id']}): Top strengths in {', '.join(summary['strengths'])}, "
            f"overall score: {summary['avg_score']:.2f}\n"
        )
    
    prompt += (
        f"\nGenerate 'Best For' taglines in this exact format with HTML breaks for line separation:\n\n"
        f"• Best for [specific user need/preference] → Product [Letter]<br/>"
        f"• Best for [specific user need/preference] → Product [Letter]<br/>"
        f"• Best for [specific user need/preference] → Product [Letter]\n\n"
        f"Focus on practical use cases like 'design lovers', 'budget-conscious buyers', "
        f"'performance seekers', 'easy maintenance', 'small spaces', etc. "
        f"Match each product's top strengths to relevant user needs. "
        f"Generate 2-4 taglines total covering the most important differentiators. "
        f"Use <br/> tags after each bullet point for proper line formatting in web display."
    )
    
    try:
        response = openai.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.3
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error generating explanation: {e}")
        # Fallback explanation
        recommendations = []
        for i, summary in enumerate(product_summaries[:3]):  # Top 3 products
            product_label = f"Product {chr(64 + i + 1)}"
            if summary['strengths']:
                primary_strength = summary['strengths'][0].lower()
                if 'quality' in primary_strength or 'performance' in primary_strength:
                    recommendations.append(f"• Best for performance seekers → {product_label}")
                elif 'value' in primary_strength or 'price' in primary_strength:
                    recommendations.append(f"• Best for budget-conscious buyers → {product_label}")
                elif 'design' in primary_strength or 'style' in primary_strength:
                    recommendations.append(f"• Best for design lovers → {product_label}")
                else:
                    recommendations.append(f"• Best for {primary_strength} priority → {product_label}")
        
        if not recommendations:
            recommendations = [f"• Best overall choice → Product A"]
        
        return f"Based on {total_reviews:,} reviews:<br/><br/>" + "<br/>".join(recommendations[:3])

# Clear cache on module load to ensure fresh attributes
clear_attributes_cache()
import pandas as pd
import os
import glob
from typing import Tuple, List, Dict


def get_available_product_categories() -> List[str]:
    """
    Get available product categories by scanning the product_reviews folder.
    Returns:
        List[str]: List of product categories.
    """
    reviews_folder = "product_reviews"
    if not os.path.exists(reviews_folder):
        return []
    
    csv_files = glob.glob(os.path.join(reviews_folder, "*_reviews.csv"))
    categories = []
    for file in csv_files:
        filename = os.path.basename(file)
        category = filename.replace("_reviews.csv", "")
        categories.append(category)
    return categories


def load_reviews_by_category(category: str) -> pd.DataFrame:
    """
    Load reviews for a specific product category.
    Args:
        category (str): Product category name.
    Returns:
        pd.DataFrame: Loaded DataFrame.
    """
    csv_path = f"product_reviews/{category}_reviews.csv"
    return load_reviews(csv_path)


def get_top_products_by_review_count(df: pd.DataFrame, top_n: int = 10) -> List[str]:
    """
    Get top N products by review count.
    Args:
        df (pd.DataFrame): Reviews DataFrame.
        top_n (int): Number of top products to return.
    Returns:
        List[str]: List of top Item IDs as strings.
    """
    stats = get_product_stats(df)
    # Sort by review count in descending order
    sorted_products = sorted(stats.items(), key=lambda x: x[1]['review_count'], reverse=True)
    return [product_id for product_id, _ in sorted_products[:top_n]]


def load_reviews(csv_path: str) -> pd.DataFrame:
    """
    Load the reviews CSV into a pandas DataFrame.
    Args:
        csv_path (str): Path to the CSV file.
    Returns:
        pd.DataFrame: Loaded DataFrame.
    """
    df = pd.read_csv(csv_path)
    return df


def get_unique_products(df: pd.DataFrame) -> List[str]:
    """
    Get unique product Item IDs from the DataFrame.
    Args:
        df (pd.DataFrame): Reviews DataFrame.
    Returns:
        List[str]: List of unique Item IDs as strings.
    """
    return df['Item ID'].astype(str).unique().tolist()


def get_product_stats(df: pd.DataFrame) -> Dict[str, Dict[str, int]]:
    """
    Compute review and pageview stats for each product.
    Args:
        df (pd.DataFrame): Reviews DataFrame.
    Returns:
        Dict[str, Dict[str, int]]: Mapping from Item ID to stats.
    """
    stats = {}
    for item_id, group in df.groupby('Item ID'):
        stats[str(item_id)] = {
            'review_count': group['Review Text'].notna().sum(),
            'pageviews': group['Pageviews'].max() if 'Pageviews' in group else None
        }
    return stats


def filter_reviews_by_products(df: pd.DataFrame, item_ids: List[str]) -> pd.DataFrame:
    """
    Filter reviews for the selected product Item IDs.
    Args:
        df (pd.DataFrame): Reviews DataFrame.
        item_ids (List[str]): List of Item IDs to filter.
    Returns:
        pd.DataFrame: Filtered DataFrame.
    """
    return df[df['Item ID'].astype(str).isin(item_ids)].copy() 
import plotly.graph_objects as go
from typing import Dict, List

def create_spider_plot(product_scores: Dict[str, Dict[str, float]], attributes: List[str]) -> go.Figure:
    """
    Generate a radar (spider) plot comparing up to 5 products across the given attributes.
    Args:
        product_scores (Dict[str, Dict[str, float]]): Mapping from product ID to attribute scores.
        attributes (List[str]): List of attribute names (axes).
    Returns:
        go.Figure: Plotly radar chart figure.
    """
    fig = go.Figure()
    for product_id, scores in product_scores.items():
        values = [scores.get(attr, 0.5) for attr in attributes]
        # Close the loop for radar chart
        values += values[:1]
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=attributes + [attributes[0]],
            fill=None,
            name=str(product_id)
        ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1],
                tickvals=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
                ticktext=['Poor', 'Fair', 'Good', 'Very Good', 'Excellent', '']
            )
        ),
        showlegend=True,
        title="Product Attribute Comparison (Spider Plot)",
        width=900,
        height=675
    )
    return fig 
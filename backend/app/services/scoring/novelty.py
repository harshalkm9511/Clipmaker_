def score_novelty(text: str) -> float:
    """Mock novelty scoring. In the future, this will compare against global DB of topics."""
    # For now, deterministic fallback
    return 0.5

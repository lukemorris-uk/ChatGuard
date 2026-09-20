class Score:
    def __init__(self, top_score: float, top_category: str, flagged: bool, all_scores: dict[str, float]) -> None:
        self.top_score: float = top_score
        self.top_category: str = top_category
        self.flagged: bool = flagged
        self.all_scores: dict[str, float] = all_scores

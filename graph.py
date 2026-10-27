class Edge:
    def __init__(self, sender_id: str, receiver_id: str) -> None:
        self.sender_id = sender_id
        self.receiver_id = receiver_id

        self.message_count: int = 0
        self.flagged_message_count: int = 0

        self.total_toxicity: float = 0.0
        self.total_flagged_toxicity: float = 0.0

        self.message_ids: list[int] = []

    def __repr__(self) -> str:
        return f"{self.sender_id} -> {self.receiver_id} # flagged_message_count: {self.flagged_message_count}, total_flagged_toxicity: {self.total_flagged_toxicity}; message_count: {self.message_count}, total_toxicity: {self.total_toxicity} #"

    def add_message(self, toxicity: float, message_id: int, flagged: bool) -> None:
        if flagged:
            self.flagged_message_count += 1
            self.total_flagged_toxicity += toxicity
        self.total_toxicity += toxicity
        self.message_count += 1
        self.message_ids.append(message_id)

    def weight(self) -> float:
        return self.total_flagged_toxicity

class InteractionGraph:
    def __init__(self):
        self._adjacency_dict: dict[str, list[Edge]] = {}

    def add_interaction(self, sender_id: str, receiver_id: str, toxicity: float, message_id: int, flagged: bool) -> None:
        if sender_id == receiver_id: return
        if sender_id not in self._adjacency_dict:
            self._adjacency_dict[sender_id] = []
        if receiver_id not in self._adjacency_dict:
            self._adjacency_dict[receiver_id] = []

        edge = self.get_edge(sender_id, receiver_id)
        if edge is not None:
            edge.add_message(toxicity, message_id, flagged)
            return

        new_edge = Edge(sender_id, receiver_id)
        new_edge.add_message(toxicity, message_id, flagged)
        self._adjacency_dict[sender_id].append(new_edge)

    def get_edge(self, sender_id: str, receiver_id: str) -> Edge | None:
        if sender_id == receiver_id: return None
        if sender_id not in self._adjacency_dict: return None
        for edge in self._adjacency_dict[sender_id]:
            if edge.receiver_id == receiver_id:
                return edge

        return None

    def out_neighbours(self, user_id: str) -> list[str]:
        neighbours: list[str] = []
        if user_id not in self._adjacency_dict: return neighbours
        for edge in self._adjacency_dict[user_id]:
            neighbours.append(edge.receiver_id)

        return neighbours

    def all_edges(self) -> list[Edge]:
        edges: list[Edge] = []
        for receivers in self._adjacency_dict.values():
            for edge in receivers:
                edges.append(edge)

        return edges

    def all_nodes(self) -> list[str]:
        nodes: list[str] = []
        for sender in self._adjacency_dict:
            nodes.append(sender)

        return nodes

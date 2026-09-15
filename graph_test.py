from graph import InteractionGraph

graph = InteractionGraph()

graph.add_interaction("userA", "userB", 0.5, 0)
graph.add_interaction("userA", "userB", 0.9, 1)
graph.add_interaction("userB", "userA", 0.9, 1)
graph.add_interaction("userA", "userC", 0.2, 2)
graph.add_interaction("userA", "userA", 0.2, 3)

print(graph.all_edges())

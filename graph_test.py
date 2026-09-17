from graph import InteractionGraph

graph = InteractionGraph()

graph.add_interaction("userA", "userB", 0.3, 0, False)
graph.add_interaction("userA", "userB", 0.9, 1, True)
graph.add_interaction("userB", "userA", 0.9, 2, True)
graph.add_interaction("userA", "userC", 0.2, 3, False)
graph.add_interaction("userA", "userA", 0.2, 4, False)

for edge in graph.all_edges():
    print(edge)

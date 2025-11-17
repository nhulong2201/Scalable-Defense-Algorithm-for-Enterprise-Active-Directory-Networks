import networkx as nx
from general import assign_weights, count_unexplored
from LP_cut import get_cut
import heapdict
import random
import multiprocessing
import numpy as np

# Shared dict Spiral Anytime
def spiral_anytime(filename, graph_name, G, S, t, budget, shared_dict, chokepoint_dict, result_value, lock, event):
    total_edges = count_unexplored(G)
    edge_candidates = set()

    while True:
        if len(edge_candidates) == total_edges:
            event.set()
            return
                    
        with lock:
            k = len(S) - result_value.value - 1
            
        edges = edge_sampling(G, S, t, k)

        with lock:
            if k not in shared_dict:
                shared_dict[k] = 0
            shared_dict[k] += 1

        for u, v in edges:
            edge_candidates.add((u, v))

            G[u][v]['weight'] += 1
                
        res, chokepoints = get_cut(G, S, t, budget, edge_candidates)
        l_edges = [G[u][v]["access_types"] for u, v in chokepoints]
        l = [[G[u][v]["access_types"], G[u][v]["connects"]] for u, v in chokepoints]
        
        with lock:
            if res > result_value.value:
                print(f'Disconnected source nodes: {res}')
                result_value.value = res
                edge_candidates.clear()
                assign_weights(graph_name, G, S, t)
                chokepoint_dict[res] = f"res = {res}, l_edges = {l_edges}\n{l}\n==============="


# Alpha
def edge_sampling(G, S, t, k):
    G_r = G.reverse()
    paths = nx.shortest_path(G_r, t, weight='weight')
    s_edges = heapdict.heapdict()

    for s in S:
        if s in paths:
            path = paths[s]
            count = 0
            for u, v in zip(path, path[1:]):
                if G_r[u][v]['weight'] <= int(1e10):
                    count -= 1
            s_edges[s] = count
    
    included_S = set()
    edges = set()
    total_count = 0
    while len(included_S) < k:
        s, count = s_edges.popitem()
        total_count -= count
        path = paths[s]
        for u, v in zip(path, path[1:]):
            if G[v][u]['weight'] <= int(1e10):
                edges.add((v, u))
            if v in S:
                included_S.add(v)
            if u in S:
                included_S.add(u)
    if len(edges) == 0:
        print(f'random sampling starts')
        pool = []
        weights = []
        for u, v in G.edges():
            if G[u][v]['weight'] <= int(1e10):
                weight = 1
                if G[u][v]['weight'] < int(1e10):
                    weight = 2
                pool.append((u, v))
                weights.append(weight)
        if len(pool) > 50:
            # Normalize the weights
            normalized_weights = np.array(weights) / sum(weights)

            # Sample indices based on the weights
            sampled_indices = np.random.choice(len(pool), size=50, replace=False, p=normalized_weights)
            
            # Get the sampled edges using the indices
            edges = [pool[i] for i in sampled_indices]
        else:
            edges = set(pool)
    return edges

import codecs
import networkx as nx
import json


def parse_adsim(file_path):
    file = open(file_path, "r", encoding="utf-8")
    text = codecs.decode(file.read().encode(), 'utf-8-sig')
    file.close()
    obj_strs = text.split('\n')

    node_type = {}
    edge_types = {}
    id_objectid = {}
    compromised_nodes = set()
    nodes_objectid_name = dict()
    edges = set()
    low_priv = {} # objectid -> node type
    objectid_name = {}
    name_objectid = {}
    objectid_types = {}
    for obj_str in obj_strs:
        # print(f"obj_str: {obj_str}")
        try:
            obj = json.loads(obj_str)
        except:
            continue
        if obj['type'] == 'node':
            # if len(obj['labels']) == 1:
            #     assert obj['labels'][0] == 'Domain'
            # Alpha
            objectid_types[obj["properties"]["objectid"]] = obj['labels']

            id_objectid[obj['id']] = obj["properties"]["objectid"]
            node_type[obj["properties"]["objectid"]] = obj['labels'][-1]
            if len(obj['labels']) > 1 and obj['labels'][-2] == 'Compromised':
                compromised_nodes.add(obj["properties"]["objectid"])
            if obj['properties']['objectid'].endswith("-512"):
                DA = obj["properties"]["objectid"]
                print(DA)

            try:
                name = obj["properties"]["name"]
                nodes_objectid_name[obj["properties"]["objectid"]] = name
            except:
                nodes_objectid_name[obj["properties"]["objectid"]] = obj["properties"]["objectid"]

            if 'highvalue' in obj["properties"]:
                if not obj["properties"]["highvalue"]:
                    assert obj["properties"]["objectid"] not in low_priv
                    low_priv[obj["properties"]["objectid"]] = obj['labels'][-1]
                    objectid_name[obj["properties"]["objectid"]] = obj["properties"]["name"]
                    # assert obj["properties"]["name"] not in name_objectid
                    # name_objectid[obj["properties"]["name"]] = obj["properties"]["objectid"]
        else:
            assert obj['type'] == 'relationship'
            if obj['start']['id'] in id_objectid and obj['end']['id'] in id_objectid:
                edge = (id_objectid[obj['start']['id']], id_objectid[obj['end']['id']])
                edges.add(obj['label'])
                if edge not in edge_types:
                    edge_types[edge] = []
                edge_types[edge].append(obj['label'])

    G = nx.DiGraph()
    for u, v in edge_types.keys():
        is_alpha_edge = False
        if "Group" in objectid_types[u] and "OU" in objectid_types[v]:
            is_alpha_edge = True
        G.add_edge(u, v, access_types=edge_types[(u, v)], connects = [nodes_objectid_name[u], nodes_objectid_name[v]], is_alpha=is_alpha_edge)
    print(DA)
    G.graph["DA"] = DA
    G.graph['node_type'] = node_type
    assert G.has_node(G.graph["DA"])
    print(f'Nodes: {G.number_of_nodes()}')
    print(f'Edges: {G.number_of_edges()}')

    return G, low_priv, objectid_name


def get_graph(graph_file):
    G, S_types, objectid_name = parse_adsim(f'{graph_file}')
    S = []
    S_names = []
    t = G.graph['DA']
    source_users = 0
    source_comps = 0
    for node in S_types.keys():
        if S_types[node] in ['User', 'Computer'] and nx.has_path(G, node, t):
            S.append(node)
            S_names.append(objectid_name[node])
            if S_types[node] == 'User':
                source_users += 1
            else:
                source_comps += 1
    print(f'Number of entry nodes: {len(S)}')
    print(f'Users = {source_users}, Comps = {source_comps}')
    
    return G, S, t

def remove_edge(G, targeted_edges):
    G.remove_edges_from(targeted_edges)

def count_removed_nodes(G, S, t):
    removal = 0
    for node in S:
        if not nx.has_path(G, node, t):
            removal += 1
    
    return removal
    

# Alpha
def assign_weights(graph_name, G, S, t):
    for u, v, data in G.edges(data=True):
        # G[u][v]['weight'] = 0
        G[u][v]['weight'] = int(1e10)
        if u == t or "Contains" in G[u][v]['access_types']:
            G[u][v]['weight'] = int(1e20)
        else:
            if G[u][v]['is_alpha']:
                G[u][v]['weight'] = 0

    for s in S:
        G.add_edge('ssrc', s)
    paths_from_s = nx.shortest_path(G, 'ssrc')
    paths_to_t = nx.shortest_path(G.reverse(), t)
    for u, v in G.edges():
        if u not in paths_from_s or v not in paths_to_t:
            G[u][v]['weight'] = int(1e20)
    G.remove_node('ssrc')

def count_unexplored(G):
    res = 0
    for u, v in G.edges():
        if G[u][v]['weight'] <= int(1e10):
            res += 1
    return res
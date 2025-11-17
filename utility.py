import json
import networkx as nx
def parse_neo4j(input_path):  
    nodes_objectid_name = dict()
    id_objectid = dict()
    edge_types = dict()
    for line in open(input_path, 'r'):
        json_line = json.loads(line)

        if json_line["type"] == "node":
            objectid = json_line["properties"]["objectid"]
            name = json_line["properties"]["name"]
            nodes_objectid_name[objectid] = name
            id_objectid[json_line["id"]] = objectid

        elif json_line["type"] == "relationship":
            if json_line['start']['id'] in id_objectid and json_line['end']['id'] in id_objectid:
                edge = (id_objectid[json_line['start']['id']], id_objectid[json_line['end']['id']])
                if edge not in edge_types:
                    edge_types[edge] = []
                edge_types[edge].append(json_line['label'])


    G = nx.DiGraph()
    for u, v in edge_types.keys():
        G.add_edge(u, v, access_types=edge_types[(u, v)])
    print(f'Nodes: {G.number_of_nodes()}')
    print(f'Edges: {G.number_of_edges()}')    

    return G, nodes_objectid_name

def extract_cuts(G, nodes_objectid_name, cuts):
    i = 1
    for cut in cuts:
        u = cut[0]
        v = cut[1]
        if G.has_edge(u, v):
            print(f"{i}. {nodes_objectid_name[u]} --- {nodes_objectid_name[v]}   {G[u][v]['access_types']}")
            i += 1

def extract_cutsets(comparator, file_name):
    # Initialize an empty list to store the sets
    sets_list = []

    # Open the file in read mode
    with open(f'{file_name}.txt', 'r') as file:
        # Read the file line by line
        for line in file:
            # Convert the line (which is a string) to a list of tuples using eval
            tuple_list = eval(line.strip())
            # Convert the list of tuples to a set
            tuple_set = set(tuple_list)
            # Append the set to the list
            sets_list.append(tuple_set)

    for set_ in sets_list:
        intersection = set_.intersection(comparator)
        # Check if the intersection is non-empty
        has_intersection = bool(intersection)

        if has_intersection:
            print("Found it")

        # if comparator.issubset(set_):
        #     print("Found it")


comparator = set([
    ("S-1-5-21-883232822-274137685-4173207997-3619", "S-1-5-21-883232822-274137685-4173207997-1150"),
    ("S-1-5-21-883232822-274137685-4173207997-3367", "S-1-5-21-883232822-274137685-4173207997-1147"),
    ("S-1-5-21-883232822-274137685-4173207997-4537", "S-1-5-21-883232822-274137685-4173207997-1151"),
    ("S-1-5-21-883232822-274137685-4173207997-3950", "S-1-5-21-883232822-274137685-4173207997-1183"),
    ("S-1-5-21-883232822-274137685-4173207997-3778", "S-1-5-21-883232822-274137685-4173207997-1071")
])

# graph_name = "secure_metagraph_secure_5k_12024-08-27_10-55-49-361"
# cuts = [('S-1-5-21-883232822-274137685-4173207997-1571', 'S-1-5-21-883232822-274137685-4173207997-5856'), ('S-1-5-21-883232822-274137685-4173207997-1057', 'S-1-5-21-883232822-274137685-4173207997-512'), ('S-1-5-21-883232822-274137685-4173207997-1072', 'S-1-5-21-883232822-274137685-4173207997-512'), ('S-1-5-21-883232822-274137685-4173207997', 'S-1-5-21-883232822-274137685-4173207997-500'), ('S-1-5-21-883232822-274137685-4173207997-3da50808-6597-420f-b6f8-23b452773178', 'S-1-5-21-883232822-274137685-4173207997-e540a822-619b-40c6-af96-4c55e3934d16')]
# G, nodes_objectid_name = parse_neo4j(f"graph_json/{graph_name}.json")
# print(graph_name)
# extract_cuts(G, nodes_objectid_name, cuts)
file_name = "secure_res_2024-09-02 15:21:17"
extract_cutsets(comparator, file_name)






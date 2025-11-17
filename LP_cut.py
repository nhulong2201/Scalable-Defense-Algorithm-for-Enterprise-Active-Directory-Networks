from pulp import LpVariable, LpProblem, LpStatus, value, lpSum, GUROBI_CMD, LpMinimize
from datetime import datetime


# def get_cut(G, S, t, budget, edge_candidates):
#     prob = LpProblem("IP", LpMinimize)
#     node_vars = {}
#     cut_vars = {}
#     for u, v in edge_candidates:
#         cut_vars[(u, v)] = LpVariable(f'c_{len(cut_vars)+1}', cat='Binary')
#     for u, v in G.edges():
#         if (u, v) not in cut_vars:
#             cut_vars[(u, v)] = 0
#     for n in G.nodes():
#         if n == t:
#             node_vars[n] = 1
#         else:
#             node_vars[n] = LpVariable(f'{n}', cat="Binary")

#     prob += lpSum([node_vars[s] for s in S]), "Minimise S"

#     # constraints
#     for u, v in G.edges():
#         prob += node_vars[u] >= node_vars[v] - cut_vars[(u, v)]
#     # budget
#     prob += lpSum(list(cut_vars.values())) <= budget
#     prob.solve(GUROBI_CMD(msg=False))
#     assert LpStatus[prob.status] == "Optimal"

#     res = len(S) - int(value(prob.objective))
#     chokepoints = []
#     for u, v in cut_vars:
#         try:
#             if cut_vars[(u, v)].varValue > 0:
#                 chokepoints.append((u, v))
#         except:
#             continue
#     return res, chokepoints

import gurobipy as gp
from gurobipy import GRB
from datetime import datetime

def get_cut(G, S, t, budget, edge_candidates):
    num_solutions=50000
    try:
        # Create a new Gurobi model
        model = gp.Model("IP")
        
        # Create variables
        cut_vars = model.addVars(edge_candidates, vtype=GRB.BINARY, name="cut")
        node_vars = model.addVars(G.nodes(), vtype=GRB.BINARY, name="node")
        
        # Set the objective: minimize the number of sources that can reach t
        model.setObjective(gp.quicksum(node_vars[s] for s in S), GRB.MINIMIZE)
        
        # Add constraints for edges
        for u, v in G.edges():
            if (u, v) in cut_vars:
                model.addConstr(node_vars[u] >= node_vars[v] - cut_vars[(u, v)], name=f"flow_{u}_{v}")
            else:
                model.addConstr(node_vars[u] >= node_vars[v], name=f"flow_{u}_{v}")
        
        # Add budget constraint
        model.addConstr(cut_vars.sum() <= budget, "budget")
        
        # Fix the target node to 1
        model.addConstr(node_vars[t] == 1, "target_node")
        
        # Set Gurobi parameters to retrieve multiple solutions
        model.setParam(GRB.Param.PoolSearchMode, 2)
        model.setParam(GRB.Param.PoolSolutions, num_solutions)
        
        # Optimize the model
        model.optimize()
        
        # Get the current date and time
        now = datetime.now()
        date_time_str = now.strftime("%Y-%m-%d %H:%M:%S")
        print(model.SolCount)
        # Write solutions to a file
        with open(f"secure_res_{date_time_str}.txt", "w") as f:            
            for i in range(model.SolCount):
                model.setParam(GRB.Param.SolutionNumber, i)
                
                # Get the number of sources that can no longer reach t
                res = len(S) - sum(node_vars[s].Xn for s in S)
                
                # Get the edges that are cut (chokepoints)
                chokepoints = [(u, v) for u, v in cut_vars.keys() if cut_vars[(u, v)].Xn > 0.5]
                
                f.write(f"{chokepoints}\n")
        
        # print(f"Solutions written to {filename}")

    except gp.GurobiError as e:
        print(f"Gurobi Error: {e}")
    except AttributeError as e:
        print(f"Attribute Error: {e}")


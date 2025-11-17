import argparse
from hpc_spiral import spiral_anytime
from general import get_graph, assign_weights
from time import time
import multiprocessing
import time
from datetime import datetime
import random

def timer_alg_pro_lock_dict(G, S, t, b, algorithm, time_limits, filename, graph):
    # Update time limits
    time_scheduling = []
    time_scheduling.append(time_limits[0])
    for i in range(1, len(time_limits)):
        time_scheduling.append(time_limits[i] - time_limits[i - 1])

    event = multiprocessing.Event()
    result_value = multiprocessing.Value('i', 0)
    manager = multiprocessing.Manager()
    shared_dict = manager.dict()
    chokepoint_dict = manager.dict()
    lock = multiprocessing.Lock()
    res_dict = dict()
    chokepoints = dict()
    k_intervals = list()
    res_intervals = []
    start_time = 0

    process = multiprocessing.Process(target=algorithm, args=(filename, graph, G, S, t, b, shared_dict, chokepoint_dict, result_value, lock, event))
    start_time_clock = time.time()
    process.start()

    for time_limit in time_scheduling:
        event_triggered = event.wait(timeout=time_limit)
        elapsed_time = int(time.time() - start_time_clock)
        with lock:
            time_from_beginning = int(time.time() - start_time_clock)
            res_intervals.append((time_from_beginning, result_value.value))
            
            res_dict = dict(shared_dict)
            chokepoints = dict(chokepoint_dict)
            last_key = next(reversed(res_dict))
            k_intervals.append((time_from_beginning, last_key))

            if event_triggered:
                break
          
    if process.is_alive():
        process.terminate()  # Terminate the process abruptly
        process.join()  # Clean up the process

    return res_intervals, res_dict, k_intervals, chokepoints

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument('b', type=int)
    parser.add_argument('g', type=str)

    args = parser.parse_args()
    graph_name = args.g
    budget = args.b
    
    random.seed(22)

    current_datetime = datetime.now()
    # Format the date and time to include seconds
    filename = current_datetime.strftime("%Y-%m-%d_%H-%M-%S-%f")[:-3]
    graphs = [
        graph_name
    ]
    
    res = 0
    count = 0
    
    # Spiral
    print(f'Running Spiral')
    results = {}
    times = range(60, 129601, 60)
    print(graph_name)
    print(f"budget = {budget}")
    for graph in graphs:
        count += 1
        print(f"Batch: {graph}")
        G, S, t = get_graph(f"graph_json/{graph}.json")
        # continue
        assign_weights(graph, G, S, t)
        res_intervals, res, k_ranges, chokepoint_dict = timer_alg_pro_lock_dict(G, S, t, budget, spiral_anytime, times, filename, graph)
        results[graph] = [(G.number_of_nodes(), G.number_of_edges()), (len(S), res_intervals)]
    
        with open(f'output_2/hpc_output_{budget}_{graph_name}_{filename}.txt', 'a') as file:
            file.write(f"Budget = {budget}\n {graph}: {results[graph]}\nk_tree = {res}\nk_trees over times = {k_ranges}\nChokepoint = {chokepoint_dict}\n")
            
    print(chokepoint_dict)
    print(f'output_2/hpc_output_{budget}_{graph_name}_{filename}.txt')
    for key, val in results.items():
        print(f"{key}: {val}")

if __name__ == '__main__':
    main()

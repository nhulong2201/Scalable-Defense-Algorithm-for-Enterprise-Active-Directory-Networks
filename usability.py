def maxProduct(root):
    def get_sum(root):
        if root is None:
            return 0
        return get_sum(root.left) + get_sum(root.right) + root.val
    
    whole_sum = get_sum(root)

    def post_order(root, res):
        if root is None:
            return 0
        
        left_sum = post_order(root, res)
        res[0] = max(res[0], left_sum * (whole_sum - left_sum))
        right_sum = post_order(root, res)
        res[0] = max(res[0], right_sum * (whole_sum - right_sum))

        return left_sum + right_sum + root.val
    
    res = [0]
    post_order(root, res)
    return res[0]

from collections import defaultdict
from collections import deque

def verticalTraversal(root):
    bfs = deque()
    map = defaultdict(list)

    bfs.append([root, 0, 0])

    while len(bfs):
        local_map = defaultdict(list)
        n = len(bfs)
        for i in range(n):
            node, r, c = bfs.popleft()
            if node.left:
                local_map[c - 1].append(node.val)
                bfs.append([node.left, r + 1, c - 1])
            if node.right:
                local_map[c + 1].append(node.val)
                bfs.append([node.right, r + 1, c + 1])
        
        for c in local_map:
            map[c].extend(local_map[c].sort())
    
    return list(map.values)

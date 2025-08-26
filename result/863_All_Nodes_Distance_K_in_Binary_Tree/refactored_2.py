from collections import defaultdict
from collections import deque

class Solution:
    def distanceK(self, root, target, K):
        """
        :type root: TreeNode
        :type target: TreeNode
        :type K: int
        :rtype: List[int]
        """
        node_to_parent = {}
        self.populate_node_to_parent_map(root, None, node_to_parent)

        queue = deque([target])
        visited = {target}
        current_distance = 0

        while queue:
            if current_distance == K:
                return [node.val for node in queue]

            for _ in range(len(queue)):
                current_node = queue.popleft()

                for neighbor in (current_node.left, current_node.right, node_to_parent.get(current_node)):
                    if neighbor and neighbor not in visited:
                        visited.add(neighbor)
                        queue.append(neighbor)

            current_distance += 1

        return []

    def populate_node_to_parent_map(self, node, parent, node_to_parent):
        if node:
            node_to_parent[node] = parent
            self.populate_node_to_parent_map(node.left, node, node_to_parent)
            self.populate_node_to_parent_map(node.right, node, node_to_parent)

from lessons import add

add(104,"Find the maximum number of nodes from a binary tree root to any leaf.",{"root":[3,9,20,None,None,15,7]},3,
["Empty tree has depth zero.","A single node has depth one."],
"Enumerate root-to-leaf paths with a stack, tracking each path depth and maximum depth.",
"Ask each child for its depth first. The depth of a node is the larger child depth plus one for the node itself.",
"O(n) time, O(h) DFS stack; n nodes, h height.","O(n) time, O(h) recursion stack; the structural recurrence provides a simpler solution rather than an asymptotic speedup.",
'''
def maxDepth(root):
    if not root:
        return 0
    stack=[(root,1)]
    best=0
    while stack:
        node,depth=stack.pop()
        best=max(best,depth)
        if node.left:
            stack.append((node.left,depth+1))
        if node.right:
            stack.append((node.right,depth+1))
    return best
''','''
def maxDepth(root):
    if not root:
        return 0
    left_depth=maxDepth(root.left)
    right_depth=maxDepth(root.right)
    return 1+max(left_depth,right_depth)
''',[({"root":[]},0),({"root":[1,None,2]},2)],["Why do we add one?","Both child depths exclude the current node, so include it after selecting the longer branch."])

add(543,"Find the length in edges of the longest path between any two binary tree nodes.",{"root":[1,2,3,4,5]},3,
["The longest path need not pass through the root.","One node has diameter zero."],
"For every node, calculate heights of its left and right subtrees separately and compare their sum.",
"Find each node’s height once, children first. At each node, left height plus right height is the longest path that bends there, so compare it with the best. Return only the larger height plus one.",
"O(nh) time (O(n²) for skewed tree), O(h) stack.","O(n) time, O(h) recursion stack.",
'''
def diameterOfBinaryTree(root):
    def height(node):
        if not node:
            return 0
        return 1+max(height(node.left),height(node.right))
    def diameter(node):
        if not node:
            return 0
        through=height(node.left)+height(node.right)
        return max(through,diameter(node.left),diameter(node.right))
    return diameter(root)
''','''
def diameterOfBinaryTree(root):
    best=0
    def height(node):
        nonlocal best
        if not node:
            return 0
        left=height(node.left)
        right=height(node.right)
        best=max(best,left+right)
        return 1+max(left,right)
    height(root)
    return best
''',[({"root":[1]},0),({"root":[1,2]},1)],["Why return only one branch height instead of left+right?","A parent can extend a path through this node along only one child; a two-branch path is already completed here."])

add(103,"Traverse binary tree levels, alternating left-to-right and right-to-left.",{"root":[3,9,20,None,None,15,7]},[[3],[20,9],[15,7]],
["Empty tree returns no levels.","Direction alternates each level, not each node."],
"Collect nodes by depth with DFS, then reverse each odd-indexed level.",
"Visit the tree level by level, always left to right. On every second level, add each value to the front of the row instead of the back, which reverses that row.",
"O(n) time and O(h) auxiliary space for recursion, where n is the number of nodes and h is the height.","O(n) time and O(w) auxiliary space for the queue and level deque, excluding output. n is the number of nodes and w is the maximum level width.",
'''
def zigzagLevelOrder(root):
    levels=[]
    def visit(node,depth):
        if not node:
            return
        if depth==len(levels):
            levels.append([])
        levels[depth].append(node.val)
        visit(node.left,depth+1)
        visit(node.right,depth+1)
    visit(root,0)
    for depth in range(1,len(levels),2):
        levels[depth].reverse()
    return levels
''','''
def zigzagLevelOrder(root):
    from collections import deque
    if not root:
        return []
    queue=deque([root])
    answer=[]
    forward=True
    while queue:
        level=deque()
        for _ in range(len(queue)):
            node=queue.popleft()
            if forward:
                level.append(node.val)
            else:
                level.appendleft(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        answer.append(list(level))
        forward=not forward
    return answer
''',[({"root":[]},[]),({"root":[1,2,3]},[[1],[3,2]])],["Why enqueue children in natural order even on reversed levels?","Only the written order of a row changes. The next level must still be collected from left to right."])

add(105,"Reconstruct a binary tree from its preorder and inorder traversal of unique values.",{"preorder":[3,9,20,15,7],"inorder":[9,3,15,20,7]},[3,9,20,None,None,15,7],
["Preorder starts with root; inorder splits left and right.","Values are distinct."],
"Take first preorder value, find it by linear search in inorder, and slice traversal arrays to recursively construct the two subtrees.",
"The next preorder value is always the root of the current part. Its position in inorder splits that part into left and right. A map gives the position directly, so nothing is searched or copied.",
"O(n²) worst-case time and slicing space; n nodes.","O(n) time, O(n) map plus O(h) recursion stack.",
'''
def buildTree(preorder,inorder):
    if not preorder:
        return None
    value=preorder[0]
    split=inorder.index(value)
    root=TreeNode(value)
    root.left=buildTree(preorder[1:split+1],inorder[:split])
    root.right=buildTree(preorder[split+1:],inorder[split+1:])
    return root
''','''
def buildTree(preorder,inorder):
    positions={value:index for index,value in enumerate(inorder)}
    cursor=0
    def build(left,right):
        nonlocal cursor
        if left>right:
            return None
        value=preorder[cursor]
        cursor+=1
        split=positions[value]
        root=TreeNode(value)
        root.left=build(left,split-1)
        root.right=build(split+1,right)
        return root
    return build(0,len(inorder)-1)
''',[({"preorder":[-1],"inorder":[-1]},[-1]),({"preorder":[1,2],"inorder":[2,1]},[1,2])],["Why build the left subtree before right?","Preorder visits root, then all left-subtree nodes, then all right-subtree nodes."])

add(199,"Return the visible node value at each depth when looking at a binary tree from the right.",{"root":[1,2,3,None,5,None,4]},[1,3,4],
["A left child can be visible if no right-side node exists at its depth.","Empty tree returns an empty list."],
"BFS each level left to right and record its last node.",
"Visit the right child before the left. The first node reached at a new depth is the one seen from the right, so save it.",
"O(n) time and O(w) auxiliary space for the queue and current level, where n is the number of nodes and w is the maximum level width.","O(n) time and O(h) auxiliary space for the DFS stack, where n is the number of nodes and h is the height.",
'''
def rightSideView(root):
    from collections import deque
    if not root:
        return []
    queue=deque([root])
    answer=[]
    while queue:
        level=[]
        for _ in range(len(queue)):
            node=queue.popleft()
            level.append(node.val)
            if node.left: queue.append(node.left)
            if node.right: queue.append(node.right)
        answer.append(level[-1])
    return answer
''','''
def rightSideView(root):
    answer=[]
    def visit(node,depth):
        if not node:
            return
        if depth==len(answer):
            answer.append(node.val)
        visit(node.right,depth+1)
        visit(node.left,depth+1)
    visit(root,0)
    return answer
''',[({"root":[]},[]),({"root":[1,2]},[1,2])],["Why can we ignore later nodes at a depth?","Right-first traversal reaches the rightmost available node at that depth before any node to its left."])

add(230,"Find the kth smallest value in a binary search tree.",{"root":[3,1,4,None,2],"k":1},1,
["k is one-based.","BST inorder traversal is sorted."],
"Collect all node values in any order, sort, and choose rank k.",
"Traverse inorder iteratively using a stack; stop as soon as the kth node is visited.",
"O(n log n) time, O(n) storage.","O(h+k) time, O(h) stack; h tree height.",
'''
def kthSmallest(root,k):
    values=[]
    stack=[root]
    while stack:
        node=stack.pop()
        if node:
            values.append(node.val)
            stack.extend([node.left,node.right])
    values.sort()
    return values[k-1]
''','''
def kthSmallest(root,k):
    stack=[]
    node=root
    remaining=k
    while stack or node:
        while node:
            stack.append(node)
            node=node.left
        node=stack.pop()
        remaining-=1
        if remaining==0:
            return node.val
        node=node.right
''',[({"root":[5,3,6,2,4,None,None,1],"k":3},3)],["Why can we stop early?","The inorder visitation order is ascending, so the kth visited node is exactly the kth smallest."])

add(236,"Find the lowest common ancestor of two existing node references in a binary tree.",{"root":[3,5,1,6,2,0,8,None,None,7,4],"p":5,"q":1},3,
["A node can be its own ancestor.","This is a general binary tree, not necessarily a BST."],
"Find root-to-p and root-to-q paths, then compare references until they diverge.",
"Each node asks both children whether they found a target. If both say yes, this node is the lowest common ancestor. If only one does, pass its answer up.",
"O(n) time, O(h) stack and paths.","O(n) time, O(h) recursion stack, with no separate paths.",
'''
def lowestCommonAncestor(root,p,q):
    def find(node,target,path):
        if not node:
            return False
        path.append(node)
        if node is target or find(node.left,target,path) or find(node.right,target,path):
            return True
        path.pop()
        return False
    first=[]
    second=[]
    find(root,p,first)
    find(root,q,second)
    answer=root
    for a,b in zip(first,second):
        if a is not b:
            break
        answer=a
    return answer
''','''
def lowestCommonAncestor(root,p,q):
    if not root or root is p or root is q:
        return root
    left=lowestCommonAncestor(root.left,p,q)
    right=lowestCommonAncestor(root.right,p,q)
    if left and right:
        return root
    return left or right
''',[({"root":[3,5,1,6,2,0,8,None,None,7,4],"p":5,"q":4},5)],["Why return a target node immediately?","If the other target lies below it, the target itself is the LCA; otherwise the other branch reports it separately."])

add(133,"Deep-copy a connected undirected graph, preserving all neighbor relationships.",{"adjList":[[2,4],[1,3],[2,4],[1,3]]},[[2,4],[1,3],[2,4],[1,3]],
["A cycle must not cause infinite traversal.","Cloned nodes must be distinct objects.","Empty graph returns null."],
"Traverse reachable originals, allocate all copies, then link edges by locating original neighbor references in the collected list.",
"Keep a map from each original node to its copy. Create the copy and save it before visiting the neighbors, so a cycle finds the saved copy instead of copying again.",
"O(V²+VE) time with list membership/index lookup, O(V) extra references apart from output.","O(V+E) expected time, O(V) identity map and recursion stack; V vertices, E edges.",
'''
def cloneGraph(node):
    if not node:
        return None
    originals=[]
    todo=[node]
    while todo:
        current=todo.pop()
        if current in originals:
            continue
        originals.append(current)
        todo.extend(current.neighbors)
    copies=[Node(original.val) for original in originals]
    for index,original in enumerate(originals):
        for neighbor in original.neighbors:
            copies[index].neighbors.append(copies[originals.index(neighbor)])
    return copies[0]
''','''
def cloneGraph(node):
    clones={}
    def clone(current):
        if not current:
            return None
        if current in clones:
            return clones[current]
        copy=Node(current.val)
        clones[current]=copy
        for neighbor in current.neighbors:
            copy.neighbors.append(clone(neighbor))
        return copy
    return clone(node)
''',[({"adjList":[[]]},[[]]),({"adjList":[]},[])],["Why save the copy before visiting the neighbors?","A neighbor may lead back to this node. The saved copy is then reused, so the walk does not go round forever."])

add(200,"Count connected islands of 1s in a grid using four-directional adjacency.",{"grid":[["1","1","0","0"],["1","0","0","1"],["0","0","1","1"]]},2,
["Diagonal land does not connect.","All-water grid has zero islands."],
"Collect land coordinates and repeatedly expand a component by scanning the remaining land for adjacent cells until no new land joins.",
"Check the cells one by one. On finding land that has not been visited, count one island and mark every land cell connected to it, so it is never counted again.",
"O(R·C + L³) worst-case time and O(L) auxiliary space, where R and C are grid dimensions and L is the number of land cells. The L³ term is a loose bound for repeated scans of the remaining land against the component.","O(R·C) expected time with constant-time visited-set operations and O(R·C) auxiliary space for the stack and visited cells. R and C are the grid dimensions.",
'''
def numIslands(grid):
    land={(r,c) for r in range(len(grid)) for c in range(len(grid[0])) if grid[r][c]=="1"}
    islands=0
    while land:
        seed=min(land)
        land.remove(seed)
        component={seed}
        islands+=1
        changed=True
        while changed:
            changed=False
            for cell in sorted(land):
                if any(abs(cell[0]-r)+abs(cell[1]-c)==1 for r,c in component):
                    component.add(cell)
                    land.remove(cell)
                    changed=True
    return islands
''','''
def numIslands(grid):
    rows,cols=len(grid),len(grid[0])
    visited=set()
    islands=0
    for row in range(rows):
        for col in range(cols):
            if grid[row][col]!="1" or (row,col) in visited:
                continue
            islands+=1
            stack=[(row,col)]
            visited.add((row,col))
            while stack:
                r,c=stack.pop()
                for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                    if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]=="1" and (nr,nc) not in visited:
                        visited.add((nr,nc))
                        stack.append((nr,nc))
    return islands
''',[({"grid":[["0"]]},0),({"grid":[["1","0"],["0","1"]]},2)],["Why mark when pushing rather than popping?","It prevents the same cell being inserted multiple times by different neighbors."])

add(207,"Determine whether all courses can be completed given prerequisite directed edges.",{"numCourses":4,"prerequisites":[[1,0],[2,1],[3,2]]},True,
["A directed cycle prevents completion.","Disconnected courses are valid."],
"Repeatedly scan all courses and finish any whose prerequisites are completed; if no progress is possible before completion, a cycle exists.",
"Count how many prerequisites each course still needs. Take any course that needs none, and lower the count of the courses that depend on it. If every course gets taken, the answer is true.",
"O(V²+VE) time for repeated scans, O(V+E) space.","O(V+E) time and space.",
'''
def canFinish(numCourses,prerequisites):
    requirements=[set() for _ in range(numCourses)]
    for course,prerequisite in prerequisites:
        requirements[course].add(prerequisite)
    completed=set()
    while len(completed)<numCourses:
        before=len(completed)
        for course in range(numCourses):
            if course not in completed and requirements[course]<=completed:
                completed.add(course)
        if len(completed)==before:
            return False
    return True
''','''
def canFinish(numCourses,prerequisites):
    from collections import deque
    graph=[[] for _ in range(numCourses)]
    indegree=[0]*numCourses
    for course,prerequisite in prerequisites:
        graph[prerequisite].append(course)
        indegree[course]+=1
    queue=deque(course for course in range(numCourses) if indegree[course]==0)
    completed=[]
    while queue:
        course=queue.popleft()
        completed.append(course)
        for dependent in graph[course]:
            indegree[dependent]-=1
            if indegree[dependent]==0:
                queue.append(dependent)
    return len(completed)==numCourses
''',[({"numCourses":2,"prerequisites":[[1,0],[0,1]]},False),({"numCourses":2,"prerequisites":[]},True)],["What does it mean if courses remain but none has a count of zero?","Every remaining course waits for another remaining course, so there is a cycle."])

add(684,"Find the redundant edge in an undirected tree with one extra edge.",{"edges":[[1,2],[1,3],[2,3]]},[2,3],
["Return the cycle-closing edge in input order.","Vertices are numbered 1 through n."],
"Before adding each edge, run DFS on the previously accepted graph to check if its endpoints are already connected.",
"Keep connected nodes in groups, each with one leader. If both ends of a new edge already have the same leader, that edge closes a cycle. Otherwise join the two groups.",
"O(n²) time for repeated searches, O(n) graph space.","O(n α(n)) amortized time, O(n) parent/size arrays; α is inverse Ackermann.",
'''
def findRedundantConnection(edges):
    graph=[[] for _ in range(len(edges)+1)]
    for a,b in edges:
        stack=[a]
        seen=set()
        while stack:
            node=stack.pop()
            if node==b:
                return [a,b]
            if node in seen:
                continue
            seen.add(node)
            stack.extend(graph[node])
        graph[a].append(b)
        graph[b].append(a)
''','''
def findRedundantConnection(edges):
    parent=list(range(len(edges)+1))
    size=[1]*len(parent)
    def find(node):
        while node!=parent[node]:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node
    for a,b in edges:
        root_a,root_b=find(a),find(b)
        if root_a==root_b:
            return [a,b]
        if size[root_a]<size[root_b]:
            root_a,root_b=root_b,root_a
        parent[root_b]=root_a
        size[root_a]+=size[root_b]
''',[({"edges":[[1,2],[2,3],[3,4],[1,4],[1,5]]},[1,4])],["Why does the same leader mean a cycle?","The two nodes are already connected by some path. One more edge between them closes the loop."])

add(743,"Find the time for a signal to reach all nodes along directed weighted edges, or -1 if unreachable.",{"times":[[2,1,1],[2,3,1],[3,4,1]],"n":4,"k":2},2,
["Edge weights are nonnegative.","Every node must be reachable.","The answer is the largest shortest-path distance."],
"Use Bellman-Ford relaxation across all edges for up to n−1 passes.",
"Always take the unfinished node with the smallest known time from a min-heap. That time is final. Then see whether going through it gives its neighbors a smaller time. This is Dijkstra’s algorithm.",
"O(VE) time, O(V) distance storage.","O((V+E)log(V+E)) time with heap, O(V+E) graph/heap; V nodes and E edges.",
'''
def networkDelayTime(times,n,k):
    distance=[float("inf")]*(n+1)
    distance[k]=0
    for _ in range(n-1):
        changed=False
        for source,target,weight in times:
            candidate=distance[source]+weight
            if candidate<distance[target]:
                distance[target]=candidate
                changed=True
        if not changed:
            break
    answer=max(distance[1:])
    return -1 if answer==float("inf") else answer
''','''
def networkDelayTime(times,n,k):
    import heapq
    graph=[[] for _ in range(n+1)]
    for source,target,weight in times:
        graph[source].append((target,weight))
    distance=[float("inf")]*(n+1)
    distance[k]=0
    heap=[(0,k)]
    while heap:
        cost,node=heapq.heappop(heap)
        if cost!=distance[node]:
            continue
        for neighbor,weight in graph[node]:
            candidate=cost+weight
            if candidate<distance[neighbor]:
                distance[neighbor]=candidate
                heapq.heappush(heap,(candidate,neighbor))
    answer=max(distance[1:])
    return -1 if answer==float("inf") else answer
''',[({"times":[[1,2,1]],"n":2,"k":1},1),({"times":[[1,2,1]],"n":2,"k":2},-1)],["Why is the smallest time in the heap final?","Travel times are never negative, so a route through any other waiting node cannot arrive earlier."])

add(787,"Find the cheapest flight from src to dst with at most k intermediate stops.",{"n":4,"flights":[[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]],"src":0,"dst":3,"k":1},700,
["k stops permits at most k+1 edges.","A cheaper route with too many edges is invalid."],
"Enumerate routes with at most k+1 flights via DFS, retain the lowest valid cost.",
"Work in rounds, at most k+1 of them. Each round reads the costs of the previous round and writes into a copy, so a route grows by at most one flight per round.",
"O(V+E + 1+b+…+b^(k+1)) time and O(V+E+k) auxiliary space. V is the number of cities, E the number of flights, b the largest outgoing degree, and k the stop limit.","O((k+1)(V+E)) time and O(V) auxiliary space. Each of the k+1 rounds copies V city distances and scans E flights.",
'''
def findCheapestPrice(n,flights,src,dst,k):
    graph=[[] for _ in range(n)]
    for a,b,price in flights:
        graph[a].append((b,price))
    best=float("inf")
    def visit(node,remaining,cost):
        nonlocal best
        if node==dst:
            best=min(best,cost)
            return
        if remaining==0 or cost>=best:
            return
        for neighbor,price in graph[node]:
            visit(neighbor,remaining-1,cost+price)
    visit(src,k+1,0)
    return -1 if best==float("inf") else best
''','''
def findCheapestPrice(n,flights,src,dst,k):
    distance=[float("inf")]*n
    distance[src]=0
    for round_no in range(k+1):
        updated=distance[:]
        for source,target,price in flights:
            updated[target]=min(updated[target],distance[source]+price)
        distance=updated
    return -1 if distance[dst]==float("inf") else distance[dst]
''',[({"n":3,"flights":[[0,1,100],[1,2,100],[0,2,500]],"src":0,"dst":2,"k":0},500),({"n":3,"flights":[[0,1,1]],"src":0,"dst":2,"k":1},-1)],["Why copy distance before each round?","Without the copy, one round could use two flights in a row and break the stop limit."])

add(994,"Find minutes until all fresh oranges rot through four-neighbor infection, or -1 if impossible.",{"grid":[[2,1,1],[1,1,0],[0,1,1]]},4,
["All initially rotten oranges spread simultaneously.","Empty cells block infection.","No fresh oranges means zero minutes."],
"Scan the entire grid each minute, record all fresh cells adjacent to rotten cells and rot them simultaneously.",
"Put every rotten orange in the queue at the start. Each round of the queue is one minute and rots the fresh neighbors. Count down the fresh oranges that are left.",
"O((rows·cols)²) worst-case time, O(rows·cols) storage.","O(rows·cols) time and queue space.",
'''
def orangesRotting(grid):
    rows,cols=len(grid),len(grid[0])
    minutes=0
    while True:
        newly=[]
        fresh=0
        for row in range(rows):
            for col in range(cols):
                if grid[row][col]==1:
                    fresh+=1
                    if any(0<=r<rows and 0<=c<cols and grid[r][c]==2 for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1))):
                        newly.append((row,col))
        if fresh==0:
            return minutes
        if not newly:
            return -1
        for row,col in newly:
            grid[row][col]=2
        minutes+=1
''','''
def orangesRotting(grid):
    from collections import deque
    rows,cols=len(grid),len(grid[0])
    queue=deque()
    fresh=0
    for row in range(rows):
        for col in range(cols):
            if grid[row][col]==2:
                queue.append((row,col))
            elif grid[row][col]==1:
                fresh+=1
    minutes=0
    while queue and fresh:
        for _ in range(len(queue)):
            row,col=queue.popleft()
            for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)):
                if 0<=r<rows and 0<=c<cols and grid[r][c]==1:
                    grid[r][c]=2
                    fresh-=1
                    queue.append((r,c))
        minutes+=1
    return minutes if fresh==0 else -1
''',[({"grid":[[2,1,1],[0,1,1],[1,0,1]]},-1),({"grid":[[0,2]]},0)],["Why process queue levels separately?","An orange that has just rotted cannot infect others until the next minute, and each round is exactly one minute."])

add(210,"Return a valid course completion order, or an empty list if a prerequisite cycle exists.",{"numCourses":4,"prerequisites":[[1,0],[2,0],[3,1],[3,2]]},[0,1,2,3],
["Multiple valid orders may exist.","A cycle makes ordering impossible."],
"Repeatedly scan courses in index order, scheduling any whose prerequisites are all completed.",
"Count how many prerequisites each course still needs. Take a course that needs none, add it to the order, and lower the count of the courses that depend on it.",
"O(V²+VE) time for repeated scans, O(V+E) storage.","O(V+E) time and space.",
'''
def findOrder(numCourses,prerequisites):
    requirements=[set() for _ in range(numCourses)]
    for course,prerequisite in prerequisites:
        requirements[course].add(prerequisite)
    completed=set()
    order=[]
    while len(order)<numCourses:
        before=len(order)
        for course in range(numCourses):
            if course not in completed and requirements[course]<=completed:
                completed.add(course)
                order.append(course)
        if len(order)==before:
            return []
    return order
''','''
def findOrder(numCourses,prerequisites):
    from collections import deque
    graph=[[] for _ in range(numCourses)]
    indegree=[0]*numCourses
    for course,prerequisite in prerequisites:
        graph[prerequisite].append(course)
        indegree[course]+=1
    queue=deque(course for course in range(numCourses) if indegree[course]==0)
    order=[]
    while queue:
        course=queue.popleft()
        order.append(course)
        for dependent in graph[course]:
            indegree[dependent]-=1
            if indegree[dependent]==0:
                queue.append(dependent)
    return order if len(order)==numCourses else []
''',[({"numCourses":2,"prerequisites":[[1,0]]},[0,1]),({"numCourses":2,"prerequisites":[[1,0],[0,1]]},[])],["Why is a course with count zero safe to take?","All its prerequisites are already in the order, or it never had any."])

add(785,"Determine whether an undirected graph is bipartite, including disconnected components.",{"graph":[[1,3],[0,2],[1,3],[0,2]]},True,
["An odd-length cycle makes bipartition impossible.","Isolated vertices are valid."],
"Try all 2^V assignments of vertices to two sets; check that every edge crosses sets.",
"Color a start node and give every neighbor the other color, spreading outward. If two neighbors ever have the same color, the split is impossible. Start again from any node without a color.",
"O(2^V(V+E)) time, O(V) assignment space.","O(V+E) time and O(V) color/queue space.",
'''
def isBipartite(graph):
    for mask in range(1<<len(graph)):
        valid=True
        for node,neighbors in enumerate(graph):
            for neighbor in neighbors:
                if ((mask>>node)&1)==((mask>>neighbor)&1):
                    valid=False
                    break
            if not valid:
                break
        if valid:
            return True
    return False
''','''
def isBipartite(graph):
    from collections import deque
    color=[-1]*len(graph)
    for start in range(len(graph)):
        if color[start]!=-1:
            continue
        color[start]=0
        queue=deque([start])
        while queue:
            node=queue.popleft()
            for neighbor in graph[node]:
                if color[neighbor]==-1:
                    color[neighbor]=1-color[node]
                    queue.append(neighbor)
                elif color[neighbor]==color[node]:
                    return False
    return True
''',[({"graph":[[1,2,3],[0,2],[0,1,3],[0,2]]},False),({"graph":[[],[]]},True)],["Why start again from every uncolored node?","The graph may be in separate pieces, and a piece not reached from the first start could still break the rule."])

add(98,"Check whether a binary tree obeys strict BST ordering for every subtree.",{"root":[5,1,4,None,None,3,6]},False,
["Duplicates are invalid.","A deeper node must satisfy ancestor bounds, not just its direct parent."],
"Generate inorder values and check that every consecutive pair is strictly increasing.",
"Give every node a lower and an upper limit. Going left, the node’s value becomes the upper limit. Going right, it becomes the lower limit. A value outside its limits makes the tree invalid.",
"O(n) time, O(n) values and O(h) recursion.","O(n) time, O(h) recursion stack.",
'''
def isValidBST(root):
    values=[]
    def visit(node):
        if node:
            visit(node.left)
            values.append(node.val)
            visit(node.right)
    visit(root)
    for index in range(1,len(values)):
        if values[index]<=values[index-1]:
            return False
    return True
''','''
def isValidBST(root):
    def valid(node,lower,upper):
        if not node:
            return True
        if not lower<node.val<upper:
            return False
        return valid(node.left,lower,node.val) and valid(node.right,node.val,upper)
    return valid(root,-float("inf"),float("inf"))
''',[({"root":[2,1,3]},True),({"root":[2,2,2]},False)],["Why is checking only direct children insufficient?","A descendant can satisfy its parent’s ordering but violate an ancestor’s allowed range."])

add(79,"Check if a word can be formed by adjacent grid cells without reusing a cell.",{"board":[["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]],"word":"ABCCED"},True,
["Only four-neighbor moves count.","The same cell cannot be used twice.","Repeated letters may require different cells."],
"Enumerate simple paths of the word length and compare the full path string.",
"Follow the word one letter at a time. Stop a path as soon as a letter does not match. Mark a cell while it is on the path and unmark it when stepping back.",
"O(R·C·L·4^L) loose time bound and O(L²) auxiliary space. R and C are board dimensions and L is the word length. Each recursive frame holds its own path string.","O(R·C·3^(L−1)) search bound with constant-time visited checks, and O(L) auxiliary space for the recursion and visited cells. R and C are board dimensions and L is the word length.",
'''
def exist(board,word):
    rows,cols=len(board),len(board[0])
    used=set()
    def visit(row,col,path):
        if not (0<=row<rows and 0<=col<cols) or (row,col) in used:
            return False
        path+=board[row][col]
        if len(path)==len(word):
            return path==word
        used.add((row,col))
        found=any(visit(r,c,path) for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)))
        used.remove((row,col))
        return found
    return any(visit(row,col,"") for row in range(rows) for col in range(cols))
''','''
def exist(board,word):
    rows,cols=len(board),len(board[0])
    used=set()
    def visit(row,col,index):
        if not (0<=row<rows and 0<=col<cols) or (row,col) in used or board[row][col]!=word[index]:
            return False
        if index==len(word)-1:
            return True
        used.add((row,col))
        found=any(visit(r,c,index+1) for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)))
        used.remove((row,col))
        return found
    return any(visit(row,col,0) for row in range(rows) for col in range(cols))
''',[({"board":[["A","B"],["C","D"]],"word":"ABDC"},True),({"board":[["A","B"]],"word":"ABA"},False)],["Why undo visited after each branch?","A different path may legitimately use those cells; the no-reuse restriction applies only to the active path."])

add(124,"Find the largest sum of values along any nonempty simple path in a binary tree.",{"root":[-10,9,20,None,None,15,7]},42,
["A path may start and end at any nodes.","All-negative tree returns its largest single value."],
"For every node, independently compute the best downward gain for each child and evaluate a path through that node.",
"Each child reports the best sum of a path going down from it, and a negative sum counts as 0. At a node, value plus both sums is a path that bends there. Pass up the value plus only the better sum.",
"O(nh) time and O(h) auxiliary space for recursion, where n is the node count and h is the tree height.","O(n) time and O(h) auxiliary space for recursion, where n is the node count and h is the tree height.",
'''
def maxPathSum(root):
    def gain(node):
        if not node:
            return 0
        return max(0,node.val+max(gain(node.left),gain(node.right)))
    def best(node):
        if not node:
            return -float("inf")
        through=node.val+gain(node.left)+gain(node.right)
        return max(through,best(node.left),best(node.right))
    return best(root)
''','''
def maxPathSum(root):
    best=-float("inf")
    def gain(node):
        nonlocal best
        if not node:
            return 0
        left=max(0,gain(node.left))
        right=max(0,gain(node.right))
        best=max(best,node.val+left+right)
        return node.val+max(left,right)
    gain(root)
    return best
''',[({"root":[-3]},-3),({"root":[1,2,3]},6)],["Why ignore a negative child gain?","Including a negative branch would only reduce the path total; a path may end at the current node."])

add(127,"Find the shortest word transformation sequence changing one letter at a time using allowed dictionary words.",{"beginWord":"hit","endWord":"cog","wordList":["hot","dot","dog","lot","log","cog"]},5,
["Every intermediate word must be in the dictionary.","Return 0 when endWord is unreachable.","Length counts both endpoints."],
"Build a word graph by comparing every pair for exactly one differing letter, then BFS from beginWord.",
"Go outward from the start word in rounds. Each round changes one letter in every possible way and keeps the results that are in the word set. Remove a word once found, so it is never queued twice.",
"O(N²L) time and O(N²) edges; N words, L length.","O(26NL²) time including string construction and O(NL) dictionary/queue storage.",
'''
def ladderLength(beginWord,endWord,wordList):
    from collections import deque
    if endWord not in wordList:
        return 0
    words=list(dict.fromkeys([beginWord]+wordList))
    graph={word:[] for word in words}
    for i,word in enumerate(words):
        for other in words[i+1:]:
            if sum(a!=b for a,b in zip(word,other))==1:
                graph[word].append(other)
                graph[other].append(word)
    queue=deque([(beginWord,1)])
    seen={beginWord}
    while queue:
        word,depth=queue.popleft()
        if word==endWord:
            return depth
        for neighbor in graph[word]:
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor,depth+1))
    return 0
''','''
def ladderLength(beginWord,endWord,wordList):
    from collections import deque
    remaining=set(wordList)
    if endWord not in remaining:
        return 0
    remaining.discard(beginWord)
    queue=deque([(beginWord,1)])
    while queue:
        word,depth=queue.popleft()
        if word==endWord:
            return depth
        for index in range(len(word)):
            for char in "abcdefghijklmnopqrstuvwxyz":
                candidate=word[:index]+char+word[index+1:]
                if candidate in remaining:
                    remaining.remove(candidate)
                    queue.append((candidate,depth+1))
    return 0
''',[({"beginWord":"hit","endWord":"cog","wordList":["hot","dot","dog","lot","log"]},0),({"beginWord":"a","endWord":"c","wordList":["a","b","c"]},2)],["Why BFS rather than DFS?","BFS reaches words in order of distance, so the first time it reaches the end word is the shortest way."])

add(94,"Return the inorder (left, node, right) traversal of a binary tree.",{"root":[1,None,2,3]},[1,3,2],
["Empty tree returns an empty list.","The tree need not be a BST."],
"Use recursive traversal, concatenating left result, root value and right result.",
"Go left as far as possible, putting nodes on a stack. Take the top node, record it, then do the same with its right side.",
"O(nh) worst-case time due to concatenation, O(nh) worst-case transient list copies, h height.","O(n) time, O(h) stack excluding output.",
'''
def inorderTraversal(root):
    if not root:
        return []
    left=inorderTraversal(root.left)
    right=inorderTraversal(root.right)
    return left+[root.val]+right
''','''
def inorderTraversal(root):
    answer=[]
    stack=[]
    node=root
    while node or stack:
        while node:
            stack.append(node)
            node=node.left
        node=stack.pop()
        answer.append(node.val)
        node=node.right
    return answer
''',[({"root":[]},[]),({"root":[1]},[1])],["Why push nodes while descending left?","They must be revisited after their left subtrees but before their right subtrees."])

add(110,"Check whether every node's left and right subtree heights differ by at most one.",{"root":[3,9,20,None,None,15,7]},True,
["Empty tree is balanced.","Root balance alone is insufficient."],
"Compute each node's left and right heights independently, and recursively check both subtrees.",
"Each node reports its height, or −1 when something below it is unbalanced. A node that receives −1 passes it on straight away.",
"O(nh) time, O(h) stack.","O(n) time, O(h) stack.",
'''
def isBalanced(root):
    def height(node):
        if not node:
            return 0
        return 1+max(height(node.left),height(node.right))
    def check(node):
        if not node:
            return True
        left=height(node.left)
        right=height(node.right)
        return abs(left-right)<=1 and check(node.left) and check(node.right)
    return check(root)
''','''
def isBalanced(root):
    def height(node):
        if not node:
            return 0
        left=height(node.left)
        if left==-1:
            return -1
        right=height(node.right)
        if right==-1 or abs(left-right)>1:
            return -1
        return 1+max(left,right)
    return height(root)!=-1
''',[({"root":[1,2,2,3,3,None,None,4,4]},False),({"root":[]},True)],["Why pass −1 all the way up?","One unbalanced part makes the whole tree unbalanced, whatever the heights above it are."])

add(112,"Check whether any root-to-leaf path has sum equal to targetSum.",{"root":[5,4,8,11,None,13,4,7,2,None,None,None,1],"targetSum":22},True,
["The path must finish at a leaf.","Negative values are allowed; sum-based early pruning is unsafe."],
"Enumerate root-to-leaf paths and compute each completed path's sum.",
"Pass the remaining target down recursion; at a leaf check whether its value finishes the required sum.",
"O(nh) worst-case time from copied paths and sums, O(h²) transient path copies.","O(n) time, O(h) recursion stack.",
'''
def hasPathSum(root,targetSum):
    def visit(node,path):
        if not node:
            return False
        path=path+[node.val]
        if not node.left and not node.right:
            return sum(path)==targetSum
        return visit(node.left,path) or visit(node.right,path)
    return visit(root,[])
''','''
def hasPathSum(root,targetSum):
    def visit(node,remaining):
        if not node:
            return False
        remaining-=node.val
        if not node.left and not node.right:
            return remaining==0
        return visit(node.left,remaining) or visit(node.right,remaining)
    return visit(root,targetSum)
''',[({"root":[1,2,3],"targetSum":5},False),({"root":[],"targetSum":0},False)],["Why check remaining only at a leaf?","The path must end at a leaf. A matching sum halfway down is not a full path."])

add(226,"Invert a binary tree by swapping the left and right child of every node.",{"root":[4,2,7,1,3,6,9]},[4,7,2,9,6,3,1],
["Empty tree stays empty.","A single node stays unchanged."],
"Construct a separate mirrored tree by recursively allocating nodes with swapped children.",
"At every node, swap the left and the right child, then do the same in both parts below.",
"O(n) time, O(n) new nodes plus O(h) recursion.","O(n) time, O(h) stack, no new tree nodes.",
'''
def invertTree(root):
    if not root:
        return None
    result=TreeNode(root.val)
    result.left=invertTree(root.right)
    result.right=invertTree(root.left)
    return result
''','''
def invertTree(root):
    if not root:
        return None
    root.left,root.right=root.right,root.left
    invertTree(root.left)
    invertTree(root.right)
    return root
''',[({"root":[]},[]),({"root":[2,1,3]},[2,3,1])],["Why invert every node rather than only root?","Swapping at the root moves whole sides, but the nodes inside each side still have their old left and right."])

add(572,"Check whether subRoot is structurally identical to some subtree of root.",{"root":[3,4,5,1,2],"subRoot":[4,1,2]},True,
["Matching root value alone is insufficient.","Null child positions matter."],
"At every root node, compare the entire candidate subtree against subRoot recursively.",
"Write both trees as text, parent first, and mark every empty child. The small tree is a subtree exactly when its text appears inside the big text. KMP finds it without going back.",
"O(nm) worst-case time, O(h) stack plus comparison depth; n,m tree sizes.","O(n+m) time and O(n+m) token/prefix storage.",
'''
def isSubtree(root,subRoot):
    def equal(a,b):
        if not a or not b:
            return a is b
        return a.val==b.val and equal(a.left,b.left) and equal(a.right,b.right)
    def search(node):
        if not node:
            return False
        return equal(node,subRoot) or search(node.left) or search(node.right)
    return search(root)
''','''
def isSubtree(root,subRoot):
    def serialize(node,tokens):
        if not node:
            tokens.append(None)
            return
        tokens.append(node.val)
        serialize(node.left,tokens)
        serialize(node.right,tokens)
    text=[]
    pattern=[]
    serialize(root,text)
    serialize(subRoot,pattern)
    prefix=[0]*len(pattern)
    matched=0
    for index in range(1,len(pattern)):
        while matched and pattern[index]!=pattern[matched]:
            matched=prefix[matched-1]
        if pattern[index]==pattern[matched]:
            matched+=1
        prefix[index]=matched
    matched=0
    for token in text:
        while matched and token!=pattern[matched]:
            matched=prefix[matched-1]
        if token==pattern[matched]:
            matched+=1
        if matched==len(pattern):
            return True
    return False
''',[({"root":[3,4,5,1,2,None,None,None,None,0],"subRoot":[4,1,2]},False)],["Why mark the empty children?","Without the marks, trees of different shapes could give the same text."])

add(733,"Recolor the four-connected component containing the starting pixel.",{"image":[[1,1,1],[1,1,0],[1,0,1]],"sr":1,"sc":1,"color":2},[[2,2,2],[2,2,0],[2,0,1]],
["If the new color equals the old color, return unchanged.","Only four-neighbor pixels of original color participate."],
"Collect component coordinates by repeatedly scanning for original-color pixels adjacent to already selected coordinates, then recolor.",
"Start at the given pixel and spread to neighbors of the same old color. Recolor each pixel as soon as it is found, so it is not visited again.",
"O((RC)²) worst-case time, O(RC) selected storage.","O(RC) time and O(RC) stack; R,C dimensions.",
'''
def floodFill(image,sr,sc,color):
    original=image[sr][sc]
    selected={(sr,sc)}
    changed=True
    while changed:
        changed=False
        for row in range(len(image)):
            for col in range(len(image[0])):
                if image[row][col]==original and (row,col) not in selected:
                    if any(cell in selected for cell in ((row-1,col),(row+1,col),(row,col-1),(row,col+1))):
                        selected.add((row,col))
                        changed=True
    for row,col in selected:
        image[row][col]=color
    return image
''','''
def floodFill(image,sr,sc,color):
    original=image[sr][sc]
    if original==color:
        return image
    rows,cols=len(image),len(image[0])
    stack=[(sr,sc)]
    image[sr][sc]=color
    while stack:
        row,col=stack.pop()
        for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)):
            if 0<=r<rows and 0<=c<cols and image[r][c]==original:
                image[r][c]=color
                stack.append((r,c))
    return image
''',[({"image":[[0,0],[0,0]],"sr":0,"sc":0,"color":0},[[0,0],[0,0]])],["Why stop at once if the old color equals the new color?","Recoloring would not change anything, so visited pixels would look unvisited and the walk would never end."])

add(102,"Return binary tree values grouped by depth from left to right.",{"root":[3,9,20,None,None,15,7]},[[3],[9,20],[15,7]],
["Empty tree has no levels.","Nodes in one level are ordered left-to-right."],
"Compute height, then traverse from root for each target depth.",
"Visit the tree level by level with a queue. Before each level, note the queue length and take exactly that many nodes.",
"O(nh) worst-case time, O(h) stack excluding output.","O(n) time, O(w) queue space excluding output.",
'''
def levelOrder(root):
    def height(node):
        return 1+max(height(node.left),height(node.right)) if node else 0
    def collect(node,depth,level):
        if not node:
            return
        if depth==0:
            level.append(node.val)
        else:
            collect(node.left,depth-1,level)
            collect(node.right,depth-1,level)
    answer=[]
    for depth in range(height(root)):
        level=[]
        collect(root,depth,level)
        answer.append(level)
    return answer
''','''
def levelOrder(root):
    from collections import deque
    if not root:
        return []
    queue=deque([root])
    answer=[]
    while queue:
        level=[]
        for _ in range(len(queue)):
            node=queue.popleft()
            level.append(node.val)
            if node.left:queue.append(node.left)
            if node.right:queue.append(node.right)
        answer.append(level)
    return answer
''',[({"root":[]},[]),({"root":[1]},[[1]])],["Why note the queue length at the start of a level?","Children enqueued while processing belong to the next level, not the current one."])

add(235,"Find the lowest common ancestor of two given nodes in a BST.",{"root":[6,2,8,0,4,7,9,None,None,3,5],"p":2,"q":8},6,
["One target may be an ancestor of the other.","The two targets exist in the tree."],
"Use general binary-tree LCA recursion, searching both children and combining found targets.",
"In a search tree, if both values are smaller go left; if both are larger go right. Otherwise they part here, so this node is the answer.",
"O(n) time, O(h) recursion.","O(h) time, O(1) iterative auxiliary space.",
'''
def lowestCommonAncestor(root,p,q):
    if not root or root is p or root is q:
        return root
    left=lowestCommonAncestor(root.left,p,q)
    right=lowestCommonAncestor(root.right,p,q)
    if left and right:
        return root
    return left or right
''','''
def lowestCommonAncestor(root,p,q):
    node=root
    while node:
        if p.val<node.val and q.val<node.val:
            node=node.left
        elif p.val>node.val and q.val>node.val:
            node=node.right
        else:
            return node
''',[({"root":[6,2,8,0,4,7,9,None,None,3,5],"p":2,"q":4},2)],["Why stop when the two values lie on different sides?","Any node further down has only one of the two values below it."])

add(547,"Count connected components of cities given a symmetric adjacency matrix.",{"isConnected":[[1,1,0],[1,1,0],[0,0,1]]},2,
["Isolated cities count as provinces.","Connections are undirected."],
"Start from an unassigned city and repeatedly scan remaining cities for a connection to any member of the growing province.",
"Take a city that has not been visited, count one province, and mark every city that can be reached from it. Repeat with the next unvisited city.",
"O(n³) worst-case repeated scans, O(n) component state.","O(n²) time for matrix traversal, O(n) visited/stack.",
'''
def findCircleNum(isConnected):
    remaining=set(range(len(isConnected)))
    provinces=0
    while remaining:
        component={remaining.pop()}
        provinces+=1
        changed=True
        while changed:
            changed=False
            for city in list(remaining):
                if any(isConnected[city][member] for member in component):
                    component.add(city)
                    remaining.remove(city)
                    changed=True
    return provinces
''','''
def findCircleNum(isConnected):
    visited=set()
    provinces=0
    for start in range(len(isConnected)):
        if start in visited:
            continue
        provinces+=1
        stack=[start]
        visited.add(start)
        while stack:
            city=stack.pop()
            for neighbor,connected in enumerate(isConnected[city]):
                if connected and neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
    return provinces
''',[({"isConnected":[[1,0],[0,1]]},2),({"isConnected":[[1]]},1)],["Why count only when starting from an unvisited city?","All cities reached from a prior start are already members of that same province."])

add(113,"Return all root-to-leaf value paths summing to targetSum.",{"root":[5,4,8,11,None,13,4,7,2,None,None,5,1],"targetSum":22},[[5,4,11,2],[5,8,4,5]],
["Paths must end at leaves.","Negative values prevent pruning merely because a prefix exceeds target."],
"Copy the path at each recursion step, compute sum at leaves, retain matching paths.",
"Go down with one shared path and the sum still needed. At a matching leaf, save a copy of the path. When going back up, remove the last value.",
"O(nh) time and O(h²) transient copies excluding output.","O(n+P·h) time, O(h) auxiliary path/stack; P matching paths.",
'''
def pathSum(root,targetSum):
    answer=[]
    def visit(node,path):
        if not node:
            return
        path=path+[node.val]
        if not node.left and not node.right and sum(path)==targetSum:
            answer.append(path)
        visit(node.left,path)
        visit(node.right,path)
    visit(root,[])
    return answer
''','''
def pathSum(root,targetSum):
    answer=[]
    path=[]
    def visit(node,remaining):
        if not node:
            return
        path.append(node.val)
        remaining-=node.val
        if not node.left and not node.right and remaining==0:
            answer.append(path[:])
        visit(node.left,remaining)
        visit(node.right,remaining)
        path.pop()
    visit(root,targetSum)
    return answer
''',[({"root":[1,2,3],"targetSum":5},[]),({"root":[1],"targetSum":1},[[1]])],["Why copy path only when storing an answer?","The path keeps changing while other branches are explored. A copy keeps the found path safe."])

add(114,"Flatten a binary tree into a right-only chain in preorder, changing original node links.",{"root":[1,2,5,3,4,None,6]},[1,None,2,None,3,None,4,None,5,None,6],
["Every left pointer becomes null.","Empty tree stays empty."],
"Collect preorder node references using a stack, then link each node's right to the next and clear left.",
"At a node with a left side, find the rightmost node of that side. Attach the old right side below it, then move the left side to the right.",
"O(n) time, O(n) reference collection.","O(n) time amortized, O(1) space.",
'''
def flatten(root):
    nodes=[]
    stack=[root] if root else []
    while stack:
        node=stack.pop()
        nodes.append(node)
        if node.right:stack.append(node.right)
        if node.left:stack.append(node.left)
    for index,node in enumerate(nodes):
        node.left=None
        node.right=nodes[index+1] if index+1<len(nodes) else None
''','''
def flatten(root):
    current=root
    while current:
        if current.left:
            predecessor=current.left
            while predecessor.right:
                predecessor=predecessor.right
            predecessor.right=current.right
            current.right=current.left
            current.left=None
        current=current.right
''',[({"root":[]},[]),({"root":[1,2]},[1,None,2])],["Why attach the old right subtree at the rightmost node of the left subtree?","In preorder the whole left side comes before the right side, and its rightmost node is the last one visited."])

add(399,"Evaluate division queries from known equations and ratios; return -1 for unknown relationships.",{"equations":[["a","b"],["b","c"]],"values":[2.0,3.0],"queries":[["a","c"],["b","a"],["a","e"],["a","a"],["x","x"]]},[6.0,0.5,-1.0,1.0,-1.0],
["Each equation implies a reciprocal edge.","Unknown variable divided by itself is still unknown.","Inputs are consistent and values nonzero."],
"For every query, DFS through weighted equation edges, multiplying ratios along one connecting path.",
"In each connected group, call one variable the unit and write every other one as a multiple of it. A query divides the two stored numbers; different groups give −1.",
"O(Q(V+E)) time, O(V+E) space.","O(V+E+Q) expected time, O(V+E) space; V variables, E equations, Q queries.",
'''
def calcEquation(equations,values,queries):
    graph={}
    for (a,b),value in zip(equations,values):
        graph.setdefault(a,[]).append((b,value))
        graph.setdefault(b,[]).append((a,1/value))
    results=[]
    for start,end in queries:
        seen=set()
        stack=[(start,1.0)] if start in graph else []
        answer=-1.0
        while stack:
            node,ratio=stack.pop()
            if node==end:
                answer=ratio
                break
            if node in seen:
                continue
            seen.add(node)
            for neighbor,weight in graph[node]:
                stack.append((neighbor,ratio*weight))
        results.append(answer)
    return results
''','''
def calcEquation(equations,values,queries):
    graph={}
    for (a,b),value in zip(equations,values):
        graph.setdefault(a,[]).append((b,value))
        graph.setdefault(b,[]).append((a,1/value))
    component={}
    potential={}
    for start in graph:
        if start in component:
            continue
        component[start]=start
        potential[start]=1.0
        stack=[start]
        while stack:
            node=stack.pop()
            for neighbor,ratio in graph[node]:
                if neighbor not in component:
                    component[neighbor]=start
                    potential[neighbor]=potential[node]/ratio
                    stack.append(neighbor)
    results=[]
    for a,b in queries:
        if a in component and b in component and component[a]==component[b]:
            results.append(potential[a]/potential[b])
        else:
            results.append(-1.0)
    return results
''',[({"equations":[["a","b"]],"values":[4.0],"queries":[["b","a"],["a","a"]]},[0.25,1.0])],["Why does dividing the two stored numbers answer a query?","Both are measured in the same unit, so the unit cancels out."])

add(417,"Find cells from which water can flow to both the Pacific and Atlantic oceans.",{"heights":[[1,2,2],[3,2,3],[2,4,5]]},[[0,1],[0,2],[1,0],[1,1],[1,2],[2,0],[2,1],[2,2]],
["Water travels from a cell to equal or lower neighbors.","Pacific touches top/left; Atlantic touches bottom/right."],
"Start DFS from each cell and follow downhill/equal moves, recording whether either ocean boundary is reached.",
"Go backwards: start from the cells at each ocean and move only to cells that are equal or higher. Cells reached from both oceans are the answer.",
"O((RC)²) time, O(RC) space per search.","O(RC) time and O(RC) visited/stack.",
'''
def pacificAtlantic(heights):
    rows,cols=len(heights),len(heights[0])
    answer=[]
    for row in range(rows):
        for col in range(cols):
            seen={(row,col)}
            stack=[(row,col)]
            pacific=atlantic=False
            while stack:
                r,c=stack.pop()
                pacific=pacific or r==0 or c==0
                atlantic=atlantic or r==rows-1 or c==cols-1
                for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                    if 0<=nr<rows and 0<=nc<cols and (nr,nc) not in seen and heights[nr][nc]<=heights[r][c]:
                        seen.add((nr,nc))
                        stack.append((nr,nc))
            if pacific and atlantic:
                answer.append([row,col])
    return answer
''','''
def pacificAtlantic(heights):
    rows,cols=len(heights),len(heights[0])
    def reach(starts):
        seen=set(starts)
        stack=list(starts)
        while stack:
            row,col=stack.pop()
            for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)):
                if 0<=r<rows and 0<=c<cols and (r,c) not in seen and heights[r][c]>=heights[row][col]:
                    seen.add((r,c))
                    stack.append((r,c))
        return seen
    pacific=reach([(0,c) for c in range(cols)]+[(r,0) for r in range(rows)])
    atlantic=reach([(rows-1,c) for c in range(cols)]+[(r,cols-1) for r in range(rows)])
    return [list(cell) for cell in sorted(pacific&atlantic)]
''',[({"heights":[[1]]},[[0,0]])],["Why move uphill when starting from the ocean?","Water flows down to the ocean, so the same way walked backwards goes up or stays level."])

add(695,"Find the greatest area of a four-connected island in a binary grid.",{"grid":[[0,1,0],[1,1,0],[0,0,1]]},3,
["An all-water grid has maximum area zero.","Diagonal land is disconnected."],
"For every land cell, independently traverse its reachable island and measure its area.",
"Look at every cell once. On new land, count all the land connected to it, mark it as visited, and keep the largest count.",
"O((RC)²) time, O(RC) per-search space.","O(RC) time and O(RC) visited/stack.",
'''
def maxAreaOfIsland(grid):
    rows,cols=len(grid),len(grid[0])
    best=0
    for row in range(rows):
        for col in range(cols):
            if grid[row][col]!=1:
                continue
            seen={(row,col)}
            stack=[(row,col)]
            while stack:
                r,c=stack.pop()
                for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                    if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]==1 and (nr,nc) not in seen:
                        seen.add((nr,nc))
                        stack.append((nr,nc))
            best=max(best,len(seen))
    return best
''','''
def maxAreaOfIsland(grid):
    rows,cols=len(grid),len(grid[0])
    visited=set()
    best=0
    for row in range(rows):
        for col in range(cols):
            if grid[row][col]!=1 or (row,col) in visited:
                continue
            area=0
            stack=[(row,col)]
            visited.add((row,col))
            while stack:
                r,c=stack.pop()
                area+=1
                for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                    if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]==1 and (nr,nc) not in visited:
                        visited.add((nr,nc))
                        stack.append((nr,nc))
            best=max(best,area)
    return best
''',[({"grid":[[0,0]]},0),({"grid":[[1,1],[1,1]]},4)],["Why does marking visited cells save work?","Each land cell belongs to exactly one island, so it is counted once."])

add(721,"Merge accounts sharing an email, preserving the owner name and sorting each merged email list.",{"accounts":[["John","a@mail.com","b@mail.com"],["John","b@mail.com","c@mail.com"],["Mary","m@mail.com"]]},[["John","a@mail.com","b@mail.com","c@mail.com"],["Mary","m@mail.com"]],
["Matching names alone do not imply the same person.","Shared email connections are transitive."],
"Repeatedly merge account groups with intersecting email sets until no two groups overlap.",
"Remember which account first had each email. When an email appears again, join the two accounts into one group. At the end, collect the emails by group.",
"O(A³E) loose upper bound for repeated pair scans with email sets.","O(E α(A)+E log E) time, O(A+E) space; A accounts, E total email occurrences.",
'''
def accountsMerge(accounts):
    groups=[(account[0],set(account[1:])) for account in accounts]
    changed=True
    while changed:
        changed=False
        for left in range(len(groups)):
            for right in range(left+1,len(groups)):
                if groups[left][1]&groups[right][1]:
                    groups[left][1].update(groups[right][1])
                    groups.pop(right)
                    changed=True
                    break
            if changed:
                break
    return sorted([[name]+sorted(emails) for name,emails in groups])
''','''
def accountsMerge(accounts):
    parent=list(range(len(accounts)))
    size=[1]*len(accounts)
    def find(index):
        while parent[index]!=index:
            parent[index]=parent[parent[index]]
            index=parent[index]
        return index
    owner={}
    for index,account in enumerate(accounts):
        for email in account[1:]:
            if email not in owner:
                owner[email]=index
            else:
                a,b=find(index),find(owner[email])
                if a!=b:
                    if size[a]<size[b]:
                        a,b=b,a
                    parent[b]=a
                    size[a]+=size[b]
    groups={}
    for email,index in owner.items():
        groups.setdefault(find(index),[]).append(email)
    return sorted([[accounts[index][0]]+sorted(emails) for index,emails in groups.items()])
''',[({"accounts":[["A","a"],["A","b"]]},[["A","a"],["A","b"]])],["Why use the final group leader and not the first account of the email?","A later email can join two groups that were separate before, so the leader may have changed."])

add(1091,"Find shortest path length in an n×n binary matrix from top-left to bottom-right, using eight directions and zero cells.",{"grid":[[0,1],[1,0]]},2,
["Both endpoints must be zero.","Diagonal movement is allowed.","Path length counts cells."],
"Repeatedly relax distances among all reachable zero cells until no changes remain.",
"Spread out from the start, one step per round. Mark a cell when it enters the queue and stop when the end is reached.",
"O(n⁴) worst-case time for repeated scans, O(n²) distances.","O(n²) time and space.",
'''
def shortestPathBinaryMatrix(grid):
    n=len(grid)
    if grid[0][0] or grid[-1][-1]:
        return -1
    distance=[[float("inf")]*n for _ in range(n)]
    distance[0][0]=1
    changed=True
    while changed:
        changed=False
        for row in range(n):
            for col in range(n):
                if grid[row][col]!=0:
                    continue
                for dr in (-1,0,1):
                    for dc in (-1,0,1):
                        r,c=row+dr,col+dc
                        if 0<=r<n and 0<=c<n and grid[r][c]==0 and distance[r][c]+1<distance[row][col]:
                            distance[row][col]=distance[r][c]+1
                            changed=True
    return -1 if distance[-1][-1]==float("inf") else distance[-1][-1]
''','''
def shortestPathBinaryMatrix(grid):
    from collections import deque
    n=len(grid)
    if grid[0][0] or grid[-1][-1]:
        return -1
    queue=deque([(0,0,1)])
    visited={(0,0)}
    while queue:
        row,col,distance=queue.popleft()
        if row==col==n-1:
            return distance
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                r,c=row+dr,col+dc
                if 0<=r<n and 0<=c<n and grid[r][c]==0 and (r,c) not in visited:
                    visited.add((r,c))
                    queue.append((r,c,distance+1))
    return -1
''',[({"grid":[[1,0],[0,0]]},-1),({"grid":[[0]]},1)],["Why can the search stop when it first reaches the end?","Every move counts the same, and rounds go in order of distance, so the first arrival is the shortest."])

add(1631,"Find a path across a height grid minimizing the largest absolute difference between consecutive cells.",{"heights":[[1,2,2],[3,8,2],[5,3,5]]},2,
["Effort is maximum edge difference, not sum.","One cell requires zero effort."],
"Enumerate every simple path by DFS and keep the smallest maximum edge difference; prune paths already no better than best.",
"The effort of a route is its largest single step. Always take the waiting cell with the smallest effort and offer its neighbors the larger of that effort and the step. This is Dijkstra’s algorithm.",
"O(4^(RC)) loose exponential time, O(RC) recursion/visited.","O(RC log(RC)) time, O(RC) distance and heap.",
'''
def minimumEffortPath(heights):
    rows,cols=len(heights),len(heights[0])
    best=float("inf")
    used={(0,0)}
    def visit(row,col,effort):
        nonlocal best
        if effort>=best:
            return
        if (row,col)==(rows-1,cols-1):
            best=effort
            return
        for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)):
            if 0<=r<rows and 0<=c<cols and (r,c) not in used:
                used.add((r,c))
                visit(r,c,max(effort,abs(heights[row][col]-heights[r][c])))
                used.remove((r,c))
    visit(0,0,0)
    return best
''','''
def minimumEffortPath(heights):
    import heapq
    rows,cols=len(heights),len(heights[0])
    distance=[[float("inf")]*cols for _ in range(rows)]
    distance[0][0]=0
    heap=[(0,0,0)]
    while heap:
        effort,row,col=heapq.heappop(heap)
        if effort!=distance[row][col]:
            continue
        if (row,col)==(rows-1,cols-1):
            return effort
        for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)):
            if 0<=r<rows and 0<=c<cols:
                candidate=max(effort,abs(heights[row][col]-heights[r][c]))
                if candidate<distance[r][c]:
                    distance[r][c]=candidate
                    heapq.heappush(heap,(candidate,r,c))
''',[({"heights":[[1]]},0),({"heights":[[1,2,3],[3,8,4],[5,3,5]]},1)],["Why can the cell with the smallest effort be final?","Going further never makes an effort smaller, so no longer route can beat it."])

add(297,"Serialize a binary tree and reconstruct the same values and shape from the serialized representation.",{"root":[1,2,3,None,None,4,5]},[1,2,3,None,None,4,5],
["Explicit null markers preserve shape.","Empty tree serializes and deserializes correctly."],
"Use a recursive preorder string with null markers; recursively parse by consuming front tokens from a list.",
"Write each node before its children and mark every empty child. To rebuild, read the items in the same order, each exactly once.",
"O(n²) worst-case time due to string concatenation and front removal, O(n+h) storage.","O(n) token-processing time, O(n+h) output tokens/recursion.",
'''
def roundTrip(root):
    def serialize(node):
        if not node:
            return "#"
        return str(node.val)+","+serialize(node.left)+","+serialize(node.right)
    encoded=serialize(root)
    tokens=encoded.split(",")
    def deserialize():
        token=tokens.pop(0)
        if token=="#":
            return None
        node=TreeNode(int(token))
        node.left=deserialize()
        node.right=deserialize()
        return node
    return deserialize()
''','''
def roundTrip(root):
    tokens=[]
    def serialize(node):
        if not node:
            tokens.append("#")
            return
        tokens.append(str(node.val))
        serialize(node.left)
        serialize(node.right)
    serialize(root)
    encoded=",".join(tokens)
    iterator=iter(encoded.split(","))
    def deserialize():
        token=next(iterator)
        if token=="#":
            return None
        node=TreeNode(int(token))
        node.left=deserialize()
        node.right=deserialize()
        return node
    return deserialize()
''',[({"root":[]},[]),({"root":[-1,None,2]},[-1,None,2])],["Why are the values alone not enough to rebuild the tree?","Without the marks for empty children, several different trees give the same list."])

add(815,"Find the minimum number of bus rides to travel from source stop to target stop.",{"routes":[[1,2,7],[3,6,7]],"source":1,"target":6},2,
["Source equal to target needs zero buses.","A route can be ridden between any of its stops.","Return -1 when unreachable."],
"Build an explicit graph of bus routes by comparing route stop sets; BFS among routes containing source until reaching a route containing target.",
"Remember which routes serve each stop. Go outward one bus ride at a time, and add all stops of a route the first time it is taken.",
"O(B²L) worst-case connectivity construction, O(B²+S) storage; B buses, L maximum route length, S total stop occurrences.","O(S) expected time, O(S) map/visited space.",
'''
def numBusesToDestination(routes,source,target):
    from collections import deque
    if source==target:
        return 0
    sets=[set(route) for route in routes]
    graph=[[] for _ in routes]
    for left in range(len(routes)):
        for right in range(left+1,len(routes)):
            if sets[left]&sets[right]:
                graph[left].append(right)
                graph[right].append(left)
    starts=[index for index,route in enumerate(sets) if source in route]
    queue=deque((index,1) for index in starts)
    seen=set(starts)
    while queue:
        bus,rides=queue.popleft()
        if target in sets[bus]:
            return rides
        for neighbor in graph[bus]:
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor,rides+1))
    return -1
''','''
def numBusesToDestination(routes,source,target):
    from collections import deque
    if source==target:
        return 0
    stop_buses={}
    for bus,route in enumerate(routes):
        for stop in route:
            stop_buses.setdefault(stop,[]).append(bus)
    queue=deque([(source,0)])
    visited={source}
    used_buses=set()
    while queue:
        stop,rides=queue.popleft()
        if stop==target:
            return rides
        for bus in stop_buses.get(stop,[]):
            if bus in used_buses:
                continue
            used_buses.add(bus)
            for neighbor in routes[bus]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor,rides+1))
    return -1
''',[({"routes":[[1,2],[3,4]],"source":1,"target":4},-1),({"routes":[[1,2]],"source":1,"target":1},0)],["Why use each bus route only once?","The first time it is reached is with the fewest rides, so taking it again later cannot help."])

add(827,"Return largest island area achievable by changing at most one zero to one.",{"grid":[[1,0],[0,1]]},3,
["A grid already all ones can remain unchanged.","When joining neighbors, count each existing island only once."],
"Try flipping each zero, compute largest component by flood fill, and restore the cell.",
"Give every island a number and store its area. For each water cell, add 1 and the areas of the different islands next to it.",
"O(n⁴) worst-case time, O(n²) flood-fill storage.","O(n²) time and O(n²) labels/areas; n grid side.",
'''
def largestIsland(grid):
    n=len(grid)
    def largest():
        seen=set()
        best=0
        for row in range(n):
            for col in range(n):
                if grid[row][col]!=1 or (row,col) in seen:
                    continue
                stack=[(row,col)]
                seen.add((row,col))
                area=0
                while stack:
                    r,c=stack.pop()
                    area+=1
                    for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                        if 0<=nr<n and 0<=nc<n and grid[nr][nc]==1 and (nr,nc) not in seen:
                            seen.add((nr,nc))
                            stack.append((nr,nc))
                best=max(best,area)
        return best
    answer=largest()
    for row in range(n):
        for col in range(n):
            if grid[row][col]==0:
                grid[row][col]=1
                answer=max(answer,largest())
                grid[row][col]=0
    return answer
''','''
def largestIsland(grid):
    n=len(grid)
    labels=[[0]*n for _ in range(n)]
    areas={}
    island=0
    for row in range(n):
        for col in range(n):
            if grid[row][col]!=1 or labels[row][col]:
                continue
            island+=1
            labels[row][col]=island
            stack=[(row,col)]
            area=0
            while stack:
                r,c=stack.pop()
                area+=1
                for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                    if 0<=nr<n and 0<=nc<n and grid[nr][nc]==1 and not labels[nr][nc]:
                        labels[nr][nc]=island
                        stack.append((nr,nc))
            areas[island]=area
    best=max(areas.values(),default=0)
    for row in range(n):
        for col in range(n):
            if grid[row][col]==0:
                neighbors={labels[r][c] for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)) if 0<=r<n and 0<=c<n and labels[r][c]}
                best=max(best,1+sum(areas[i] for i in neighbors))
    return best
''',[({"grid":[[1,1],[1,1]]},4),({"grid":[[0]]},1)],["Why count each neighboring island only once?","The same island may touch the flipped cell on multiple sides; its area should be added only once."])

add(108,"Construct a height-balanced BST from a sorted array of unique values.",{"nums":[-10,-3,0,5,9]},[0,-10,5,None,-3,None,9],
["An empty array forms an empty tree.","Choose one consistent midpoint convention; different valid balanced BSTs are possible."],
"Recursively choose the middle value and create new slices for the left and right halves.",
"Pass inclusive index bounds into recursion, constructing nodes without copying subarrays.",
"O(n log n) time for slices, O(n) transient slice storage plus output.","O(n) time, O(log n) recursion excluding output.",
'''
def sortedArrayToBST(nums):
    if not nums:
        return None
    mid=(len(nums)-1)//2
    root=TreeNode(nums[mid])
    root.left=sortedArrayToBST(nums[:mid])
    root.right=sortedArrayToBST(nums[mid+1:])
    return root
''','''
def sortedArrayToBST(nums):
    def build(left,right):
        if left>right:
            return None
        mid=(left+right)//2
        root=TreeNode(nums[mid])
        root.left=build(left,mid-1)
        root.right=build(mid+1,right)
        return root
    return build(0,len(nums)-1)
''',[({"nums":[1,3]},[1,None,3]),({"nums":[]},[])],["Why choose the midpoint?","It splits the sorted interval into nearly equal smaller and larger halves, yielding both BST order and balanced height."])

add(111,"Find the minimum number of nodes from binary tree root to a leaf.",{"root":[3,9,20,None,None,15,7]},2,
["A missing child is not a leaf path.","Empty tree has depth zero."],
"Recursively compute minimum depths, taking the nonempty child's depth when the other is missing.",
"BFS level by level and return when the first leaf is dequeued.",
"O(n) time, O(h) recursive stack.","O(n) worst-case time, O(w) queue; may stop before visiting deeper nodes.",
'''
def minDepth(root):
    if not root:
        return 0
    left=minDepth(root.left)
    right=minDepth(root.right)
    if not root.left or not root.right:
        return 1+max(left,right)
    return 1+min(left,right)
''','''
def minDepth(root):
    from collections import deque
    if not root:
        return 0
    queue=deque([(root,1)])
    while queue:
        node,depth=queue.popleft()
        if not node.left and not node.right:
            return depth
        if node.left:queue.append((node.left,depth+1))
        if node.right:queue.append((node.right,depth+1))
''',[({"root":[2,None,3,None,4]},3),({"root":[]},0)],["Why can BFS return immediately at the first leaf?","All nodes at smaller depths were already processed."])

add(144,"Return the preorder (node, left, right) traversal of a binary tree.",{"root":[1,None,2,3]},[1,2,3],
["Empty tree returns an empty list.","Visit root before children."],
"Recursively concatenate root value and left/right traversal sequences.",
"Use a stack, visiting the popped node and pushing right before left so left is processed first.",
"O(nh) time for recursive list concatenation, O(h) call stack plus transient copies.","O(n) time, O(h) stack excluding output.",
'''
def preorderTraversal(root):
    if not root:
        return []
    return [root.val]+preorderTraversal(root.left)+preorderTraversal(root.right)
''','''
def preorderTraversal(root):
    answer=[]
    stack=[root] if root else []
    while stack:
        node=stack.pop()
        answer.append(node.val)
        if node.right:stack.append(node.right)
        if node.left:stack.append(node.left)
    return answer
''',[({"root":[]},[]),({"root":[1,2,3]},[1,2,3])],["Why push right before left?","A stack reverses insertion order; left must be popped first."])

add(145,"Return the postorder (left, right, node) traversal of a binary tree.",{"root":[1,None,2,3]},[3,2,1],
["Empty tree returns no values.","A node is visited after both children."],
"Recursively concatenate left result, right result and current value.",
"Use a stack to visit root-right-left by pushing left before right, then reverse the output to obtain left-right-root.",
"O(nh) time due to concatenation; O(h) recursion plus transient lists.","O(n) time, O(h) stack excluding output.",
'''
def postorderTraversal(root):
    if not root:
        return []
    return postorderTraversal(root.left)+postorderTraversal(root.right)+[root.val]
''','''
def postorderTraversal(root):
    answer=[]
    stack=[root] if root else []
    while stack:
        node=stack.pop()
        answer.append(node.val)
        if node.left:stack.append(node.left)
        if node.right:stack.append(node.right)
    answer.reverse()
    return answer
''',[({"root":[]},[]),({"root":[1,2,3]},[2,3,1])],["Why reverse root-right-left?","Reversing the entire sequence yields left-right-root at every subtree."])

add(257,"Return all root-to-leaf paths formatted with arrows between values.",{"root":[1,2,3,None,5]},["1->2->5","1->3"],
["Paths must terminate at a leaf.","Single node yields one path."],
"Copy a string prefix at each recursion step and save it at leaves.",
"Reuse a list of path values and join only when a leaf is reached; pop on return.",
"O(nh) character-copy time, O(h²) transient prefixes for bounded-width values.","O(n+P·h) time including path output, O(h) auxiliary path and recursion; P leaves.",
'''
def binaryTreePaths(root):
    answer=[]
    def visit(node,path):
        if not node:
            return
        path=path+"->"+str(node.val) if path else str(node.val)
        if not node.left and not node.right:
            answer.append(path)
        visit(node.left,path)
        visit(node.right,path)
    visit(root,"")
    return answer
''','''
def binaryTreePaths(root):
    answer=[]
    path=[]
    def visit(node):
        if not node:
            return
        path.append(str(node.val))
        if not node.left and not node.right:
            answer.append("->".join(path))
        visit(node.left)
        visit(node.right)
        path.pop()
    visit(root)
    return answer
''',[({"root":[1]},["1"])],["Why pop after visiting both children?","The shared path must reflect the parent prefix before entering the next sibling subtree."])

add(1971,"Determine whether an undirected graph contains a path between source and destination.",{"n":3,"edges":[[0,1],[1,2],[2,0]],"source":0,"destination":2},True,
["Source equal to destination is reachable.","Graph may be disconnected."],
"Grow a reachable set by repeatedly scanning edges until it stops changing or destination is reached.",
"Create adjacency lists and traverse from source with DFS, marking each discovered vertex.",
"O(VE) time for repeated scans, O(V) reachable storage.","O(V+E) time and space.",
'''
def validPath(n,edges,source,destination):
    reached={source}
    changed=True
    while changed:
        changed=False
        for a,b in edges:
            if (a in reached)!=(b in reached):
                reached.update((a,b))
                changed=True
        if destination in reached:
            return True
    return False
''','''
def validPath(n,edges,source,destination):
    graph=[[] for _ in range(n)]
    for a,b in edges:
        graph[a].append(b)
        graph[b].append(a)
    stack=[source]
    visited={source}
    while stack:
        node=stack.pop()
        if node==destination:
            return True
        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                stack.append(neighbor)
    return False
''',[({"n":6,"edges":[[0,1],[0,2],[3,5],[5,4],[4,3]],"source":0,"destination":5},False),({"n":1,"edges":[],"source":0,"destination":0},True)],["Why keep visited even if only one destination is sought?","Cycles could otherwise cause unlimited revisits."])

add(437,"Count downward paths whose node values sum to targetSum; paths may start and end anywhere.",{"root":[10,5,-3,3,2,None,11,3,-2,None,1],"targetSum":8},3,
["Paths follow parent-to-child edges only.","Negative and zero values are allowed."],
"From every node, traverse downward and count every continuation with the required sum.",
"Maintain prefix-sum frequencies along the current root-to-node path. A prior prefix equal to current-target identifies a matching downward path.",
"O(nh) time, O(h) stack.","O(n) expected time, O(h) prefix frequency and stack.",
'''
def pathSum(root,targetSum):
    def count(node,remaining):
        if not node:
            return 0
        remaining-=node.val
        return int(remaining==0)+count(node.left,remaining)+count(node.right,remaining)
    def search(node):
        if not node:
            return 0
        return count(node,targetSum)+search(node.left)+search(node.right)
    return search(root)
''','''
def pathSum(root,targetSum):
    counts={0:1}
    def visit(node,total):
        if not node:
            return 0
        total+=node.val
        answer=counts.get(total-targetSum,0)
        counts[total]=counts.get(total,0)+1
        answer+=visit(node.left,total)+visit(node.right,total)
        counts[total]-=1
        if counts[total]==0:
            del counts[total]
        return answer
    return visit(root,0)
''',[({"root":[1,-1,0],"targetSum":0},2),({"root":[],"targetSum":0},0)],["Why remove the current prefix after recursively exploring children?","A prefix from one branch must not match a path in a sibling branch."])

add(450,"Delete a key from a binary search tree while preserving strict ordering.",{"root":[5,3,6,2,4,None,7],"key":3},[5,4,6,2,None,None,7],
["Key may be absent.","Deleting a node with no children or one child is straightforward.","Two-child deletion can use the inorder successor."],
"Search both subtrees without exploiting order until target is found, then apply structural deletion using the successor.",
"Follow only the BST comparison direction. For two children, copy the smallest value of the right subtree and delete that successor.",
"O(n) time, O(h) recursion.","O(h) time, O(h) recursion; h height.",
'''
def deleteNode(root,key):
    if not root:
        return None
    if root.val!=key:
        root.left=deleteNode(root.left,key)
        root.right=deleteNode(root.right,key)
        return root
    if not root.left:
        return root.right
    if not root.right:
        return root.left
    successor=root.right
    while successor.left:
        successor=successor.left
    root.val=successor.val
    root.right=deleteNode(root.right,successor.val)
    return root
''','''
def deleteNode(root,key):
    if not root:
        return None
    if key<root.val:
        root.left=deleteNode(root.left,key)
    elif key>root.val:
        root.right=deleteNode(root.right,key)
    else:
        if not root.left:
            return root.right
        if not root.right:
            return root.left
        successor=root.right
        while successor.left:
            successor=successor.left
        root.val=successor.val
        root.right=deleteNode(root.right,successor.val)
    return root
''',[({"root":[2,1,3],"key":2},[3,1]),({"root":[],"key":0},[])],["Why choose the smallest node of the right subtree?","Its value is greater than everything in the left subtree and no greater than any remaining right-subtree value."])

add(1584,"Connect all points with minimum total Manhattan edge cost.",{"points":[[0,0],[2,2],[3,10],[5,2],[7,0]]},20,
["Every pair can be connected.","The minimum spanning tree uses exactly n−1 edges."],
"Build all pairwise weighted edges, sort and use Kruskal with DSU to choose cheapest cycle-free edges.",
"Use dense Prim: maintain each outside point's smallest connection cost to the existing tree; repeatedly add the closest one and update costs.",
"O(n² log n) time, O(n²) edge space.","O(n²) time, O(n) auxiliary space.",
'''
def minCostConnectPoints(points):
    n=len(points)
    edges=[]
    for a in range(n):
        for b in range(a+1,n):
            cost=abs(points[a][0]-points[b][0])+abs(points[a][1]-points[b][1])
            edges.append((cost,a,b))
    edges.sort()
    parent=list(range(n))
    def find(node):
        while node!=parent[node]:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node
    total=used=0
    for cost,a,b in edges:
        root_a,root_b=find(a),find(b)
        if root_a!=root_b:
            parent[root_b]=root_a
            total+=cost
            used+=1
            if used==n-1:
                break
    return total
''','''
def minCostConnectPoints(points):
    n=len(points)
    cost=[float("inf")]*n
    cost[0]=0
    used=set()
    total=0
    for _ in range(n):
        node=min((i for i in range(n) if i not in used),key=lambda i:cost[i])
        used.add(node)
        total+=cost[node]
        for neighbor in range(n):
            if neighbor not in used:
                distance=abs(points[node][0]-points[neighbor][0])+abs(points[node][1]-points[neighbor][1])
                cost[neighbor]=min(cost[neighbor],distance)
    return total
''',[({"points":[[3,12],[-2,5],[-4,1]]},18),({"points":[[0,0]]},0)],["Why is the minimum edge across the tree/outside cut safe?","The cut property guarantees a minimum spanning tree containing a cheapest crossing edge."])

add(116,"Populate each perfect binary tree node's next pointer to the node directly to its right on the same level.",{"root":[1,2,3,4,5,6,7]},[1,"#",2,3,"#",4,5,6,7,"#"],
["The tree is perfect: every internal node has two children.","Rightmost nodes have next=null."],
"Use BFS with a queue. Link each node to the next node within its layer.",
"Walk levels using already-created next links; connect sibling children and bridge to the next parent's left child.",
"O(n) time, O(w) queue space.","O(n) time, O(1) extra space.",
'''
def connect(root):
    from collections import deque
    if not root:
        return None
    queue=deque([root])
    while queue:
        previous=None
        for _ in range(len(queue)):
            node=queue.popleft()
            if previous:
                previous.next=node
            previous=node
            if node.left:queue.append(node.left)
            if node.right:queue.append(node.right)
        previous.next=None
    return root
''','''
def connect(root):
    level=root
    while level and level.left:
        node=level
        while node:
            node.left.next=node.right
            if node.next:
                node.right.next=node.next.left
            node=node.next
        level=level.left
    return root
''',[({"root":[]},[]),({"root":[1]},[1,"#"])],["How does the perfect-tree assumption help?","Every internal parent has both children, so crossing next links can directly connect the next parent’s left child."])

add(129,"Sum the decimal numbers represented by every root-to-leaf digit path.",{"root":[1,2,3]},25,
["Each node value is a digit from 0 through 9.","Only complete root-to-leaf paths contribute."],
"Build a digit string for each branch and convert it to an integer at leaves.",
"Carry the numeric prefix; extending by a digit means prefix*10+digit. Sum recursively at leaves.",
"O(nh) worst-case string-copy/conversion time, O(h²) temporary prefix storage.","O(n) arithmetic operations, O(h) recursion stack (bounded integer values).",
'''
def sumNumbers(root):
    def visit(node,path):
        if not node:
            return 0
        path+=str(node.val)
        if not node.left and not node.right:
            return int(path)
        return visit(node.left,path)+visit(node.right,path)
    return visit(root,"")
''','''
def sumNumbers(root):
    def visit(node,total):
        if not node:
            return 0
        total=total*10+node.val
        if not node.left and not node.right:
            return total
        return visit(node.left,total)+visit(node.right,total)
    return visit(root,0)
''',[({"root":[4,9,0,5,1]},1026),({"root":[0]},0)],["Why multiply prefix by ten before adding the digit?","This shifts all existing digits one decimal place and appends the new digit in the ones place."])

add(337,"Maximize values robbed from a binary tree without robbing directly connected parent and child nodes.",{"root":[3,2,3,None,3,None,1]},7,
["Skipping one node does not force skipping grandchildren.","Choose independently across disjoint subtrees."],
"For each node compare robbing it plus grandchildren versus skipping it plus both children; recursively recompute overlapping decisions.",
"Postorder tree DP returns two values: rob current, skip current. Combine child states in constant time per node.",
"O(2^n) loose exponential time, O(h) recursion.","O(n) time, O(h) recursion stack.",
'''
def rob(root):
    if not root:
        return 0
    take=root.val
    if root.left:
        take+=rob(root.left.left)+rob(root.left.right)
    if root.right:
        take+=rob(root.right.left)+rob(root.right.right)
    skip=rob(root.left)+rob(root.right)
    return max(take,skip)
''','''
def rob(root):
    def visit(node):
        if not node:
            return 0,0
        left_take,left_skip=visit(node.left)
        right_take,right_skip=visit(node.right)
        take=node.val+left_skip+right_skip
        skip=max(left_take,left_skip)+max(right_take,right_skip)
        return take,skip
    return max(visit(root))
''',[({"root":[3,4,5,1,3,None,1]},9),({"root":[1]},1)],["Why return two values instead of the best alone?","The parent may rob itself, in which case each child must supply its skip state."])

add(701,"Insert a new unique value as a leaf in a binary search tree.",{"root":[4,2,7,1,3],"val":5},[4,2,7,1,3,5],
["Insertion into an empty tree creates the root.","Existing nodes need not be rearranged."],
"Recursively descend according to BST comparisons, creating the node at the first empty child.",
"Iteratively walk the search path and attach the new node when the required child is null, avoiding recursion.",
"O(h) time, O(h) call stack.","O(h) time, O(1) extra space.",
'''
def insertIntoBST(root,val):
    if not root:
        return TreeNode(val)
    if val<root.val:
        root.left=insertIntoBST(root.left,val)
    else:
        root.right=insertIntoBST(root.right,val)
    return root
''','''
def insertIntoBST(root,val):
    if not root:
        return TreeNode(val)
    node=root
    while True:
        if val<node.val:
            if not node.left:
                node.left=TreeNode(val)
                break
            node=node.left
        else:
            if not node.right:
                node.right=TreeNode(val)
                break
            node=node.right
    return root
''',[({"root":[],"val":5},[5]),({"root":[2],"val":1},[2,1])],["Why does insertion preserve BST ordering?","At each ancestor the comparison restricts the new value to the proper subtree interval."])

add(310,"Return roots of an undirected tree that minimize its height.",{"n":4,"edges":[[1,0],[1,2],[1,3]]},[1],
["A tree has one or two centers.","A single vertex is its own center."],
"Run BFS from every vertex and measure maximum distance, then keep all roots with minimum height.",
"Peel all current degree-one leaves in layers until at most two vertices remain. These are the centers.",
"O(n²) time, O(n) space for tree adjacency and BFS.","O(n) time, O(n) adjacency and queue.",
'''
def findMinHeightTrees(n,edges):
    from collections import deque
    graph=[[] for _ in range(n)]
    for a,b in edges:
        graph[a].append(b)
        graph[b].append(a)
    heights=[]
    for start in range(n):
        queue=deque([(start,0)])
        seen={start}
        height=0
        while queue:
            node,depth=queue.popleft()
            height=max(height,depth)
            for neighbor in graph[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append((neighbor,depth+1))
        heights.append(height)
    return [node for node in range(n) if heights[node]==min(heights)]
''','''
def findMinHeightTrees(n,edges):
    from collections import deque
    if n==1:
        return [0]
    graph=[[] for _ in range(n)]
    degree=[0]*n
    for a,b in edges:
        graph[a].append(b)
        graph[b].append(a)
        degree[a]+=1
        degree[b]+=1
    leaves=deque(i for i in range(n) if degree[i]==1)
    remaining=n
    while remaining>2:
        layer=len(leaves)
        remaining-=layer
        for _ in range(layer):
            leaf=leaves.popleft()
            for neighbor in graph[leaf]:
                degree[neighbor]-=1
                if degree[neighbor]==1:
                    leaves.append(neighbor)
    return sorted(leaves)
''',[({"n":1,"edges":[]},[0]),({"n":6,"edges":[[3,0],[3,1],[3,2],[3,4],[5,4]]},[3,4])],["Why peel leaves?","Any minimum-height root is a center of the longest path; deleting all leaves shrinks both ends while preserving the center."])

add(752,"Find the fewest wheel turns from 0000 to target without entering any deadend, or -1.",{"deadends":["0001"],"target":"0011"},2,
["Each of four digits wraps between 0 and 9.","A dead start is impossible."],
"Run BFS from 0000, generating all eight one-wheel neighbors each step.",
"Use bidirectional BFS, expanding the smaller frontier and stopping when the two searches meet.",
"O(10⁴·8) time and O(10⁴) space.","O(10⁴·8) worst-case time and O(10⁴) space; smaller practical expanded frontier.",
'''
def openLock(deadends,target):
    from collections import deque
    blocked=set(deadends)
    if "0000" in blocked:
        return -1
    queue=deque([("0000",0)])
    seen={"0000"}
    while queue:
        code,turns=queue.popleft()
        if code==target:
            return turns
        for index in range(4):
            for delta in (-1,1):
                candidate=code[:index]+str((int(code[index])+delta)%10)+code[index+1:]
                if candidate not in seen and candidate not in blocked:
                    seen.add(candidate)
                    queue.append((candidate,turns+1))
    return -1
''','''
def openLock(deadends,target):
    blocked=set(deadends)
    if "0000" in blocked or target in blocked:
        return -1
    front={"0000"}
    back={target}
    visited_front=set(front)
    visited_back=set(back)
    turns=0
    while front and back:
        if front&back:
            return turns
        if len(front)>len(back):
            front,back=back,front
            visited_front,visited_back=visited_back,visited_front
        following=set()
        for code in front:
            for index in range(4):
                for delta in (-1,1):
                    candidate=code[:index]+str((int(code[index])+delta)%10)+code[index+1:]
                    if candidate in blocked or candidate in visited_front:
                        continue
                    if candidate in visited_back:
                        return turns+1
                    following.add(candidate)
                    visited_front.add(candidate)
        front=following
        turns+=1
    return -1
''',[({"deadends":["8888"],"target":"0009"},1),({"deadends":["0000"],"target":"8888"},-1),({"deadends":[],"target":"0000"},0)],["Why expand the smaller frontier?","It reduces the number of states expanded while still exploring each side in BFS layers."])

add(797,"Return all directed paths from vertex 0 to vertex n−1 in a DAG.",{"graph":[[1,2],[3],[3],[]]},[[0,1,3],[0,2,3]],
["The graph is acyclic.","Different paths may share suffixes."],
"Recursively build a new path list for each branch and store it upon reaching destination.",
"Reuse a single path using append/pop to avoid copying every prefix; copy only completed paths.",
"O(P·n²+V+E) loose path-copy time, O(n²) transient path storage; P output paths.","O(P·n+S) time for path search and output, S visited path-prefix edges; O(n) auxiliary stack.",
'''
def allPathsSourceTarget(graph):
    answer=[]
    def visit(node,path):
        path=path+[node]
        if node==len(graph)-1:
            answer.append(path)
            return
        for neighbor in graph[node]:
            visit(neighbor,path)
    visit(0,[])
    return answer
''','''
def allPathsSourceTarget(graph):
    answer=[]
    path=[0]
    def visit(node):
        if node==len(graph)-1:
            answer.append(path[:])
            return
        for neighbor in graph[node]:
            path.append(neighbor)
            visit(neighbor)
            path.pop()
    visit(0)
    return answer
''',[({"graph":[[1],[]]},[[0,1]])],["Why do we not globally mark a vertex visited?","Different paths may reach the same node, and each distinct prefix must generate its valid suffix paths."])

add(947,"Maximize removable stones when a stone can be removed if another stone shares its row or column.",{"stones":[[0,0],[0,1],[1,0],[1,2],[2,1],[2,2]]},5,
["Every connected component must leave at least one stone.","Sharing a row or column connects two stones."],
"Build a graph comparing every pair of stones, count connected components, and return stones minus components.",
"Union stone indices using maps from row/column to previously encountered index, so each stone needs at most two unions.",
"O(n²) time and O(n²) adjacency storage.","O(n α(n)) expected time, O(n) maps and DSU.",
'''
def removeStones(stones):
    n=len(stones)
    graph=[[] for _ in stones]
    for a in range(n):
        for b in range(a+1,n):
            if stones[a][0]==stones[b][0] or stones[a][1]==stones[b][1]:
                graph[a].append(b)
                graph[b].append(a)
    seen=set()
    components=0
    for start in range(n):
        if start in seen:
            continue
        components+=1
        stack=[start]
        seen.add(start)
        while stack:
            node=stack.pop()
            for neighbor in graph[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
    return n-components
''','''
def removeStones(stones):
    n=len(stones)
    parent=list(range(n))
    size=[1]*n
    components=n
    row_owner={}
    col_owner={}
    def find(node):
        while node!=parent[node]:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node
    def union(a,b):
        nonlocal components
        a,b=find(a),find(b)
        if a==b:return
        if size[a]<size[b]:a,b=b,a
        parent[b]=a
        size[a]+=size[b]
        components-=1
    for index,(row,col) in enumerate(stones):
        if row in row_owner:union(index,row_owner[row])
        else:row_owner[row]=index
        if col in col_owner:union(index,col_owner[col])
        else:col_owner[col]=index
    return n-components
''',[({"stones":[[0,0]]},0),({"stones":[[0,0],[1,1]]},0)],["Why is one stone per component sufficient?","Choose a spanning tree in the component and repeatedly remove its leaves; each removed stone shares a connection with a remaining parent."])

add(1319,"Find minimum cable moves needed to connect all computers, or -1 if too few cables exist.",{"n":4,"connections":[[0,1],[0,2],[1,2]]},1,
["At least n−1 cables are necessary.","A redundant cycle edge can be reused to connect components."],
"Repeatedly grow components by scanning cable endpoints. Count components after verifying cable count.",
"Use DSU to merge cable endpoints, maintain component count, and return count−1 when at least n−1 cables exist.",
"O(VE) time, O(V) component storage.","O(E α(V)) amortized time, O(V) parent/size.",
'''
def makeConnected(n,connections):
    if len(connections)<n-1:
        return -1
    remaining=set(range(n))
    components=0
    while remaining:
        component={remaining.pop()}
        components+=1
        changed=True
        while changed:
            changed=False
            for a,b in connections:
                if a in component and b in remaining:
                    remaining.remove(b);component.add(b);changed=True
                elif b in component and a in remaining:
                    remaining.remove(a);component.add(a);changed=True
    return components-1
''','''
def makeConnected(n,connections):
    if len(connections)<n-1:
        return -1
    parent=list(range(n))
    size=[1]*n
    components=n
    def find(node):
        while node!=parent[node]:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node
    for a,b in connections:
        root_a,root_b=find(a),find(b)
        if root_a!=root_b:
            if size[root_a]<size[root_b]:
                root_a,root_b=root_b,root_a
            parent[root_b]=root_a
            size[root_a]+=size[root_b]
            components-=1
    return components-1
''',[({"n":6,"connections":[[0,1],[0,2],[0,3],[1,2]]},-1),({"n":1,"connections":[]},0)],["Why are components−1 cable moves enough?","Each moved redundant cable joins two separate components, decreasing their number by one."])

add(332,"Reconstruct the lexicographically smallest itinerary starting at JFK using every directed ticket once.",{"tickets":[["MUC","LHR"],["JFK","MUC"],["SFO","SJC"],["LHR","SFO"]]},["JFK","MUC","LHR","SFO","SJC"],
["Duplicate tickets are separate edges.","A complete itinerary is guaranteed.","Lexicographic order is among complete routes only."],
"Sort candidate ticket indices, DFS using unused edges, and return the first complete itinerary.",
"Use Hierholzer's algorithm with per-airport reverse-sorted destination lists. Pop smallest available edge; append airport only when no outgoing tickets remain, then reverse.",
"O(E!·E) loose worst-case backtracking time, O(E) path/used.","O(E log E) sorting time, O(E) adjacency and path.",
'''
def findItinerary(tickets):
    ordered=sorted(tickets)
    used=[False]*len(tickets)
    path=["JFK"]
    def visit(airport):
        if len(path)==len(tickets)+1:
            return True
        for index,(source,target) in enumerate(ordered):
            if not used[index] and source==airport:
                used[index]=True
                path.append(target)
                if visit(target):
                    return True
                path.pop()
                used[index]=False
        return False
    visit("JFK")
    return path
''','''
def findItinerary(tickets):
    graph={}
    for source,target in sorted(tickets,reverse=True):
        graph.setdefault(source,[]).append(target)
    stack=["JFK"]
    route=[]
    while stack:
        airport=stack[-1]
        if graph.get(airport):
            stack.append(graph[airport].pop())
        else:
            route.append(stack.pop())
    return route[::-1]
''',[({"tickets":[["JFK","KUL"],["JFK","NRT"],["NRT","JFK"]]},["JFK","NRT","JFK","KUL"])],["Why append airports on dead ends rather than immediately?","A dead end belongs at the end of the remaining Euler trail; backtracking splices other unused edge circuits before it."])

add(1293,"Find the shortest four-directional grid path from top-left to bottom-right with up to k obstacle eliminations.",{"grid":[[0,0,0],[1,1,0],[0,0,0],[0,1,1],[0,0,0]],"k":1},6,
["The start and destination are empty.","Reaching the same cell with more remaining eliminations can improve future options."],
"BFS over full states (row,col,remaining) and retain every distinct state.",
"BFS with dominance pruning: for each cell track the maximum remaining budget encountered; discard new states with no greater remaining budget.",
"O(RC(k+1)) time and space.","O(RC(k+1)) worst-case time, O(RC) dominance table plus O(RC(k+1)) worst-case queue; fewer practical states.",
'''
def shortestPath(grid,k):
    from collections import deque
    rows,cols=len(grid),len(grid[0])
    queue=deque([(0,0,k,0)])
    visited={(0,0,k)}
    while queue:
        row,col,remaining,steps=queue.popleft()
        if (row,col)==(rows-1,cols-1):
            return steps
        for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)):
            if 0<=r<rows and 0<=c<cols:
                left=remaining-grid[r][c]
                if left>=0 and (r,c,left) not in visited:
                    visited.add((r,c,left))
                    queue.append((r,c,left,steps+1))
    return -1
''','''
def shortestPath(grid,k):
    from collections import deque
    rows,cols=len(grid),len(grid[0])
    best=[[-1]*cols for _ in range(rows)]
    best[0][0]=k
    queue=deque([(0,0,k,0)])
    while queue:
        row,col,remaining,steps=queue.popleft()
        if (row,col)==(rows-1,cols-1):
            return steps
        for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)):
            if 0<=r<rows and 0<=c<cols:
                left=remaining-grid[r][c]
                if left>=0 and left>best[r][c]:
                    best[r][c]=left
                    queue.append((r,c,left,steps+1))
    return -1
''',[({"grid":[[0,1,1],[1,1,1],[1,0,0]],"k":1},-1),({"grid":[[0]],"k":0},0)],["Why is a previously seen cell with at least as much remaining budget dominant?","BFS reached it no later, and its remaining budget can support every future route the new state could take."])

add(222,"Count nodes in a complete binary tree, whose last level is filled left to right.",{"root":[1,2,3,4,5,6]},6,
["A complete tree need not be perfect.","Empty tree has zero nodes."],
"Visit every node and sum counts of its children plus one.",
"Measure leftmost and rightmost heights. Equal heights prove a perfect subtree and its node count is 2^h−1; otherwise recurse into both subtrees.",
"O(n) time, O(h) recursion.","O(log² n) time, O(log n) recursion for complete trees.",
'''
def countNodes(root):
    if not root:
        return 0
    return 1+countNodes(root.left)+countNodes(root.right)
''','''
def countNodes(root):
    if not root:
        return 0
    left_height=right_height=0
    left=right=root
    while left:
        left_height+=1
        left=left.left
    while right:
        right_height+=1
        right=right.right
    if left_height==right_height:
        return (1<<left_height)-1
    return 1+countNodes(root.left)+countNodes(root.right)
''',[({"root":[]},0),({"root":[1,2,3]},3)],["Why does equal extreme height imply perfection here?","Completeness fills last-level positions from the left; reaching the rightmost position proves no missing positions."])

add(404,"Sum values of leaves that are a left child of their parent.",{"root":[3,9,20,None,None,15,7]},24,
["Root alone is not a left leaf.","Only childless nodes qualify."],
"Traverse all nodes and collect each qualifying left-child leaf into a list, then sum it.",
"Recursive DFS carries whether the current node is a left child; a leaf contributes only if the flag is true.",
"O(n) time, O(n) leaf collection plus O(h) traversal.","O(n) time, O(h) recursion stack.",
'''
def sumOfLeftLeaves(root):
    leaves=[]
    stack=[root] if root else []
    while stack:
        node=stack.pop()
        if node.left:
            if not node.left.left and not node.left.right:
                leaves.append(node.left.val)
            stack.append(node.left)
        if node.right:stack.append(node.right)
    return sum(leaves)
''','''
def sumOfLeftLeaves(root):
    def visit(node,is_left):
        if not node:
            return 0
        if not node.left and not node.right:
            return node.val if is_left else 0
        return visit(node.left,True)+visit(node.right,False)
    return visit(root,False)
''',[({"root":[1]},0),({"root":[1,2,3]},2)],["Why use a flag rather than inspecting the node's position after reaching it?","The child relation belongs to the parent, so passing the flag retains that information locally."])

add(501,"Return all most frequent values in a BST that may contain duplicates.",{"root":[1,None,2,2]},[2],
["Several values can tie for maximum frequency.","Equal values occur consecutively in inorder traversal."],
"Traverse all nodes and build a frequency map, then return all keys with maximal count.",
"Read inorder values while tracking current run length, previous value, and best run; reset answers on a new maximum and append on ties.",
"O(n) expected time, O(n) frequency map plus O(h) stack.","O(n) time, O(h) recursion excluding result; constant run counters.",
'''
def findMode(root):
    counts={}
    def visit(node):
        if not node:
            return
        counts[node.val]=counts.get(node.val,0)+1
        visit(node.left)
        visit(node.right)
    visit(root)
    best=max(counts.values())
    return sorted(value for value,count in counts.items() if count==best)
''','''
def findMode(root):
    answer=[]
    previous=None
    run=best=0
    def visit(node):
        nonlocal previous,run,best,answer
        if not node:
            return
        visit(node.left)
        run=run+1 if previous==node.val else 1
        previous=node.val
        if run>best:
            best=run
            answer=[node.val]
        elif run==best:
            answer.append(node.val)
        visit(node.right)
    visit(root)
    return answer
''',[({"root":[0]},[0]),({"root":[2,1,3]},[1,2,3])],["Why does inorder produce frequency runs?","BST ordering ensures equal values are contiguous in the sorted value sequence."])

add(530,"Find the minimum absolute difference between any two distinct nodes in a BST.",{"root":[4,2,6,1,3]},1,
["At least two nodes exist.","The closest pair must be consecutive in sorted order."],
"Collect all node values and compare every pair.",
"Traverse inorder, compare each value to its previous sorted value, and keep the smallest difference.",
"O(n²) time, O(n) collection.","O(n) time, O(h) recursion and constant counters.",
'''
def getMinimumDifference(root):
    values=[]
    stack=[root]
    while stack:
        node=stack.pop()
        values.append(node.val)
        if node.left:stack.append(node.left)
        if node.right:stack.append(node.right)
    best=float("inf")
    for left in range(len(values)):
        for right in range(left+1,len(values)):
            best=min(best,abs(values[left]-values[right]))
    return best
''','''
def getMinimumDifference(root):
    previous=None
    best=float("inf")
    def visit(node):
        nonlocal previous,best
        if not node:return
        visit(node.left)
        if previous is not None:
            best=min(best,node.val-previous)
        previous=node.val
        visit(node.right)
    visit(root)
    return best
''',[({"root":[1,0,48,None,None,12,49]},1)],["Why need only compare adjacent sorted values?","The difference between nonadjacent values is a sum of nonnegative adjacent gaps and cannot be smaller than all of them."])

add(617,"Merge two binary trees by summing overlapping nodes and retaining nonoverlapping branches.",{"root1":[1,3,2,5],"root2":[2,1,3,None,4,None,7]},[3,4,5,5,4,None,7],
["Either root may be empty.","Missing nodes contribute zero."],
"Allocate a completely new tree, recursively summing values of corresponding nodes.",
"Merge into the first tree in place; if one branch is absent return the other directly, otherwise add values and recurse.",
"O(n+m) time and O(n+m) new node storage.","O(min(n,m)) overlapping processing plus boundary calls, O(h) recursion; h overlap depth. Reuses input branches.",
'''
def mergeTrees(root1,root2):
    if not root1 and not root2:
        return None
    result=TreeNode((root1.val if root1 else 0)+(root2.val if root2 else 0))
    result.left=mergeTrees(root1.left if root1 else None,root2.left if root2 else None)
    result.right=mergeTrees(root1.right if root1 else None,root2.right if root2 else None)
    return result
''','''
def mergeTrees(root1,root2):
    if not root1:return root2
    if not root2:return root1
    root1.val+=root2.val
    root1.left=mergeTrees(root1.left,root2.left)
    root1.right=mergeTrees(root1.right,root2.right)
    return root1
''',[({"root1":[1],"root2":[1,2]},[2,2]),({"root1":[],"root2":[2]},[2])],["When is reusing a branch valid?","When its counterpart is empty, the entire branch remains unchanged in the merged result."])

add(653,"Determine whether two distinct nodes in a BST sum to k.",{"root":[5,3,6,2,4,None,7],"k":9},True,
["The same node cannot be used twice.","Values may be negative."],
"Collect all values and try every distinct pair.",
"Use DFS with a hash set of earlier values; check k minus current before inserting current.",
"O(n²) time, O(n) collected values.","O(n) expected time, O(n) hash set plus O(h) stack.",
'''
def findTarget(root,k):
    values=[]
    stack=[root] if root else []
    while stack:
        node=stack.pop()
        values.append(node.val)
        if node.left:stack.append(node.left)
        if node.right:stack.append(node.right)
    for left in range(len(values)):
        for right in range(left+1,len(values)):
            if values[left]+values[right]==k:
                return True
    return False
''','''
def findTarget(root,k):
    seen=set()
    stack=[root] if root else []
    while stack:
        node=stack.pop()
        complement=k-node.val
        if complement in seen:
            return True
        seen.add(node.val)
        if node.left:stack.append(node.left)
        if node.right:stack.append(node.right)
    return False
''',[({"root":[5,3,6,2,4,None,7],"k":28},False),({"root":[1],"k":2},False)],["Why check complement before inserting?","It prevents the current node from matching itself."])

add(700,"Find the node containing val in a BST and return the subtree rooted at that node.",{"root":[4,2,7,1,3],"val":2},[2,1,3],
["Missing value returns null.","A matching node may be the root."],
"Run ordinary DFS ignoring the BST ordering, stopping when a value matches.",
"At each node, compare val with node value; follow only left or right as dictated by BST order.",
"O(n) time, O(h) DFS stack.","O(h) time, O(1) iterative space.",
'''
def searchBST(root,val):
    stack=[root] if root else []
    while stack:
        node=stack.pop()
        if node.val==val:
            return node
        if node.right:stack.append(node.right)
        if node.left:stack.append(node.left)
    return None
''','''
def searchBST(root,val):
    node=root
    while node:
        if node.val==val:
            return node
        node=node.left if val<node.val else node.right
    return None
''',[({"root":[4,2,7,1,3],"val":5},[]),({"root":[1],"val":1},[1])],["Why discard the other subtree?","BST value ranges guarantee the target cannot occur in the wrong branch."])

add(106,"Reconstruct a tree from unique-value inorder and postorder traversals.",{"inorder":[9,3,15,20,7],"postorder":[9,15,7,20,3]},[3,9,20,None,None,15,7],
["Postorder ends with root.","Inorder splits left and right subtrees."],
"Use last postorder value as root, locate it in inorder, recursively slice traversals for child subtrees.",
"Map inorder positions and consume postorder backward, building right before left with index bounds.",
"O(n²) worst-case slicing/search time and transient copies.","O(n) time, O(n) map and O(h) recursion.",
'''
def buildTree(inorder,postorder):
    if not inorder:
        return None
    value=postorder[-1]
    split=inorder.index(value)
    root=TreeNode(value)
    root.left=buildTree(inorder[:split],postorder[:split])
    root.right=buildTree(inorder[split+1:],postorder[split:-1])
    return root
''','''
def buildTree(inorder,postorder):
    positions={value:index for index,value in enumerate(inorder)}
    cursor=len(postorder)-1
    def build(left,right):
        nonlocal cursor
        if left>right:return None
        value=postorder[cursor]
        cursor-=1
        split=positions[value]
        root=TreeNode(value)
        root.right=build(split+1,right)
        root.left=build(left,split-1)
        return root
    return build(0,len(inorder)-1)
''',[({"inorder":[-1],"postorder":[-1]},[-1]),({"inorder":[2,1],"postorder":[2,1]},[1,2])],["Why build the right subtree first when reading backwards?","Reversed postorder is root, right, left."])

add(449,"Serialize and deserialize a BST compactly while preserving its shape.",{"root":[2,1,3]},[2,1,3],
["Strict BST ordering allows omission of null markers.","An empty tree must round-trip."],
"Serialize preorder with null markers like a generic binary tree, then reconstruct token-by-token.",
"Serialize only preorder values. Reconstruct with a shared cursor and exclusive BST bounds, consuming a value only if it fits the current subtree.",
"O(n) time, O(n) tokens plus O(h) stack.","O(n) time, O(n) values plus O(h) recursion; uses fewer tokens for strict BSTs.",
'''
def roundTrip(root):
    tokens=[]
    def encode(node):
        if not node:
            tokens.append("#")
            return
        tokens.append(str(node.val))
        encode(node.left)
        encode(node.right)
    encode(root)
    iterator=iter(tokens)
    def decode():
        token=next(iterator)
        if token=="#":return None
        node=TreeNode(int(token))
        node.left=decode()
        node.right=decode()
        return node
    return decode()
''','''
def roundTrip(root):
    values=[]
    def encode(node):
        if node:
            values.append(node.val)
            encode(node.left)
            encode(node.right)
    encode(root)
    cursor=0
    def decode(lower,upper):
        nonlocal cursor
        if cursor==len(values) or not lower<values[cursor]<upper:
            return None
        value=values[cursor]
        cursor+=1
        node=TreeNode(value)
        node.left=decode(lower,value)
        node.right=decode(value,upper)
        return node
    return decode(-float("inf"),float("inf"))
''',[({"root":[]},[]),({"root":[4,2,6,1,3,5,7]},[4,2,6,1,3,5,7])],["Why can null markers be omitted for a BST?","The exclusive value bounds determine whether the next preorder value belongs to the current subtree."])

add(515,"Return the largest node value on every binary tree level.",{"root":[1,3,2,5,3,None,9]},[1,3,9],
["Negative values require initializing maxima correctly.","Empty tree returns an empty list."],
"Collect all values at every depth using BFS, then compute the maximum of each level list.",
"DFS updates the answer for each depth directly, creating a new entry at the first visit and taking max on subsequent visits.",
"O(n) time, O(n) temporary level values plus queue.","O(n) time, O(h) recursion excluding answer.",
'''
def largestValues(root):
    from collections import deque
    if not root:return []
    queue=deque([root])
    answer=[]
    while queue:
        values=[]
        for _ in range(len(queue)):
            node=queue.popleft()
            values.append(node.val)
            if node.left:queue.append(node.left)
            if node.right:queue.append(node.right)
        answer.append(max(values))
    return answer
''','''
def largestValues(root):
    answer=[]
    def visit(node,depth):
        if not node:return
        if depth==len(answer):
            answer.append(node.val)
        else:
            answer[depth]=max(answer[depth],node.val)
        visit(node.left,depth+1)
        visit(node.right,depth+1)
    visit(root,0)
    return answer
''',[({"root":[-1,-2,-3]},[-1,-2]),({"root":[]},[])],["Why initialize the maximum using a real node value?","Starting from zero would incorrectly dominate levels containing only negative numbers."])

add(538,"Convert a BST so each node's value becomes its original value plus all original greater values.",{"root":[4,1,6,0,2,5,7,None,None,None,3,None,None,None,8]},[30,36,21,36,35,26,15,None,None,None,33,None,None,None,8],
["Values are unique.","The original tree shape is preserved."],
"Collect all node references and original values; for each node sum every original value at least as large as its own.",
"Reverse inorder visits values descending. Accumulate a running sum and replace each visited value by that total.",
"O(n²) time, O(n) original-value storage.","O(n) time, O(h) recursion stack.",
'''
def convertBST(root):
    nodes=[]
    stack=[root] if root else []
    while stack:
        node=stack.pop()
        nodes.append(node)
        if node.left:stack.append(node.left)
        if node.right:stack.append(node.right)
    values=[node.val for node in nodes]
    for index,node in enumerate(nodes):
        node.val=sum(value for value in values if value>=values[index])
    return root
''','''
def convertBST(root):
    total=0
    def visit(node):
        nonlocal total
        if not node:return
        visit(node.right)
        total+=node.val
        node.val=total
        visit(node.left)
    visit(root)
    return root
''',[({"root":[0,None,1]},[1,None,1]),({"root":[]},[])],["Why reverse inorder?","It visits every greater value before the current value so the running sum is exactly the required total."])

add(117,"Populate every node's next pointer for an arbitrary binary tree.",{"root":[1,2,3,4,5,None,7]},[1,"#",2,3,"#",4,5,7,"#"],
["Missing children may occur anywhere.","Each level ends with next=null."],
"BFS each level and connect consecutive nodes using a queue.",
"Walk the current level along next links while building the next level with a dummy node and tail, skipping missing children.",
"O(n) time, O(w) queue space.","O(n) time, O(1) auxiliary space apart from temporary dummy nodes.",
'''
def connect(root):
    from collections import deque
    if not root:return None
    queue=deque([root])
    while queue:
        previous=None
        for _ in range(len(queue)):
            node=queue.popleft()
            if previous:previous.next=node
            previous=node
            if node.left:queue.append(node.left)
            if node.right:queue.append(node.right)
        previous.next=None
    return root
''','''
def connect(root):
    level=root
    while level:
        dummy=TreeNode()
        tail=dummy
        node=level
        while node:
            for child in (node.left,node.right):
                if child:
                    tail.next=child
                    tail=child
            node=node.next
        tail.next=None
        level=dummy.next
    return root
''',[({"root":[]},[]),({"root":[1,None,2,3]},[1,"#",2,"#",3,"#"])],["How does this differ from the perfect-tree solution?","It constructs each next-level chain by appending existing children, so gaps do not break the connection."])

add(433,"Find the minimum single-character mutations from startGene to endGene using only genes in bank.",{"startGene":"AACCGGTT","endGene":"AAACGGTA","bank":["AACCGGTA","AACCGCTA","AAACGGTA"]},2,
["A mutation changes exactly one character.","End gene must be in bank unless start already equals end."],
"Build a graph by comparing every pair of bank/start genes for exactly one differing character, then BFS.",
"Generate eight-position mutations using the four DNA bases during BFS, using a set for bank membership.",
"O(B²L) time and O(B²) edge storage; B genes, L length.","O(BL²) time for string construction, O(BL) bank/queue storage.",
'''
def minMutation(startGene,endGene,bank):
    from collections import deque
    genes=list(dict.fromkeys([startGene]+bank))
    graph={gene:[] for gene in genes}
    for i,gene in enumerate(genes):
        for other in genes[i+1:]:
            if sum(a!=b for a,b in zip(gene,other))==1:
                graph[gene].append(other);graph[other].append(gene)
    queue=deque([(startGene,0)])
    seen={startGene}
    while queue:
        gene,steps=queue.popleft()
        if gene==endGene:return steps
        for neighbor in graph[gene]:
            if neighbor not in seen:
                seen.add(neighbor);queue.append((neighbor,steps+1))
    return -1
''','''
def minMutation(startGene,endGene,bank):
    from collections import deque
    remaining=set(bank)
    remaining.discard(startGene)
    queue=deque([(startGene,0)])
    while queue:
        gene,steps=queue.popleft()
        if gene==endGene:return steps
        for index in range(len(gene)):
            for base in "ACGT":
                candidate=gene[:index]+base+gene[index+1:]
                if candidate in remaining:
                    remaining.remove(candidate)
                    queue.append((candidate,steps+1))
    return -1
''',[({"startGene":"AACCGGTT","endGene":"AACCGGTA","bank":["AACCGGTA"]},1),({"startGene":"AACCGGTT","endGene":"AACCGGTA","bank":[]},-1)],["Why use BFS?","Each mutation costs exactly one step; BFS explores by shortest number of steps."])

add(841,"Determine if every room can be visited starting in room 0, using keys found inside rooms.",{"rooms":[[1],[2],[3],[]]},True,
["A key can be reused but revisits add no new access.","Some rooms may be unreachable."],
"Repeatedly scan all already accessible rooms and add their keys until no new room unlocks.",
"DFS from room 0, mark each newly unlocked room and explore its keys once.",
"O(V(V+E)) loose repeated-scan time, O(V) access set.","O(V+E) time, O(V) visited/stack.",
'''
def canVisitAllRooms(rooms):
    reached={0}
    changed=True
    while changed:
        before=len(reached)
        for room in list(reached):
            reached.update(rooms[room])
        changed=len(reached)>before
    return len(reached)==len(rooms)
''','''
def canVisitAllRooms(rooms):
    stack=[0]
    visited={0}
    while stack:
        room=stack.pop()
        for key in rooms[room]:
            if key not in visited:
                visited.add(key)
                stack.append(key)
    return len(visited)==len(rooms)
''',[({"rooms":[[1,3],[3,0,1],[2],[0]]},False),({"rooms":[[]]},True)],["Why only process each room once?","It provides the same fixed set of keys on every visit."])

add(886,"Determine whether n people can be divided into two groups so each dislike pair is separated.",{"n":4,"dislikes":[[1,2],[1,3],[2,4]]},True,
["The conflict graph may be disconnected.","An odd cycle prevents two-coloring."],
"Try all binary group assignments and verify every dislike pair crosses groups.",
"Build an undirected conflict graph and BFS two-color every disconnected component, rejecting conflicting colors.",
"O(2^n(n+E)) time, O(n) assignment state.","O(n+E) time and space.",
'''
def possibleBipartition(n,dislikes):
    for mask in range(1<<n):
        valid=True
        for a,b in dislikes:
            if ((mask>>(a-1))&1)==((mask>>(b-1))&1):
                valid=False
                break
        if valid:return True
    return False
''','''
def possibleBipartition(n,dislikes):
    from collections import deque
    graph=[[] for _ in range(n+1)]
    for a,b in dislikes:
        graph[a].append(b);graph[b].append(a)
    color=[-1]*(n+1)
    for start in range(1,n+1):
        if color[start]!=-1:continue
        color[start]=0
        queue=deque([start])
        while queue:
            node=queue.popleft()
            for neighbor in graph[node]:
                if color[neighbor]==-1:
                    color[neighbor]=1-color[node]
                    queue.append(neighbor)
                elif color[neighbor]==color[node]:
                    return False
    return True
''',[({"n":3,"dislikes":[[1,2],[1,3],[2,3]]},False),({"n":1,"dislikes":[]},True)],["Why does an odd cycle fail?","Alternating two colors around an odd number of edges returns to the start with the opposite required color."])

add(909,"Find minimum dice rolls to reach the last square of a snakes-and-ladders board.",{"board":[[-1,-1,-1],[-1,9,8],[-1,-1,-1]]},1,
["Numbering alternates left-to-right and right-to-left from the bottom.","Apply at most one snake or ladder per roll."],
"Convert square numbers to coordinates, repeatedly relax all reachable dice transitions until distances stabilize.",
"BFS numbered squares, exploring up to six destinations per roll and applying a single board jump; mark destination states as visited.",
"O(n⁴) worst-case relaxation time, O(n²) distance storage.","O(n²) time and space for BFS; n board side.",
'''
def snakesAndLadders(board):
    n=len(board)
    end=n*n
    def jump(square):
        row,offset=divmod(square-1,n)
        col=offset if row%2==0 else n-1-offset
        value=board[n-1-row][col]
        return square if value==-1 else value
    distance=[float("inf")]*(end+1)
    distance[1]=0
    changed=True
    while changed:
        changed=False
        for square in range(1,end):
            for landing in range(square+1,min(square+6,end)+1):
                target=jump(landing)
                if distance[square]+1<distance[target]:
                    distance[target]=distance[square]+1
                    changed=True
    return -1 if distance[end]==float("inf") else distance[end]
''','''
def snakesAndLadders(board):
    from collections import deque
    n=len(board)
    end=n*n
    queue=deque([(1,0)])
    visited={1}
    while queue:
        square,rolls=queue.popleft()
        if square==end:return rolls
        for landing in range(square+1,min(square+6,end)+1):
            row,offset=divmod(landing-1,n)
            col=offset if row%2==0 else n-1-offset
            jump=board[n-1-row][col]
            target=landing if jump==-1 else jump
            if target not in visited:
                visited.add(target)
                queue.append((target,rolls+1))
    return -1
''',[({"board":[[-1,-1],[-1,-1]]},1)],["Why BFS after applying a jump instead of counting each jump separately?","A snake or ladder is part of the dice roll and incurs no extra move."])

add(990,"Determine whether equality and inequality equations between lowercase letters are simultaneously satisfiable.",{"equations":["a==b","b==c","a!=c"]},False,
["Equality is transitive.","Process equality constraints before inequalities."],
"Construct an equality graph and run connectivity search for each inequality; connected endpoints contradict inequality.",
"Union all equal variables via DSU, then reject any inequality whose endpoints have equal representatives.",
"O(E(V+E)) worst-case time, O(V+E) graph storage; V≤26.","O(E α(V)) time, O(V) DSU storage.",
'''
def equationsPossible(equations):
    graph=[[] for _ in range(26)]
    for equation in equations:
        if equation[1:3]=="==":
            a,b=ord(equation[0])-97,ord(equation[3])-97
            graph[a].append(b);graph[b].append(a)
    for equation in equations:
        if equation[1:3]=="!=":
            a,b=ord(equation[0])-97,ord(equation[3])-97
            stack=[a]
            seen=set()
            while stack:
                node=stack.pop()
                if node==b:return False
                if node in seen:continue
                seen.add(node)
                stack.extend(graph[node])
    return True
''','''
def equationsPossible(equations):
    parent=list(range(26))
    def find(node):
        while node!=parent[node]:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node
    for equation in equations:
        if equation[1:3]=="==":
            a,b=ord(equation[0])-97,ord(equation[3])-97
            parent[find(a)]=find(b)
    for equation in equations:
        if equation[1:3]=="!=":
            a,b=ord(equation[0])-97,ord(equation[3])-97
            if find(a)==find(b):return False
    return True
''',[({"equations":["b==a","a==b"]},True),({"equations":["a!=a"]},False)],["Why not test inequalities as they arrive?","Later equalities may indirectly merge previously separate variables and introduce a contradiction."])

add(1254,"Count islands of zero cells completely surrounded by ones and not touching the grid boundary.",{"grid":[[1,1,1,1,1],[1,0,0,1,1],[1,0,1,0,1],[1,1,1,0,1],[1,1,1,1,1]]},2,
["Here zero is land and one is water.","A component touching any boundary is open."],
"Discover each zero component and inspect all its coordinates for boundary contact.",
"First flood-fill all boundary-connected zeros, marking them as open. Then flood-fill each remaining zero island and count it.",
"O(RC) time, O(RC) visited/component space.","O(RC) time, O(RC) stack/visited; separates open and closed regions conceptually.",
'''
def closedIsland(grid):
    rows,cols=len(grid),len(grid[0])
    visited=set()
    count=0
    for row in range(rows):
        for col in range(cols):
            if grid[row][col]!=0 or (row,col) in visited:continue
            stack=[(row,col)]
            visited.add((row,col))
            closed=True
            while stack:
                r,c=stack.pop()
                if r in (0,rows-1) or c in (0,cols-1):closed=False
                for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                    if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]==0 and (nr,nc) not in visited:
                        visited.add((nr,nc));stack.append((nr,nc))
            if closed:count+=1
    return count
''','''
def closedIsland(grid):
    rows,cols=len(grid),len(grid[0])
    def fill(row,col):
        stack=[(row,col)]
        grid[row][col]=1
        while stack:
            r,c=stack.pop()
            for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]==0:
                    grid[nr][nc]=1
                    stack.append((nr,nc))
    for row in range(rows):
        for col in range(cols):
            if (row in (0,rows-1) or col in (0,cols-1)) and grid[row][col]==0:
                fill(row,col)
    count=0
    for row in range(rows):
        for col in range(cols):
            if grid[row][col]==0:
                count+=1
                fill(row,col)
    return count
''',[({"grid":[[0,0],[0,0]]},0),({"grid":[[1,1,1],[1,0,1],[1,1,1]]},1)],["Why remove boundary-connected land first?","Any component reachable from a boundary zero cannot be a closed island."])

add(1376,"Compute minutes needed to inform every employee in a management tree.",{"n":6,"headID":2,"manager":[2,2,-1,2,2,2],"informTime":[0,0,1,0,0,0]},1,
["A manager informs all direct reports simultaneously.","The longest weighted chain determines total time."],
"For each employee, follow managers back to the head and sum their notification times.",
"Build manager-to-report adjacency lists. DFS/BFS from head, carrying arrival time and adding the current manager's informTime to each report.",
"O(nh) time, O(1) per chain; h management depth.","O(n) time, O(n) adjacency/stack.",
'''
def numOfMinutes(n,headID,manager,informTime):
    best=0
    for employee in range(n):
        current=employee
        minutes=0
        while manager[current]!=-1:
            boss=manager[current]
            minutes+=informTime[boss]
            current=boss
        best=max(best,minutes)
    return best
''','''
def numOfMinutes(n,headID,manager,informTime):
    reports=[[] for _ in range(n)]
    for employee,boss in enumerate(manager):
        if boss!=-1:reports[boss].append(employee)
    stack=[(headID,0)]
    best=0
    while stack:
        employee,minutes=stack.pop()
        best=max(best,minutes)
        for report in reports[employee]:
            stack.append((report,minutes+informTime[employee]))
    return best
''',[({"n":1,"headID":0,"manager":[-1],"informTime":[0]},0)],["Why use the maximum, not sum of all manager times?","Different branches inform employees concurrently."])

add(1514,"Find the maximum probability of reaching an end vertex using undirected edges with success probabilities.",{"n":3,"edges":[[0,1],[1,2],[0,2]],"succProb":[0.5,0.5,0.2],"start_node":0,"end_node":2},0.25,
["Path probability is product of edge probabilities.","Unreachable target has probability zero."],
"Relax best probabilities along every undirected edge for up to n−1 passes.",
"Use max-priority Dijkstra: pop the highest current probability, relax neighbors by multiplying edge probabilities, stop when destination is finalized.",
"O(VE) time, O(V) probability storage.","O((V+E)log(V+E)) time, O(V+E) adjacency and heap.",
'''
def maxProbability(n,edges,succProb,start_node,end_node):
    best=[0.0]*n
    best[start_node]=1.0
    for _ in range(n-1):
        changed=False
        for (a,b),probability in zip(edges,succProb):
            if best[a]*probability>best[b]:
                best[b]=best[a]*probability;changed=True
            if best[b]*probability>best[a]:
                best[a]=best[b]*probability;changed=True
        if not changed:break
    return best[end_node]
''','''
def maxProbability(n,edges,succProb,start_node,end_node):
    import heapq
    graph=[[] for _ in range(n)]
    for (a,b),probability in zip(edges,succProb):
        graph[a].append((b,probability));graph[b].append((a,probability))
    best=[0.0]*n
    best[start_node]=1.0
    heap=[(-1.0,start_node)]
    while heap:
        negative,node=heapq.heappop(heap)
        probability=-negative
        if probability<best[node]:continue
        if node==end_node:return probability
        for neighbor,edge_probability in graph[node]:
            candidate=probability*edge_probability
            if candidate>best[neighbor]:
                best[neighbor]=candidate
                heapq.heappush(heap,(-candidate,neighbor))
    return 0.0
''',[({"n":3,"edges":[[0,1]],"succProb":[0.5],"start_node":0,"end_node":2},0.0)],["Why can the highest-probability state be finalized?","Multiplying by edge probabilities at most one cannot increase a path's probability."])

add(637,"Return the average of node values at each level.",{"root":[3,9,20,None,None,15,7]},[3.0,14.5,11.0],
["Values may be negative.","Use floating-point division."],
"Collect each level's full value list using BFS and compute its average.",
"Use DFS with one running sum and count per depth, then divide corresponding sums by counts.",
"O(n) time, O(n) temporary values and queue.","O(n) time, O(h) sums/counts and recursion; h tree height.",
'''
def averageOfLevels(root):
    from collections import deque
    queue=deque([root])
    answer=[]
    while queue:
        values=[]
        for _ in range(len(queue)):
            node=queue.popleft()
            values.append(node.val)
            if node.left:queue.append(node.left)
            if node.right:queue.append(node.right)
        answer.append(sum(values)/len(values))
    return answer
''','''
def averageOfLevels(root):
    totals=[]
    counts=[]
    def visit(node,depth):
        if not node:return
        if depth==len(totals):
            totals.append(0);counts.append(0)
        totals[depth]+=node.val
        counts[depth]+=1
        visit(node.left,depth+1)
        visit(node.right,depth+1)
    visit(root,0)
    return [total/count for total,count in zip(totals,counts)]
''',[({"root":[1]},[1.0]),({"root":[1,-2,-4]},[1.0,-3.0])],["Why track count separately from sum?","Different levels contain different numbers of nodes, so their denominators differ."])

add(783,"Find the minimum difference between the values of any two distinct nodes in a BST.",{"root":[4,2,6,1,3]},1,
["There are at least two nodes.","Inorder values are ascending."],
"Collect node values, sort and compare all consecutive gaps.",
"Traverse inorder directly, tracking previous value and minimum gap without a separate array.",
"O(n log n) time, O(n) collection.","O(n) time, O(h) recursion stack.",
'''
def minDiffInBST(root):
    values=[]
    stack=[root]
    while stack:
        node=stack.pop()
        values.append(node.val)
        if node.left:stack.append(node.left)
        if node.right:stack.append(node.right)
    values.sort()
    return min(values[index]-values[index-1] for index in range(1,len(values)))
''','''
def minDiffInBST(root):
    previous=None
    best=float("inf")
    def visit(node):
        nonlocal previous,best
        if not node:return
        visit(node.left)
        if previous is not None:
            best=min(best,node.val-previous)
        previous=node.val
        visit(node.right)
    visit(root)
    return best
''',[({"root":[1,None,3]},2)],["Why use only consecutive values?","Any nonconsecutive difference includes all intervening adjacent gaps."])

add(513,"Return the value of the leftmost node on the deepest tree level.",{"root":[1,2,3,4,None,5,6,None,None,7]},7,
["The root is valid for a single-node tree.","A deepest node may lie in the right subtree."],
"Collect each level's full values with BFS, then take the first value of the last level.",
"DFS left before right, updating answer only when entering a strictly deeper level.",
"O(n) time, O(n) temporary level storage.","O(n) time, O(h) recursion stack.",
'''
def findBottomLeftValue(root):
    from collections import deque
    queue=deque([root])
    levels=[]
    while queue:
        values=[]
        for _ in range(len(queue)):
            node=queue.popleft()
            values.append(node.val)
            if node.left:queue.append(node.left)
            if node.right:queue.append(node.right)
        levels.append(values)
    return levels[-1][0]
''','''
def findBottomLeftValue(root):
    answer=root.val
    deepest=-1
    def visit(node,depth):
        nonlocal answer,deepest
        if not node:return
        if depth>deepest:
            deepest=depth
            answer=node.val
        visit(node.left,depth+1)
        visit(node.right,depth+1)
    visit(root,0)
    return answer
''',[({"root":[2,1,3]},1),({"root":[1]},1)],["Why not replace answer at equal depth?","The first node at each depth is leftmost under left-first DFS."])

add(669,"Trim a BST to retain only values in the inclusive range [low,high], preserving relative structure.",{"root":[3,0,4,None,2,None,None,1],"low":1,"high":3},[3,2,None,1],
["The root may be discarded.","An entire subtree may lie outside the interval."],
"Recursively trim both children before deciding whether to retain the current node.",
"Use BST ordering to prune: if node value is below low discard its entire left subtree, and if above high discard its entire right subtree.",
"O(n) time, O(h) recursion.","O(n) worst-case time, O(h) recursion; can avoid many out-of-range nodes.",
'''
def trimBST(root,low,high):
    if not root:return None
    root.left=trimBST(root.left,low,high)
    root.right=trimBST(root.right,low,high)
    if root.val<low:return root.right
    if root.val>high:return root.left
    return root
''','''
def trimBST(root,low,high):
    if not root:return None
    if root.val<low:return trimBST(root.right,low,high)
    if root.val>high:return trimBST(root.left,low,high)
    root.left=trimBST(root.left,low,high)
    root.right=trimBST(root.right,low,high)
    return root
''',[({"root":[1,0,2],"low":1,"high":2},[1,None,2]),({"root":[1],"low":2,"high":3},[])],["Why can the entire left branch be discarded when current is below low?","Every left-subtree value is smaller than current, hence also below low."])

add(959,"Count planar regions formed by slash and backslash barriers in an n×n grid.",{"grid":[" /","/ "]},2,
["Spaces contain no internal barrier.","Slash and backslash have different diagonal orientation."],
"Expand every cell to a 3×3 raster and mark diagonal barrier pixels. Count four-connected unblocked areas using DFS.",
"Split each cell into four triangles. Union triangles not separated by its slash and union touching triangles in neighboring cells; count distinct representatives.",
"O(n²) time and O(9n²) raster storage.","O(n² α(n²)) amortized time, O(4n²) DSU storage; compact geometric representation.",
'''
def regionsBySlashes(grid):
    n=len(grid)
    raster=[[0]*(3*n) for _ in range(3*n)]
    for row in range(n):
        for col in range(n):
            if grid[row][col]=="/":
                for i in range(3):raster[3*row+i][3*col+2-i]=1
            elif grid[row][col]==chr(92):
                for i in range(3):raster[3*row+i][3*col+i]=1
    regions=0
    for row in range(3*n):
        for col in range(3*n):
            if raster[row][col]!=0:continue
            regions+=1
            stack=[(row,col)]
            raster[row][col]=2
            while stack:
                r,c=stack.pop()
                for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                    if 0<=nr<3*n and 0<=nc<3*n and raster[nr][nc]==0:
                        raster[nr][nc]=2;stack.append((nr,nc))
    return regions
''','''
def regionsBySlashes(grid):
    n=len(grid)
    parent=list(range(4*n*n))
    count=len(parent)
    def find(node):
        while parent[node]!=node:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node
    def union(a,b):
        nonlocal count
        a,b=find(a),find(b)
        if a!=b:
            parent[b]=a
            count-=1
    for row in range(n):
        for col in range(n):
            cell=4*(row*n+col)
            char=grid[row][col]
            if char!="/":
                union(cell,cell+1);union(cell+2,cell+3)
            if char!=chr(92):
                union(cell,cell+3);union(cell+1,cell+2)
            if row+1<n:union(cell+2,cell+4*n)
            if col+1<n:union(cell+1,cell+7)
    return count
''',[({"grid":[" "]},1),({"grid":["/"]},2),({"grid":["\\"]},2)],["Why split into four triangles?","Each slash separates two pairs of side-adjacent triangles, and neighboring cells connect through corresponding sides."])

add(1129,"Find shortest paths from node 0 with strictly alternating red and blue directed edges.",{"n":3,"redEdges":[[0,1],[1,2]],"blueEdges":[]},[0,1,-1],
["Either color can be first.","A vertex may need different distances depending on previous edge color."],
"Relax both last-color distance states for each edge repeatedly until no changes remain.",
"BFS over (vertex,lastColor), following only edges of opposite color. Start node 0 with both possible previous colors.",
"O(VE) time, O(V) distance states.","O(V+E) time and space.",
'''
def shortestAlternatingPaths(n,redEdges,blueEdges):
    distance=[[float("inf")]*2 for _ in range(n)]
    distance[0]=[0,0]
    for _ in range(2*n):
        changed=False
        for color,edges in enumerate((redEdges,blueEdges)):
            for a,b in edges:
                candidate=distance[a][1-color]+1
                if candidate<distance[b][color]:
                    distance[b][color]=candidate;changed=True
        if not changed:break
    return [-1 if min(row)==float("inf") else min(row) for row in distance]
''','''
def shortestAlternatingPaths(n,redEdges,blueEdges):
    from collections import deque
    graph=[[[] for _ in range(n)] for _ in range(2)]
    for color,edges in enumerate((redEdges,blueEdges)):
        for a,b in edges:graph[color][a].append(b)
    distance=[[-1,-1] for _ in range(n)]
    distance[0]=[0,0]
    queue=deque([(0,0),(0,1)])
    while queue:
        node,last=queue.popleft()
        color=1-last
        for neighbor in graph[color][node]:
            if distance[neighbor][color]==-1:
                distance[neighbor][color]=distance[node][last]+1
                queue.append((neighbor,color))
    return [min((d for d in row if d>=0),default=-1) for row in distance]
''',[({"n":3,"redEdges":[[0,1]],"blueEdges":[[1,2]]},[0,1,2])],["Why track last edge color in visited state?","Reaching the same vertex by a different color changes which edges are allowed next."])

add(1334,"Find the city with fewest other cities reachable within distanceThreshold, choosing the greatest index on ties.",{"n":4,"edges":[[0,1,3],[1,2,1],[1,3,4],[2,3,1]],"distanceThreshold":4},3,
["Distances use weighted shortest paths.","Exclude the starting city itself.","Choose larger ID on tied counts."],
"Run Floyd-Warshall all-pairs shortest paths, then count reachable cities per source.",
"Run threshold-pruned Dijkstra from each source, skipping tentative distances exceeding threshold.",
"O(V³) time, O(V²) distance matrix.","O(V(V+E)log(V+E)) time, O(V+E) working graph/heap; can be faster for sparse graphs or small thresholds.",
'''
def findTheCity(n,edges,distanceThreshold):
    distance=[[float("inf")]*n for _ in range(n)]
    for city in range(n):distance[city][city]=0
    for a,b,weight in edges:
        distance[a][b]=distance[b][a]=min(distance[a][b],weight)
    for via in range(n):
        for a in range(n):
            for b in range(n):
                distance[a][b]=min(distance[a][b],distance[a][via]+distance[via][b])
    counts=[sum(value<=distanceThreshold for value in row)-1 for row in distance]
    return min(range(n),key=lambda city:(counts[city],-city))
''','''
def findTheCity(n,edges,distanceThreshold):
    import heapq
    graph=[[] for _ in range(n)]
    for a,b,weight in edges:
        graph[a].append((b,weight));graph[b].append((a,weight))
    best_count=n
    answer=0
    for source in range(n):
        distance=[float("inf")]*n
        distance[source]=0
        heap=[(0,source)]
        while heap:
            cost,node=heapq.heappop(heap)
            if cost!=distance[node]:continue
            for neighbor,weight in graph[node]:
                candidate=cost+weight
                if candidate<=distanceThreshold and candidate<distance[neighbor]:
                    distance[neighbor]=candidate
                    heapq.heappush(heap,(candidate,neighbor))
        count=sum(value<=distanceThreshold for value in distance)-1
        if count<=best_count:
            best_count=count
            answer=source
    return answer
''',[({"n":2,"edges":[[0,1,5]],"distanceThreshold":3},1)],["Why can Dijkstra skip candidates beyond threshold?","All weights are nonnegative, so extending an already-too-long path cannot produce an in-threshold distance."])

add(1462,"Answer whether one course is a direct or indirect prerequisite of another.",{"numCourses":3,"prerequisites":[[1,2],[1,0],[2,0]],"queries":[[1,0],[1,2],[0,1]]},[True,True,False],
["Queries ask directed reachability.","The prerequisite graph is acyclic.","Indirect paths count."],
"Build adjacency lists and run one DFS per query.",
"Use a transitive closure table; for every intermediate course, propagate reachability from source through intermediate to target.",
"O(Q(V+E)) time, O(V+E) graph/visited.","O(V³+Q) time, O(V²) closure table; faster queries after preprocessing.",
'''
def checkIfPrerequisite(numCourses,prerequisites,queries):
    graph=[[] for _ in range(numCourses)]
    for a,b in prerequisites:graph[a].append(b)
    results=[]
    for source,target in queries:
        stack=[source]
        seen=set()
        while stack:
            node=stack.pop()
            if node in seen:continue
            seen.add(node)
            stack.extend(graph[node])
        results.append(target in seen and source!=target)
    return results
''','''
def checkIfPrerequisite(numCourses,prerequisites,queries):
    reach=[[False]*numCourses for _ in range(numCourses)]
    for a,b in prerequisites:reach[a][b]=True
    for via in range(numCourses):
        for a in range(numCourses):
            if reach[a][via]:
                for b in range(numCourses):
                    reach[a][b]=reach[a][b] or reach[via][b]
    return [reach[a][b] for a,b in queries]
''',[({"numCourses":2,"prerequisites":[],"queries":[[0,1],[1,0]]},[False,False])],["Why does the closure iterate over intermediate vertices outermost?","It maintains the invariant that paths may use only previously processed intermediates."])

add(1557,"Find the smallest set of starting vertices from which all vertices in a DAG are reachable.",{"n":6,"edges":[[0,1],[0,2],[2,5],[3,4],[4,2]]},[0,3],
["The graph is acyclic.","All zero-indegree vertices must be included."],
"For every vertex, check every edge to determine whether it has any incoming edge.",
"Mark all destination vertices during one edge scan; return all unmarked vertices.",
"O(VE) time, O(V) output.","O(V+E) time, O(V) incoming flags.",
'''
def findSmallestSetOfVertices(n,edges):
    answer=[]
    for node in range(n):
        has_incoming=False
        for a,b in edges:
            if b==node:
                has_incoming=True
                break
        if not has_incoming:answer.append(node)
    return answer
''','''
def findSmallestSetOfVertices(n,edges):
    incoming=[False]*n
    for a,b in edges:
        incoming[b]=True
    return [node for node in range(n) if not incoming[node]]
''',[({"n":3,"edges":[]},[0,1,2]),({"n":3,"edges":[[0,1],[1,2]]},[0])],["Why are zero-indegree vertices sufficient in a DAG?","Following incoming edges backward must eventually reach a source; no cycle can prevent termination."])

add(1722,"Minimize Hamming distance between source and target after arbitrary allowed index swaps.",{"source":[1,2,3,4],"target":[2,1,4,5],"allowedSwaps":[[0,1],[2,3]]},1,
["Swaps connect index positions transitively.","Values can repeat.","Within a connected index component, any permutation is possible."],
"Build swap graph, find the connected indices of each source position, and greedily find an unmatched target occurrence in its component.",
"Union allowed swaps into index components; build a frequency map of source values per component, then consume matching target values.",
"O(n(n+E+n)) worst-case repeated component searches, O(n+E) space.","O((n+E)α(n)) expected time, O(n) frequency/DSU storage.",
'''
def minimumHammingDistance(source,target,allowedSwaps):
    n=len(source)
    graph=[[] for _ in range(n)]
    for a,b in allowedSwaps:
        graph[a].append(b);graph[b].append(a)
    matched=set()
    distance=0
    for index,number in enumerate(source):
        stack=[index]
        seen=set()
        found=False
        while stack:
            node=stack.pop()
            if node in seen:continue
            seen.add(node)
            if node not in matched and target[node]==number:
                matched.add(node);found=True;break
            stack.extend(graph[node])
        if not found:distance+=1
    return distance
''','''
def minimumHammingDistance(source,target,allowedSwaps):
    n=len(source)
    parent=list(range(n))
    size=[1]*n
    def find(node):
        while node!=parent[node]:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node
    for a,b in allowedSwaps:
        a,b=find(a),find(b)
        if a!=b:
            if size[a]<size[b]:a,b=b,a
            parent[b]=a;size[a]+=size[b]
    counts={}
    for index,number in enumerate(source):
        key=(find(index),number)
        counts[key]=counts.get(key,0)+1
    distance=0
    for index,number in enumerate(target):
        key=(find(index),number)
        if counts.get(key,0):counts[key]-=1
        else:distance+=1
    return distance
''',[({"source":[1,2,3,4],"target":[1,3,2,4],"allowedSwaps":[]},2)],["Why frequencies rather than matching individual swap sequences?","Every permutation inside a connected component is achievable, so only the multiplicities of each value determine matches."])

add(2115,"Find recipes that can be prepared from initial supplies and other completed recipes.",{"recipes":["bread","sandwich","burger"],"ingredients":[["yeast","flour"],["bread","meat"],["sandwich","bread","meat"]],"supplies":["yeast","flour","meat"]},["bread","burger","sandwich"],
["An ingredient may be another recipe.","A missing or cyclic ingredient can prevent preparation."],
"Repeatedly scan recipes and add any whose ingredients are all currently available until no further recipe becomes possible.",
"Build ingredient-to-dependent-recipe edges and remaining ingredient counts. BFS from supplies, decrementing counts until recipes unlock.",
"O(RI) worst-case repeated scanning; R recipes, I total ingredient occurrences.","O(I+R+S) graph/queue time plus output sorting, O(I+R+S) space.",
'''
def findAllRecipes(recipes,ingredients,supplies):
    available=set(supplies)
    answer=set()
    changed=True
    while changed:
        changed=False
        for recipe,needs in zip(recipes,ingredients):
            if recipe not in answer and all(item in available for item in needs):
                answer.add(recipe)
                available.add(recipe)
                changed=True
    return sorted(answer)
''','''
def findAllRecipes(recipes,ingredients,supplies):
    from collections import deque
    graph={}
    remaining={}
    for recipe,needs in zip(recipes,ingredients):
        remaining[recipe]=len(needs)
        for item in needs:graph.setdefault(item,[]).append(recipe)
    queue=deque(supplies)
    answer=[]
    while queue:
        item=queue.popleft()
        for recipe in graph.get(item,[]):
            remaining[recipe]-=1
            if remaining[recipe]==0:
                answer.append(recipe)
                queue.append(recipe)
    return sorted(answer)
''',[({"recipes":["bread"],"ingredients":[["yeast","flour"]],"supplies":["yeast"]},[])],["Why count ingredients rather than waiting for repeated rescans?","Each ingredient availability event updates only recipes that depend on it."])

add(2316,"Count unordered pairs of distinct graph vertices that cannot reach each other.",{"n":7,"edges":[[0,2],[0,5],[2,4],[1,6],[5,4]]},14,
["Vertices within a component are reachable.","Count each unordered pair once."],
"Find each component size, then for every pair of components multiply their sizes and sum.",
"Traverse components, accumulating previously processed vertex count. A new component of size s contributes s*previous vertices.",
"O(V+E+C²) time, O(V+E) graph and sizes; C components.","O(V+E) time, O(V+E) graph/visited.",
'''
def countPairs(n,edges):
    graph=[[] for _ in range(n)]
    for a,b in edges:graph[a].append(b);graph[b].append(a)
    seen=set()
    sizes=[]
    for start in range(n):
        if start in seen:continue
        stack=[start];seen.add(start);size=0
        while stack:
            node=stack.pop();size+=1
            for neighbor in graph[node]:
                if neighbor not in seen:seen.add(neighbor);stack.append(neighbor)
        sizes.append(size)
    answer=0
    for left in range(len(sizes)):
        for right in range(left+1,len(sizes)):
            answer+=sizes[left]*sizes[right]
    return answer
''','''
def countPairs(n,edges):
    graph=[[] for _ in range(n)]
    for a,b in edges:graph[a].append(b);graph[b].append(a)
    seen=set()
    processed=answer=0
    for start in range(n):
        if start in seen:continue
        stack=[start];seen.add(start);size=0
        while stack:
            node=stack.pop();size+=1
            for neighbor in graph[node]:
                if neighbor not in seen:seen.add(neighbor);stack.append(neighbor)
        answer+=processed*size
        processed+=size
    return answer
''',[({"n":3,"edges":[]},3),({"n":3,"edges":[[0,1],[1,2]]},0)],["Why multiply processed by size?","Every vertex in the new component is disconnected from every previously processed vertex, and each pair is counted once."])

add(847,"Find the shortest walk visiting every vertex of a connected undirected graph, allowing revisits.",{"graph":[[1,2,3],[0],[0],[0]]},4,
["You can start/end anywhere.","Visiting a vertex again is allowed.","Track visited set in state."],
"Run a separate BFS of (vertex, visited mask) from each start and retain the shortest complete walk.",
"Use multi-source BFS over the same state graph, initially starting at every vertex with its own one-bit mask.",
"O(n³·2^n) loose bound for n starts in dense graph, O(n·2^n) visited states.","O(n²·2^n) worst-case edge transitions, O(n·2^n) state storage.",
'''
def shortestPathLength(graph):
    from collections import deque
    full=(1<<len(graph))-1
    answer=float("inf")
    for start in range(len(graph)):
        queue=deque([(start,1<<start,0)])
        seen={(start,1<<start)}
        while queue:
            node,mask,distance=queue.popleft()
            if mask==full:
                answer=min(answer,distance);break
            for neighbor in graph[node]:
                state=(neighbor,mask|(1<<neighbor))
                if state not in seen:
                    seen.add(state);queue.append((*state,distance+1))
    return answer
''','''
def shortestPathLength(graph):
    from collections import deque
    full=(1<<len(graph))-1
    queue=deque((node,1<<node,0) for node in range(len(graph)))
    seen={(node,1<<node) for node in range(len(graph))}
    while queue:
        node,mask,distance=queue.popleft()
        if mask==full:return distance
        for neighbor in graph[node]:
            state=(neighbor,mask|(1<<neighbor))
            if state not in seen:
                seen.add(state)
                queue.append((*state,distance+1))
''',[({"graph":[[]]},0),({"graph":[[1],[0,2],[1]]},2)],["Why cannot we mark just the vertex visited?","A walk reaching the same vertex with a larger visited set may be much closer to covering all nodes."])

add(924,"Remove one initially infected node to minimize final malware spread, choosing the smallest index on ties.",{"graph":[[1,1,0],[1,1,0],[0,0,1]],"initial":[0,1]},0,
["Removing a node from initial does not remove it physically from graph.","A component remains infected if at least one initial infection remains."],
"Try every initially infected node removal and simulate spread from all other infected nodes via graph traversal.",
"Compute connected components and their sizes, count initial infections per component. Removing an infection saves its entire component only if it is the sole infection there.",
"O(I V²) time for matrix traversals, O(V) visited; I initially infected.","O(V²+I) time and O(V) component data for adjacency matrix.",
'''
def minMalwareSpread(graph,initial):
    best=len(graph)+1
    answer=min(initial)
    for removed in sorted(initial):
        infected=set(initial)-{removed}
        stack=list(infected)
        while stack:
            node=stack.pop()
            for neighbor,edge in enumerate(graph[node]):
                if edge and neighbor not in infected:
                    infected.add(neighbor);stack.append(neighbor)
        if len(infected)<best:
            best=len(infected);answer=removed
    return answer
''','''
def minMalwareSpread(graph,initial):
    n=len(graph)
    component=[-1]*n
    sizes=[]
    for start in range(n):
        if component[start]!=-1:continue
        label=len(sizes)
        component[start]=label
        stack=[start]
        size=0
        while stack:
            node=stack.pop();size+=1
            for neighbor,edge in enumerate(graph[node]):
                if edge and component[neighbor]==-1:
                    component[neighbor]=label;stack.append(neighbor)
        sizes.append(size)
    infected=[0]*len(sizes)
    for node in initial:infected[component[node]]+=1
    answer=min(initial)
    saved=0
    for node in sorted(initial):
        label=component[node]
        if infected[label]==1 and sizes[label]>saved:
            saved=sizes[label];answer=node
    return answer
''',[({"graph":[[1,0,0],[0,1,0],[0,0,1]],"initial":[0,2]},0),({"graph":[[1,1,0],[1,1,0],[0,0,1]],"initial":[0,2]},0)],["Why does a component with two initial infections gain nothing from removing one?","The remaining infection eventually spreads to every vertex in that connected component."])

add(1192,"Find all bridges in an undirected connected network: edges whose removal disconnects the graph.",{"n":4,"connections":[[0,1],[1,2],[2,0],[1,3]]},[[1,3]],
["Edges on cycles are not bridges.","Return each bridge once."],
"Remove each edge conceptually, run DFS from one endpoint and check whether its other endpoint is still reachable.",
"Tarjan DFS records discovery time and low-link value. A tree edge parent→child is a bridge if child's low exceeds parent's discovery time.",
"O(E(V+E)) time, O(V+E) adjacency.","O(V+E) time and space.",
'''
def criticalConnections(n,connections):
    graph=[[] for _ in range(n)]
    for a,b in connections:
        graph[a].append(b);graph[b].append(a)
    answer=[]
    for a,b in connections:
        seen={a};stack=[a]
        while stack:
            node=stack.pop()
            for neighbor in graph[node]:
                if (node,neighbor) in ((a,b),(b,a)):continue
                if neighbor not in seen:
                    seen.add(neighbor);stack.append(neighbor)
        if b not in seen:answer.append(sorted([a,b]))
    return sorted(answer)
''','''
def criticalConnections(n,connections):
    graph=[[] for _ in range(n)]
    for a,b in connections:graph[a].append(b);graph[b].append(a)
    discovery=[-1]*n
    low=[-1]*n
    time=0
    answer=[]
    def visit(node,parent):
        nonlocal time
        discovery[node]=low[node]=time;time+=1
        for neighbor in graph[node]:
            if neighbor==parent:continue
            if discovery[neighbor]==-1:
                visit(neighbor,node)
                low[node]=min(low[node],low[neighbor])
                if low[neighbor]>discovery[node]:answer.append(sorted([node,neighbor]))
            else:
                low[node]=min(low[node],discovery[neighbor])
    visit(0,-1)
    return sorted(answer)
''',[({"n":2,"connections":[[0,1]]},[[0,1]]),({"n":3,"connections":[[0,1],[1,2],[2,0]]},[])],["Why compare low[child] > discovery[parent]?","The child subtree has no back edge reaching the parent or any ancestor, so this edge is its only connection."])

add(1368,"Find minimum arrow changes required for a path from top-left to bottom-right of a directional grid.",{"grid":[[1,1,3],[3,2,2],[1,1,4]]},0,
["Directions 1=right, 2=left, 3=down, 4=up.","Following a cell's current arrow costs zero; another direction costs one."],
"Use repeated relaxation over all grid edges until distances stabilize.",
"Use 0–1 BFS: push zero-cost transitions to front of deque and one-cost transitions to back.",
"O((RC)²) worst-case time, O(RC) distance table.","O(RC) time and space because each grid cell has at most four edges.",
'''
def minCost(grid):
    rows,cols=len(grid),len(grid[0])
    directions=[(0,1),(0,-1),(1,0),(-1,0)]
    distance=[[float("inf")]*cols for _ in range(rows)]
    distance[0][0]=0
    changed=True
    while changed:
        changed=False
        for row in range(rows):
            for col in range(cols):
                for index,(dr,dc) in enumerate(directions,1):
                    r,c=row+dr,col+dc
                    if 0<=r<rows and 0<=c<cols:
                        candidate=distance[row][col]+(grid[row][col]!=index)
                        if candidate<distance[r][c]:
                            distance[r][c]=candidate;changed=True
    return distance[-1][-1]
''','''
def minCost(grid):
    from collections import deque
    rows,cols=len(grid),len(grid[0])
    directions=[(0,1),(0,-1),(1,0),(-1,0)]
    distance=[[float("inf")]*cols for _ in range(rows)]
    distance[0][0]=0
    queue=deque([(0,0,0)])
    while queue:
        cost,row,col=queue.popleft()
        if cost!=distance[row][col]:continue
        if (row,col)==(rows-1,cols-1):return cost
        for index,(dr,dc) in enumerate(directions,1):
            r,c=row+dr,col+dc
            if 0<=r<rows and 0<=c<cols:
                edge_cost=int(grid[row][col]!=index)
                candidate=cost+edge_cost
                if candidate<distance[r][c]:
                    distance[r][c]=candidate
                    if edge_cost:queue.append((candidate,r,c))
                    else:queue.appendleft((candidate,r,c))
''',[({"grid":[[1,2],[4,3]]},1),({"grid":[[1]]},0)],["Why place zero-cost edges at the front?","They have the current shortest distance; one-cost transitions belong to the next distance layer."])

add(1579,"Remove as many edges as possible while both Alice (types 1/3) and Bob (types 2/3) still have connected graphs.",{"n":4,"edges":[[3,1,2],[3,2,3],[1,1,3],[1,2,4],[1,1,2],[2,3,4]]},2,
["Type 3 is shared by both users.","If either cannot be fully connected return -1."],
"Enumerate retained-edge subsets, test reachability for Alice and Bob, and minimize retained count.",
"Use two DSUs. First add type-3 edges that merge both components, then add necessary exclusive edges. Every edge not used is removable.",
"O(2^E(V+E)) time, O(V+E) working graph/selection.","O(E α(V)) time, O(V) two DSUs.",
'''
def maxNumEdgesToRemove(n,edges):
    best=len(edges)+1
    for mask in range(1<<len(edges)):
        kept=mask.bit_count()
        if kept>=best:continue
        valid=True
        for person in (1,2):
            graph=[[] for _ in range(n+1)]
            for index,(kind,a,b) in enumerate(edges):
                if mask&(1<<index) and kind in (person,3):
                    graph[a].append(b);graph[b].append(a)
            stack=[1];seen={1}
            while stack:
                node=stack.pop()
                for neighbor in graph[node]:
                    if neighbor not in seen:seen.add(neighbor);stack.append(neighbor)
            if len(seen)!=n:
                valid=False;break
        if valid:best=kept
    return -1 if best>len(edges) else len(edges)-best
''','''
def maxNumEdgesToRemove(n,edges):
    alice=list(range(n+1))
    bob=list(range(n+1))
    def find(parent,node):
        while node!=parent[node]:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node
    def union(parent,a,b):
        a,b=find(parent,a),find(parent,b)
        if a==b:return False
        parent[b]=a
        return True
    used=0
    alice_components=bob_components=n
    for kind,a,b in edges:
        if kind==3 and union(alice,a,b):
            union(bob,a,b)
            used+=1
            alice_components-=1;bob_components-=1
    for kind,a,b in edges:
        if kind==1 and union(alice,a,b):
            used+=1;alice_components-=1
        elif kind==2 and union(bob,a,b):
            used+=1;bob_components-=1
    return len(edges)-used if alice_components==bob_components==1 else -1
''',[({"n":4,"edges":[[3,1,2],[3,3,4],[1,1,3],[2,2,4]]},0),({"n":4,"edges":[[3,1,2],[1,1,3],[2,2,4]]},-1)],["Why process shared edges first?","Each necessary shared edge joins components for both users at once, replacing as many as two exclusive connections."])

add(1697,"For each query, determine whether two vertices connect using only edges strictly lighter than the query limit.",{"n":3,"edgeList":[[0,1,2],[1,2,4],[2,0,8],[1,0,16]],"queries":[[0,1,2],[0,2,5]]},[False,True],
["Edge weight must be strictly less than limit.","Query answers must preserve original order."],
"For every query run a traversal, ignoring edges whose weight is at least the limit.",
"Sort edges by weight and queries by limit. Union all edges below each current limit; answer connectivity and restore original query order.",
"O(Q(V+E)) time, O(V+E) graph/visited.","O(E log E+Q log Q+(E+Q)α(V)) time, O(V+E+Q) sorted arrays and DSU.",
'''
def distanceLimitedPathsExist(n,edgeList,queries):
    graph=[[] for _ in range(n)]
    for a,b,weight in edgeList:
        graph[a].append((b,weight));graph[b].append((a,weight))
    answer=[]
    for source,target,limit in queries:
        stack=[source];seen={source}
        while stack:
            node=stack.pop()
            for neighbor,weight in graph[node]:
                if weight<limit and neighbor not in seen:
                    seen.add(neighbor);stack.append(neighbor)
        answer.append(target in seen)
    return answer
''','''
def distanceLimitedPathsExist(n,edgeList,queries):
    parent=list(range(n))
    size=[1]*n
    def find(node):
        while node!=parent[node]:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node
    edges=sorted(edgeList,key=lambda edge:edge[2])
    ordered=sorted(enumerate(queries),key=lambda item:item[1][2])
    answer=[False]*len(queries)
    cursor=0
    for index,(a,b,limit) in ordered:
        while cursor<len(edges) and edges[cursor][2]<limit:
            u,v,_=edges[cursor]
            u,v=find(u),find(v)
            if u!=v:
                if size[u]<size[v]:u,v=v,u
                parent[v]=u;size[u]+=size[v]
            cursor+=1
        answer[index]=find(a)==find(b)
    return answer
''',[({"n":2,"edgeList":[[0,1,5]],"queries":[[0,1,6],[0,1,5]]},[True,False])],["Why sort queries by increasing limit?","As limits increase, previously eligible edges remain eligible, so DSU updates can be reused monotonically."])

add(2050,"Compute minimum total months to complete courses with prerequisite edges and individual durations, allowing parallel study.",{"n":3,"relations":[[1,3],[2,3]],"time":[3,2,5]},8,
["A course begins only after every prerequisite finishes.","Independent courses can run in parallel."],
"Repeatedly scan unscheduled courses and compute finish time once all prerequisites have known finish times.",
"Topological BFS tracks each dependent's maximum predecessor finish time, scheduling it when indegree becomes zero.",
"O(V(V+E)) repeated-scan time, O(V+E) space.","O(V+E) time and space.",
'''
def minimumTime(n,relations,time):
    prerequisites=[[] for _ in range(n)]
    for a,b in relations:prerequisites[b-1].append(a-1)
    finish=[None]*n
    completed=0
    while completed<n:
        for course in range(n):
            if finish[course] is None and all(finish[p] is not None for p in prerequisites[course]):
                finish[course]=time[course]+max((finish[p] for p in prerequisites[course]),default=0)
                completed+=1
    return max(finish)
''','''
def minimumTime(n,relations,time):
    from collections import deque
    graph=[[] for _ in range(n)]
    indegree=[0]*n
    for a,b in relations:graph[a-1].append(b-1);indegree[b-1]+=1
    finish=time[:]
    queue=deque(i for i in range(n) if indegree[i]==0)
    while queue:
        course=queue.popleft()
        for neighbor in graph[course]:
            finish[neighbor]=max(finish[neighbor],finish[course]+time[neighbor])
            indegree[neighbor]-=1
            if indegree[neighbor]==0:queue.append(neighbor)
    return max(finish)
''',[({"n":1,"relations":[],"time":[5]},5)],["Why take maximum of predecessor finish times?","Prerequisites execute concurrently, but this course must wait for the latest one."])

add(2092,"Find everyone knowing a secret after all meetings; sharing is instantaneous within meetings at the same time.",{"n":6,"meetings":[[1,2,5],[2,3,8],[1,5,10]],"firstPerson":1},[0,1,2,3,5],
["Meetings are processed chronologically.","At the same timestamp, chains can transmit instantly.","Earlier missed meetings cannot transmit retroactively."],
"Group meetings by timestamp. Repeatedly scan each time group and spread until no new person learns.",
"Group by time, build temporary adjacency among participants, and BFS from those already informed, propagating only within this time group.",
"O(M²+M log M) worst-case repeated scans, O(n+M) storage.","O(M log M+M+n) time, O(n+M) group graph and known set.",
'''
def findAllPeople(n,meetings,firstPerson):
    from itertools import groupby
    known={0,firstPerson}
    ordered=sorted(meetings,key=lambda meeting:meeting[2])
    for time,group in groupby(ordered,key=lambda meeting:meeting[2]):
        edges=list(group)
        changed=True
        while changed:
            changed=False
            for a,b,_ in edges:
                if (a in known)!=(b in known):
                    known.update((a,b));changed=True
    return sorted(known)
''','''
def findAllPeople(n,meetings,firstPerson):
    from itertools import groupby
    from collections import deque
    known={0,firstPerson}
    ordered=sorted(meetings,key=lambda meeting:meeting[2])
    for time,group in groupby(ordered,key=lambda meeting:meeting[2]):
        graph={}
        for a,b,_ in group:
            graph.setdefault(a,[]).append(b)
            graph.setdefault(b,[]).append(a)
        queue=deque(person for person in graph if person in known)
        while queue:
            person=queue.popleft()
            for neighbor in graph[person]:
                if neighbor not in known:
                    known.add(neighbor)
                    queue.append(neighbor)
    return sorted(known)
''',[({"n":4,"meetings":[[3,1,3],[1,2,2],[0,3,3]],"firstPerson":3},[0,1,3]),({"n":5,"meetings":[[2,3,1],[1,2,1],[3,4,1]],"firstPerson":1},[0,1,2,3,4])],["Why group equal timestamps before spreading?","A person informed at that timestamp can immediately relay the secret through another simultaneous meeting, regardless of input order."])

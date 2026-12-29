from lessons import add

add(104,"Find the maximum number of nodes from a binary tree root to any leaf.",{"root":[3,9,20,None,None,15,7]},3,
["Empty tree has depth zero.","A single node has depth one."],
"Enumerate root-to-leaf paths with a stack, tracking each path depth and maximum depth.",
"Use recursive postorder: the depth of a node is one plus the larger depth of its children.",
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
"Compute heights once using postorder recursion. At each node update global best with left+right while returning 1+max(left,right).",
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
"Use BFS in natural left-to-right order, appending values to the corresponding end of a deque depending on level direction.",
"O(n) time, O(h) recursion plus O(n) output.","O(n) time, O(w) queue and level deque excluding output; w maximum width.",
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
''',[({"root":[]},[]),({"root":[1,2,3]},[[1],[3,2]])],["Why enqueue children in natural order even on reversed levels?","Only output orientation changes; the next level still needs normal breadth-first discovery order."])

add(105,"Reconstruct a binary tree from its preorder and inorder traversal of unique values.",{"preorder":[3,9,20,15,7],"inorder":[9,3,15,20,7]},[3,9,20,None,None,15,7],
["Preorder starts with root; inorder splits left and right.","Values are distinct."],
"Take first preorder value, find it by linear search in inorder, and slice traversal arrays to recursively construct the two subtrees.",
"Map inorder values to indices and use one advancing preorder cursor with inclusive inorder boundaries; avoid search and slicing.",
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
"DFS visit right before left, recording only the first node reached at each new depth.",
"O(n) time, O(w) queue.","O(n) time, O(h) DFS stack; improves auxiliary space on wide trees but not on skewed trees.",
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
"Postorder recursion returns a found target or ancestor. If both child calls find a target, current is LCA; otherwise return the non-null result.",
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
"Use DFS with an original-to-clone map. Allocate and memoize a clone before visiting neighbors to handle cycles.",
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
''',[({"adjList":[[]]},[[]]),({"adjList":[]},[])],["Why memoize before cloning neighbors?","A neighbor may lead back to the same original; the existing copy breaks the recursive cycle."])

add(200,"Count connected islands of 1s in a grid using four-directional adjacency.",{"grid":[["1","1","0","0"],["1","0","0","1"],["0","0","1","1"]]},2,
["Diagonal land does not connect.","All-water grid has zero islands."],
"Collect land coordinates and repeatedly expand a component by scanning the remaining land for adjacent cells until no new land joins.",
"Scan cells once. When an unvisited land cell is found, run DFS/BFS flood fill and mark its entire component visited.",
"O(L³) loose time bound for repeated pairwise scans; O(L) space, L land cells.","O(rows·cols) time and O(rows·cols) visited/stack space.",
'''
def numIslands(grid):
    land={(r,c) for r in range(len(grid)) for c in range(len(grid[0])) if grid[r][c]=="1"}
    islands=0
    while land:
        component={land.pop()}
        islands+=1
        changed=True
        while changed:
            changed=False
            for cell in list(land):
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
"Build prerequisite-to-course edges and indegrees. Use Kahn's topological BFS: process zero-indegree courses and decrement dependents.",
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
''',[({"numCourses":2,"prerequisites":[[1,0],[0,1]]},False),({"numCourses":2,"prerequisites":[]},True)],["What does an unfinished graph with no zero-indegree course mean?","Every remaining vertex depends on another remaining vertex, which implies a directed cycle."])

add(684,"Find the redundant edge in an undirected tree with one extra edge.",{"edges":[[1,2],[1,3],[2,3]]},[2,3],
["Return the cycle-closing edge in input order.","Vertices are numbered 1 through n."],
"Before adding each edge, run DFS on the previously accepted graph to check if its endpoints are already connected.",
"Use disjoint-set union with path compression and union by size. If endpoints have the same representative before union, the edge creates a cycle.",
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
''',[({"edges":[[1,2],[2,3],[3,4],[1,4],[1,5]]},[1,4])],["Why does a same-root edge create a cycle?","A preexisting path joins its endpoints; adding another connection closes that path into a cycle."])

add(743,"Find the time for a signal to reach all nodes along directed weighted edges, or -1 if unreachable.",{"times":[[2,1,1],[2,3,1],[3,4,1]],"n":4,"k":2},2,
["Edge weights are nonnegative.","Every node must be reachable.","The answer is the largest shortest-path distance."],
"Use Bellman-Ford relaxation across all edges for up to n−1 passes.",
"Dijkstra's algorithm: repeatedly finalize the smallest tentative distance from a min-heap; relax outgoing edges and skip stale entries.",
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
''',[({"times":[[1,2,1]],"n":2,"k":1},1),({"times":[[1,2,1]],"n":2,"k":2},-1)],["Why can Dijkstra trust the smallest popped distance?","With nonnegative weights, a route through a not-yet-finalized vertex cannot later improve that smallest cost."])

add(787,"Find the cheapest flight from src to dst with at most k intermediate stops.",{"n":4,"flights":[[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]],"src":0,"dst":3,"k":1},700,
["k stops permits at most k+1 edges.","A cheaper route with too many edges is invalid."],
"Enumerate routes with at most k+1 flights via DFS, retain the lowest valid cost.",
"Perform at most k+1 Bellman-Ford rounds. Each round reads the previous distances and writes a copy, preventing multiple extra edges in a single round.",
"O(b^(k+1)) search paths, O(V+E+k) space; b maximum outgoing degree.","O((k+1)E) time, O(V) distance storage.",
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
''',[({"n":3,"flights":[[0,1,100],[1,2,100],[0,2,500]],"src":0,"dst":2,"k":0},500),({"n":3,"flights":[[0,1,1]],"src":0,"dst":2,"k":1},-1)],["Why copy distance before each round?","Using freshly updated entries could traverse multiple edges in a single round and violate the stop limit."])

add(994,"Find minutes until all fresh oranges rot through four-neighbor infection, or -1 if impossible.",{"grid":[[2,1,1],[1,1,0],[0,1,1]]},4,
["All initially rotten oranges spread simultaneously.","Empty cells block infection.","No fresh oranges means zero minutes."],
"Scan the entire grid each minute, record all fresh cells adjacent to rotten cells and rot them simultaneously.",
"Start a multi-source BFS from every rotten cell. Each queue level advances one minute; count remaining fresh cells.",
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
''',[({"grid":[[2,1,1],[0,1,1],[1,0,1]]},-1),({"grid":[[0,2]]},0)],["Why process queue levels separately?","Newly rotten oranges cannot infect others until the next minute; each level represents one simultaneous wave."])

add(210,"Return a valid course completion order, or an empty list if a prerequisite cycle exists.",{"numCourses":4,"prerequisites":[[1,0],[2,0],[3,1],[3,2]]},[0,1,2,3],
["Multiple valid orders may exist.","A cycle makes ordering impossible."],
"Repeatedly scan courses in index order, scheduling any whose prerequisites are all completed.",
"Kahn's topological queue: process zero-indegree courses and unlock dependents when their indegrees become zero.",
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
''',[({"numCourses":2,"prerequisites":[[1,0]]},[0,1]),({"numCourses":2,"prerequisites":[[1,0],[0,1]]},[])],["Why is a zero-indegree course safe to schedule?","Every prerequisite has already been completed or there were none."])

add(785,"Determine whether an undirected graph is bipartite, including disconnected components.",{"graph":[[1,3],[0,2],[1,3],[0,2]]},True,
["An odd-length cycle makes bipartition impossible.","Isolated vertices are valid."],
"Try all 2^V assignments of vertices to two sets; check that every edge crosses sets.",
"Color each connected component with BFS, alternating colors across every edge. Reject if neighbors share a color.",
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
''',[({"graph":[[1,2,3],[0,2],[0,1,3],[0,2]]},False),({"graph":[[],[]]},True)],["Why traverse every uncolored vertex?","Disconnected components may contain cycles not reachable from the first starting vertex."])

add(98,"Check whether a binary tree obeys strict BST ordering for every subtree.",{"root":[5,1,4,None,None,3,6]},False,
["Duplicates are invalid.","A deeper node must satisfy ancestor bounds, not just its direct parent."],
"Generate inorder values and check that every consecutive pair is strictly increasing.",
"Pass an exclusive lower and upper bound through recursion; each left child inherits the tighter upper bound, each right child the tighter lower bound.",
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
"Backtrack while matching the next required character; prune mismatches and mark used cells temporarily.",
"O(RC·4^L) loose time, O(L) path space plus visited; L word length.","O(RC·3^(L−1)) worst-case time, O(L) recursion/visited; pruning reduces practical work.",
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
"Use one postorder traversal. Return node value plus the better nonnegative child gain; update a global best using both nonnegative child gains.",
"O(nh) time, O(h) recursion.","O(n) time, O(h) stack.",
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
"Generate possible one-letter mutations during BFS and use a set for dictionary membership; remove a word when discovered.",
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
''',[({"beginWord":"hit","endWord":"cog","wordList":["hot","dot","dog","lot","log"]},0),({"beginWord":"a","endWord":"c","wordList":["a","b","c"]},2)],["Why BFS rather than DFS?","Each transformation has equal cost, and BFS discovers vertices in increasing step distance."])

add(94,"Return the inorder (left, node, right) traversal of a binary tree.",{"root":[1,None,2,3]},[1,3,2],
["Empty tree returns an empty list.","The tree need not be a BST."],
"Use recursive traversal, concatenating left result, root value and right result.",
"Use an explicit stack: descend left, pop and visit, then move right. Store output once without repeatedly copying lists.",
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
"Postorder traversal returns a height or −1 sentinel for imbalance. Propagate −1 without unnecessary work.",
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
''',[({"root":[1,2,2,3,3,None,None,4,4]},False),({"root":[]},True)],["Why propagate −1?","An unbalanced descendant makes the entire tree unbalanced, regardless of ancestor height."])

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
''',[({"root":[1,2,3],"targetSum":5},False),({"root":[],"targetSum":0},False)],["Why check remaining only at a leaf?","An internal prefix with correct sum does not represent a complete root-to-leaf path."])

add(226,"Invert a binary tree by swapping the left and right child of every node.",{"root":[4,2,7,1,3,6,9]},[4,7,2,9,6,3,1],
["Empty tree stays empty.","A single node stays unchanged."],
"Construct a separate mirrored tree by recursively allocating nodes with swapped children.",
"Modify original nodes: swap their child references, then recurse into both resulting subtrees.",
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
''',[({"root":[]},[]),({"root":[2,1,3]},[2,3,1])],["Why invert every node rather than only root?","Mirroring the root swaps entire subtrees, but their internal left/right relationships also need reversing."])

add(572,"Check whether subRoot is structurally identical to some subtree of root.",{"root":[3,4,5,1,2],"subRoot":[4,1,2]},True,
["Matching root value alone is insufficient.","Null child positions matter."],
"At every root node, compare the entire candidate subtree against subRoot recursively.",
"Serialize both with explicit null markers and token boundaries. Use KMP to search the subRoot token sequence in root's preorder tokens.",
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
''',[({"root":[3,4,5,1,2,None,None,None,None,0],"subRoot":[4,1,2]},False)],["Why serialize null markers?","Without them, different structures can yield identical preorder values."])

add(733,"Recolor the four-connected component containing the starting pixel.",{"image":[[1,1,1],[1,1,0],[1,0,1]],"sr":1,"sc":1,"color":2},[[2,2,2],[2,2,0],[2,0,1]],
["If the new color equals the old color, return unchanged.","Only four-neighbor pixels of original color participate."],
"Collect component coordinates by repeatedly scanning for original-color pixels adjacent to already selected coordinates, then recolor.",
"Flood fill using a stack, recoloring a pixel immediately when discovered so it cannot be visited again.",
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
''',[({"image":[[0,0],[0,0]],"sr":0,"sc":0,"color":0},[[0,0],[0,0]])],["Why return immediately if original equals color?","Recoloring would not mark a pixel visited, so neighboring cells could revisit it indefinitely."])

add(102,"Return binary tree values grouped by depth from left to right.",{"root":[3,9,20,None,None,15,7]},[[3],[9,20],[15,7]],
["Empty tree has no levels.","Nodes in one level are ordered left-to-right."],
"Compute height, then traverse from root for each target depth.",
"Use a BFS queue; process exactly the current queue length for each layer before moving to the next.",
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
''',[({"root":[]},[]),({"root":[1]},[[1]])],["Why snapshot the queue length at the start of a level?","Children enqueued while processing belong to the next level, not the current one."])

add(235,"Find the lowest common ancestor of two given nodes in a BST.",{"root":[6,2,8,0,4,7,9,None,None,3,5],"p":2,"q":8},6,
["One target may be an ancestor of the other.","The two targets exist in the tree."],
"Use general binary-tree LCA recursion, searching both children and combining found targets.",
"Use BST order: if both values are below current move left, if both above move right, otherwise current separates them and is the LCA.",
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
''',[({"root":[6,2,8,0,4,7,9,None,None,3,5],"p":2,"q":4},2)],["Why stop when values straddle the current node?","The two targets lie in different branches or one is current; no deeper node can contain both."])

add(547,"Count connected components of cities given a symmetric adjacency matrix.",{"isConnected":[[1,1,0],[1,1,0],[0,0,1]]},2,
["Isolated cities count as provinces.","Connections are undirected."],
"Start from an unassigned city and repeatedly scan remaining cities for a connection to any member of the growing province.",
"Run DFS from every unvisited city, marking all reachable vertices once. Each city scans its matrix row.",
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
''',[({"isConnected":[[1,0],[0,1]]},2),({"isConnected":[[1]]},1)],["Why count only when starting an unvisited city?","All cities reached from a prior start are already members of that same province."])

add(113,"Return all root-to-leaf value paths summing to targetSum.",{"root":[5,4,8,11,None,13,4,7,2,None,None,5,1],"targetSum":22},[[5,4,11,2],[5,8,4,5]],
["Paths must end at leaves.","Negative values prevent pruning merely because a prefix exceeds target."],
"Copy the path at each recursion step, compute sum at leaves, retain matching paths.",
"Reuse one path list and carry remaining sum while descending. Copy only when a matching leaf is reached and undo choices on return.",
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
''',[({"root":[1,2,3],"targetSum":5},[]),({"root":[1],"targetSum":1},[[1]])],["Why copy path only when storing an answer?","The active list is reused during backtracking; copies preserve successful paths without copying every prefix."])

add(114,"Flatten a binary tree into a right-only chain in preorder, changing original node links.",{"root":[1,2,5,3,4,None,6]},[1,None,2,None,3,None,4,None,5,None,6],
["Every left pointer becomes null.","Empty tree stays empty."],
"Collect preorder node references using a stack, then link each node's right to the next and clear left.",
"At each node with a left subtree, find that subtree's rightmost node, attach the original right subtree there, and move the left subtree to the right.",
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
''',[({"root":[]},[]),({"root":[1,2]},[1,None,2])],["Why attach the old right subtree at the rightmost node of the left subtree?","Preorder visits the entire left subtree before the old right subtree."])

add(399,"Evaluate division queries from known equations and ratios; return -1 for unknown relationships.",{"equations":[["a","b"],["b","c"]],"values":[2.0,3.0],"queries":[["a","c"],["b","a"],["a","e"],["a","a"],["x","x"]]},[6.0,0.5,-1.0,1.0,-1.0],
["Each equation implies a reciprocal edge.","Unknown variable divided by itself is still unknown.","Inputs are consistent and values nonzero."],
"For every query, DFS through weighted equation edges, multiplying ratios along one connecting path.",
"Assign each component a common reference potential by graph traversal. A query in the same component is the quotient of potentials; different components are unrelated.",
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
''',[({"equations":[["a","b"]],"values":[4.0],"queries":[["b","a"],["a","a"]]},[0.25,1.0])],["Why divide potentials to answer a ratio?","Both values are relative to the same reference variable, so that common factor cancels."])

add(417,"Find cells from which water can flow to both the Pacific and Atlantic oceans.",{"heights":[[1,2,2],[3,2,3],[2,4,5]]},[[0,1],[0,2],[1,0],[1,1],[1,2],[2,0],[2,1],[2,2]],
["Water travels from a cell to equal or lower neighbors.","Pacific touches top/left; Atlantic touches bottom/right."],
"Start DFS from each cell and follow downhill/equal moves, recording whether either ocean boundary is reached.",
"Reverse flow: run multi-source searches from each ocean boundary; move only uphill/equal. Intersect both reachable sets.",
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
''',[({"heights":[[1]]},[[0,0]])],["Why reverse the inequality for ocean traversal?","A cell can flow down to a reachable cell exactly when its height is at least that reachable cell's height."])

add(695,"Find the greatest area of a four-connected island in a binary grid.",{"grid":[[0,1,0],[1,1,0],[0,0,1]]},3,
["An all-water grid has maximum area zero.","Diagonal land is disconnected."],
"For every land cell, independently traverse its reachable island and measure its area.",
"Scan once, flood-fill every unvisited island, and track its area while marking visited cells globally.",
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
''',[({"grid":[[0,0]]},0),({"grid":[[1,1],[1,1]]},4)],["Why does global visited avoid repeated work?","Every land cell belongs to exactly one connected component and is counted once."])

add(721,"Merge accounts sharing an email, preserving the owner name and sorting each merged email list.",{"accounts":[["John","a@mail.com","b@mail.com"],["John","b@mail.com","c@mail.com"],["Mary","m@mail.com"]]},[["John","a@mail.com","b@mail.com","c@mail.com"],["Mary","m@mail.com"]],
["Matching names alone do not imply the same person.","Shared email connections are transitive."],
"Repeatedly merge account groups with intersecting email sets until no two groups overlap.",
"Use DSU over account indices. Map each email to its first account and union accounts that share it; gather emails by final representative.",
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
''',[({"accounts":[["A","a"],["A","b"]]},[["A","a"],["A","b"]])],["Why group by final representative rather than first owner directly?","Later unions can merge two previously separate email-owner groups."])

add(1091,"Find shortest path length in an n×n binary matrix from top-left to bottom-right, using eight directions and zero cells.",{"grid":[[0,1],[1,0]]},2,
["Both endpoints must be zero.","Diagonal movement is allowed.","Path length counts cells."],
"Repeatedly relax distances among all reachable zero cells until no changes remain.",
"BFS from start; each queue layer adds one step. Mark on enqueue and stop when destination is reached.",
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
''',[({"grid":[[1,0],[0,0]]},-1),({"grid":[[0]]},1)],["Why can BFS stop at first destination visit?","All edges have equal cost, so BFS visits positions in increasing path length."])

add(1631,"Find a path across a height grid minimizing the largest absolute difference between consecutive cells.",{"heights":[[1,2,2],[3,8,2],[5,3,5]]},2,
["Effort is maximum edge difference, not sum.","One cell requires zero effort."],
"Enumerate every simple path by DFS and keep the smallest maximum edge difference; prune paths already no better than best.",
"Use Dijkstra with minimax cost: candidate effort is max(previous effort, edge difference). Pop the smallest effort and relax neighbors.",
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
''',[({"heights":[[1]]},0),({"heights":[[1,2,3],[3,8,4],[5,3,5]]},1)],["Why is Dijkstra still valid for max cost?","Extending a path cannot decrease its maximum edge cost, preserving the greedy ordering property."])

add(297,"Serialize a binary tree and reconstruct the same values and shape from the serialized representation.",{"root":[1,2,3,None,None,4,5]},[1,2,3,None,None,4,5],
["Explicit null markers preserve shape.","Empty tree serializes and deserializes correctly."],
"Use a recursive preorder string with null markers; recursively parse by consuming front tokens from a list.",
"Use preorder tokens and an iterator to consume each token exactly once. Serialize with one shared buffer and reconstruct without front-list deletion.",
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
''',[({"root":[]},[]),({"root":[-1,None,2]},[-1,None,2])],["Why can't preorder values alone restore a general binary tree?","Without null markers the same value order can describe several different branch structures."])

add(815,"Find the minimum number of bus rides to travel from source stop to target stop.",{"routes":[[1,2,7],[3,6,7]],"source":1,"target":6},2,
["Source equal to target needs zero buses.","A route can be ridden between any of its stops.","Return -1 when unreachable."],
"Build an explicit graph of bus routes by comparing route stop sets; BFS among routes containing source until reaching a route containing target.",
"Map each stop to routes serving it. BFS over stops in ride layers, expanding each route only once; enqueue all its stops.",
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
''',[({"routes":[[1,2],[3,4]],"source":1,"target":4},-1),({"routes":[[1,2]],"source":1,"target":1},0)],["Why mark a bus as used globally?","The first time BFS reaches that route is with the fewest rides, so reexpanding it cannot improve any stop."])

add(827,"Return largest island area achievable by changing at most one zero to one.",{"grid":[[1,0],[0,1]]},3,
["A grid already all ones can remain unchanged.","When joining neighbors, count each existing island only once."],
"Try flipping each zero, compute largest component by flood fill, and restore the cell.",
"Label each existing island with a unique ID and area. For every zero, sum areas of distinct adjacent IDs plus one.",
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
''',[({"grid":[[1,1],[1,1]]},4),({"grid":[[0]]},1)],["Why deduplicate adjacent island IDs?","The same island may touch the flipped cell on multiple sides; its area should be added only once."])

"""Authored code breakdowns for the reviewed Trees & Graphs Group A lessons."""

BREAKDOWNS = {
    (103, "brute"): [
        ("levels=[]", "Store one list per depth. The helper stops at a missing child and opens a list the first time it reaches a new depth."),
        ("levels[depth].append(node.val)", "Place the current value in its depth list. Recursing into the left child before the right keeps the nodes at each depth in left-to-right order."),
        ("visit(root,0)", "Fill all levels from the root. Reversing only depths 1, 3, 5, and so on gives the alternating zigzag order."),
    ],
    (103, "fast"): [
        ("from collections import deque", "Use a queue to visit nodes level by level. An empty tree has no levels."),
        ("queue=deque([root])", "Begin with the root as the first frontier. The direction starts left to right."),
        ("while queue:", "Freeze the number of nodes currently waiting. These are exactly the nodes for this level, even as children join the queue behind them."),
        ("if forward:", "Append on the right for a forward level or on the left for a reverse level. The end used for insertion controls the order of the saved level."),
        ("if node.left:", "Queue the left child before the right child to keep traversal order consistent on the next level."),
        ("answer.append(list(level))", "Copy the finished deque into the output and flip the insertion direction for the next level."),
    ],
    (199, "brute"): [
        ("from collections import deque", "Begin the breadth-first scan with the root. Return an empty answer for a missing root."),
        ("while queue:", "Start a fresh level list and read exactly the number of nodes already waiting. Appending their children behind the current frontier keeps those children for the next level."),
        ("answer.append(level[-1])", "Save the last value of the level. The queue visits siblings left to right, so the last value is the one visible from the right."),
    ],
    (199, "fast"): [
        ("answer=[]", "Store one visible value for each depth. The helper stops at missing children."),
        ("if depth==len(answer):", "An answer list of length equal to the depth means this is the first visit to that depth. In a right-first walk this is the rightmost value at that depth."),
        ("visit(node.right,depth+1)", "Explore the right subtree before the left subtree. A left branch can still reach a deeper level that the right branch never reaches."),
        ("visit(root,0)", "Start at depth zero and return the recorded values from top to bottom."),
    ],
    (200, "brute"): [
        ('land={(r,c) for r in range(len(grid)) for c in range(len(grid[0])) if grid[r][c]=="1"}', "Collect the coordinates of every land cell. The set supports membership and removal, and its iteration can jump between rows."),
        ("while land:", "Remove an arbitrary unclaimed cell as a seed. As every prior component is already complete, the seed belongs to another island."),
        ("while changed:", "Repeat the sweep as long as the last one grew the component. Copy the set to a list so removing cells cannot invalidate the iterator."),
        ("if any(abs(cell[0]-r)+abs(cell[1]-c)==1 for r,c in component):", "A Manhattan distance of one means shared sides. Claim any cell that touches the component and arrange another pass if anything joined."),
        ("return islands", "Once every component has been removed from the land set, the number of seeds is the number of islands."),
    ],
    (200, "fast"): [
        ("rows,cols=len(grid),len(grid[0])", "Keep a set of land coordinates already discovered anywhere in the grid."),
        ("for row in range(rows):", "Walk the grid in row-major order. Water cannot start an island, and marked land already belongs to an earlier flood."),
        ("islands+=1", "A new island starts at unvisited land. Count it, put the seed on the stack, and immediately mark it visited."),
        ("while stack:", "Pop a discovered cell and inspect its four side neighbors. Ignore coordinates outside the grid, water, and land already marked."),
        ("visited.add((nr,nc))", "Mark new land at discovery, immediately before pushing it. This ensures two neighbors can never schedule the same cell twice."),
        ("return islands", "After each stack empties, all land connected to the seed has been discovered. The outer scan therefore counts each component once."),
    ],
    (207, "brute"): [
        ("requirements=[set() for _ in range(numCourses)]", "Store each course's prerequisites as a set. This makes it possible to test whether all required courses appear in the completed set."),
        ("completed=set()", "Keep taking sweeps until every course is finished. Record the completed count before each sweep to detect a stalled schedule."),
        ("for course in range(numCourses):", "Finish a course as soon as all its prerequisites are completed. Later courses in the same sweep can use that progress immediately."),
        ("if len(completed)==before:", "When a full sweep changes nothing, every remaining course needs another unfinished course, so a prerequisite cycle prevents completion."),
    ],
    (207, "fast"): [
        ("from collections import deque", "Build a graph from each prerequisite to the courses that depend on it. Each course also has a count of prerequisites still unfinished."),
        ("for course,prerequisite in prerequisites:", "Add the outgoing edge to the prerequisite's list and increment the destination course's count. Each incoming edge contributes one requirement."),
        ("queue=deque(course for course in range(numCourses) if indegree[course]==0)", "Seed the queue with every course whose prerequisites are already satisfied because its count is zero."),
        ("while queue:", "Take a ready course and record it as completed. This frees one requirement for every outgoing neighbor."),
        ("indegree[dependent]-=1", "Decrement the pending count for that neighbor. It becomes ready exactly when the last pending prerequisite is finished."),
        ("return len(completed)==numCourses", "If the queue empties before every course finishes, a cycle has left some courses with unresolved prerequisites."),
    ],
    (787, "brute"): [
        ("graph=[[] for _ in range(n)]", "Index each flight by its departure city so route exploration can iterate over the available next flights."),
        ('best=float("inf")', "Record the cheapest complete route seen. At the destination, compare its total price with the best total so far."),
        ("if remaining==0 or cost>=best:", "Prune a route when it runs out of flights or cannot beat the best known price. Positive flight prices ensure an extension cannot lower its cost."),
        ("for neighbor,price in graph[node]:", "Try each departure with one fewer flight and the fare added to the running total."),
        ("visit(src,k+1,0)", "Allow up to one more flight than the number of intermediate stops. Return −1 if no route ever reached the destination."),
    ],
    (787, "fast"): [
        ('distance=[float("inf")]*n', "Before any flights, only the source is reachable at zero cost. Every other price starts as infinity."),
        ("for round_no in range(k+1):", "Use one round per permitted flight. Copy the current distances so prices for shorter routes carry forward."),
        ("for source,target,price in flights:", "For each flight, compare the current best target price with the old source price plus the fare. Read from the previous round and write into the copy, which prevents chaining two new flights within a round."),
        ("distance=updated", "After checking every flight, the copied row is complete and becomes the input to the next round. The final destination price obeys the stop limit."),
    ],
    (79, "brute"): [
        ("rows,cols=len(board),len(board[0])", "Use a set for cells in the current walk. Reject moves outside the board or back onto a cell used by that walk."),
        ("path+=board[row][col]", "Collect the letter at the new cell. Wait until the path has the same length as the word before comparing them."),
        ("used.add((row,col))", "Mark the cell before trying adjacent moves. Remove it on return so another path can use the cell. The search stops trying neighbors after a match."),
        ('return any(visit(row,col,"") for row in range(rows) for col in range(cols))', "Try every starting cell in row-major order until the first successful spelling."),
    ],
    (79, "fast"): [
        ("rows,cols=len(board),len(board[0])", "Keep the current path's coordinates in a set. A move is rejected for leaving the board, reusing a cell, or mismatching the next required letter."),
        ("if index==len(word)-1:", "The guard has already checked this letter, so matching the last index completes the word."),
        ("used.add((row,col))", "Mark this matching cell while trying its neighbors for the next letter. Then remove the mark so the next candidate path can use it."),
        ("return any(visit(row,col,0) for row in range(rows) for col in range(cols))", "Try each cell as a possible first letter. Stop as soon as one path spells the word."),
    ],
    (124, "brute"): [
        ("def gain(node):", "Find the best downward contribution from this child: extend through only one of its two children, and use zero if the whole branch would lower the total."),
        ("def best(node):", "Try the current node as the top of a path. Score both child contributions through it, then compare with the best paths entirely inside either child subtree."),
        ("return best(root)", "Start from the full tree, so the result considers every possible topmost node. The same child gains can be recomputed at multiple ancestors."),
    ],
    (124, "fast"): [
        ('best=-float("inf")', "Keep one global best sum. A missing child contributes zero. Starting the best sum at negative infinity also handles trees containing only negative values."),
        ("left=max(0,gain(node.left))", "Compute both child branch sums. Each variable holds the usable contribution on its own side: take zero when the returned sum is negative."),
        ("best=max(best,node.val+left+right)", "Score the complete path that bends through this node. Both sides may appear because the path joins one child branch to the other."),
        ("return node.val+max(left,right)", "Return a single downward branch to the parent, using the larger child contribution. This raw return may be negative and is clamped by the caller."),
        ("gain(root)", "Visit the tree once and return the best complete path recorded anywhere. The root's one-branch return is only a helper result."),
    ],
}

# Priority Group A review

This review covers the 25 reported lessons in Group A of A. Basics, B. Intermediate, and C. Trees & Graphs. The rest of the roadmap is outside this review.

The Previous and Next controls step through the work. The values strip should show the working variables and auxiliary storage that the implementation uses, with their current values and never a complexity label such as O(1). A counter such as “pairs tried” measures work, so it belongs in the narration when it helps explain the trace. Returned results are excluded from the auxiliary-space bound. For design problems, the bound includes the storage used by the data structure.

The reported solutions had generic code breakdowns that inferred a variable's purpose from its name. That produced incorrect explanations such as treating Sort Colors' `mid` as a binary-search midpoint. Each reported approach has an authored breakdown that includes the entire implementation and explains its actual decisions. Complexity notes distinguish bounds that rely on expected hash-table performance from deterministic bounds.

## A. Basics

| Lesson | Reported issue and what to check |
| --- | --- |
| 1. Two Sum | The final comparison and completion had identical diagrams. Show the matched indices explicitly at completion. Replace “pairs tried” in the values strip with the live variables and their current values. |
| 242. Valid Anagram | The sorting breakdown said it prepares for “the next search.” Sorting makes the character multisets directly comparable. The optimized count table has at most 26 entries. |
| 49. Group Anagrams | The displayed groups can appear in a different order from the example. The specification accepts any group order and any order within a group. |
| 15. 3Sum | The duplicate skip was missing, match recording was combined with pointer moves, narration repeated, and the index roles were missing. Appended a third `−1` to the existing example so it exercises a duplicate partner after a match. The two expected triplets stay the same. The save, pointer moves, and skip each have their own state. |
| 424. Longest Repeating Character Replacement | Explain why a historical maximum can overstate the current maximum frequency without overstating the best length. Keep the final window and counts tied to the same current interval. |
| 48. Rotate Image | The brute-force opening showed an empty saved grid. The diagram should show the actual copied input before any cell is overwritten. |
| 380. Insert Delete GetRandom O(1) | The reproducible trace showed a single random result without explaining the contract. Each current value is equally likely and the trace is one possible run. |
| 76. Minimum Window Substring | The final live counts, best-window label, and answer disagreed. Check them independently. Show valid windows that fail to improve the best and account for the brute-force work between displayed trials. |

## B. Intermediate

| Lesson | Reported issue and what to check |
| --- | --- |
| 138. Copy List with Random Pointer | A null random reference had no visible step. Distinguish allocating clones from wiring their references. Within the wiring pass, follow the source's actual per-node `next` and `random` writes. |
| 146. LRU Cache | An eviction looked like it ran before `put`. The full-cache removal happens inside the current `put` for a new key, before that key is inserted. |
| 75. Sort Colors | `mid += 1` was described as moving a binary-search midpoint. Here `mid` is the next unclassified slot, and it stays put after a swap from the right. |
| 33. Search in Rotated Sorted Array | One comparison read backwards and a singleton was described as a half. Verify the target bound against the actual retained range and handle a one-position range explicitly. |
| 22. Generate Parentheses | The brute walkthrough implied that all 64 candidates were shown. It displays 25 and accounts for 39 grouped failures. The optimized method shows the forced closing moves before saving the string. Its immutable prefixes take quadratic peak auxiliary space. |
| 78. Subsets | The breakdown omitted adding the chosen item to the active path. Explain that write, the recursive call, and removal on return. Mask and DFS enumeration yield different valid orders. |
| 215. Kth Largest Element | Remove the isolated `k=1` time note. `O(n log(k+1))` covers every valid rank, and the heap uses `O(k)` auxiliary space. |
| 23. Merge k Sorted Lists | The final linked list rendered null as though it were another data node. Show a terminal reference instead. The heap time bound includes visiting the input list heads. |
| 25. Reverse Nodes in k-Group | Step 18's wording did not describe the actual pointer change. Check the original first node's role as the new group tail and the final `8 → None` reference. |
| 4. Median of Two Sorted Arrays | The final cut showed values 14 and 10 on the left. The accepted left partition consists of `A=[1,3,8]` and `B=[2,5,7]`. |

## C. Trees & Graphs

| Lesson | Reported issue and what to check |
| --- | --- |
| 103. Binary Tree Zigzag Level Order Traversal | The breakdown did not explain `visit(node.left)`. DFS visits left before right, then reverses the odd-indexed levels. |
| 199. Binary Tree Right Side View | The breakdown omitted `answer.append(level[-1])`. BFS visits left to right, so the last node on the completed level is the visible node. |
| 200. Number of Islands | The brute solution iterates its remaining-land set, so the trace should say it chooses and scans cells in set order. Optimized DFS marks each land cell visited when pushing it, including the seed. |
| 207. Course Schedule | The optimized graph-build breakdown omitted the indegree increment. Each directed edge contributes one prerequisite to the destination course. |
| 787. Cheapest Flights Within K Stops | The final “before” and “this round” labels both showed the result. The previous round and current update use different distance arrays. The breakdown must include the relaxation, and each round's time includes copying the city distances. |
| 79. Word Search | A real neighbor mismatch was skipped and reaching the final cell was combined with confirming success. Show the rejected attempt, arrival, and the successful match. Brute recursion retains a separate path prefix per level. |
| 124. Binary Tree Maximum Path Sum | At node −3, distinguish the raw optimized return of −3 from the usable gain of 0 when its parent clamps it. The brute gain is clamped directly. The breakdown must name the left and right child gains correctly and distinguish a path through a node from a gain returned to its parent. |

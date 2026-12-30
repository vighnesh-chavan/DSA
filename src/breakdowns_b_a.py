"""Authored code breakdowns for the reviewed Intermediate Group A lessons."""

BREAKDOWNS = {
    (138, 'brute'): [
        ('originals=[]', 'Collect original nodes and bare copies in parallel. Each pair shares an index, so all potential reference targets have a corresponding copy before wiring begins.'),
        ('for index,original in enumerate(originals):', 'Visit one original at a time. Set the corresponding copy’s next reference when a following node exists. If the original has a random target, find its index in the originals and link to the copy at that index. A null target leaves the copy’s reference empty.'),
        ('return copies[0] if copies else None', 'The first copy starts the new list. If the input was empty, there is no head to return.'),
    ],
    (138, 'fast'): [
        ('while current:', 'Create a bare copy for each original and index it by original node identity. Distinct originals with equal values must still receive separate copies.'),
        ('current=head', 'Start a second pass. Retrieve each original’s copy, then use the map to set next and random references before advancing. Looking up a null reference returns None.'),
        ('return clones.get(head)', 'Find the copy of the original head. The lookup also handles an empty list because no copy is stored for None.'),
    ],
    (146, 'brute'): [
        ('values={}', 'Keep cached values in a dictionary and keys in a list from least to most recent. Process calls in order so each lookup sees the effects of earlier calls.'),
        ('if action=="get":', 'A miss returns −1 without changing the list. A hit moves the key to the most-recent end and returns its stored value. Finding the key in the order list can take a scan.'),
        ('else:', 'Inside a put, updating an existing key removes its old position in the order. Inserting a new key into a full cache evicts the least-recent key before storing the new value.'),
        ('values[key]=value', 'Write the value and append the key at the most-recent end. A put has no return value, so the operation response is None.'),
    ],
    (146, 'fast'): [
        ('head,tail=ListNode("LRU"),ListNode("MRU")', 'Use sentinel nodes to make both ends of the doubly linked list uniform. The dictionary stores the node for each key.'),
        ('def unlink(node):', 'Unlink a node by joining its neighbours to each other. To append a node, splice it in immediately before the most-recent sentinel. Both operations change a fixed number of links.'),
        ('for operation in operations:', 'On a get hit, look up the node by key, detach it, and move it to the most-recent end before returning its value. A miss leaves the cache alone.'),
        ('else:', 'Inside a put, detach the existing node for an update. For a new key, evict the first real node if the cache is full, then allocate and record the replacement.'),
        ('append(node)', 'Finish every put by making its node the most recently used. The driver records None as the response to a write.'),
    ],
    (75, 'brute'): [
        ('counts=[0,0,0]', 'Count the three possible values. The tally needs three entries regardless of the number of input positions.'),
        ('write=0', 'Overwrite the same array from left to right. Iterating the counters in order writes all zeros, then ones, then twos in exactly the original quantities.'),
    ],
    (75, 'fast'): [
        ('low=mid=0', 'The pointers mark the next zero slot, the current unchecked position, and the last unchecked position. The checked ones lie from low up to, but excluding, mid.'),
        ('if nums[mid]==0:', 'Swap the zero to the front of the still-relevant range. The value brought back is a checked one or the same zero. Advance both low and mid, which is the scan pointer.'),
        ('elif nums[mid]==2:', 'Swap the two to the back and move high one position left. The value arriving from the back is still unchecked, so keep mid in place.'),
        ('else:', 'A one is already in its proper region. Advance mid by one to examine the next unchecked position. The loop ends when the unchecked region is empty.'),
    ],
    (33, 'brute'): [
        ('for index,number in enumerate(nums):', 'Compare each value with the target. Keep its index so an equality can return the requested position immediately. Rotation does not affect a linear scan.'),
        ('return -1', 'An exhausted scan means no position held the target.'),
    ],
    (33, 'fast'): [
        ('left,right=0,len(nums)-1', 'Search an inclusive range. Check the middle first, so the middle can be excluded from both possible remaining ranges.'),
        ('if nums[left]<=nums[mid]:', 'The left segment is sorted when its first value is at most the middle value. Keep the positions before the middle only when the target is at least the left endpoint and strictly below the middle value.'),
        ('if nums[mid]<target<=nums[right]:', 'If the left segment is not sorted, the right segment is sorted. Keep it only when the target is strictly above the middle value and at most the right endpoint. The final −1 handles an empty range.'),
    ],
    (22, 'brute'): [
        ('from itertools import product', 'Generate each length-2n candidate from the two bracket choices. An opener increases the count of unmatched opening brackets, and a closer decreases it.'),
        ('if balance<0:', 'A negative balance means a closer appeared before any available opener. Stop checking this candidate immediately because later characters cannot fix that prefix.'),
        ('else:', 'The for-loop’s else runs only if the check reached the end without breaking. Keep the string only at balance zero, when every opener found a closer.'),
    ],
    (22, 'fast'): [
        ('answer=[]', 'Save only completed strings. Each recursive call adds a character to a prefix that already has no unmatched closer and uses at most n openers.'),
        ('if opened<n:', 'An opener is legal until the limit of n is reached. A closer is legal when an unmatched opener remains. Once all openers are used, subsequent calls can only take the closer branch.'),
        ('backtrack("",0,0)', 'Start with an empty prefix and zero counts. Each string follows a unique sequence of choices, so a completed string is saved once.'),
    ],
    (78, 'brute'): [
        ('answer=[]', 'Count from zero through the last n-bit mask. Build a new subset for each mask, using one bit per input position. A set bit includes the element at that position.'),
        ('answer.append(current)', 'Save the subset after checking all bits. The subsets come out in mask order. The example output shows a different order for the same subsets.'),
    ],
    (78, 'fast'): [
        ('answer=[]', 'Keep a single mutable path for the current choices. Save a copy of it at each call so future changes do not modify subsets already returned.'),
        ('for index in range(start,len(nums)):', 'Append the number at this index to the path, then recurse from the following index. That keeps choices in increasing index order. Pop the appended number on return so the next branch starts with the same prefix.'),
        ('backtrack(0)', 'Begin at the first index with the empty path. The first call saves the empty subset, then explores every possible first element.'),
    ],
    (215, 'brute'): [
        ('ranked=sorted(nums,reverse=True)', 'Sort a copy in descending order, keeping duplicate occurrences. The first position has rank one.'),
        ('return ranked[k-1]', 'Read index k−1 because ranks start at one and indices start at zero.'),
    ],
    (215, 'fast'): [
        ('import heapq', 'Use a min-heap to track the k largest occurrences seen so far. Its smallest retained value is always at the root.'),
        ('if len(heap)>k:', 'A push can make the heap briefly hold k+1 values. Remove the minimum because the remaining k are at least as large. The final root is the kth largest occurrence.'),
    ],
    (23, 'brute'): [
        ('values=[]', 'Walk every input list and collect every node value. This lets one sort order all values at once.'),
        ('values.sort()', 'Sort the collected values, then allocate and append a new node for each value. The dummy provides a place to attach the first real node.'),
        ('return dummy.next', 'Return the first new node after the dummy. If there were no values, return None.'),
    ],
    (23, 'fast'): [
        ('import heapq', 'Seed the min-heap with the first node of each nonempty list. A serial number breaks value ties without requiring node objects to be ordered.'),
        ('dummy=ListNode(0)', 'Take the smallest current front and save its successor before relinking the node. Append the node to the merged list and clear its old next reference so the merged tail ends here.'),
        ('if next_node:', 'Insert the saved successor when it exists, because it is the next smallest remaining node of that source list. The heap then compares one front per active list.'),
    ],
    (25, 'brute'): [
        ('nodes=[]', 'Save references to the existing nodes in order. This creates a separate array of references while leaving all of the linked list arrows intact.'),
        ('for start in range(0,len(nodes)-k+1,k):', 'Reverse each complete group of references in the array. The stopping bound prevents an incomplete final group from being reversed.'),
        ('for index in range(len(nodes)-1):', 'Rewire each node to the following node in the new array order. Set the final node’s next reference to None and return the first node, or None for an empty list.'),
    ],
    (25, 'fast'): [
        ('dummy=ListNode(0,head)', 'A dummy gives the first group a predecessor. Before changing any links, count k nodes from that predecessor. If the count reaches None, return immediately with the short tail untouched.'),
        ('group_next=kth_node.next', 'Save the first node after the group and use it as the initial previous reference. This makes the original first node, which becomes the reversed group’s tail, point to the rest of the list.'),
        ('while current is not group_next:', 'Save each outgoing next reference before overwriting it, then move to that saved node. Stop at the first node outside the group.'),
        ('old_start=group_prev.next', 'Link the predecessor to the kth node, the group’s new head. Use the group’s new tail as the predecessor for the next group.'),
    ],
    (4, 'brute'): [
        ('merged=[]', 'Keep one cursor per input. Compare the two current values and advance the cursor supplying the smaller value so the output stays sorted.'),
        ('merged.extend(nums1[left:])', 'When one input is exhausted, append the untouched suffix of the other. For odd length read the central value. For even length average the two central values.'),
    ],
    (4, 'fast'): [
        ('if len(nums1)>len(nums2):', 'Search only the shorter array. Its cut fixes how many values must come from the other array to give the left half the required total size.'),
        ('left1=nums1[cut1-1] if cut1 else -float("inf")', 'Read the last left value and first right value in each array. Infinities represent empty sides so the same boundary checks still work.'),
        ('if left1<=right2 and left2<=right1:', 'A valid partition puts every left value at or below every right value. For odd total length the left side holds the median. Otherwise average the largest left and smallest right values.'),
        ('if left1>right2:', 'If A’s left boundary exceeds B’s right boundary, take fewer values from A. If B’s left boundary is too large, take more from A. Each failed partition cuts the search range down.'),
    ],
}

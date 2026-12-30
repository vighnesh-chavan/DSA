"""Authored solution breakdowns for the reviewed Basics lessons."""

BREAKDOWNS = {
    (1, 'brute'): [
        ('for left in range(len(nums)):', 'Pair each index with later indices. The two elements come from different positions, and each unordered pair is tried at most once.'),
        ('if nums[left] + nums[right] == target: # Test this distinct pair', 'Return the two indices as soon as their values sum to the target. The problem guarantees a unique pair.'),
    ],
    (1, 'fast'): [
        ('seen = {}', 'Store the index of each previously visited value so it can serve as a partner later.'),
        ('complement = target - number # Only this value completes the target', 'Subtract the current value from the target to find the only possible partner. If it is already stored, the two indices give the answer.'),
        ('seen[number] = index # Remember this index for later numbers', 'Save the current index after the lookup. That order prevents the current element from matching itself, while allowing two equal values at different indices.'),
    ],
    (242, 'brute'): [
        ('sorted_s = sorted(s)', 'Sort both words into a standard letter order. Each sorted list still contains every occurrence from its original word.'),
        ('return sorted_s == sorted_t', 'The sorted lists are equal exactly when every character occurs the same number of times, which is the anagram condition.'),
    ],
    (242, 'fast'): [
        ('if len(s) != len(t):', 'Words of unequal length cannot have the same letter counts.'),
        ('counts = {}', 'Count every available occurrence in the first word. A missing key represents zero occurrences.'),
        ('for index, char in enumerate(t):', 'Spend one counted occurrence for each letter in the second word. A missing or exhausted letter disproves the anagram. If all letters are spent, equal lengths guarantee no extras remain.'),
    ],
    (49, 'brute'): [
        ('groups = []', 'Keep groups in first-encounter order. Sorting each word gives a signature that ignores letter order but preserves counts.'),
        ('for group in groups:', 'The first word represents its whole group because all members share one signature. Append to the first matching group and stop comparing.'),
        ('groups.append([word])', 'The loop’s else branch runs only when no match caused a break, so this word starts a new group. Either group order or order within a group is valid.'),
    ],
    (49, 'fast'): [
        ('groups = {}', 'Map each letter-count signature to a group. One array of 26 counters is enough to count a single lowercase word.'),
        ('key = tuple(counts)', 'Turn the counts into an immutable key. Anagrams produce the same key, so append to that one group without scanning the other groups.'),
        ('return list(groups.values())', 'Return the grouped words without the signature keys. Their ordering does not affect correctness.'),
    ],
    (15, 'brute'): [
        ('triplets = set()', 'Keep a set of distinct value triples. The nested loops visit three increasing indices, so they cover each combination of positions once.'),
        ('if nums[first] + nums[left] + nums[right] == 0:', 'Only a sum of zero qualifies. Sort its three values before adding it to the set so the same values from different positions collapse to one entry.'),
        ('return [list(triplet) for triplet in sorted(triplets)]', 'Sort the unique triplets for a stable display and convert each tuple to the required list.'),
    ],
    (15, 'fast'): [
        ('nums = sorted(nums)', 'Sort a copy so moving either boundary changes the sum in a predictable direction while leaving the input intact.'),
        ('for first in range(len(nums) - 2):', 'Choose the first value and leave space for two partners. When this anchor repeats, its earlier copy already covered every value triple this one could produce.'),
        ('left, right = first + 1, len(nums) - 1', 'Start with the outermost two partners. With the anchor fixed, even the largest right value cannot rescue a sum below zero, and even the smallest left value cannot rescue one above zero.'),
        ('triplets.append([nums[first], nums[left], nums[right]])', 'Save the triplet at zero, then move both boundaries. With a fixed anchor, either saved value requires the other saved value to reach zero again.'),
        ('while left < right and nums[left] == nums[left - 1]:', 'Continue past any copies of the two just-used partner values. This keeps the next comparison useful and avoids emitting an identical value triplet.'),
        ('return triplets', 'Each reported triplet sums to zero. The anchor and partner skips avoid duplicates without a separate set.'),
    ],
    (424, 'brute'): [
        ('max_length = 0', 'Restart the count map at each possible left edge so it describes only windows starting there.'),
        ('for right in range(left, len(s)):', 'Extend the window by one letter and update its largest count. A window of length L with maximum count F needs exactly L − F replacements.'),
        ('if right - left + 1 - max_frequency <= k:', 'Only windows whose replacement cost fits the budget can improve the answer.'),
    ],
    (424, 'fast'): [
        ('counts = {}', 'Maintain live letter counts for one sliding window. The historical maximum count starts at zero and only increases.'),
        ('for right, char in enumerate(s):', 'Add the new rightmost letter and update the historical maximum before shrinking. The count was actually reached at that moment.'),
        ('while right - left + 1 - max_frequency > k:', 'Drop leftmost letters when the window is longer than the historical maximum plus the budget. Decrement live counts but keep the historical maximum.'),
        ('max_length = max(max_length, right - left + 1)', 'The live window can tie a previously proven length even after losing frequent letters. A window that reached the recorded frequency can be extended to the saved length using at most k replacements, so the length remains achievable.'),
    ],
    (48, 'brute'): [
        ('n = len(matrix)', 'Copy every row so future writes cannot destroy source values that still need to move.'),
        ('for row in range(n):', 'A clockwise turn maps original row r and column c to row c and column n − 1 − r. The two loops cover every source cell, including the center.'),
    ],
    (48, 'fast'): [
        ('n = len(matrix)', 'The matrix is square. A transpose followed by reversing each row makes a clockwise quarter turn.'),
        ('for col in range(row + 1, n):', 'Visit only cells above the main diagonal so each reflected pair swaps exactly once. The diagonal stays put during the transpose.'),
        ('matrix[row].reverse()', 'Reverse every transposed row in place. The combined destination is row c and column n − 1 − r, with no second grid.'),
    ],
    (380, 'brute'): [
        ('import random', 'A dense list holds the current set and supplies uniformly random positions. The operation results are stored separately for the caller.'),
        ('if operation == "insert":', 'Search the list for the value. Append only if it is absent, keeping one slot per distinct value.'),
        ('elif operation == "remove":', 'Check that the value exists before removing it. Removing a middle item shifts all later items left.'),
        ('results.append(random.choice(values))', 'Choose uniformly from the nonempty list. Any stored value is valid, and each appears in exactly one slot.'),
    ],
    (380, 'fast'): [
        ('import random', 'Use a dense list for random access and a dictionary from each stored value to its index.'),
        ('if operation == "insert":', 'Look up duplicates in the dictionary. For a new value, save its destination index before appending it.'),
        ('elif operation == "remove":', 'Find the hole directly in the dictionary. Move the last element into it because the set has no required ordering.'),
        ('positions[last_value] = index', 'Update the moved value’s index, remove the tail slot, and delete the requested key. These same steps also work when the requested value was already at the tail.'),
        ('results.append(random.choice(values))', 'Sample a list slot uniformly. Since the list is dense and has no duplicates, each currently stored value is equally likely.'),
    ],
    (76, 'brute'): [
        ('required = {}', 'Count the required multiplicities in the target. A target letter repeated twice needs two occurrences in the window.'),
        ('for left in range(len(s)):', 'Start a fresh count map at each left edge and extend one character at a time. Track only needed letters.'),
        ('if all(counts.get(c, 0) >= needed for c, needed in required.items()):', 'Check every required count. The first window that covers the target is the shortest one for this start. Save it only when it beats the current record, then move to the next start.'),
        ('return best', 'Return the shortest saved substring, or the original empty string if no window ever met the requirements.'),
    ],
    (76, 'fast'): [
        ('required = {}', 'Store required counts separately from live counts. The variable satisfied counts distinct requirements whose live counts have reached the target.'),
        ('for right, char in enumerate(s):', 'Extend right until every required letter meets its count. Increment the coverage counter only at the threshold crossing, even if later copies are added.'),
        ('while satisfied == len(required):', 'While fully covered, compare the current length to the record and save its indices if it is shorter. Then try removing the leftmost character.'),
        ('if outgoing in required:', 'An outgoing required letter breaks coverage only if there was exactly enough of it. Subtract its count and advance left. If coverage broke, grow right again.'),
        ('return "" if best_length > len(s) else s[best_start:best_start + best_length]', 'Return the saved interval independently of where the live pointers stopped. The sentinel length indicates that no complete window was found.'),
    ],
}

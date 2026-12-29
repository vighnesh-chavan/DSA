# Each lesson defines original explanations, runnable Python, and independently checked examples.
LESSONS = {}
def add(id, goal, args, expected, edges, brute_reason, fast_reason, brute_complexity, fast_complexity, brute, fast, tests, quiz):
    LESSONS[id] = dict(goal=goal,args=args,expected=expected,edges=edges,brute_reason=brute_reason,fast_reason=fast_reason,brute_complexity=brute_complexity,fast_complexity=fast_complexity,brute=brute.strip(),fast=fast.strip(),tests=tests,quiz=quiz)

add(1,"Find the indices of two distinct numbers whose sum equals target.",{"nums":[2,7,11,15],"target":9},[0,1],
["Duplicates can form the answer: [3,3], target 6 → [0,1].","Do not reuse the same index. A valid pair is guaranteed."],
"Try every distinct pair. The second index starts beyond the first so no pair is inspected twice.",
"Store previously seen numbers and their indices. For each number, look for target minus that number before inserting it. This ensures two different positions.",
"O(n²) time for pairs, O(1) auxiliary space. n is the number of values.","O(n) expected time and O(n) space for the hash map; worst-case hash collisions can degrade lookup.",
'''
def twoSum(nums, target):
    for left in range(len(nums)):
        for right in range(left + 1, len(nums)):
            if nums[left] + nums[right] == target: # Test this distinct pair
                return [left, right]
''','''
def twoSum(nums, target):
    seen = {}
    for index, number in enumerate(nums):
        complement = target - number # Only this value completes the target
        if complement in seen:
            return [seen[complement], index]
        seen[number] = index # Remember this index for later numbers
''', [({"nums":[3,3],"target":6},[0,1]),({"nums":[-3,4,3,90],"target":0},[0,2])],
["Why check the map before inserting?","To avoid pairing a number with its own index."])

add(242,"Check whether two lowercase strings contain the same characters with the same frequencies.",{"s":"anagram","t":"nagaram"},True,
["Different lengths cannot match.","Repeated letters matter: aab and abb are different."],
"Sort both strings and compare the arrangements. Equal sorted strings contain the same multiset of characters.",
"Count characters in the first string, subtract counts using the second, and reject any missing or exhausted character. Equal lengths ensure all counts end at zero.",
"O(n log n + m log m) time and O(n+m) space for sorted lists; n,m are string lengths.","O(n+m) expected time, O(1) auxiliary space for the fixed 26-letter alphabet (O(u) for a general alphabet).",
'''
def isAnagram(s, t):
    sorted_s = sorted(s)
    sorted_t = sorted(t)
    return sorted_s == sorted_t
''','''
def isAnagram(s, t):
    if len(s) != len(t):
        return False
    counts = {}
    for index, char in enumerate(s):
        counts[char] = counts.get(char, 0) + 1
    for index, char in enumerate(t):
        if counts.get(char, 0) == 0: # No matching occurrence remains
            return False
        counts[char] -= 1
    return True
''',[({"s":"rat","t":"car"},False),({"s":"aab","t":"abb"},False),({"s":"a","t":"a"},True)],
["Why isn't a set enough?","A set loses the number of occurrences of each character."])

add(125,"Check whether a string reads the same backward after ignoring non-alphanumeric characters and case.",{"s":"A man, a plan, a canal: Panama"},True,
["Only punctuation becomes an empty palindrome.","Case is ignored; digits count as alphanumeric."],
"Build a cleaned lowercase string and compare it with its reverse.",
"Move two pointers inward, skipping non-alphanumeric characters. Every remaining pair must match. Once the pointers cross, every required pair has been verified.",
"O(n) time and O(n) extra space for the cleaned and reversed strings.","O(n) time and O(1) auxiliary space; n is the string length.",
'''
def isPalindrome(s):
    cleaned = ""
    for index, char in enumerate(s):
        if char.isalnum():
            cleaned += char.lower()
    return cleaned == cleaned[::-1]
'''.replace('cleaned = ""','cleaned = []').replace('cleaned += char.lower()','cleaned.append(char.lower())'),'''
def isPalindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        if not s[left].isalnum():
            left += 1
        elif not s[right].isalnum():
            right -= 1
        elif s[left].lower() != s[right].lower():
            return False
        else:
            left += 1
            right -= 1
    return True
''',[({"s":"race a car"},False),({"s":" "},True),({"s":"0P"},False)],
["Why skip punctuation before comparing?","It is excluded by the problem's definition of a valid palindrome."])

add(121,"Find the maximum profit from buying once and selling on a later day, or return zero.",{"prices":[7,1,5,3,6,4]},5,
["Descending prices yield zero.","A single day cannot produce a profit."],
"Compare every possible buy day with each later sell day and retain the largest nonnegative profit.",
"Track the cheapest price seen so far. For each sell day the best purchase is the lowest earlier price. Update the maximum profit, then update the minimum price.",
"O(n²) time and O(1) auxiliary space; n is the number of days.","O(n) time and O(1) auxiliary space.",
'''
def maxProfit(prices):
    max_profit = 0
    for buy in range(len(prices)):
        for sell in range(buy + 1, len(prices)):
            profit = prices[sell] - prices[buy]
            max_profit = max(max_profit, profit)
    return max_profit
''','''
def maxProfit(prices):
    min_price = prices[0]
    max_profit = 0
    for index, price in enumerate(prices):
        profit = price - min_price
        max_profit = max(max_profit, profit)
        min_price = min(min_price, price)
    return max_profit
''',[({"prices":[7,6,4,3,1]},0),({"prices":[5]},0)],
["Why do we need only the lowest earlier price?","For a fixed sell price, subtracting the smallest earlier buy price maximizes profit."])

add(49,"Group words that are anagrams of one another; group and item ordering do not matter.",{"strs":["eat","tea","tan","ate","nat","bat"]},[["eat","tea","ate"],["tan","nat"],["bat"]],
["Empty strings belong in a single group.","Identical words must retain their multiplicity."],
"Keep groups with a representative; sort the current word and compare against each group's sorted representative.",
"Use a 26-entry frequency tuple as a hash key. Two lowercase words are anagrams exactly when their frequency vectors match.",
"O(n² k log k) upper-bound time, O(nk) output plus O(k) temporary space; n words, max length k.","O(n(k+26)) expected time and O(26n) auxiliary key/group storage, excluding output words.",
'''
def groupAnagrams(strs):
    groups = []
    for index, word in enumerate(strs):
        key = sorted(word)
        for group in groups:
            if sorted(group[0]) == key:
                group.append(word)
                break
        else:
            groups.append([word])
    return groups
''','''
def groupAnagrams(strs):
    groups = {}
    for index, word in enumerate(strs):
        counts = [0] * 26
        for char in word:
            counts[ord(char) - ord('a')] += 1
        key = tuple(counts)
        groups.setdefault(key, []).append(word)
    return list(groups.values())
''',[({"strs":[""]},[[""]]),({"strs":["ab","ba","ab"]},[["ab","ba","ab"]])],
["Why convert counts to a tuple?","A tuple of integers is immutable and hashable; a list cannot be a dictionary key."])

add(238,"For each index, return the product of all other values without division.",{"nums":[1,2,3,4]},[24,12,8,6],
["One zero gives nonzero product only at the zero index.","Two zeros make every output zero.","Negative numbers affect sign."],
"For every index multiply every other value; this repeats almost all computations.",
"First store the product strictly to the left of each position. Traverse backward multiplying by a running suffix product that contains only values to its right.",
"O(n²) time; O(1) auxiliary space excluding the result.","O(n) time and O(1) auxiliary space excluding the result; n is the array length.",
'''
def productExceptSelf(nums):
    answer = []
    for index in range(len(nums)):
        product = 1
        for other in range(len(nums)):
            if other != index:
                product *= nums[other]
        answer.append(product)
    return answer
''','''
def productExceptSelf(nums):
    answer = [1] * len(nums)
    prefix = 1
    for index in range(len(nums)):
        answer[index] = prefix # Product strictly before index
        prefix *= nums[index]
    suffix = 1
    for index in range(len(nums) - 1, -1, -1):
        answer[index] *= suffix # Multiply by product strictly after index
        suffix *= nums[index]
    return answer
''',[({"nums":[0,2,3]},[6,0,0]),({"nums":[0,0,3]},[0,0,0]),({"nums":[-1,2]},[2,-1])],
["Why update prefix after assigning answer[index]?","Because the current element must not be included in its own product."])

add(128,"Find the length of the longest consecutive integer sequence, regardless of array order.",{"nums":[100,4,200,1,3,2]},4,
["Empty input returns zero.","Duplicates do not extend a sequence.","Negative integers can be consecutive."],
"Start at every value and repeatedly check for its next integer using a linear list scan. This repeats work for every suffix of a sequence.",
"Build a set. Only start counting at a value with no predecessor; every consecutive run is traversed once.",
"O(n³) worst-case time (n starts, n extensions, n membership scan), O(1) auxiliary space.","O(n) expected time and O(n) space for the set; hash lookup is expected O(1), not guaranteed.",
'''
def longestConsecutive(nums):
    max_length = 0
    for index, number in enumerate(nums):
        current = number
        length = 1
        while current + 1 in nums:
            current += 1
            length += 1
        max_length = max(max_length, length)
    return max_length
''','''
def longestConsecutive(nums):
    numbers = set(nums)
    max_length = 0
    for number in sorted(numbers): # deterministic trace; see note below
        if number - 1 not in numbers:
            current = number
            length = 1
            while current + 1 in numbers:
                current += 1
                length += 1
            max_length = max(max_length, length)
    return max_length
'''.replace("sorted(numbers): # deterministic trace; see note below","numbers:"),[({"nums":[]},0),({"nums":[1,2,2,3]},3),({"nums":[-2,-1,0]},3)],
["Why only start if number - 1 is absent?","Otherwise this value is inside a run already counted from its smallest element."])

add(560,"Count contiguous subarrays whose sum equals k, including arrays with negative values.",{"nums":[1,2,3,-2,2],"k":3},4,
["Zero can produce many overlapping subarrays.","Negative numbers invalidate a monotonic sliding-window strategy.","Initialize the empty prefix with count one."],
"Choose each starting index and extend the ending index while maintaining the sum. Count every matching interval.",
"If current prefix sum is P, any earlier prefix equal to P-k defines a qualifying subarray. Store counts rather than just existence because many earlier prefixes may match.",
"O(n²) time and O(1) auxiliary space.","O(n) expected time and O(n) auxiliary space for prefix frequencies.",
'''
def subarraySum(nums, k):
    total = 0
    for left in range(len(nums)):
        current_sum = 0
        for right in range(left, len(nums)):
            current_sum += nums[right]
            if current_sum == k:
                total += 1
    return total
''','''
def subarraySum(nums, k):
    prefix_counts = {0: 1}
    prefix_sum = 0
    total = 0
    for index, number in enumerate(nums):
        prefix_sum += number
        required_sum = prefix_sum - k
        total += prefix_counts.get(required_sum, 0)
        prefix_counts[prefix_sum] = prefix_counts.get(prefix_sum, 0) + 1
    return total
''',[({"nums":[1,1,1],"k":2},2),({"nums":[0,0],"k":0},3),({"nums":[1,-1,0],"k":0},3)],
["Why record the prefix after counting matches?","Otherwise for k=0 we would count the current prefix as a zero-length subarray."])

add(15,"Return unique value triplets whose sum is zero.",{"nums":[-1,0,1,2,-1,-4]},[[-1,-1,2],[-1,0,1]],
["Repeated values may form a valid triplet, but duplicate triplets are not allowed.","All positive values give no result; [0,0,0] gives one triplet."],
"Enumerate index triples, sort each matching triple and store it in a set to deduplicate.",
"Sort once. Fix each first value, then use two pointers for the remaining target. If the sum is too small move left forward; if too large move right backward. Skip duplicate values.",
"O(n³) expected time; O(r) space for r unique output triplets.","O(n²) time; O(n) space for a sorted copy, excluding output. n is the array length.",
'''
def threeSum(nums):
    triplets = set()
    for first in range(len(nums)):
        for left in range(first + 1, len(nums)):
            for right in range(left + 1, len(nums)):
                if nums[first] + nums[left] + nums[right] == 0:
                    triplets.add(tuple(sorted([nums[first], nums[left], nums[right]])))
    return [list(triplet) for triplet in sorted(triplets)]
''','''
def threeSum(nums):
    nums = sorted(nums)
    triplets = []
    for first in range(len(nums) - 2):
        if first > 0 and nums[first] == nums[first - 1]:
            continue
        left, right = first + 1, len(nums) - 1
        while left < right:
            total = nums[first] + nums[left] + nums[right]
            if total < 0:
                left += 1
            elif total > 0:
                right -= 1
            else:
                triplets.append([nums[first], nums[left], nums[right]])
                left += 1
                right -= 1
                while left < right and nums[left] == nums[left - 1]:
                    left += 1
                while left < right and nums[right] == nums[right + 1]:
                    right -= 1
    return triplets
''',[({"nums":[0,0,0,0]},[[0,0,0]]),({"nums":[1,2,3]},[])],
["Why is moving left safe when the sum is negative?","Every candidate using the same left and a smaller right is no larger, so cannot reach zero."])

add(11,"Choose two vertical walls that enclose the largest container area.",{"height":[1,8,6,2,5,4,8,3,7]},49,
["Two equal walls: area is their height times distance.","Width is index distance, not number of bars between walls."],
"Inspect every pair of walls. Area is the distance times the smaller height, since water spills over the shorter wall.",
"Start with the widest pair. Move the shorter wall inward: keeping it and reducing width cannot improve its area. Moving the taller wall alone cannot raise the limiting height.",
"O(n²) time and O(1) auxiliary space.","O(n) time and O(1) auxiliary space.",
'''
def maxArea(height):
    max_area = 0
    for left in range(len(height)):
        for right in range(left + 1, len(height)):
            width = right - left
            limiting_height = min(height[left], height[right])
            area = width * limiting_height
            max_area = max(max_area, area)
    return max_area
''','''
def maxArea(height):
    left, right = 0, len(height) - 1
    max_area = 0
    while left < right:
        width = right - left
        limiting_height = min(height[left], height[right])
        area = width * limiting_height
        max_area = max(max_area, area)
        if height[left] < height[right]:
            left += 1 # Keeping the shorter wall cannot improve area
        else:
            right -= 1
    return max_area
''',[({"height":[1,1]},1),({"height":[0,2]},0),({"height":[4,3,2,1,4]},16)],
["Which pointer moves if the heights are equal?","Either is safe: the other wall with reduced width cannot improve the current equal-height pair."])

add(3,"Find the longest substring containing no repeated character.",{"s":"abcabcbb"},3,
["Empty string returns 0.","All equal characters → 1; all distinct → full length."],
"Start at each index, extend until the first repeated character, and retain the longest valid substring.",
"Maintain a sliding window and the last index of each character. If a duplicate lies inside the window, jump left beyond its last occurrence. Left never moves backward.",
"O(n²) expected time, O(u) space for u distinct characters.","O(n) expected time and O(u) space; n is string length.",
'''
def lengthOfLongestSubstring(s):
    max_length = 0
    for left in range(len(s)):
        seen = set()
        for right in range(left, len(s)):
            if s[right] in seen:
                break
            seen.add(s[right])
            max_length = max(max_length, right - left + 1)
    return max_length
''','''
def lengthOfLongestSubstring(s):
    last_seen = {}
    left = 0
    max_length = 0
    for right, char in enumerate(s):
        if char in last_seen:
            left = max(left, last_seen[char] + 1)
        last_seen[char] = right
        max_length = max(max_length, right - left + 1)
    return max_length
''',[({"s":""},0),({"s":"bbbbb"},1),({"s":"abba"},2)],
["Why use max when updating left?","An earlier occurrence may be outside the current window; moving left backward would restore invalid characters."])

add(424,"Return the longest substring that can be made uniform with at most k replacements.",{"s":"AABABBA","k":1},4,
["k=0 means longest existing uniform run.","If k is at least the string length, the entire string fits."],
"Extend each possible start, track counts, and evaluate how many characters differ from the most frequent letter.",
"Maintain a sliding window and historical maximum frequency. If window length minus max frequency exceeds k, shrink from left. A stale maximum can retain an invalid current window, but never falsely improve the best length: a window of that size with that historical frequency was already reachable.",
"O(n²) expected time; O(1) space for the 26 uppercase letters.","O(n) expected time, O(1) space for the fixed alphabet; n is string length.",
'''
def characterReplacement(s, k):
    max_length = 0
    for left in range(len(s)):
        counts = {}
        max_frequency = 0
        for right in range(left, len(s)):
            char = s[right]
            counts[char] = counts.get(char, 0) + 1
            max_frequency = max(max_frequency, counts[char])
            if right - left + 1 - max_frequency <= k:
                max_length = max(max_length, right - left + 1)
    return max_length
''','''
def characterReplacement(s, k):
    counts = {}
    left = 0
    max_frequency = 0
    max_length = 0
    for right, char in enumerate(s):
        counts[char] = counts.get(char, 0) + 1
        max_frequency = max(max_frequency, counts[char])
        while right - left + 1 - max_frequency > k:
            counts[s[left]] -= 1
            left += 1
        max_length = max(max_length, right - left + 1)
    return max_length
''',[({"s":"ABAB","k":2},4),({"s":"AAAA","k":0},4),({"s":"ABCDE","k":0},1)],
["What does window length minus most frequent count represent?","The number of characters that must be replaced to make the window uniform."])

add(209,"Return the minimum length of a contiguous subarray with sum at least target, or zero if none exists. Values are positive.",{"target":7,"nums":[2,3,1,2,4,3]},2,
["No qualifying interval → 0.","An individual value at least target → 1.","Positivity is essential to the sliding window."],
"Extend every starting position until the sum reaches target, keeping the shortest qualifying interval.",
"Expand right to grow the sum. While the sum is at least target, record the length and remove the left element. Positivity ensures removing a left value cannot increase the sum.",
"O(n²) time, O(1) space.","O(n) time because each pointer moves at most n times; O(1) extra space.",
'''
def minSubArrayLen(target, nums):
    min_length = len(nums) + 1
    for left in range(len(nums)):
        current_sum = 0
        for right in range(left, len(nums)):
            current_sum += nums[right]
            if current_sum >= target:
                min_length = min(min_length, right - left + 1)
                break
    return min_length if min_length <= len(nums) else 0
''','''
def minSubArrayLen(target, nums):
    left = 0
    current_sum = 0
    min_length = len(nums) + 1
    for right, number in enumerate(nums):
        current_sum += number
        while current_sum >= target:
            min_length = min(min_length, right - left + 1)
            current_sum -= nums[left]
            left += 1
    return min_length if min_length <= len(nums) else 0
''',[({"target":4,"nums":[1,4,4]},1),({"target":11,"nums":[1,1,1]},0)],
["Why shrink while the sum still qualifies?","We want the shortest interval for each right endpoint, not just the first one."])

add(53,"Find the largest sum of any non-empty contiguous subarray.",{"nums":[-2,1,-3,4,-1,2,1,-5,4]},6,
["All-negative input: return the largest element, not zero.","A single element is the answer."],
"Consider every starting index and extend the end, accumulating each candidate sum.",
"Kadane's algorithm tracks the best sum ending at the current index. Either extend the previous subarray or start fresh at the current number. Taking the maximum over all endings covers every optimal interval.",
"O(n²) time, O(1) auxiliary space.","O(n) time and O(1) space.",
'''
def maxSubArray(nums):
    max_sum = nums[0]
    for left in range(len(nums)):
        current_sum = 0
        for right in range(left, len(nums)):
            current_sum += nums[right]
            max_sum = max(max_sum, current_sum)
    return max_sum
''','''
def maxSubArray(nums):
    current_sum = nums[0]
    max_sum = nums[0]
    for index in range(1, len(nums)):
        number = nums[index]
        current_sum = max(number, current_sum + number)
        max_sum = max(max_sum, current_sum)
    return max_sum
''',[({"nums":[-3,-2,-5]},-2),({"nums":[5]},5),({"nums":[1,2,3]},6)],
["Why discard a negative running sum?","Adding it to a later subarray can only lower that subarray's sum."])

add(48,"Rotate a square matrix clockwise by 90 degrees in place.",{"matrix":[[1,2,3],[4,5,6],[7,8,9]]},[[7,4,1],[8,5,2],[9,6,3]],
["A 1×1 matrix stays unchanged.","Transpose across the main diagonal, not the anti-diagonal."],
"Copy the matrix and place every old cell (row,col) at (col,n-1-row). This uses extra storage and is not the required constant-space solution.",
"Transpose the matrix by swapping cells above the main diagonal with their mirrors, then reverse every row. This maps (r,c) → (c,r) → (c,n-1-r). Both operations mutate the input.",
"O(n²) time and O(n²) auxiliary space; n is matrix side length.","O(n²) time and O(1) auxiliary space.",
'''
def rotate(matrix):
    n = len(matrix)
    original = [row[:] for row in matrix]
    for row in range(n):
        for col in range(n):
            matrix[col][n - 1 - row] = original[row][col]
''','''
def rotate(matrix):
    n = len(matrix)
    for row in range(n):
        for col in range(row + 1, n):
            matrix[row][col], matrix[col][row] = matrix[col][row], matrix[row][col]
    for row in range(n):
        matrix[row].reverse()
''',[({"matrix":[[1]]},[[1]]),({"matrix":[[1,2],[3,4]]},[[3,1],[4,2]])],
["Why only swap cells above the diagonal?","Swapping both triangles would undo each swap."])

add(5,"Return a longest contiguous palindromic substring.",{"s":"cbbd"},"bb",
["Single characters are palindromes.","Even-length palindromes have a center between two characters.","In ties, any longest palindrome is valid."],
"Test every substring by comparing it with its reverse and keep the longest match.",
"Every palindrome has a center. Expand around each character and each gap until a mismatch or boundary. Retain the longest expanded interval.",
"O(n³) time, O(n) temporary space for slices.","O(n²) time and O(1) working space excluding returned substring.",
'''
def longestPalindrome(s):
    best = ""
    for left in range(len(s)):
        for right in range(left, len(s)):
            candidate = s[left:right + 1]
            if candidate == candidate[::-1] and len(candidate) > len(best):
                best = candidate
    return best
''','''
def longestPalindrome(s):
    best_start = 0
    best_length = 1
    for center in range(len(s)):
        for offset in (0, 1):
            left, right = center, center + offset
            while left >= 0 and right < len(s) and s[left] == s[right]:
                length = right - left + 1
                if length > best_length:
                    best_start, best_length = left, length
                left -= 1
                right += 1
    return s[best_start:best_start + best_length]
''',[({"s":"a"},"a"),({"s":"racecar"},"racecar"),({"s":"aaaa"},"aaaa")],
["Why consider gaps between characters?","An even-length palindrome such as bb has no single central character."])

add(347,"Return the k values with the largest frequencies, in any order.",{"nums":[1,1,1,2,2,3],"k":2},[1,2],
["k can equal the number of distinct values.","Negative values are valid keys.","Result order is unimportant."],
"Calculate frequency for each distinct value, sort values by frequency, and take the first k.",
"Count frequencies once, then put each value in a bucket indexed by its frequency. Traverse buckets from largest frequency downward until k values are collected.",
"O(n+u log u) expected time and O(u) auxiliary space; u distinct values, n total values.","O(n) expected time and O(n) auxiliary space for counts and buckets.",
'''
def topKFrequent(nums, k):
    counts = {}
    for index, number in enumerate(nums):
        counts[number] = counts.get(number, 0) + 1
    ranked = sorted(counts, key=counts.get, reverse=True)
    return ranked[:k]
''','''
def topKFrequent(nums, k):
    counts = {}
    for index, number in enumerate(nums):
        counts[number] = counts.get(number, 0) + 1
    buckets = [[] for _ in range(len(nums) + 1)]
    for number, frequency in counts.items():
        buckets[frequency].append(number)
    answer = []
    for frequency in range(len(nums), 0, -1):
        for number in buckets[frequency]:
            answer.append(number)
            if len(answer) == k:
                return answer
''',[({"nums":[4],"k":1},[4]),({"nums":[-1,-1,2],"k":1},[-1])],
["Why can the biggest bucket index be n?","No number can occur more often than the total number of input elements."])

add(380,"Design a set supporting insert, remove and uniformly random selection in expected constant time.",{"operations":[["insert",1],["insert",2],["remove",1],["getRandom",None],["insert",2],["remove",3]]},[True,True,True,2,False,False],
["Inserting an existing value or removing a missing value returns False.","getRandom is called only on a nonempty set.","Deleting the last element must not leave a stale map entry."],
"Keep values in a list. Membership checks and middle deletions scan or shift elements. Random indexing is constant time.",
"Keep a dense values list and a value-to-index map. Swap the last value into the removed position, update its index, pop the last slot and delete the removed key. Uniform random index means uniform random value.",
"Insert/remove O(n) time, getRandom O(1), O(n) storage for n current elements.","Insert/remove/getRandom expected amortized O(1); O(n) storage. Hash collisions or list resizing can make individual operations slower.",
'''
def run_operations(operations):
    import random
    values = []
    results = []
    for operation, value in operations:
        if operation == "insert":
            if value in values:
                results.append(False)
            else:
                values.append(value)
                results.append(True)
        elif operation == "remove":
            if value not in values:
                results.append(False)
            else:
                values.remove(value)
                results.append(True)
        else:
            results.append(random.choice(values))
    return results
''','''
def run_operations(operations):
    import random
    values = []
    positions = {}
    results = []
    for operation, value in operations:
        if operation == "insert":
            if value in positions:
                results.append(False)
            else:
                positions[value] = len(values)
                values.append(value)
                results.append(True)
        elif operation == "remove":
            if value not in positions:
                results.append(False)
            else:
                index = positions[value]
                last_value = values[-1]
                values[index] = last_value
                positions[last_value] = index
                values.pop()
                del positions[value]
                results.append(True)
        else:
            results.append(random.choice(values))
    return results
''',[({"operations":[["insert",9],["remove",9],["insert",7],["getRandom",None]]},[True,True,True,7])],
["Why swap with the last element instead of shifting?","Only one index changes; shifting would require updating every later map entry."])

add(42,"Compute how many unit squares of rain water are trapped between elevation bars.",{"height":[0,1,0,2,1,0,1,3,2,1,2,1]},6,
["A monotonic elevation profile traps no water.","The first and last bars cannot trap water themselves.","A valley may trap multiple units at one index."],
"For each index scan left and right for the tallest boundary on each side. Water is the smaller boundary height minus the current bar height. Sum those nonnegative quantities.",
"Maintain left and right maximum heights. Process the side with the smaller current maximum; the opposite side already guarantees a boundary at least that high. After updating the chosen maximum, compute local water and advance that pointer.",
"O(n²) time, O(1) extra space; n bars.","O(n) time and O(1) extra space.",
'''
def trap(height):
    total_water = 0
    for index in range(len(height)):
        left_max = 0
        right_max = 0
        for scan_left in range(index + 1):
            left_max = max(left_max, height[scan_left])
        for scan_right in range(index, len(height)):
            right_max = max(right_max, height[scan_right])
        water = min(left_max, right_max) - height[index]
        total_water += water
    return total_water
''','''
def trap(height):
    left, right = 0, len(height) - 1
    left_max = right_max = 0
    total_water = 0
    while left <= right:
        if left_max <= right_max:
            left_max = max(left_max, height[left])
            water = left_max - height[left]
            total_water += water
            left += 1
        else:
            right_max = max(right_max, height[right])
            water = right_max - height[right]
            total_water += water
            right -= 1
    return total_water
''',[({"height":[4,2,0,3,2,5]},9),({"height":[1,2,3]},0),({"height":[2,0,2]},2)],
["Why is the smaller known maximum enough to calculate water?","The other side already contains a boundary at least as high. Any taller unknown boundary cannot change the limiting height."])

add(76,"Find the shortest substring of s that contains every character of t, including duplicates; return empty if impossible.",{"s":"ADOBECODEBANC","t":"ABC"},"BANC",
["Target duplicates count: AAB requires two As.","If no covering substring exists, return an empty string.","A target longer than source cannot be covered."],
"Try each start and extend until the substring covers all required character counts. Keep the shortest qualifying interval.",
"Maintain required counts, window counts, and the number of distinct requirements satisfied. Expand right until all are satisfied; shrink left until a requirement breaks. Each right endpoint's shortest valid window is considered.",
"O(n²u + m) upper-bound time; O(u) counts, n source length, m target length, u distinct target characters.","O(n+m) expected time and O(u) auxiliary space for target counts (window tracks only target letters).",
'''
def minWindow(s, t):
    required = {}
    for char in t:
        required[char] = required.get(char, 0) + 1
    best = ""
    for left in range(len(s)):
        counts = {}
        for right in range(left, len(s)):
            char = s[right]
            if char in required:
                counts[char] = counts.get(char, 0) + 1
            if all(counts.get(c, 0) >= needed for c, needed in required.items()):
                candidate = s[left:right + 1]
                if not best or len(candidate) < len(best):
                    best = candidate
                break
    return best
''','''
def minWindow(s, t):
    required = {}
    for char in t:
        required[char] = required.get(char, 0) + 1
    counts = {}
    satisfied = 0
    left = 0
    best_start = 0
    best_length = len(s) + 1
    for right, char in enumerate(s):
        if char in required:
            counts[char] = counts.get(char, 0) + 1
            if counts[char] == required[char]:
                satisfied += 1
        while satisfied == len(required):
            if right - left + 1 < best_length:
                best_start, best_length = left, right - left + 1
            outgoing = s[left]
            if outgoing in required:
                if counts[outgoing] == required[outgoing]:
                    satisfied -= 1
                counts[outgoing] -= 1
            left += 1
    return "" if best_length > len(s) else s[best_start:best_start + best_length]
''',[({"s":"a","t":"aa"},""),({"s":"aaab","t":"aab"},"aab"),({"s":"a","t":"a"},"a")],
["When does satisfied decrease?","Only when removing a required character whose count was exactly at its required threshold."])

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
"O(n log(n+1) + m log(m+1)) time and O(n+m) auxiliary space for sorted lists. n and m are the input lengths.","O(n+m) time and O(1) auxiliary space for the fixed 26-letter alphabet. n and m are the input lengths. With an expanding alphabet, the dictionary uses space proportional to the distinct letters and the linear time assumes constant-time hash operations.",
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
"Remember the cheapest price so far. For each day, selling today earns today’s price minus that cheapest price. Keep the largest profit seen.",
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
"Count how often each of the 26 letters appears in a word. Two words are anagrams exactly when all 26 counts match, so those counts are the group label.",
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
["Why convert counts to a tuple?","A tuple cannot change, so Python accepts it as a dictionary key. A list can change, so it is not accepted."])

add(238,"For each index, return the product of all other values without division.",{"nums":[1,2,3,4]},[24,12,8,6],
["One zero gives nonzero product only at the zero index.","Two zeros make every output zero.","Negative numbers affect sign."],
"For every index multiply every other value; this repeats almost all computations.",
"First store the product of everything to the left of each position. Then go from right to left and multiply by the product of everything to the right.",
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
"Put all values in a set. Start counting only at a value whose previous number is missing, because that is where a run begins. Each run is then counted once.",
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
"Keep the running sum. If it is P now, every earlier running sum equal to P − k marks a subarray that adds up to k. Store how many times each running sum appeared, because each one counts.",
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
"O(n³) expected time with hash-set deduplication. The set uses O(r) auxiliary space, where n is the array length and r is the number of unique output triplets.","O(n²) time and O(n) auxiliary space for a sorted copy, excluding the output. n is the array length.",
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
"Grow a window to the right and remember the highest letter count seen. If window length minus that count is more than k, move left forward by one. An old high count is harmless: the window only gets longer when some letter beats that count.",
"O(n²) time and O(1) auxiliary space. n is the string length, and the count table has at most 26 entries.","O(n) time and O(1) auxiliary space. n is the string length, each pointer advances at most n times, and the count table has at most 26 entries.",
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
"Move right to grow the sum. While the sum is at least the target, record the length and drop the leftmost value. All values are positive, so dropping one always makes the sum smaller.",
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
"At each number, keep the best sum that ends exactly there: either add the number to the previous sum or start again from it. The largest of these sums is the answer. This is called Kadane’s algorithm.",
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
"Swap each cell above the main diagonal with its mirror cell below it, then reverse every row. The two moves together turn the grid 90 degrees clockwise, inside the same grid.",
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
"Keep the values in a list and remember each value’s position in a map. To remove a value, move the last value into its place, update that position, then drop the last slot. A random position then gives every value the same chance.",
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
"Keep the highest wall seen from each side. Work on the side whose highest wall is lower: the other side is already high enough, so this wall sets the water level.",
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
"Move right until the window has every needed letter. Then move left to shrink it until a needed letter is lost, saving the shortest window each time.",
"O(n²u + m) time and O(n+u) auxiliary space for substring copies and count tables. n and m are the source and target lengths, and u is the number of distinct target letters.","O(n+m) time for the fixed English-letter alphabet and O(u) auxiliary space excluding the returned substring. n and m are the source and target lengths, and u is the number of distinct target letters.",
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

add(387,"Return the index of the first character that occurs exactly once, or -1.",{"s":"loveleetcode"},2,
["No unique character returns -1.","If every character is unique, return 0."],
"Check each character's count in the whole string; stop at the first count of one.",
"Count each character once, then scan the original order for the first frequency of one.",
"O(n²) time, O(1) extra space.","O(n) expected time, O(1) extra space for the fixed alphabet.",
'''
def firstUniqChar(s):
    for index, char in enumerate(s):
        if s.count(char) == 1:
            return index
    return -1
''','''
def firstUniqChar(s):
    counts = {}
    for index, char in enumerate(s):
        counts[char] = counts.get(char, 0) + 1
    for index, char in enumerate(s):
        if counts[char] == 1:
            return index
    return -1
''',[({"s":"aabb"},-1),({"s":"z"},0)],["Why iterate the original string again?","The required result is the earliest index, not just any unique character."])

add(217,"Determine if at least one value appears twice.",{"nums":[1,2,3,1]},True,
["A single value gives False.","Negative numbers and zero are ordinary set keys."],
"Compare every distinct pair of indices.",
"Remember earlier values in a set; if the current number is already present, a duplicate exists.",
"O(n²) time, O(1) space.","O(n) expected time, O(n) auxiliary space.",
'''
def containsDuplicate(nums):
    for left in range(len(nums)):
        for right in range(left + 1, len(nums)):
            if nums[left] == nums[right]:
                return True
    return False
''','''
def containsDuplicate(nums):
    seen = set()
    for index, number in enumerate(nums):
        if number in seen:
            return True
        seen.add(number)
    return False
''',[({"nums":[1]},False),({"nums":[-1,0,-1]},True)],["What does the set represent?","Exactly the values inspected before the current iteration."])

add(283,"Move all zeros to the end in place, preserving relative order of nonzero values.",{"nums":[0,1,0,3,12]},[1,3,12,0,0],
["All zeros remain zeros.","No zeros: input is unchanged."],
"Collect nonzero values separately, then write them back followed by zeros. This uses extra space.",
"Use a write pointer to place each nonzero value as it is read. Fill the rest with zeros; nonzero order is preserved because read visits left to right.",
"O(n) time and O(n) auxiliary space.","O(n) time, O(1) auxiliary space.",
'''
def moveZeroes(nums):
    nonzero = []
    for index, number in enumerate(nums):
        if number != 0:
            nonzero.append(number)
    nums[:] = nonzero + [0] * (len(nums) - len(nonzero))
''','''
def moveZeroes(nums):
    write = 0
    for read in range(len(nums)):
        if nums[read] != 0:
            nums[write] = nums[read]
            write += 1
    while write < len(nums):
        nums[write] = 0
        write += 1
''',[({"nums":[0,0]},[0,0]),({"nums":[1,2]},[1,2])],["Why is overwriting nums[write] safe?","write never gets ahead of read; unprocessed entries are not overwritten."])

add(88,"Merge sorted nums2 into nums1 in place, using the trailing reserved slots in nums1.",{"nums1":[1,2,3,0,0,0],"m":3,"nums2":[2,5,6],"n":3},[1,2,2,3,5,6],
["m=0: copy all nums2 values.","n=0: nums1 already contains the answer.","Zero can be a real value within the first m entries."],
"Copy nums1's valid part, concatenate nums2 and sort. This ignores the opportunity to merge sorted arrays.",
"Fill the destination from right to left, choosing the larger of the two unmerged tail values. Reserved slots mean we never overwrite needed nums1 elements.",
"O((m+n) log(m+n)) time and O(m+n) auxiliary space.","O(m+n) time and O(1) auxiliary space; m,n are valid lengths.",
'''
def merge(nums1, m, nums2, n):
    nums1[:] = sorted(nums1[:m] + nums2)
''','''
def merge(nums1, m, nums2, n):
    left = m - 1
    right = n - 1
    write = m + n - 1
    while right >= 0:
        if left >= 0 and nums1[left] > nums2[right]:
            nums1[write] = nums1[left]
            left -= 1
        else:
            nums1[write] = nums2[right]
            right -= 1
        write -= 1
''',[({"nums1":[0],"m":0,"nums2":[1],"n":1},[1]),({"nums1":[1],"m":1,"nums2":[],"n":0},[1])],["Why stop when right is negative?","All nums2 elements have been placed; remaining nums1 elements already occupy correct positions."])

add(169,"Return the value occurring more than half the time; a majority is guaranteed.",{"nums":[2,2,1,1,1,2,2]},2,
["A single element is the majority.","The majority need not be the largest numerical value."],
"Count the occurrences of every candidate until one exceeds n//2.",
"Keep one candidate and a count. An equal value adds one, a different value cancels one, and at zero the next value becomes the candidate. The majority value appears more than half the time, so it cannot be fully cancelled.",
"O(n²) time, O(1) auxiliary space.","O(n) time and O(1) auxiliary space.",
'''
def majorityElement(nums):
    for index, number in enumerate(nums):
        count = nums.count(number)
        if count > len(nums) // 2:
            return number
''','''
def majorityElement(nums):
    candidate = None
    count = 0
    for index, number in enumerate(nums):
        if count == 0:
            candidate = number
        if number == candidate:
            count += 1
        else:
            count -= 1
    return candidate
''',[({"nums":[7]},7),({"nums":[3,3,4]},3)],["Would we need verification without the guarantee?","Yes. Without the guarantee, count the candidate once more to be sure it really appears more than half the time."])

add(14,"Find the longest prefix shared by every string.",{"strs":["flower","flow","flight"]},"fl",
["An empty word forces an empty prefix.","One word returns itself."],
"Compare characters column by column across all strings until the first mismatch or a string ends.",
"Take the first and the last word in alphabetical order. Every other word lies between them, so whatever these two share at the start, all words share.",
"O(n(k+1)) time, O(k) working space for prefix; n words, k shortest length.","O(nL) worst-case time to compare extremes (L maximum length), O(1) working space excluding output. This is an alternative, not an asymptotic improvement.",
'''
def longestCommonPrefix(strs):
    prefix = []
    for index, char in enumerate(strs[0]):
        for word in strs:
            if index >= len(word) or word[index] != char:
                return "".join(prefix)
        prefix.append(char)
    return "".join(prefix)
''','''
def longestCommonPrefix(strs):
    smallest = min(strs)
    largest = max(strs)
    index = 0
    while index < len(smallest) and index < len(largest) and smallest[index] == largest[index]:
        index += 1
    return smallest[:index]
''',[({"strs":["dog","racecar","car"]},""),({"strs":[""]},""),({"strs":["abc"]},"abc")],["Why is comparing only the first and last word in alphabetical order enough?","A word that did not share their common start would be sorted before the first or after the last."])

add(28,"Return the first starting index of needle in haystack, or -1.",{"haystack":"sadbutsad","needle":"sad"},0,
["Needle longer than haystack returns -1.","Overlapping pattern prefixes should not be discarded blindly."],
"Try every possible start and compare needle with each candidate slice.",
"For each place in the needle, store how many of its last letters repeat its first letters. After a mismatch, continue from that repeat, so the haystack is never read twice. This is called KMP.",
"O((n-m+1)m) worst-case time, O(m) temporary slice space when n≥m.","O(n+m) time and O(m) extra space; n haystack length, m needle length.",
'''
def strStr(haystack, needle):
    for index in range(len(haystack) - len(needle) + 1):
        if haystack[index:index + len(needle)] == needle:
            return index
    return -1
''','''
def strStr(haystack, needle):
    if not needle:
        return 0
    lps = [0] * len(needle)
    length = 0
    index = 1
    while index < len(needle):
        if needle[index] == needle[length]:
            length += 1
            lps[index] = length
            index += 1
        elif length:
            length = lps[length - 1]
        else:
            index += 1
    matched = 0
    for index, char in enumerate(haystack):
        while matched and char != needle[matched]:
            matched = lps[matched - 1]
        if char == needle[matched]:
            matched += 1
        if matched == len(needle):
            return index - matched + 1
    return -1
''',[({"haystack":"leetcode","needle":"leeto"},-1),({"haystack":"abababca","needle":"ababca"},2)],["What does lps[i] store?","How many letters at the end of needle[0..i] are the same as the letters at its start, not counting the whole piece."])

add(167,"Find two numbers in a sorted array that sum to target. Return their 1-based indices.",{"numbers":[2,7,11,15],"target":9},[1,2],
["Indices are one-based, unlike Two Sum.","Duplicates may form the unique solution."],
"Inspect all pairs and return the matching indices plus one.",
"Start at both ends. If sum is too small, even the largest right cannot make the current left work; move left. If too large, move right.",
"O(n²) time, O(1) auxiliary space.","O(n) time, O(1) extra space.",
'''
def twoSum(numbers, target):
    for left in range(len(numbers)):
        for right in range(left + 1, len(numbers)):
            if numbers[left] + numbers[right] == target:
                return [left + 1, right + 1]
''','''
def twoSum(numbers, target):
    left, right = 0, len(numbers) - 1
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target:
            return [left + 1, right + 1]
        if total < target:
            left += 1
        else:
            right -= 1
''',[({"numbers":[2,3,4],"target":6},[1,3]),({"numbers":[-1,0],"target":-1},[1,2])],["Why can we avoid a hash map?","Sorted order lets each comparison safely eliminate one remaining boundary."])

add(189,"Rotate nums to the right by k steps in place.",{"nums":[1,2,3,4,5,6,7],"k":3},[5,6,7,1,2,3,4],
["k larger than n wraps around.","k=0 or k multiple of n leaves array unchanged."],
"Move the last value to the front k mod n times. Each front insertion shifts the list.",
"After reducing k modulo n, reverse the full array, then reverse the first k values and the remaining n-k values separately. This swaps the two blocks and restores their internal order.",
"O(n·(k mod n)) time and O(1) auxiliary space (ignoring list resize capacity).","O(n) time and O(1) auxiliary space.",
'''
def rotate(nums, k):
    for step in range(k % len(nums)):
        last = nums.pop()
        nums.insert(0, last)
''','''
def rotate(nums, k):
    k %= len(nums)
    nums.reverse()
    left, right = 0, k - 1
    while left < right:
        nums[left], nums[right] = nums[right], nums[left]
        left += 1
        right -= 1
    left, right = k, len(nums) - 1
    while left < right:
        nums[left], nums[right] = nums[right], nums[left]
        left += 1
        right -= 1
''',[({"nums":[-1,-100,3,99],"k":2},[3,99,-1,-100]),({"nums":[1],"k":9},[1])],["Why reverse each block after the full reverse?","The full reverse swaps the blocks but reverses their internal order; the block reversals restore it."])

add(36,"Validate a partially filled 9×9 Sudoku board; dots are empty and only uniqueness matters.",{"board":[list(x) for x in ["53..7....","6..195...",".98....6.","8...6...3","4..8.3..1","7...2...6",".6....28.","...419..5","....8..79"]]},True,
["Dots never count as duplicates.","A valid partial board need not be solvable.","A repeated digit in any row, column or 3×3 box invalidates the board."],
"Check each row, each column and each box separately with sets.",
"Visit each cell once and add its digit to the set of its row, its column and its 3 × 3 box. If the digit is already in one of them, the board is invalid.",
"O(81) time and O(9) temporary space for the fixed board.","O(81) time and O(81) space; both are constants for a fixed 9×9 board. Single pass trades space for simpler state.",
'''
def isValidSudoku(board):
    for row in range(9):
        values = [v for v in board[row] if v != "."]
        if len(values) != len(set(values)):
            return False
    for col in range(9):
        values = [board[row][col] for row in range(9) if board[row][col] != "."]
        if len(values) != len(set(values)):
            return False
    for box_row in range(0, 9, 3):
        for box_col in range(0, 9, 3):
            values = [board[row][col] for row in range(box_row, box_row + 3) for col in range(box_col, box_col + 3) if board[row][col] != "."]
            if len(values) != len(set(values)):
                return False
    return True
''','''
def isValidSudoku(board):
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    for row in range(9):
        for col in range(9):
            digit = board[row][col]
            if digit == ".":
                continue
            box = (row // 3) * 3 + col // 3
            if digit in rows[row] or digit in cols[col] or digit in boxes[box]:
                return False
            rows[row].add(digit)
            cols[col].add(digit)
            boxes[box].add(digit)
    return True
''',[({"board":[list("11.......")]+[list(".........") for _ in range(8)]},False),({"board":[list(".........") for _ in range(9)]},True)],["Why not check whether the puzzle has a full solution?","The task only asks whether the filled cells break a rule, not whether the puzzle can be finished."])

add(438,"Return all starting indices where a substring is an anagram of p.",{"s":"cbaebabacd","p":"abc"},[0,6],
["If p is longer than s, no window fits.","Repeated characters in p require repeated occurrences."],
"Sort every length-m substring and compare it with sorted p.",
"Slide a window as long as the pattern. Add the letter that enters, remove the one that leaves, and compare the letter counts with those of the pattern.",
"O((n-m+1)m log m) time, O(m) extra space when n≥m.","O(n+m) time and O(1) auxiliary space for 26 lowercase letters; n=|s|, m=|p|.",
'''
def findAnagrams(s, p):
    target = sorted(p)
    answer = []
    for left in range(len(s) - len(p) + 1):
        right = left + len(p) - 1
        if sorted(s[left:right + 1]) == target:
            answer.append(left)
    return answer
''','''
def findAnagrams(s, p):
    required = [0] * 26
    counts = [0] * 26
    for char in p:
        required[ord(char) - 97] += 1
    answer = []
    left = 0
    for right, char in enumerate(s):
        counts[ord(char) - 97] += 1
        if right - left + 1 > len(p):
            counts[ord(s[left]) - 97] -= 1
            left += 1
        if right - left + 1 == len(p) and counts == required:
            answer.append(left)
    return answer
''',[({"s":"abab","p":"ab"},[0,1,2]),({"s":"a","p":"ab"},[])],["Why remove exactly one character when the window exceeds m?","Every iteration adds exactly one character, so the window needs at most one removal."])

add(525,"Find the longest contiguous binary subarray containing equal numbers of 0 and 1.",{"nums":[0,1,0,0,1,1,0]},6,
["All zeros or all ones → zero.","A balanced prefix starting at index 0 must be considered."],
"Extend every start, treating zero as -1 and one as +1. Balance zero means equal counts.",
"Count 1 as plus one and 0 as minus one. When the running balance has a value seen before, the part in between has equal numbers of both. Keep the first position of each balance to get the longest part.",
"O(n²) time and O(1) auxiliary space.","O(n) expected time and O(n) auxiliary space.",
'''
def findMaxLength(nums):
    max_length = 0
    for left in range(len(nums)):
        balance = 0
        for right in range(left, len(nums)):
            balance += 1 if nums[right] == 1 else -1
            if balance == 0:
                max_length = max(max_length, right - left + 1)
    return max_length
''','''
def findMaxLength(nums):
    first_index = {0: -1}
    balance = 0
    max_length = 0
    for index, number in enumerate(nums):
        balance += 1 if number == 1 else -1
        if balance in first_index:
            max_length = max(max_length, index - first_index[balance])
        else:
            first_index[balance] = index
    return max_length
''',[({"nums":[0,1]},2),({"nums":[0,0]},0),({"nums":[0,1,0]},2)],["Why preserve the earliest index?","It gives the longest possible interval for a repeated balance."])

add(713,"Count contiguous subarrays whose product is strictly less than k; all values are positive.",{"nums":[10,5,2,6],"k":100},8,
["k≤1 yields zero, because each product is at least 1.","A product equal to k is not counted."],
"Extend each possible start, multiplying values until the product reaches k.",
"Grow a window to the right and drop left values while the product is too big. Every subarray that ends at right and starts inside the window is valid, so add the window length.",
"O(n²) time, O(1) auxiliary space.","O(n) time and O(1) auxiliary space.",
'''
def numSubarrayProductLessThanK(nums, k):
    total = 0
    for left in range(len(nums)):
        product = 1
        for right in range(left, len(nums)):
            product *= nums[right]
            if product >= k:
                break
            total += 1
    return total
''','''
def numSubarrayProductLessThanK(nums, k):
    if k <= 1:
        return 0
    left = 0
    product = 1
    total = 0
    for right, number in enumerate(nums):
        product *= number
        while product >= k:
            product //= nums[left]
            left += 1
        total += right - left + 1
    return total
''',[({"nums":[1,2,3],"k":0},0),({"nums":[2,2],"k":4},2),({"nums":[1,1,1],"k":2},6)],["Why add right-left+1?","Each start position from left to right gives one valid subarray ending at right."])

add(567,"Return whether s2 contains any permutation of s1 as a contiguous substring.",{"s1":"ab","s2":"eidbaooo"},True,
["If target is longer than source, return False.","Target duplicates must be counted."],
"Compare sorted target with each equal-length substring.",
"Slide a window as long as the first word over the second word and keep its letter counts. If the counts match, the window is a rearrangement of the first word.",
"O((n-m+1)m log m) time for n≥m, O(m) extra space.","O(n+m) time and O(1) auxiliary space for the fixed alphabet.",
'''
def checkInclusion(s1, s2):
    target = sorted(s1)
    for left in range(len(s2) - len(s1) + 1):
        right = left + len(s1) - 1
        if sorted(s2[left:right + 1]) == target:
            return True
    return False
''','''
def checkInclusion(s1, s2):
    required = [0] * 26
    counts = [0] * 26
    for char in s1:
        required[ord(char) - 97] += 1
    left = 0
    for right, char in enumerate(s2):
        counts[ord(char) - 97] += 1
        if right - left + 1 > len(s1):
            counts[ord(s2[left]) - 97] -= 1
            left += 1
        if right - left + 1 == len(s1) and counts == required:
            return True
    return False
''',[({"s1":"ab","s2":"eidboaoo"},False),({"s1":"aa","s2":"baa"},True)],["How does this differ from finding all anagrams?","It stops immediately when the first matching frequency window is found."])

add(152,"Find the maximum product of a non-empty contiguous subarray.",{"nums":[2,3,-2,4]},6,
["Zero separates product runs.","Two negatives may produce a large positive product.","A single negative value is the answer when alone."],
"Extend every start, multiplying each new value, and remember the greatest product.",
"At each position keep both the largest and the smallest product ending there. A negative number swaps them, so the smallest can become the largest. Also consider starting again here.",
"O(n²) time and O(1) extra space.","O(n) time and O(1) extra space.",
'''
def maxProduct(nums):
    max_product = nums[0]
    for left in range(len(nums)):
        product = 1
        for right in range(left, len(nums)):
            product *= nums[right]
            max_product = max(max_product, product)
    return max_product
''','''
def maxProduct(nums):
    current_max = current_min = nums[0]
    max_product = nums[0]
    for index in range(1, len(nums)):
        number = nums[index]
        previous_max = current_max
        previous_min = current_min
        current_max = max(number, previous_max * number, previous_min * number)
        current_min = min(number, previous_max * number, previous_min * number)
        max_product = max(max_product, current_max)
    return max_product
''',[({"nums":[-2,0,-1]},0),({"nums":[-2,3,-4]},24),({"nums":[-3]},-3)],["Why keep the minimum product too?","A very negative product becomes a large positive one when multiplied by another negative number."])

add(73,"If a matrix cell is zero, set its entire row and column to zero in place.",{"matrix":[[1,1,1],[1,0,1],[1,1,1]]},[[1,0,1],[0,0,0],[1,0,1]],
["Remember original zero locations before modifying anything.","First row and first column need independent flags."],
"Find all original zero rows and columns using sets, then clear matching positions.",
"Use the first row and the first column to note which columns and rows must become zero. First remember whether they had a zero themselves. Clear the inside, then clear them last.",
"O(mn) time and O(m+n) auxiliary space.","O(mn) time, O(1) auxiliary space; m rows and n columns.",
'''
def setZeroes(matrix):
    zero_rows, zero_cols = set(), set()
    for row in range(len(matrix)):
        for col in range(len(matrix[0])):
            if matrix[row][col] == 0:
                zero_rows.add(row)
                zero_cols.add(col)
    for row in range(len(matrix)):
        for col in range(len(matrix[0])):
            if row in zero_rows or col in zero_cols:
                matrix[row][col] = 0
''','''
def setZeroes(matrix):
    m, n = len(matrix), len(matrix[0])
    first_row_zero = 0 in matrix[0]
    first_col_zero = any(matrix[row][0] == 0 for row in range(m))
    for row in range(1, m):
        for col in range(1, n):
            if matrix[row][col] == 0:
                matrix[row][0] = 0
                matrix[0][col] = 0
    for row in range(1, m):
        for col in range(1, n):
            if matrix[row][0] == 0 or matrix[0][col] == 0:
                matrix[row][col] = 0
    if first_row_zero:
        for col in range(n):
            matrix[0][col] = 0
    if first_col_zero:
        for row in range(m):
            matrix[row][0] = 0
''',[({"matrix":[[0,1],[1,1]]},[[0,0],[0,1]]),({"matrix":[[1,2]]},[[1,2]])],["Why not clear each zero row immediately?","The new zeros would look like original ones, and too many rows and columns would be cleared."])

add(54,"Return matrix elements in clockwise spiral order.",{"matrix":[[1,2,3],[4,5,6],[7,8,9]]},[1,2,3,6,9,8,7,4,5],
["Single row or column must not be repeated.","Non-square matrices have different row and column bounds."],
"Simulate movement using direction vectors and a visited set; turn when the next cell is outside or already visited.",
"Maintain top, bottom, left and right boundaries. Walk each side of the remaining rectangle, shrink bounds, and check that the next side still exists.",
"O(mn) time, O(mn) auxiliary visited storage excluding the output.","O(mn) time, O(1) extra space excluding output.",
'''
def spiralOrder(matrix):
    m, n = len(matrix), len(matrix[0])
    directions = [(0,1),(1,0),(0,-1),(-1,0)]
    direction = 0
    row, col = 0, 0
    visited = set()
    answer = []
    for step in range(m * n):
        answer.append(matrix[row][col])
        visited.add((row,col))
        delta_row, delta_col = directions[direction]
        next_row, next_col = row + delta_row, col + delta_col
        if not (0 <= next_row < m and 0 <= next_col < n) or (next_row,next_col) in visited:
            direction = (direction + 1) % 4
            delta_row, delta_col = directions[direction]
        row += delta_row
        col += delta_col
    return answer
''','''
def spiralOrder(matrix):
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    answer = []
    while top <= bottom and left <= right:
        for col in range(left, right + 1):
            answer.append(matrix[top][col])
        top += 1
        for row in range(top, bottom + 1):
            answer.append(matrix[row][right])
        right -= 1
        if top <= bottom:
            for col in range(right, left - 1, -1):
                answer.append(matrix[bottom][col])
            bottom -= 1
        if left <= right:
            for row in range(bottom, top - 1, -1):
                answer.append(matrix[row][left])
            left += 1
    return answer
''',[({"matrix":[[1,2,3]]},[1,2,3]),({"matrix":[[1],[2],[3]]},[1,2,3])],["Why check bounds before bottom and left traversals?","The remaining rectangle may already be empty after traversing its top or right side."])

add(74,"Search a matrix whose rows are sorted and each row begins after the previous row's last value.",{"matrix":[[1,3,5,7],[10,11,16,20],[23,30,34,60]],"target":16},True,
["Target may be outside the entire value range.","One row or column still obeys global sorted order."],
"Scan every cell and stop on a match.",
"Read row after row, the whole matrix is one sorted list. Position mid is in row mid // n and column mid % n, so binary search works without copying anything.",
"O(mn) time; O(1) auxiliary space.","O(log(mn)) time and O(1) auxiliary space; m rows, n columns.",
'''
def searchMatrix(matrix, target):
    for row in range(len(matrix)):
        for col in range(len(matrix[0])):
            if matrix[row][col] == target:
                return True
    return False
''','''
def searchMatrix(matrix, target):
    m, n = len(matrix), len(matrix[0])
    left, right = 0, m * n - 1
    while left <= right:
        mid = (left + right) // 2
        row, col = mid // n, mid % n
        value = matrix[row][col]
        if value == target:
            return True
        if value < target:
            left = mid + 1
        else:
            right = mid - 1
    return False
''',[({"matrix":[[1,3],[5,7]],"target":4},False),({"matrix":[[1]],"target":1},True)],["Why does binary search work across rows?","Each row starts with a value larger than the end of the row before it, so the whole reading order is sorted."])

add(151,"Reverse word order in a string and normalize spaces to single separators.",{"s":"  the sky   is blue  "},"blue is sky the",
["Leading, trailing and repeated spaces are removed.","A one-word string returns that word."],
"Parse words left to right into a list, reverse their order, and join with one space.",
"Scan from the right, skip spaces, locate the previous word's start and append it directly. In Python both approaches require linear output/storage; split-join is usually preferred.",
"O(n) time and O(n) auxiliary/output space.","O(n) time and O(n) space for words/output; n is the input length. No asymptotic improvement over split-join.",
'''
def reverseWords(s):
    words = s.split()
    words.reverse()
    return " ".join(words)
''','''
def reverseWords(s):
    words = []
    right = len(s) - 1
    while right >= 0:
        while right >= 0 and s[right] == " ":
            right -= 1
        if right < 0:
            break
        left = right
        while left >= 0 and s[left] != " ":
            left -= 1
        words.append(s[left + 1:right + 1])
        right = left
    return " ".join(words)
''',[({"s":" hello world "},"world hello"),({"s":"a"},"a")],["Why collect words instead of reversing single letters?","The problem changes only word order, not the letters inside each word."])

add(1004,"Return the longest consecutive sequence of ones after flipping at most k zeros.",{"nums":[1,1,1,0,0,0,1,1,1,1,0],"k":2},6,
["k=0: find the longest existing run of ones.","If k covers all zeros, the entire array fits."],
"Extend every start until the number of zeros exceeds k; keep the maximum valid length.",
"Track zeros in a sliding window. Expand right, and while zeros exceed k, shrink left. Record valid window lengths.",
"O(n²) time and O(1) auxiliary space.","O(n) time, O(1) auxiliary space.",
'''
def longestOnes(nums, k):
    max_length = 0
    for left in range(len(nums)):
        zeros = 0
        for right in range(left, len(nums)):
            if nums[right] == 0:
                zeros += 1
            if zeros > k:
                break
            max_length = max(max_length, right - left + 1)
    return max_length
''','''
def longestOnes(nums, k):
    left = 0
    zeros = 0
    max_length = 0
    for right, number in enumerate(nums):
        if number == 0:
            zeros += 1
        while zeros > k:
            if nums[left] == 0:
                zeros -= 1
            left += 1
        max_length = max(max_length, right - left + 1)
    return max_length
''',[({"nums":[0,0,0],"k":1},1),({"nums":[1,0,1,1],"k":0},2)],["What is always true about the window after shrinking?","After shrinking, the window contains at most k zeros, so flipping them makes it all ones."])

add(303,"Support repeated inclusive range-sum queries on an immutable array.",{"nums":[-2,0,3,-5,2,-1],"queries":[[0,2],[2,5],[0,5]]},[1,-1,-3],
["Single-element range returns that value.","Negative values do not change the prefix difference rule."],
"Sum each requested range directly by visiting its values.",
"Precompute prefix sums with an initial zero. For inclusive [left,right], subtract prefix[left] from prefix[right+1]. Each query then costs constant time.",
"O(qn) worst-case query time, O(1) extra space excluding output; q queries, n values.","O(n) preprocessing, O(1) per query, O(n) space. Total O(n+q).",
'''
def sum_ranges(nums, queries):
    answer = []
    for left, right in queries:
        current_sum = 0
        for index in range(left, right + 1):
            current_sum += nums[index]
        answer.append(current_sum)
    return answer
''','''
def sum_ranges(nums, queries):
    prefix = [0]
    for index, number in enumerate(nums):
        prefix.append(prefix[-1] + number)
    answer = []
    for left, right in queries:
        answer.append(prefix[right + 1] - prefix[left])
    return answer
''',[({"nums":[5],"queries":[[0,0]]},[5])],["Why keep prefix[0]=0?","It naturally handles a range starting at index zero without special cases."])

add(268,"Find the sole missing integer from 0 through n, given n distinct values.",{"nums":[3,0,1]},2,
["Missing number may be 0 or n.","Input values are distinct by guarantee."],
"Check every candidate 0 through n against the list.",
"XOR all indices and values along with n. Equal numbers cancel because x XOR x = 0 and 0 XOR x = x.",
"O(n²) time, O(1) auxiliary space.","O(n) time, O(1) auxiliary space.",
'''
def missingNumber(nums):
    for number in range(len(nums) + 1):
        if number not in nums:
            return number
''','''
def missingNumber(nums):
    missing = len(nums)
    for index, number in enumerate(nums):
        missing ^= index ^ number
    return missing
''',[({"nums":[0,1]},2),({"nums":[1]},0)],["Why initialize with n?","The loop visits indices 0 to n-1, so n must also appear in the expected range."])

add(680,"Determine if deleting at most one character can make s a palindrome.",{"s":"abca"},True,
["Already a palindrome → True.","At the first mismatch either conflicting endpoint could be the removable character."],
"Check the original string and every possible one-character deletion.",
"Move two pointers inward. At the first mismatch, try skipping left or right and verify each remaining interval; no other deletion can repair that mismatch.",
"O(n²) time, O(n) auxiliary space for candidate strings.","O(n) time, O(1) auxiliary space using index scans.",
'''
def validPalindrome(s):
    if s == s[::-1]:
        return True
    for index in range(len(s)):
        candidate = s[:index] + s[index + 1:]
        if candidate == candidate[::-1]:
            return True
    return False
''','''
def validPalindrome(s):
    left, right = 0, len(s) - 1
    while left < right and s[left] == s[right]:
        left += 1
        right -= 1
    if left >= right:
        return True
    for skip_left in (True, False):
        low = left + int(skip_left)
        high = right - int(not skip_left)
        while low < high and s[low] == s[high]:
            low += 1
            high -= 1
        if low >= high:
            return True
    return False
''',[({"s":"aba"},True),({"s":"abc"},False)],["Why only check two deletion candidates?","The first mismatch must be fixed by deleting one of its conflicting endpoints."])

add(383,"Determine whether ransomNote can be constructed using characters of magazine, each occurrence at most once.",{"ransomNote":"aa","magazine":"aab"},True,
["Repeated letters require separate occurrences.","A shorter magazine cannot supply a longer note."],
"Keep available magazine letters in a list and remove one matching occurrence for each note character.",
"Count magazine characters, then consume a count for each required note character. Fail when none remains.",
"O(mn) worst-case time due to scans/removals; O(m) extra space; m magazine length, n note length.","O(m+n) expected time, O(1) auxiliary space for lowercase alphabet.",
'''
def canConstruct(ransomNote, magazine):
    available = list(magazine)
    for index, char in enumerate(ransomNote):
        if char not in available:
            return False
        available.remove(char)
    return True
''','''
def canConstruct(ransomNote, magazine):
    counts = {}
    for char in magazine:
        counts[char] = counts.get(char, 0) + 1
    for index, char in enumerate(ransomNote):
        if counts.get(char, 0) == 0:
            return False
        counts[char] -= 1
    return True
''',[({"ransomNote":"aa","magazine":"ab"},False),({"ransomNote":"a","magazine":"b"},False)],["Why decrease a count after each match?","An individual magazine character occurrence cannot be reused."])

add(205,"Determine if two strings have a one-to-one character mapping preserving order.",{"s":"egg","t":"add"},True,
["One source cannot map to two targets.","Two different source letters cannot map to one target."],
"For each index compare equality relationships with all earlier positions.",
"Maintain dictionaries in both directions. Any conflicting mapping invalidates the bijection.",
"O(n²) time, O(1) auxiliary space.","O(n) expected time and O(u) extra space for u distinct characters.",
'''
def isIsomorphic(s, t):
    if len(s) != len(t):
        return False
    for index in range(len(s)):
        for other in range(index):
            if (s[index] == s[other]) != (t[index] == t[other]):
                return False
    return True
''','''
def isIsomorphic(s, t):
    if len(s) != len(t):
        return False
    forward = {}
    backward = {}
    for index, (source, target) in enumerate(zip(s,t)):
        if source in forward and forward[source] != target:
            return False
        if target in backward and backward[target] != source:
            return False
        forward[source] = target
        backward[target] = source
    return True
''',[({"s":"foo","t":"bar"},False),({"s":"ab","t":"aa"},False),({"s":"paper","t":"title"},True)],["What does the reverse map prevent?","It prevents two distinct source characters mapping to the same target."])

add(724,"Find the leftmost index where the sum to its left equals the sum to its right.",{"nums":[1,7,3,6,5,6]},3,
["An endpoint may be a pivot because the empty side sums to zero.","Return -1 if no pivot exists."],
"Compute left and right sums for every index independently.",
"Precompute total sum, then maintain a running left sum. Derive right sum as total-left-current.",
"O(n²) time, O(n) temporary slice space.","O(n) time, O(1) auxiliary space.",
'''
def pivotIndex(nums):
    for index in range(len(nums)):
        left_sum = sum(nums[:index])
        right_sum = sum(nums[index + 1:])
        if left_sum == right_sum:
            return index
    return -1
''','''
def pivotIndex(nums):
    total = sum(nums)
    left_sum = 0
    for index, number in enumerate(nums):
        right_sum = total - left_sum - number
        if left_sum == right_sum:
            return index
        left_sum += number
    return -1
''',[({"nums":[1,2,3]},-1),({"nums":[2,1,-1]},0)],["Why subtract the current number?","The pivot itself belongs to neither side."])

add(26,"Remove duplicates from a sorted array in place and return the number k of distinct values; first k positions contain them.",{"nums":[0,0,1,1,1,2,2,3,3,4]},[5,[0,1,2,3,4]],
["All equal → k=1.","Only the first k values matter; leftover slots are ignored."],
"Collect distinct values separately, copy them to the prefix and return their count.",
"Sorted order groups duplicates. Advance read through the array, writing only when a value differs from the last distinct value.",
"O(n) time and O(n) auxiliary space.","O(n) time, O(1) auxiliary space.",
'''
def removeDuplicates(nums):
    unique = []
    for index, number in enumerate(nums):
        if not unique or number != unique[-1]:
            unique.append(number)
    nums[:len(unique)] = unique
    return len(unique)
''','''
def removeDuplicates(nums):
    write = 1
    for read in range(1,len(nums)):
        if nums[read] != nums[write - 1]:
            nums[write] = nums[read]
            write += 1
    return write
''',[({"nums":[1,1,1]},[1,[1]]),({"nums":[1,2]},[2,[1,2]])],["Why compare to nums[write-1]?","It is the last retained distinct value, regardless of how many duplicates read skipped."])

add(977,"Return a sorted array of the squares of a nondecreasing integer array.",{"nums":[-4,-1,0,3,10]},[0,1,9,16,100],
["All negatives reverse their order when squared.","Zeros and equal absolute values are valid."],
"Square every element, then sort.",
"The largest absolute value of a sorted interval is at one endpoint. Compare the two squares and fill the result from the end.",
"O(n log n) time and O(n) result/sorting storage.","O(n) time, O(1) auxiliary space excluding output.",
'''
def sortedSquares(nums):
    squares = [number * number for number in nums]
    squares.sort()
    return squares
''','''
def sortedSquares(nums):
    answer = [0] * len(nums)
    left, right = 0, len(nums) - 1
    for write in range(len(nums) - 1, -1, -1):
        left_square = nums[left] ** 2
        right_square = nums[right] ** 2
        if left_square > right_square:
            answer[write] = left_square
            left += 1
        else:
            answer[write] = right_square
            right -= 1
    return answer
''',[({"nums":[-7,-3,-1]},[1,9,49]),({"nums":[0]},[0])],["Why fill from the end?","The next value chosen is the largest remaining square."])

add(392,"Determine if s is a subsequence of t, preserving order but not necessarily adjacency.",{"s":"abc","t":"ahbgdc"},True,
["Empty s is always a subsequence.","A reversed occurrence order is not sufficient."],
"Enumerate index combinations of t of the requested length and compare the selected characters.",
"Scan t once, advancing the pointer into s only on a match. Taking the earliest possible match leaves the most room for remaining characters.",
"O(C(m,n)·n) candidate work in worst case (m=|t|, n=|s|), O(n) temporary space.","O(m) time and O(1) auxiliary space.",
'''
def isSubsequence(s,t):
    from itertools import combinations
    for positions in combinations(range(len(t)),len(s)):
        candidate = "".join(t[index] for index in positions)
        if candidate == s:
            return True
    return False
''','''
def isSubsequence(s,t):
    left = 0
    for right, char in enumerate(t):
        if left < len(s) and s[left] == char:
            left += 1
    return left == len(s)
''',[({"s":"axc","t":"ahbgdc"},False),({"s":"","t":"abc"},True)],["Why is matching the earliest possible character safe?","It never eliminates a later position that could match the remaining subsequence."])

add(643,"Find the maximum average among contiguous subarrays of exactly k values.",{"nums":[1,12,-5,-6,50,3],"k":4},12.75,
["All-negative inputs must not initialize best to zero.","k=n produces the full-array average."],
"Calculate the sum of every length-k slice independently.",
"Compute the first window sum, then slide by subtracting the outgoing value and adding the incoming value. Since all lengths are k, compare sums and divide once.",
"O(nk) time, O(k) temporary slice space.","O(n) time, O(1) auxiliary space.",
'''
def findMaxAverage(nums,k):
    max_sum = sum(nums[:k])
    for left in range(len(nums)-k+1):
        right = left+k-1
        current_sum = 0
        for index in range(left,right+1):
            current_sum += nums[index]
        max_sum = max(max_sum,current_sum)
    return max_sum/k
''','''
def findMaxAverage(nums,k):
    current_sum = 0
    for index in range(k):
        current_sum += nums[index]
    max_sum = current_sum
    left = 0
    for right in range(k,len(nums)):
        current_sum += nums[right] - nums[left]
        left += 1
        max_sum = max(max_sum,current_sum)
    return max_sum/k
''',[({"nums":[-5,-2,-3],"k":2},-2.5),({"nums":[5],"k":1},5.0)],["Why can we compare sums without dividing every time?","Every candidate has the same positive length k."])

add(647,"Count all palindromic substrings by their positions.",{"s":"aaa"},6,
["Duplicate text in different locations counts separately.","Every individual character is a palindrome."],
"Test every possible substring by comparing it with its reverse.",
"Expand around every character and every gap. Each successful matched expansion adds exactly one distinct palindrome.",
"O(n³) time, O(n) temporary slice space.","O(n²) time and O(1) auxiliary space.",
'''
def countSubstrings(s):
    total = 0
    for left in range(len(s)):
        for right in range(left,len(s)):
            candidate = s[left:right+1]
            if candidate == candidate[::-1]:
                total += 1
    return total
''','''
def countSubstrings(s):
    total = 0
    for center in range(len(s)):
        for offset in (0,1):
            left,right = center,center+offset
            while left >= 0 and right < len(s) and s[left] == s[right]:
                total += 1
                left -= 1
                right += 1
    return total
''',[({"s":"abc"},3),({"s":"aba"},4)],["Why do we count each successful expansion?","Every expansion has a unique center and radius, hence a unique substring position."])

add(523,"Check whether any contiguous subarray of length at least two has a sum divisible by positive k.",{"nums":[23,2,4,6,7],"k":6},True,
["Adjacent zeros give sum zero, divisible by positive k.","Length one is insufficient even if its value is divisible by k."],
"Try every start and extend end, checking length and divisibility.",
"Equal prefix remainders imply their difference is a multiple of k. Store the earliest index for each remainder and require the distance to be at least two.",
"O(n²) time, O(1) auxiliary space.","O(n) expected time, O(min(n,k)) space for remainder indices.",
'''
def checkSubarraySum(nums,k):
    for left in range(len(nums)):
        current_sum=0
        for right in range(left,len(nums)):
            current_sum += nums[right]
            if right-left+1 >= 2 and current_sum % k == 0:
                return True
    return False
''','''
def checkSubarraySum(nums,k):
    first_index={0:-1}
    prefix_sum=0
    for index,number in enumerate(nums):
        prefix_sum += number
        remainder=prefix_sum % k
        if remainder in first_index:
            if index-first_index[remainder] >= 2:
                return True
        else:
            first_index[remainder]=index
    return False
''',[({"nums":[0,0],"k":1},True),({"nums":[1,2,3],"k":7},False)],["Why not replace earliest remainder indices?","The earliest occurrence gives the greatest distance and is best for the minimum-length constraint."])

add(451,"Return characters sorted in descending order of their frequency; ties may appear in any order.",{"s":"tree"},"eetr",
["Case-sensitive: A and a differ.","All characters may have equal frequency; any valid tie order works."],
"Count frequencies and sort unique characters by decreasing count.",
"Create frequency buckets indexed by counts and traverse from high to low, repeating each character its frequency times.",
"O(n+u log u) expected time, O(n+u) space including output chunks; u distinct chars.","O(n) expected time, O(n) auxiliary space for buckets and output chunks.",
'''
def frequencySort(s):
    counts={}
    for char in s:
        counts[char]=counts.get(char,0)+1
    ranked=sorted(counts,key=counts.get,reverse=True)
    return "".join(char*counts[char] for char in ranked)
''','''
def frequencySort(s):
    counts={}
    for index,char in enumerate(s):
        counts[char]=counts.get(char,0)+1
    buckets=[[] for _ in range(len(s)+1)]
    for char,frequency in counts.items():
        buckets[frequency].append(char)
    answer=[]
    for frequency in range(len(s),0,-1):
        for char in buckets[frequency]:
            answer.append(char*frequency)
    return "".join(answer)
''',[({"s":"cccaaa"},"cccaaa"),({"s":"a"},"a")],["Why are buckets bounded by n?","A character cannot appear more times than the string length."])

add(16,"Return the sum of three distinct indices whose sum is closest to target.",{"nums":[-1,2,1,-4],"target":1},2,
["Exactly three values: their sum is the answer.","An exact match can return immediately."],
"Try all index triples and track the sum with smallest absolute error.",
"Sort values, fix one index and use two pointers. When sum is below target, increase left; when above, decrease right. Track best before moving.",
"O(n³) time and O(1) auxiliary space.","O(n²) time, O(n) auxiliary space for sorted copy.",
'''
def threeSumClosest(nums,target):
    best=sum(nums[:3])
    for first in range(len(nums)-2):
        for left in range(first+1,len(nums)-1):
            for right in range(left+1,len(nums)):
                total=nums[first]+nums[left]+nums[right]
                if abs(total-target)<abs(best-target):
                    best=total
    return best
''','''
def threeSumClosest(nums,target):
    nums=sorted(nums)
    best=sum(nums[:3])
    for first in range(len(nums)-2):
        left,right=first+1,len(nums)-1
        while left<right:
            total=nums[first]+nums[left]+nums[right]
            if abs(total-target)<abs(best-target):
                best=total
            if total==target:
                return total
            if total<target:
                left+=1
            else:
                right-=1
    return best
''',[({"nums":[0,0,0],"target":1},0),({"nums":[1,2,3,4],"target":9},9)],["Why update the best before moving a pointer?","The current candidate could be closest even though it is not an exact match."])

add(986,"Return all intersections of two sorted lists of pairwise disjoint closed intervals.",{"firstList":[[0,2],[5,10],[13,23],[24,25]],"secondList":[[1,5],[8,12],[15,24],[25,26]]},[[1,2],[5,5],[8,10],[15,23],[24,24],[25,25]],
["A single shared endpoint is a valid intersection.","An empty input yields no intersections."],
"Compare every pair. The intersection begins at the later start and ends at the earlier end, if those bounds overlap.",
"Compare current intervals and advance whichever finishes earlier. That interval cannot intersect any later interval on the other side because later intervals start beyond the other's end.",
"O(mn) time, O(1) extra space excluding output.","O(m+n) time, O(1) extra space excluding output; m,n list lengths.",
'''
def intervalIntersection(firstList,secondList):
    answer=[]
    for left in range(len(firstList)):
        for right in range(len(secondList)):
            start=max(firstList[left][0],secondList[right][0])
            end=min(firstList[left][1],secondList[right][1])
            if start<=end:
                answer.append([start,end])
    return answer
''','''
def intervalIntersection(firstList,secondList):
    left=right=0
    answer=[]
    while left<len(firstList) and right<len(secondList):
        start=max(firstList[left][0],secondList[right][0])
        end=min(firstList[left][1],secondList[right][1])
        if start<=end:
            answer.append([start,end])
        if firstList[left][1]<secondList[right][1]:
            left+=1
        else:
            right+=1
    return answer
''',[({"firstList":[],"secondList":[[1,2]]},[]),({"firstList":[[1,2]],"secondList":[[2,3]]},[[2,2]])],["Why advance the earlier ending interval?","It has no remaining overlap with later intervals in the opposite list."])

add(18,"Return all unique quadruplets of values from distinct indices with sum target.",{"nums":[1,0,-1,0,-2,2],"target":0},[[-2,-1,1,2],[-2,0,0,2],[-1,0,0,1]],
["Repeated values can form a valid quadruplet.","Do not emit duplicate value quadruplets."],
"Enumerate every index quadruple; use a set of sorted tuples to remove duplicates.",
"Sort once, fix the first two values and search remaining values using two pointers. Skip duplicate fixed values and duplicates after each match.",
"O(n⁴) expected time; O(r) storage for unique results.","O(n³) time, O(n) temporary sorted copy excluding output.",
'''
def fourSum(nums,target):
    answer=set()
    for first in range(len(nums)):
        for second in range(first+1,len(nums)):
            for left in range(second+1,len(nums)):
                for right in range(left+1,len(nums)):
                    if nums[first]+nums[second]+nums[left]+nums[right]==target:
                        answer.add(tuple(sorted([nums[first],nums[second],nums[left],nums[right]])))
    return [list(item) for item in sorted(answer)]
''','''
def fourSum(nums,target):
    nums=sorted(nums)
    answer=[]
    for first in range(len(nums)-3):
        if first>0 and nums[first]==nums[first-1]:
            continue
        for second in range(first+1,len(nums)-2):
            if second>first+1 and nums[second]==nums[second-1]:
                continue
            left,right=second+1,len(nums)-1
            while left<right:
                total=nums[first]+nums[second]+nums[left]+nums[right]
                if total<target:
                    left+=1
                elif total>target:
                    right-=1
                else:
                    answer.append([nums[first],nums[second],nums[left],nums[right]])
                    left+=1
                    right-=1
                    while left<right and nums[left]==nums[left-1]:
                        left+=1
                    while left<right and nums[right]==nums[right+1]:
                        right-=1
    return answer
''',[({"nums":[2,2,2,2,2],"target":8},[[2,2,2,2]]),({"nums":[1,2,3],"target":6},[])],["Why fix two values instead of three?","Two remaining sorted pointers search the last pair in linear time."])

add(904,"Find the longest contiguous interval containing at most two distinct fruit types.",{"fruits":[1,2,3,2,2]},4,
["All fruits of one type → full length.","A third type forces the left boundary to move."],
"Try each start, extend until a third distinct type appears.",
"Maintain a window with counts of fruit types. Add fruit at right; while more than two types remain, remove from left and delete zero-count keys.",
"O(n²) time, O(1) set space (at most three types).","O(n) expected time, O(1) map space (at most three types).",
'''
def totalFruit(fruits):
    max_length=0
    for left in range(len(fruits)):
        basket=set()
        for right in range(left,len(fruits)):
            basket.add(fruits[right])
            if len(basket)>2:
                break
            max_length=max(max_length,right-left+1)
    return max_length
''','''
def totalFruit(fruits):
    counts={}
    left=0
    max_length=0
    for right,fruit in enumerate(fruits):
        counts[fruit]=counts.get(fruit,0)+1
        while len(counts)>2:
            outgoing=fruits[left]
            counts[outgoing]-=1
            if counts[outgoing]==0:
                del counts[outgoing]
            left+=1
        max_length=max(max_length,right-left+1)
    return max_length
''',[({"fruits":[1,2,1]},3),({"fruits":[0,1,2,2]},3)],["Why delete zero-count keys?","The number of map keys represents distinct fruit types currently in the window."])

add(918,"Find the maximum non-empty subarray sum in a circular array, using each element at most once.",{"nums":[5,-3,5]},10,
["All-negative arrays must return the largest element, not zero.","Wrapping is optional; the entire array can be chosen."],
"Start at every index and extend up to n positions using modulo indexing.",
"Compute ordinary maximum and minimum subarray sums via Kadane. A wrapping maximum is total sum minus a contiguous minimum subarray, unless this removes the entire array (all-negative case).",
"O(n²) time, O(1) auxiliary space.","O(n) time, O(1) auxiliary space.",
'''
def maxSubarraySumCircular(nums):
    best=nums[0]
    n=len(nums)
    for left in range(n):
        current_sum=0
        for length in range(n):
            right=(left+length)%n
            current_sum+=nums[right]
            best=max(best,current_sum)
    return best
''','''
def maxSubarraySumCircular(nums):
    current_max=current_min=0
    max_sum=min_sum=nums[0]
    total=0
    for index,number in enumerate(nums):
        current_max=max(number,current_max+number)
        current_min=min(number,current_min+number)
        max_sum=max(max_sum,current_max)
        min_sum=min(min_sum,current_min)
        total+=number
    if max_sum<0:
        return max_sum
    return max(max_sum,total-min_sum)
''',[({"nums":[-3,-2,-3]},-2),({"nums":[1,-2,3,-2]},3)],["Why exclude the all-negative wrapping formula?","Removing the entire array would leave an invalid empty subarray with sum zero."])

add(8,"Parse a signed integer from the beginning of a string, skipping leading spaces and clamping to signed 32-bit range.",{"s":"   -42 words"},-42,
["No digits after optional sign → 0.","Stop at the first non-digit.","Clamp outside [-2147483648,2147483647]."],
"Scan leading spaces and sign, collect digit characters, convert the digit sequence while keeping the result clamped.",
"Parse digit by digit into a bounded accumulator. Once the value would exceed the allowed magnitude, return the corresponding bound. This avoids storing digits or building an unbounded integer.",
"O(n) time, O(n) auxiliary space for digits.","O(n) time, O(1) auxiliary space; n string length.",
'''
def myAtoi(s):
    index=0
    while index<len(s) and s[index]==" ":
        index+=1
    sign=1
    if index<len(s) and s[index] in "+-":
        sign=-1 if s[index]=="-" else 1
        index+=1
    digits=[]
    while index<len(s) and "0"<=s[index]<="9":
        digits.append(s[index])
        index+=1
    value=0
    for digit in digits:
        value=min(2**31,value*10+int(digit))
    return max(-2**31,min(2**31-1,sign*value))
''','''
def myAtoi(s):
    index=0
    while index<len(s) and s[index]==" ":
        index+=1
    sign=1
    if index<len(s) and s[index] in "+-":
        sign=-1 if s[index]=="-" else 1
        index+=1
    limit=2**31 if sign<0 else 2**31-1
    value=0
    while index<len(s) and "0"<=s[index]<="9":
        digit=ord(s[index])-ord("0")
        if value>(limit-digit)//10:
            return sign*limit
        value=value*10+digit
        index+=1
    return sign*value
''',[({"s":"words and 987"},0),({"s":"-91283472332"},-2147483648),({"s":"2147483648"},2147483647)],["Why check overflow before multiplying by ten?","It prevents exceeding the permitted magnitude, even in languages with fixed-width integers."])

add(6,"Write characters in a zigzag across numRows and return the concatenation of its rows.",{"s":"PAYPALISHIRING","numRows":3},"PAHNAPLSIIGYIR",
["One row returns the original string.","If rows exceed string length, each character occupies its own row."],
"Simulate bouncing down and up through row buffers, then combine rows.",
"Use the repeating zigzag cycle of length 2*numRows-2. Each row has a vertical position per cycle and interior rows also have a diagonal position. Read them directly without storing row buffers.",
"O(n+r) time, O(n+r) storage for row buffers/output, r rows.","O(n+r) time, O(n) output buffer and O(1) auxiliary space excluding output; each character selected once.",
'''
def convert(s,numRows):
    if numRows==1 or numRows>=len(s):
        return s
    rows=[[] for _ in range(numRows)]
    row=0
    direction=1
    for index,char in enumerate(s):
        rows[row].append(char)
        if row==0:
            direction=1
        elif row==numRows-1:
            direction=-1
        row+=direction
    return "".join("".join(chars) for chars in rows)
''','''
def convert(s,numRows):
    if numRows==1 or numRows>=len(s):
        return s
    answer=[]
    cycle=2*numRows-2
    for row in range(numRows):
        for index in range(row,len(s),cycle):
            answer.append(s[index])
            diagonal=index+cycle-2*row
            if 0<row<numRows-1 and diagonal<len(s):
                answer.append(s[diagonal])
    return "".join(answer)
''',[({"s":"ABC","numRows":1},"ABC"),({"s":"ABCD","numRows":2},"ACBD")],["Why skip diagonal positions in first and last rows?","Their diagonal index duplicates a vertical position in the current or neighboring cycle."])

add(290,"Determine whether each pattern character corresponds to exactly one distinct word in s.",{"pattern":"abba","s":"dog cat cat dog"},True,
["Different lengths fail.","Two pattern symbols cannot share one word."],
"Compare equality relationships between every pair of pattern positions and words.",
"Track a bidirectional mapping; reject conflicts in either direction.",
"O(n²) word comparisons, O(n) space for split words.","O(n) expected map operations, O(n) space plus word processing; n words. Character hashing/comparison cost depends on word lengths.",
'''
def wordPattern(pattern,s):
    words=s.split()
    if len(words)!=len(pattern):
        return False
    for index in range(len(pattern)):
        for other in range(index):
            if (pattern[index]==pattern[other])!=(words[index]==words[other]):
                return False
    return True
''','''
def wordPattern(pattern,s):
    words=s.split()
    if len(words)!=len(pattern):
        return False
    forward={}
    backward={}
    for index,(char,word) in enumerate(zip(pattern,words)):
        if char in forward and forward[char]!=word:
            return False
        if word in backward and backward[word]!=char:
            return False
        forward[char]=word
        backward[word]=char
    return True
''',[({"pattern":"abba","s":"dog cat cat fish"},False),({"pattern":"aaaa","s":"dog cat cat dog"},False)],["What does a backward mapping guarantee?","No two pattern characters can map to the same word."])

add(844,"Compare the final text after interpreting # as backspace.",{"s":"ab#c","t":"ad#c"},True,
["Backspacing an empty text has no effect.","Several consecutive backspaces may delete everything."],
"Simulate typed text with two stacks, popping on backspace when nonempty.",
"Scan backwards with skip counters. A # skips the next surviving character to its left. Compare unskipped characters directly without storing the edited texts.",
"O(n+m) time, O(n+m) extra space.","O(n+m) time, O(1) auxiliary space; n,m string lengths.",
'''
def backspaceCompare(s,t):
    texts=[]
    for text in (s,t):
        stack=[]
        for index,char in enumerate(text):
            if char=="#":
                if stack:
                    stack.pop()
            else:
                stack.append(char)
        texts.append(stack)
    return texts[0]==texts[1]
''','''
def backspaceCompare(s,t):
    left,right=len(s)-1,len(t)-1
    skip_s=skip_t=0
    while left>=0 or right>=0:
        while left>=0:
            if s[left]=="#":
                skip_s+=1
            elif skip_s:
                skip_s-=1
            else:
                break
            left-=1
        while right>=0:
            if t[right]=="#":
                skip_t+=1
            elif skip_t:
                skip_t-=1
            else:
                break
            right-=1
        if left<0 or right<0:
            return left<0 and right<0
        if s[left]!=t[right]:
            return False
        left-=1
        right-=1
    return True
''',[({"s":"ab##","t":"c#d#"},True),({"s":"a#c","t":"b"},False)],["Why scan backward?","We know how many earlier characters are erased before inspecting them."])

add(349,"Return unique values present in both arrays.",{"nums1":[1,2,2,1],"nums2":[2,2]},[2],
["Duplicate matches appear once.","Disjoint arrays return an empty list."],
"Scan both arrays for matches, avoiding repeated output.",
"Build a set of the first array, then consume each matched value from the set so it cannot be emitted twice.",
"O(nm) worst-case time, O(r) result space.","O(n+m) expected time, O(n) auxiliary space; n,m array lengths.",
'''
def intersection(nums1,nums2):
    answer=[]
    for left,number in enumerate(nums1):
        if number not in answer:
            for right in range(len(nums2)):
                if number==nums2[right]:
                    answer.append(number)
                    break
    return answer
''','''
def intersection(nums1,nums2):
    available=set(nums1)
    answer=[]
    for index,number in enumerate(nums2):
        if number in available:
            answer.append(number)
            available.remove(number)
    return answer
''',[({"nums1":[1],"nums2":[2]},[]),({"nums1":[4,4],"nums2":[4,4]},[4])],["Why remove matched values?","It enforces uniqueness without a separate output set."])

add(350,"Return elements common to both arrays, respecting the smaller multiplicity in each.",{"nums1":[1,2,2,1],"nums2":[2,2]},[2,2],
["Repeated values should appear min(count1,count2) times.","Disjoint arrays return empty."],
"Use a mutable copy of nums2 and remove one occurrence per matched value.",
"Count one array, then consume a frequency for each matching value in the other.",
"O(nm) time, O(m) copied array space.","O(n+m) expected time, O(u) auxiliary space for u unique values of nums1.",
'''
def intersect(nums1,nums2):
    available=nums2[:]
    answer=[]
    for index,number in enumerate(nums1):
        if number in available:
            available.remove(number)
            answer.append(number)
    return answer
''','''
def intersect(nums1,nums2):
    counts={}
    for number in nums1:
        counts[number]=counts.get(number,0)+1
    answer=[]
    for index,number in enumerate(nums2):
        if counts.get(number,0)>0:
            counts[number]-=1
            answer.append(number)
    return answer
''',[({"nums1":[1,1,1],"nums2":[1]},[1]),({"nums1":[1],"nums2":[2]},[])],["Why a map rather than set?","We must preserve and consume multiplicity."])

add(448,"Find values missing from 1 through n in an n-element array with values restricted to that range.",{"nums":[4,3,2,7,8,2,3,1]},[5,6],
["Duplicates indicate missing positions.","No missing values returns empty."],
"Test each candidate value against the entire array.",
"Use index number-1 as a marker, negate its value to record that number appeared. Read numbers with still-positive markers. Use absolute values when retrieving numbers from already marked cells.",
"O(n²) time, O(1) auxiliary space excluding result.","O(n) time, O(1) auxiliary space excluding result; input is restored after marking in this version.",
'''
def findDisappearedNumbers(nums):
    answer=[]
    for number in range(1,len(nums)+1):
        if number not in nums:
            answer.append(number)
    return answer
''','''
def findDisappearedNumbers(nums):
    for index in range(len(nums)):
        number=abs(nums[index])
        marker=number-1
        nums[marker]=-abs(nums[marker])
    answer=[]
    for index,number in enumerate(nums):
        if number>0:
            answer.append(index+1)
        nums[index]=abs(number)
    return answer
''',[({"nums":[1,1]},[2]),({"nums":[1,2]},[])],["Why use -abs rather than multiplying by -1?","A duplicate must leave its marker negative, not toggle it back to positive."])

add(27,"Remove all occurrences of val in place and return the kept count; only the first k positions matter.",{"nums":[3,2,2,3],"val":3},[2,[2,2]],
["Every value removed → k=0.","No match leaves all values kept."],
"Build a new list of kept values and copy it into the front of nums.",
"Use read and write pointers. Write values not equal to val into the next available prefix slot.",
"O(n) time, O(n) auxiliary space.","O(n) time, O(1) auxiliary space.",
'''
def removeElement(nums,val):
    kept=[]
    for index,number in enumerate(nums):
        if number!=val:
            kept.append(number)
    nums[:len(kept)]=kept
    return len(kept)
''','''
def removeElement(nums,val):
    write=0
    for read in range(len(nums)):
        if nums[read]!=val:
            nums[write]=nums[read]
            write+=1
    return write
''',[({"nums":[1,1],"val":1},[0,[]]),({"nums":[],"val":2},[0,[]])],["What does write represent?","The next free slot in the prefix, also the count of kept values."])

add(66,"Add one to a nonnegative integer represented by decimal digits.",{"digits":[1,2,9]},[1,3,0],
["All nines require a leading 1.","No carry means only the last digit changes."],
"Build a Python integer from all digits, add one and extract decimal digits. This is simple but relies on big integers.",
"Propagate carry right to left. Convert each 9 to zero; increment the first non-nine and stop. If all were nine, prepend 1.",
"O(n) digit iterations, but arbitrary-precision arithmetic may cost superlinear time; O(n) integer/result storage.","O(n) time, O(1) auxiliary space excluding output (new leading digit case).",
'''
def plusOne(digits):
    number=0
    for index,digit in enumerate(digits):
        number=number*10+digit
    number+=1
    answer=[]
    while number:
        answer.append(number%10)
        number//=10
    answer.reverse()
    return answer
''','''
def plusOne(digits):
    for index in range(len(digits)-1,-1,-1):
        if digits[index]<9:
            digits[index]+=1
            return digits
        digits[index]=0
    return [1]+digits
''',[({"digits":[9,9]},[1,0,0]),({"digits":[0]},[1])],["When can we stop carrying?","At the first digit below 9: increment it and no additional carry remains."])

add(67,"Add two binary strings and return their binary sum.",{"a":"1010","b":"1011"},"10101",
["Different lengths require treating absent bits as zero.","A final carry may add an extra digit."],
"Convert both values to integers, add and format in base two; this relies on arbitrary precision.",
"Add from right to left with a carry. Append total modulo two and carry total divided by two. Reverse output at the end.",
"O(n+m) bit conversion/addition for Python power-of-two bases, O(n+m) big integer/output storage.","O(max(n,m)) time, O(max(n,m)) output buffer space; fixed-size carry.",
'''
def addBinary(a,b):
    first=int(a,2)
    second=int(b,2)
    total=first+second
    return bin(total)[2:]
''','''
def addBinary(a,b):
    left,right=len(a)-1,len(b)-1
    carry=0
    answer=[]
    while left>=0 or right>=0 or carry:
        total=carry
        if left>=0:
            total+=int(a[left])
            left-=1
        if right>=0:
            total+=int(b[right])
            right-=1
        answer.append(str(total%2))
        carry=total//2
    return "".join(reversed(answer))
''',[({"a":"0","b":"0"},"0"),({"a":"11","b":"1"},"100")],["Why is carry total//2?","Each binary position has base 2; the quotient moves to the next higher bit."])

add(2461,"Return maximum sum of a length-k subarray containing k distinct values, or zero if none.",{"nums":[1,5,4,2,9,9,9],"k":3},15,
["Duplicate-containing windows are invalid.","If k=1, every individual value qualifies."],
"Check every length-k slice for distinctness and sum.",
"Maintain a length-k window with frequencies and running sum. A full window is distinct exactly when it has k keys.",
"O(nk) expected time, O(k) auxiliary space.","O(n) expected time and O(k) auxiliary space.",
'''
def maximumSubarraySum(nums,k):
    best=0
    for left in range(len(nums)-k+1):
        right=left+k-1
        window=nums[left:right+1]
        if len(set(window))==k:
            best=max(best,sum(window))
    return best
''','''
def maximumSubarraySum(nums,k):
    counts={}
    current_sum=0
    best=0
    left=0
    for right,number in enumerate(nums):
        counts[number]=counts.get(number,0)+1
        current_sum+=number
        if right-left+1>k:
            outgoing=nums[left]
            current_sum-=outgoing
            counts[outgoing]-=1
            if counts[outgoing]==0:
                del counts[outgoing]
            left+=1
        if right-left+1==k and len(counts)==k:
            best=max(best,current_sum)
    return best
''',[({"nums":[4,4,4],"k":3},0),({"nums":[1,9],"k":1},9)],["Why require len(counts)==k?","The window has k positions; k distinct keys means every position is unique."])

add(1438,"Find the longest contiguous interval with max minus min at most limit.",{"nums":[10,1,2,4,7,2],"limit":5},4,
["Limit zero permits only equal values in a valid window.","A single value always qualifies."],
"Extend each start, maintaining its minimum and maximum; stop when the difference exceeds limit.",
"Maintain decreasing and increasing deques of indices for the current maximum and minimum. Each new index removes dominated candidates from the back. If invalid, shrink left and expire indices from the front.",
"O(n²) time, O(1) extra space.","O(n) amortized time and O(n) auxiliary space for deques.",
'''
def longestSubarray(nums,limit):
    best=0
    for left in range(len(nums)):
        minimum=maximum=nums[left]
        for right in range(left,len(nums)):
            minimum=min(minimum,nums[right])
            maximum=max(maximum,nums[right])
            if maximum-minimum>limit:
                break
            best=max(best,right-left+1)
    return best
''','''
def longestSubarray(nums,limit):
    from collections import deque
    max_indices,min_indices=deque(),deque()
    left=0
    best=0
    for right,number in enumerate(nums):
        while max_indices and nums[max_indices[-1]]<number:
            max_indices.pop()
        while min_indices and nums[min_indices[-1]]>number:
            min_indices.pop()
        max_indices.append(right)
        min_indices.append(right)
        while nums[max_indices[0]]-nums[min_indices[0]]>limit:
            if max_indices[0]==left:
                max_indices.popleft()
            if min_indices[0]==left:
                min_indices.popleft()
            left+=1
        best=max(best,right-left+1)
    return best
''',[({"nums":[8,2,4,7],"limit":4},2),({"nums":[4,2,2,2,4,4,2,2],"limit":0},3)],["Why can a smaller max-deque tail be discarded?","The new larger value remains in the window at least as long and is a better maximum."])

add(1423,"Pick exactly k cards from either end of an array to maximize total points.",{"cardPoints":[1,2,3,4,5,6,1],"k":3},12,
["k=n requires every card.","Picking only from one side is allowed."],
"Try every split of k picks between the left and right ends, recomputing sums.",
"Start by taking k left cards. Exchange one selected left card for one right card per iteration. This evaluates all k+1 splits with a running score.",
"O(k²) time, O(k) slice space.","O(k) time, O(1) extra space.",
'''
def maxScore(cardPoints,k):
    best=0
    for left_count in range(k+1):
        right_count=k-left_count
        score=sum(cardPoints[:left_count])+sum(cardPoints[len(cardPoints)-right_count:])
        best=max(best,score)
    return best
''','''
def maxScore(cardPoints,k):
    current_sum=0
    for index in range(k):
        current_sum+=cardPoints[index]
    best=current_sum
    for index in range(1,k+1):
        left=k-index
        right=len(cardPoints)-index
        current_sum+=cardPoints[right]-cardPoints[left]
        best=max(best,current_sum)
    return best
''',[({"cardPoints":[2,2,2],"k":2},4),({"cardPoints":[9,7,7,9,7,7,9],"k":7},55)],["Why do k+1 splits cover all possible picks?","Picking from ends always leaves a contiguous middle segment; only the number picked from each end matters."])

add(1358,"Count substrings of a string containing at least one each of a, b and c.",{"s":"abcabc"},10,
["A string missing any one required character gives zero.","Repeated letters can be present in valid substrings."],
"Expand every possible start and count windows once all three letters have appeared.",
"Track the last seen index of each required character. For an ending index, every start at or before the minimum of those indices includes all three.",
"O(n²) time, O(1) extra space.","O(n) time, O(1) auxiliary space.",
'''
def numberOfSubstrings(s):
    total=0
    for left in range(len(s)):
        seen=set()
        for right in range(left,len(s)):
            seen.add(s[right])
            if len(seen)==3:
                total+=1
    return total
''','''
def numberOfSubstrings(s):
    last_seen={"a":-1,"b":-1,"c":-1}
    total=0
    for right,char in enumerate(s):
        last_seen[char]=right
        earliest=min(last_seen.values())
        total+=earliest+1
    return total
''',[({"s":"aaacb"},3),({"s":"abc"},1)],["Why add earliest+1?","Valid starts are the indices 0 through the smallest of the three latest occurrences."])

add(1456,"Return the maximum number of vowels in any substring of exactly length k.",{"s":"abciiidef","k":3},3,
["No vowels yields zero.","If every character in a window is a vowel, the answer is k."],
"Count vowels separately in every length-k window.",
"Maintain a vowel count; each slide adds the new right vowel (if any) and subtracts the outgoing left vowel.",
"O(nk) time and O(k) slice space.","O(n) time and O(1) auxiliary space.",
'''
def maxVowels(s,k):
    best=0
    for left in range(len(s)-k+1):
        right=left+k-1
        count=sum(char in "aeiou" for char in s[left:right+1])
        best=max(best,count)
    return best
''','''
def maxVowels(s,k):
    vowels="aeiou"
    count=0
    best=0
    left=0
    for right,char in enumerate(s):
        count+=int(char in vowels)
        if right-left+1>k:
            count-=int(s[left] in vowels)
            left+=1
        if right-left+1==k:
            best=max(best,count)
    return best
''',[({"s":"rhythms","k":4},0),({"s":"aeiou","k":2},2)],["Why check full window length?","The task requires exactly k positions, not arbitrary-length windows."])

add(1493,"Find longest nonempty-or-zero run of ones after deleting exactly one element.",{"nums":[1,1,0,1]},3,
["All ones: must delete one, so answer n-1.","All zeros: answer 0."],
"Try every deletion, scan the remaining array for longest run of ones.",
"Maintain a window with at most one zero. Deleting exactly one element leaves window length minus one, whether the removed element is zero or one.",
"O(n²) time and O(n) slice storage.","O(n) time, O(1) auxiliary space.",
'''
def longestSubarray(nums):
    best=0
    for index in range(len(nums)):
        remaining=nums[:index]+nums[index+1:]
        length=0
        for number in remaining:
            length=length+1 if number==1 else 0
            best=max(best,length)
    return best
''','''
def longestSubarray(nums):
    left=0
    zeros=0
    best=0
    for right,number in enumerate(nums):
        if number==0:
            zeros+=1
        while zeros>1:
            if nums[left]==0:
                zeros-=1
            left+=1
        best=max(best,right-left)
    return best
''',[({"nums":[1,1,1]},2),({"nums":[0,0]},0)],["Why use right-left instead of right-left+1?","The window length includes the element that must be deleted."])

add(1838,"With at most k increment operations, maximize the frequency of a value.",{"nums":[1,2,4],"k":5},3,
["Only increments allowed, not decrements.","k=0 means maximum original frequency."],
"Sort, choose each right endpoint as target and sum cost to raise each preceding candidate group to that value.",
"After sorting, maintain a window ending at target nums[right]. Required increments equal target*window_length minus window_sum. Shrink when cost exceeds k; keep largest feasible window.",
"O(n²) scan time plus O(n log n) sorting, O(n) sorted copy.","O(n log n) sorting plus O(n) window; O(n) sorted copy.",
'''
def maxFrequency(nums,k):
    nums=sorted(nums)
    best=1
    for right in range(len(nums)):
        cost=0
        for left in range(right,-1,-1):
            cost+=nums[right]-nums[left]
            if cost>k:
                break
            best=max(best,right-left+1)
    return best
''','''
def maxFrequency(nums,k):
    nums=sorted(nums)
    left=0
    current_sum=0
    best=1
    for right,number in enumerate(nums):
        current_sum+=number
        while number*(right-left+1)-current_sum>k:
            current_sum-=nums[left]
            left+=1
        best=max(best,right-left+1)
    return best
''',[({"nums":[1,4,8,13],"k":5},2),({"nums":[3,9,6],"k":2},1)],["Why select a contiguous sorted group?","For a fixed target, closer smaller values cost less to raise than farther smaller values."])

add(240,"Search a matrix whose rows and columns are each sorted ascending, without requiring globally sorted row-major order.",{"matrix":[[1,4,7],[2,5,8],[3,6,9]],"target":6},True,
["Unlike LC 74, row-major values may not be globally sorted.","One row or column works too."],
"Inspect every cell for the target.",
"Start at top-right. If current value exceeds target, discard its column (all values below are at least current). If smaller, discard its row (all values to the left are smaller).",
"O(mn) time and O(1) auxiliary space.","O(m+n) time, O(1) auxiliary space.",
'''
def searchMatrix(matrix,target):
    for row in range(len(matrix)):
        for col in range(len(matrix[0])):
            if matrix[row][col]==target:
                return True
    return False
''','''
def searchMatrix(matrix,target):
    row,col=0,len(matrix[0])-1
    while row<len(matrix) and col>=0:
        value=matrix[row][col]
        if value==target:
            return True
        if value>target:
            col-=1
        else:
            row+=1
    return False
''',[({"matrix":[[1,4],[2,5]],"target":3},False),({"matrix":[[7]],"target":7},True)],["Why start at the top-right?","One direction decreases values and the other increases, allowing elimination after each comparison."])

add(229,"Return all values occurring strictly more than floor(n/3) times.",{"nums":[1,1,1,3,3,2,2,2]},[1,2],
["At most two qualifying values can exist.","Candidate verification is necessary; majority is not guaranteed."],
"Count all distinct values and filter those above the threshold.",
"Generalized Boyer–Moore keeps two candidates and cancels triples of different values. Any strict n/3 majority survives cancellations. Verify both survivors with a second scan.",
"O(n) expected time, O(n) auxiliary space for frequencies.","O(n) time, O(1) auxiliary space excluding at most two results.",
'''
def majorityElement(nums):
    counts={}
    for index,number in enumerate(nums):
        counts[number]=counts.get(number,0)+1
    return [number for number,count in counts.items() if count>len(nums)//3]
''','''
def majorityElement(nums):
    first=second=None
    count_first=count_second=0
    for index,number in enumerate(nums):
        if number==first:
            count_first+=1
        elif number==second:
            count_second+=1
        elif count_first==0:
            first,count_first=number,1
        elif count_second==0:
            second,count_second=number,1
        else:
            count_first-=1
            count_second-=1
    answer=[]
    for candidate in (first,second):
        if candidate is not None and nums.count(candidate)>len(nums)//3:
            answer.append(candidate)
    return sorted(answer)
''',[({"nums":[3,2,3]},[3]),({"nums":[1,2]},[1,2])],["Why at most two majority candidates?","Three values each occurring more than n/3 times would require more than n positions."])

add(930,"Count binary subarrays with sum exactly goal.",{"nums":[1,0,1,0,1],"goal":2},4,
["Goal zero counts all-zero nonempty subarrays.","Overlapping valid intervals count independently."],
"Extend every starting index and count matches.",
"Use prefix-sum counts. At current prefix P, all earlier prefixes P-goal identify valid nonempty intervals. Seed count of zero for starting-at-zero intervals.",
"O(n²) time and O(1) auxiliary space.","O(n) expected time, O(n) auxiliary space. An at-most-window difference also gives O(1) extra space for binary inputs.",
'''
def numSubarraysWithSum(nums,goal):
    total=0
    for left in range(len(nums)):
        current_sum=0
        for right in range(left,len(nums)):
            current_sum+=nums[right]
            if current_sum==goal:
                total+=1
    return total
''','''
def numSubarraysWithSum(nums,goal):
    prefix_counts={0:1}
    prefix_sum=0
    total=0
    for index,number in enumerate(nums):
        prefix_sum+=number
        required_sum=prefix_sum-goal
        total+=prefix_counts.get(required_sum,0)
        prefix_counts[prefix_sum]=prefix_counts.get(prefix_sum,0)+1
    return total
''',[({"nums":[0,0,0],"goal":0},6),({"nums":[1,1],"goal":3},0)],["Why not use a plain exact-sum variable sliding window?","Zeros allow multiple matching starts for one ending; the prefix counts account for all of them."])

add(443,"Compress consecutive equal characters in place, writing count digits after groups longer than one; return compressed length.",{"chars":["a","a","b","b","c","c","c"]},[6,["a","2","b","2","c","3"]],
["Single occurrences omit the digit 1.","Counts with multiple digits must occupy individual character slots."],
"Scan runs into a separate buffer and copy the compressed prefix back.",
"Use read to identify run boundaries and write to emit one char plus any count digits into the array prefix. Compressed length cannot exceed original group length.",
"O(n) time, O(n) extra buffer space.","O(n) time, O(log n) transient count-string space; constant with bounded LeetCode input length. No second array.",
'''
def compress(chars):
    answer=[]
    left=0
    while left<len(chars):
        right=left+1
        while right<len(chars) and chars[right]==chars[left]:
            right+=1
        answer.append(chars[left])
        count=right-left
        if count>1:
            answer.extend(str(count))
        left=right
    chars[:len(answer)]=answer
    return len(answer)
''','''
def compress(chars):
    read=write=0
    while read<len(chars):
        char=chars[read]
        start=read
        while read<len(chars) and chars[read]==char:
            read+=1
        chars[write]=char
        write+=1
        count=read-start
        if count>1:
            for digit in str(count):
                chars[write]=digit
                write+=1
    return write
''',[({"chars":["a"]},[1,["a"]]),({"chars":["b"]*12},[3,["b","1","2"]])],["Why is writing into the original array safe?","A run of length c compresses to at most c positions, so write never passes unprocessed read."])

add(165,"Compare numerical revision components of version strings and return -1, 0 or 1.",{"version1":"1.01","version2":"1.001"},0,
["Leading zeros in components are ignored.","Missing trailing components count as zero."],
"Split versions into components, pad missing ones with zero and compare numerically.",
"Scan one component at a time using two indices and accumulate digits to avoid storing all split strings.",
"O(n+m) character processing, O(n+m) space for component lists.","O(n+m) character processing, O(1) auxiliary space for bounded component integers; n,m lengths.",
'''
def compareVersion(version1,version2):
    first=version1.split(".")
    second=version2.split(".")
    for index in range(max(len(first),len(second))):
        a=int(first[index]) if index<len(first) else 0
        b=int(second[index]) if index<len(second) else 0
        if a!=b:
            return 1 if a>b else -1
    return 0
''','''
def compareVersion(version1,version2):
    left=right=0
    while left<len(version1) or right<len(version2):
        a=b=0
        while left<len(version1) and version1[left]!=".":
            a=a*10+int(version1[left])
            left+=1
        while right<len(version2) and version2[right]!=".":
            b=b*10+int(version2[right])
            right+=1
        if a!=b:
            return 1 if a>b else -1
        left+=1
        right+=1
    return 0
''',[({"version1":"1.0","version2":"1.0.0"},0),({"version1":"0.1","version2":"1.1"},-1)],["Why compare revisions numerically rather than lexicographically?","A string such as 10 sorts before 2 lexicographically, but ten is numerically greater."])

add(594,"Find the longest subsequence whose maximum and minimum differ by exactly one.",{"nums":[1,3,2,2,5,2,3,7]},5,
["All equal values do not qualify.","Values need not be adjacent in the input."],
"For each candidate lower value, count occurrences of that value and the next integer.",
"Build a frequency map. Every valid subsequence uses all occurrences of x and x+1; evaluate each consecutive pair of keys.",
"O(n²) time, O(1) working space.","O(n) expected time and O(u) extra space, u distinct values.",
'''
def findLHS(nums):
    best=0
    for index,number in enumerate(nums):
        lower=nums.count(number)
        upper=nums.count(number+1)
        if upper:
            best=max(best,lower+upper)
    return best
''','''
def findLHS(nums):
    counts={}
    for index,number in enumerate(nums):
        counts[number]=counts.get(number,0)+1
    best=0
    for number in counts:
        if number+1 in counts:
            best=max(best,counts[number]+counts[number+1])
    return best
''',[({"nums":[1,1,1]},0),({"nums":[-1,0,0]},3)],["Why require both values?","The difference must be exactly one, not zero."])

add(58,"Return the length of the final word, ignoring trailing spaces.",{"s":"   fly me   to   the moon  "},4,
["A single word works.","Leading, trailing and repeated spaces are allowed."],
"Split the string into words and measure the final one.",
"Scan backward past trailing spaces, then count letters until a space or the beginning.",
"O(n) time and O(n) split storage.","O(n) worst-case time, O(1) extra space.",
'''
def lengthOfLastWord(s):
    words=s.split()
    return len(words[-1])
''','''
def lengthOfLastWord(s):
    index=len(s)-1
    while index>=0 and s[index]==" ":
        index-=1
    length=0
    while index>=0 and s[index]!=" ":
        length+=1
        index-=1
    return length
''',[({"s":"Hello World"},5),({"s":"a   "},1)],["Why begin from the right?","Only the final word matters, so earlier words need not be inspected."])

add(344,"Reverse the input character list in place.",{"s":["h","e","l","l","o"]},["o","l","l","e","h"],
["One character is unchanged.","Odd-length strings keep the middle character in place."],
"Create a reversed copy, then write the copy back into the original list.",
"Swap the first and last characters, then move the pointers inward until they meet.",
"O(n) time, O(n) extra space.","O(n) time, O(1) extra space.",
'''
def reverseString(s):
    reversed_copy=s[::-1]
    s[:]=reversed_copy
''','''
def reverseString(s):
    left,right=0,len(s)-1
    while left<right:
        s[left],s[right]=s[right],s[left]
        left+=1
        right-=1
''',[({"s":["a"]},["a"]),({"s":["a","b"]},["b","a"])],["What makes the two-pointer solution in-place?","Each swap uses constant temporary storage and writes to the original list."])

add(345,"Reverse only vowels, keeping consonants and other characters at their original indices.",{"s":"IceCreAm"},"AceCreIm",
["No vowels leaves the string unchanged.","Uppercase and lowercase vowels both count."],
"Collect all vowels, reverse their order, and replace only vowel positions.",
"Use two pointers to locate vowels on opposite ends; swap them and advance inward.",
"O(n) time, O(n) auxiliary storage for the character list and vowels.","O(n) time, O(n) space for a mutable character list/output; O(1) additional pointer space.",
'''
def reverseVowels(s):
    vowels="aeiouAEIOU"
    collected=[char for char in s if char in vowels]
    chars=list(s)
    for index,char in enumerate(chars):
        if char in vowels:
            chars[index]=collected.pop()
    return "".join(chars)
''','''
def reverseVowels(s):
    vowels="aeiouAEIOU"
    chars=list(s)
    left,right=0,len(chars)-1
    while left<right:
        if chars[left] not in vowels:
            left+=1
        elif chars[right] not in vowels:
            right-=1
        else:
            chars[left],chars[right]=chars[right],chars[left]
            left+=1
            right-=1
    return "".join(chars)
''',[({"s":"hello"},"holle"),({"s":"rhythm"},"rhythm")],["Why use a list in Python?","Strings are immutable; their individual characters cannot be swapped directly."])

add(557,"Reverse the characters of each word without reversing word order.",{"s":"Let's take LeetCode contest"},"s'teL ekat edoCteeL tsetnoc",
["A one-character word stays unchanged.","Input words are separated by single spaces."],
"Split into words, reverse each word, and join using spaces.",
"Scan for word boundaries and reverse each word in a mutable character array with inward swaps. Spaces stay fixed.",
"O(n) time, O(n) space for split/output.","O(n) time, O(n) mutable output storage and O(1) extra pointer space; same asymptotic complexity.",
'''
def reverseWords(s):
    words=s.split(" ")
    answer=[]
    for index,word in enumerate(words):
        answer.append(word[::-1])
    return " ".join(answer)
''','''
def reverseWords(s):
    chars=list(s)
    start=0
    for index in range(len(chars)+1):
        if index==len(chars) or chars[index]==" ":
            left,right=start,index-1
            while left<right:
                chars[left],chars[right]=chars[right],chars[left]
                left+=1
                right-=1
            start=index+1
    return "".join(chars)
''',[({"s":"God Ding"},"doG gniD"),({"s":"a"},"a")],["Why reverse at each space?","It marks a completed word, so its characters can be reversed independently."])

add(696,"Count binary substrings with equal-sized adjacent runs of zeros and ones.",{"s":"00110011"},6,
["All equal bits produce zero valid substrings.","Each qualifying substring has exactly one transition."],
"At each start, count the initial run, then pair equal-length prefixes from the next run.",
"Track lengths of previous and current equal-bit runs. Each neighboring pair contributes the smaller run length.",
"O(n²) worst-case time, O(1) extra space.","O(n) time, O(1) auxiliary space.",
'''
def countBinarySubstrings(s):
    total=0
    for left in range(len(s)):
        middle=left
        while middle<len(s) and s[middle]==s[left]:
            middle+=1
        length=middle-left
        right=middle
        while right<len(s) and right-middle<length and s[right]!=s[left]:
            right+=1
        if right-middle==length:
            total+=1
    return total
''','''
def countBinarySubstrings(s):
    previous=0
    current=1
    total=0
    for index in range(1,len(s)):
        if s[index]==s[index-1]:
            current+=1
        else:
            total+=min(previous,current)
            previous,current=current,1
    return total+min(previous,current)
''',[({"s":"10101"},4),({"s":"000"},0)],["Why min(previous,current)?","Each length from one through the smaller of adjacent runs creates exactly one valid substring."])

add(459,"Determine whether a string can be formed by repeating a smaller substring.",{"s":"abab"},True,
["Single character cannot be a repetition of a shorter nonempty string.","A period must divide the total length."],
"Try prefix lengths that divide n, repeat each prefix and compare with the full string.",
"Use the doubled-string observation: a nontrivial cyclic rotation equals the original exactly when it has a repeating period. Search in doubled string excluding its first and last characters.",
"O(n²) conservative time bound, O(n) temporary space.","O(n) extra space. Python substring search is implementation-dependent; O(n²) conservative worst-case bound, efficient in practice. KMP gives guaranteed O(n) time.",
'''
def repeatedSubstringPattern(s):
    for length in range(1,len(s)//2+1):
        if len(s)%length==0:
            candidate=s[:length]*(len(s)//length)
            if candidate==s:
                return True
    return False
''','''
def repeatedSubstringPattern(s):
    doubled=s+s
    interior=doubled[1:-1]
    return s in interior
''',[({"s":"aba"},False),({"s":"abcabcabc"},True),({"s":"a"},False)],["Why remove the first and last characters of s+s?","They exclude the two trivial occurrences at offsets zero and n."])

add(13,"Convert a valid Roman numeral to its integer value.",{"s":"MCMXCIV"},1994,
["Smaller symbol before a larger one means subtraction.","The input is guaranteed to be a valid Roman numeral."],
"Replace the six subtractive combinations with equivalent additive sequences, then sum symbol values.",
"Compare each symbol with the following one; subtract it when smaller, otherwise add it.",
"O(n) time for six replacement passes, O(n) temporary string space.","O(n) time and O(1) extra space for fixed symbol mapping.",
'''
def romanToInt(s):
    values={"I":1,"V":5,"X":10,"L":50,"C":100,"D":500,"M":1000}
    pairs={"IV":"IIII","IX":"VIIII","XL":"XXXX","XC":"LXXXX","CD":"CCCC","CM":"DCCCC"}
    for pair,expanded in pairs.items():
        s=s.replace(pair,expanded)
    total=0
    for index,char in enumerate(s):
        total+=values[char]
    return total
''','''
def romanToInt(s):
    values={"I":1,"V":5,"X":10,"L":50,"C":100,"D":500,"M":1000}
    total=0
    for index,char in enumerate(s):
        value=values[char]
        if index+1<len(s) and value<values[s[index+1]]:
            total-=value
        else:
            total+=value
    return total
''',[({"s":"III"},3),({"s":"LVIII"},58)],["Why compare with the next symbol?","Valid subtractive pairs always put the smaller symbol immediately before the larger."])

add(409,"Find the maximum length of a palindrome constructible using input letters.",{"s":"abccccdd"},7,
["Case-sensitive letters are distinct.","At most one odd-count letter can occupy the center."],
"Count letters and use the largest even amount from each frequency; add one center if any odd frequency exists.",
"Track unmatched characters in a set. Every time a letter repeats, pair it with the waiting occurrence and add two. A leftover letter can be the center.",
"O(n) expected time, O(u) auxiliary space.","O(n) expected time, O(u) space; u distinct characters. The set avoids a separate frequency aggregation pass.",
'''
def longestPalindrome(s):
    counts={}
    for index,char in enumerate(s):
        counts[char]=counts.get(char,0)+1
    length=0
    for count in counts.values():
        length+=count//2*2
    return length+int(length<len(s))
''','''
def longestPalindrome(s):
    unmatched=set()
    length=0
    for index,char in enumerate(s):
        if char in unmatched:
            unmatched.remove(char)
            length+=2
        else:
            unmatched.add(char)
    return length+int(bool(unmatched))
''',[({"s":"a"},1),({"s":"Aa"},1),({"s":"aabb"},4)],["Why is only one unmatched letter usable?","A palindrome has symmetric pairs and at most one unpaired center."])

add(454,"Count tuples selecting one element from each of four arrays whose sum is zero.",{"nums1":[1,2],"nums2":[-2,-1],"nums3":[-1,2],"nums4":[0,2]},2,
["Different index selections count separately even if values equal.","No matching combination yields zero."],
"Enumerate all four index selections and count sums equal to zero.",
"Count all sums from arrays 1 and 2. For each pair from arrays 3 and 4, find the count of the opposite sum.",
"O(n⁴) time, O(1) space for n values per array.","O(n²) expected time and O(n²) auxiliary space.",
'''
def fourSumCount(nums1,nums2,nums3,nums4):
    total=0
    for a in nums1:
        for b in nums2:
            for c in nums3:
                for d in nums4:
                    if a+b+c+d==0:
                        total+=1
    return total
''','''
def fourSumCount(nums1,nums2,nums3,nums4):
    counts={}
    for a in nums1:
        for b in nums2:
            pair_sum=a+b
            counts[pair_sum]=counts.get(pair_sum,0)+1
    total=0
    for c in nums3:
        for d in nums4:
            needed=-(c+d)
            total+=counts.get(needed,0)
    return total
''',[({"nums1":[0],"nums2":[0],"nums3":[0],"nums4":[0]},1)],["Why keep pair-sum counts instead of a set?","Many distinct index pairs may produce the same sum, and every combination counts."])

add(2486,"Find the minimum characters that must be appended to s so t becomes a subsequence.",{"s":"coaching","t":"coding"},4,
["If t is already a subsequence, append zero.","If none of t matches, append all of t."],
"Test target prefixes from longest to shortest for subsequence membership; append the rest of the longest matching prefix.",
"Scan s greedily matching the next needed character of t. The unmatched suffix is exactly what must be appended.",
"O(nm) worst-case time, O(1) extra space; n=|s|, m=|t|.","O(n) time and O(1) auxiliary space.",
'''
def appendCharacters(s,t):
    for length in range(len(t),-1,-1):
        matched=0
        for index,char in enumerate(s):
            if matched<length and char==t[matched]:
                matched+=1
        if matched==length:
            return len(t)-length
''','''
def appendCharacters(s,t):
    matched=0
    for index,char in enumerate(s):
        if matched<len(t) and char==t[matched]:
            matched+=1
    return len(t)-matched
''',[({"s":"abcde","t":"a"},0),({"s":"z","t":"abcde"},5)],["Why match greedily from the beginning?","The earliest match leaves maximal source positions for matching later target characters."])

add(1052,"Maximize satisfied customers by suppressing grumpiness for one contiguous minutes-long period.",{"customers":[1,0,1,2,1,1,7,5],"grumpy":[0,1,0,1,0,1,0,1],"minutes":3},16,
["Already-satisfied customers count regardless of the special window.","A full-length window satisfies everyone."],
"Compute customers already satisfied, then try each suppression window and sum customers newly saved in it.",
"Use a fixed-size sliding window of newly recoverable customers. Add new grumpy-minute customers and subtract outgoing ones.",
"O(n·minutes) time, O(1) extra space.","O(n) time, O(1) extra space.",
'''
def maxSatisfied(customers,grumpy,minutes):
    baseline=sum(c for c,g in zip(customers,grumpy) if not g)
    best_extra=0
    for left in range(len(customers)-minutes+1):
        right=left+minutes-1
        extra=sum(customers[index]*grumpy[index] for index in range(left,right+1))
        best_extra=max(best_extra,extra)
    return baseline+best_extra
''','''
def maxSatisfied(customers,grumpy,minutes):
    baseline=sum(c for c,g in zip(customers,grumpy) if not g)
    extra=0
    best_extra=0
    left=0
    for right,number in enumerate(customers):
        extra+=number*grumpy[right]
        if right-left+1>minutes:
            extra-=customers[left]*grumpy[left]
            left+=1
        if right-left+1==minutes:
            best_extra=max(best_extra,extra)
    return baseline+best_extra
''',[({"customers":[1],"grumpy":[0],"minutes":1},1),({"customers":[2,3],"grumpy":[1,1],"minutes":2},5)],["Why separate baseline and extra?","Customers already satisfied must never be counted twice."])

add(1208,"Find the longest substring transformable from s to t without exceeding maxCost.",{"s":"abcd","t":"bcdf","maxCost":3},3,
["Equal letters have zero cost.","A single expensive character can force the window to become empty."],
"Try each start and accumulate character-conversion costs until the limit is exceeded.",
"Maintain a running window cost. Expand right and shrink from left while cost exceeds the budget.",
"O(n²) time, O(1) auxiliary space.","O(n) time, O(1) auxiliary space.",
'''
def equalSubstring(s,t,maxCost):
    best=0
    for left in range(len(s)):
        cost=0
        for right in range(left,len(s)):
            cost+=abs(ord(s[right])-ord(t[right]))
            if cost>maxCost:
                break
            best=max(best,right-left+1)
    return best
''','''
def equalSubstring(s,t,maxCost):
    left=0
    cost=0
    best=0
    for right in range(len(s)):
        cost+=abs(ord(s[right])-ord(t[right]))
        while cost>maxCost:
            cost-=abs(ord(s[left])-ord(t[left]))
            left+=1
        best=max(best,right-left+1)
    return best
''',[({"s":"abcd","t":"cdef","maxCost":3},1),({"s":"a","t":"z","maxCost":0},0)],["Why can we shrink based on total cost?","All character-conversion costs are nonnegative; removing a position cannot increase cost."])

add(978,"Find the longest contiguous interval whose comparison signs alternate strictly.",{"arr":[9,4,2,10,7,8,8,1,9]},5,
["Equal adjacent numbers break turbulence.","A single element is always turbulent."],
"Start each candidate, extend while comparison signs are nonzero and alternate.",
"Track lengths of intervals ending with rising and falling comparisons. A rise extends only a falling run, and vice versa; equality resets both.",
"O(n²) time, O(1) extra space.","O(n) time, O(1) auxiliary space.",
'''
def maxTurbulenceSize(arr):
    best=1
    for left in range(len(arr)):
        previous=0
        for right in range(left+1,len(arr)):
            sign=(arr[right]>arr[right-1])-(arr[right]<arr[right-1])
            if sign==0 or sign==previous:
                break
            previous=sign
            best=max(best,right-left+1)
    return best
''','''
def maxTurbulenceSize(arr):
    rising=falling=1
    best=1
    for index in range(1,len(arr)):
        if arr[index]>arr[index-1]:
            rising,falling=falling+1,1
        elif arr[index]<arr[index-1]:
            rising,falling=1,rising+1
        else:
            rising=falling=1
        best=max(best,rising,falling)
    return best
''',[({"arr":[4,8,12,16]},2),({"arr":[100]},1),({"arr":[1,1]},1)],["Why keep two lengths?","The next comparison must have the opposite sign to extend the run."])

add(791,"Reorder s so characters listed in order appear in that relative order; unlisted characters may appear anywhere.",{"order":"cba","s":"abcd"},"cbad",
["Order characters absent from s add nothing.","Unlisted characters may appear in any order; shown output is one valid answer."],
"Sort the characters of s with a custom rank; unlisted characters use a later default rank.",
"Count characters, then emit each ordered character as many times as it occurs, and append the remaining characters.",
"O(n log n) sorting time plus O(m) ranks, O(n+m) storage.","O(n+m) expected time and O(u+n) storage including output; m=|order|, n=|s|, u distinct chars.",
'''
def customSortString(order,s):
    rank={char:index for index,char in enumerate(order)}
    chars=sorted(s,key=lambda char:rank.get(char,len(order)))
    return "".join(chars)
''','''
def customSortString(order,s):
    counts={}
    for index,char in enumerate(s):
        counts[char]=counts.get(char,0)+1
    answer=[]
    for char in order:
        answer.append(char*counts.pop(char,0))
    for char,count in counts.items():
        answer.append(char*count)
    return "".join(answer)
''',[({"order":"bcafg","s":"abcd"},"bcad"),({"order":"a","s":"aaa"},"aaa")],["Why can counts replace sorting?","Only the order of distinct specified letters matters; all copies are emitted together."])

add(12,"Convert an integer from 1 to 3999 into standard Roman numerals.",{"num":1994},"MCMXCIV",
["Numbers 4, 9, 40, 90, 400 and 900 use subtractive pairs.","The input range excludes zero."],
"Use precomputed Roman representations for each decimal digit and place value.",
"Greedily emit the largest allowed symbol or subtractive pair not exceeding the remaining value; repeat until zero.",
"O(1) fixed input-range time and space, apart from output.","O(1) fixed input-range time and space; more generally proportional to emitted symbols.",
'''
def intToRoman(num):
    thousands=["","M","MM","MMM"]
    hundreds=["","C","CC","CCC","CD","D","DC","DCC","DCCC","CM"]
    tens=["","X","XX","XXX","XL","L","LX","LXX","LXXX","XC"]
    ones=["","I","II","III","IV","V","VI","VII","VIII","IX"]
    answer=[]
    for digit,table in [(num//1000,thousands),(num//100%10,hundreds),(num//10%10,tens),(num%10,ones)]:
        answer.append(table[digit])
    return "".join(answer)
''','''
def intToRoman(num):
    symbols=[(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),(50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]
    answer=[]
    for value,symbol in symbols:
        while num>=value:
            answer.append(symbol)
            num-=value
    return "".join(answer)
''',[({"num":58},"LVIII"),({"num":4},"IV")],["Why include subtractive pairs as symbols?","Greedy selection must choose the conventional subtractive form rather than four or nine repeated symbols."])

add(43,"Multiply two nonnegative decimal strings without converting either whole string to an integer.",{"num1":"123","num2":"456"},"56088",
["Multiplication by zero returns string zero.","Carries may propagate across multiple positions."],
"Generate each grade-school partial product as a shifted digit buffer and add it to a running result digit by digit.",
"Accumulate each digit multiplication directly into result positions i+j and i+j+1; normalize carry as we go. Skip leading zeros in the result.",
"O(mn+n(m+n)) time for m and n digits, O(m+n) extra space.","O(mn) time and O(m+n) extra space for the output digits.",
'''
def multiply(num1,num2):
    answer=[0]*(len(num1)+len(num2))
    for right in range(len(num2)-1,-1,-1):
        partial=[0]*len(answer)
        carry=0
        for left in range(len(num1)-1,-1,-1):
            product=int(num1[left])*int(num2[right])+carry
            partial[left+right+1]=product%10
            carry=product//10
        partial[right]=carry
        carry=0
        for index in range(len(answer)-1,-1,-1):
            total=answer[index]+partial[index]+carry
            answer[index]=total%10
            carry=total//10
    return "".join(map(str,answer)).lstrip("0") or "0"
''','''
def multiply(num1,num2):
    if num1=="0" or num2=="0":
        return "0"
    answer=[0]*(len(num1)+len(num2))
    for left in range(len(num1)-1,-1,-1):
        for right in range(len(num2)-1,-1,-1):
            product=int(num1[left])*int(num2[right])
            total=product+answer[left+right+1]
            answer[left+right+1]=total%10
            answer[left+right]+=total//10
    return "".join(map(str,answer)).lstrip("0")
''',[({"num1":"2","num2":"3"},"6"),({"num1":"0","num2":"52"},"0"),({"num1":"99","num2":"99"},"9801")],["Why allocate m+n digit positions?","The product of m-digit and n-digit decimal numbers has at most m+n digits."])

add(38,"Generate the nth term of the count-and-say sequence beginning with 1.",{"n":4},"1211",
["n=1 returns 1.","Describe consecutive runs only, even if the same digit appears elsewhere."],
"Repeatedly scan the entire previous term and build descriptions with string concatenation.",
"Group each contiguous run with start/end pointers and collect descriptions in a list before joining.",
"O(sum Lᵢ²) conservative string concatenation bound, O(max Lᵢ) storage, Lᵢ term lengths.","O(sum Lᵢ) time and O(max Lᵢ) working/output space, Lᵢ term lengths.",
'''
def countAndSay(n):
    term="1"
    for step in range(1,n):
        next_term=""
        left=0
        while left<len(term):
            right=left+1
            while right<len(term) and term[right]==term[left]:
                right+=1
            next_term+=str(right-left)+term[left]
            left=right
        term=next_term
    return term
''','''
def countAndSay(n):
    term="1"
    for step in range(1,n):
        pieces=[]
        left=0
        while left<len(term):
            right=left+1
            while right<len(term) and term[right]==term[left]:
                right+=1
            pieces.append(str(right-left)+term[left])
            left=right
        term="".join(pieces)
    return term
''',[({"n":1},"1"),({"n":5},"111221")],["Why not count digits across the whole string?","The description preserves consecutive run order."])

add(2444,"Count contiguous subarrays whose minimum equals minK and maximum equals maxK.",{"nums":[1,3,5,2,7,5],"minK":1,"maxK":5},2,
["A value outside the allowed range breaks any valid subarray.","If minK=maxK, only runs of that single value qualify."],
"Extend each starting position, update min/max and count every interval with the required bounds.",
"Track most recent invalid value and most recent occurrences of both bounds. For each right endpoint, valid starts are after the invalid index and at or before the earlier bound occurrence.",
"O(n²) time, O(1) auxiliary space.","O(n) time, O(1) auxiliary space.",
'''
def countSubarrays(nums,minK,maxK):
    total=0
    for left in range(len(nums)):
        minimum=maximum=nums[left]
        for right in range(left,len(nums)):
            minimum=min(minimum,nums[right])
            maximum=max(maximum,nums[right])
            if minimum<minK or maximum>maxK:
                break
            if minimum==minK and maximum==maxK:
                total+=1
    return total
''','''
def countSubarrays(nums,minK,maxK):
    last_invalid=last_min=last_max=-1
    total=0
    for right,number in enumerate(nums):
        if number<minK or number>maxK:
            last_invalid=right
        if number==minK:
            last_min=right
        if number==maxK:
            last_max=right
        total+=max(0,min(last_min,last_max)-last_invalid)
    return total
''',[({"nums":[1,1,1],"minK":1,"maxK":1},6),({"nums":[2,2],"minK":1,"maxK":2},0)],["Why take the earlier of last_min and last_max?","Every valid start must include both bound occurrences."])

add(273,"Convert an integer from 0 to 2³¹−1 into US English words.",{"num":1234567},"One Million Two Hundred Thirty Four Thousand Five Hundred Sixty Seven",
["Zero is special.","Skip empty three-digit groups and avoid extra spaces."],
"Break into three-digit groups from highest scale to lowest, translating each via a helper.",
"Process successively smaller chunks using divmod from the least-significant end, attaching the scale only to nonzero chunks, then reverse the chunks.",
"O(d) time, O(d) output storage with d decimal digits; bounded input has at most 10 digits.","O(d) time, O(d) output storage and O(1) bounded chunk state; no asymptotic improvement.",
'''
def numberToWords(num):
    if num==0:
        return "Zero"
    small=["","One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten","Eleven","Twelve","Thirteen","Fourteen","Fifteen","Sixteen","Seventeen","Eighteen","Nineteen"]
    tens=["","","Twenty","Thirty","Forty","Fifty","Sixty","Seventy","Eighty","Ninety"]
    def chunk_words(value):
        words=[]
        if value>=100:
            words.extend([small[value//100],"Hundred"])
            value%=100
        if value>=20:
            words.append(tens[value//10])
            value%=10
        if value:
            words.append(small[value])
        return words
    answer=[]
    for divisor,scale in [(10**9,"Billion"),(10**6,"Million"),(1000,"Thousand"),(1,"")]:
        chunk=num//divisor
        num%=divisor
        if chunk:
            answer.extend(chunk_words(chunk))
            if scale:
                answer.append(scale)
    return " ".join(answer)
''','''
def numberToWords(num):
    if num==0:
        return "Zero"
    small=["","One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten","Eleven","Twelve","Thirteen","Fourteen","Fifteen","Sixteen","Seventeen","Eighteen","Nineteen"]
    tens=["","","Twenty","Thirty","Forty","Fifty","Sixty","Seventy","Eighty","Ninety"]
    scales=["","Thousand","Million","Billion"]
    groups=[]
    scale_index=0
    while num:
        num,chunk=divmod(num,1000)
        words=[]
        if chunk:
            if chunk>=100:
                words.extend([small[chunk//100],"Hundred"])
                chunk%=100
            if chunk>=20:
                words.append(tens[chunk//10])
                chunk%=10
            if chunk:
                words.append(small[chunk])
            if scales[scale_index]:
                words.append(scales[scale_index])
            groups.append(" ".join(words))
        scale_index+=1
    return " ".join(reversed(groups))
''',[({"num":0},"Zero"),({"num":1000},"One Thousand"),({"num":100001},"One Hundred Thousand One")],["Why skip zero chunks?","They contribute no words or scale name in the English representation."])

add(206,"Reverse a singly linked list and return its new head.",{"head":[1,2,3,4,5]},[5,4,3,2,1],
["Empty list returns None.","One node remains its own head.","Save the next reference before changing a link."],
"Collect original node references in a list, then connect them from the end toward the start.",
"Traverse once using previous and current. Save current.next, redirect current.next to previous, then advance previous and current. At the end previous is the new head.",
"O(n) time, O(n) auxiliary node-reference storage.","O(n) time and O(1) auxiliary space.",
'''
def reverseList(head):
    nodes=[]
    current=head
    while current:
        nodes.append(current)
        current=current.next
    if not nodes:
        return None
    for index in range(len(nodes)-1,0,-1):
        nodes[index].next=nodes[index-1]
    nodes[0].next=None
    return nodes[-1]
''','''
def reverseList(head):
    previous=None
    current=head
    while current:
        next_node=current.next
        current.next=previous
        previous=current
        current=next_node
    return previous
''',[({"head":[]},[]),({"head":[7]},[7]),({"head":[1,2]},[2,1])],["Why save next_node before reversing current.next?","Otherwise the original remaining chain becomes inaccessible."])

add(141,"Detect whether a linked list contains a cycle. pos is the test fixture's zero-based tail connection, not a function parameter.",{"head":[3,2,0,-4],"pos":1},True,
["pos=-1 means no cycle.","A single node may link to itself.","Compare node identity, not values."],
"Visit nodes and store their references. Seeing a reference again proves a cycle.",
"Move slow one link and fast two links per round. In a cycle fast gets one node closer to slow every round until they meet. Without a cycle, fast reaches None.",
"O(n) time and O(n) extra space.","O(n) time and O(1) extra space.",
'''
def hasCycle(head):
    seen=set()
    current=head
    while current:
        if current in seen:
            return True
        seen.add(current)
        current=current.next
    return False
''','''
def hasCycle(head):
    slow=fast=head
    while fast and fast.next:
        slow=slow.next
        fast=fast.next.next
        if slow is fast:
            return True
    return False
''',[({"head":[1,2],"pos":-1},False),({"head":[1],"pos":0},True),({"head":[],"pos":-1},False)],["Why must the pointers meet in a cycle?","Once both are inside the cycle, the gap from fast to slow shrinks by exactly one each round, so it must reach zero."])

add(20,"Check whether opening and closing brackets are properly nested and matched.",{"s":"{[()]}"},True,
["A closing bracket cannot precede its matching opener.","Odd lengths are invalid unless empty.","Mixed bracket types must close in reverse nesting order."],
"Repeatedly remove adjacent matching pairs until no more reductions are possible. The string is valid exactly when it is empty.",
"Use a stack of unmatched opening brackets. For each closing bracket, require the matching type at the top; then pop. The stack must be empty at the end.",
"O(n²) worst-case time, O(n) extra string storage.","O(n) time and O(n) auxiliary stack space.",
'''
def isValid(s):
    while s:
        shortened=s.replace("()","").replace("[]","").replace("{}","")
        if shortened==s:
            return False
        s=shortened
    return True
''','''
def isValid(s):
    pairs={")":"(","]":"[","}":"{"}
    stack=[]
    for index,char in enumerate(s):
        if char in pairs:
            if not stack or stack[-1]!=pairs[char]:
                return False
            stack.pop()
        else:
            stack.append(char)
    return not stack
''',[({"s":"([)]"},False),({"s":"()[]{}"},True),({"s":"("},False)],["Why use a stack?","The most recently opened unmatched bracket must be the first one closed."])

add(19,"Remove the nth node from the end of a nonempty linked list and return its head.",{"head":[1,2,3,4,5],"n":2},[1,2,3,5],
["n can equal the list length, so the head is removed.","A single-node list becomes empty.","A dummy node simplifies deletion of the head."],
"Count nodes, then walk from a dummy node to the predecessor of the target and bypass it.",
"Start fast and slow at a dummy node before the head. Move fast n+1 links ahead, then move both until fast is None. Slow is now just before the node to delete, so link it past that node.",
"O(n) time, O(1) auxiliary space; two passes.","O(n) time, O(1) auxiliary space; one coordinated traversal.",
'''
def removeNthFromEnd(head,n):
    length=0
    current=head
    while current:
        length+=1
        current=current.next
    dummy=ListNode(0,head)
    previous=dummy
    for index in range(length-n):
        previous=previous.next
    previous.next=previous.next.next
    return dummy.next
''','''
def removeNthFromEnd(head,n):
    dummy=ListNode(0,head)
    fast=slow=dummy
    for index in range(n+1):
        fast=fast.next
    while fast:
        fast=fast.next
        slow=slow.next
    slow.next=slow.next.next
    return dummy.next
''',[({"head":[1],"n":1},[]),({"head":[1,2],"n":2},[2]),({"head":[1,2],"n":1},[1])],["Why move fast n+1 links from the dummy?","It makes slow stop immediately before the node being deleted when fast reaches None."])

add(138,"Create a deep copy of a linked list with next and random references. Each test pair is [value, random-node index].",{"head":[[7,None],[13,0],[11,4],[10,2],[1,0]]},[[7,None],[13,0],[11,4],[10,2],[1,0]],
["Random references may be null, self-referential or point backward/forward.","Copied links must refer only to copied nodes.","The original list must have its own next references back at the end."],
"A copy's arrow must point to a copy, so we need a way to get from any original to its copy. A hash map gives that. The first pass makes every copy and stores original → copy. The second pass looks up the copy of each next and random target.",
"The map only answers one question: where is the copy of this node? Put each copy right after its original and the answer is always original.next, so no map is needed. Pass 1 weaves the copies in. Pass 2 sets each random. Pass 3 separates the two lists and restores the original.",
"O(n) expected time and O(n) auxiliary map space excluding the copied nodes. Here n is the number of nodes.","O(n) time for three passes and O(1) auxiliary space excluding the copied nodes. Here n is the number of nodes.",
'''
def copyRandomList(head):
    clones={}
    current=head
    while current:
        clones[current]=Node(current.val)
        current=current.next
    current=head
    while current:
        clone=clones[current]
        clone.next=clones.get(current.next)
        clone.random=clones.get(current.random)
        current=current.next
    return clones.get(head)
''','''
def copyRandomList(head):
    current=head
    while current:
        copy=Node(current.val)
        copy.next=current.next
        current.next=copy
        current=copy.next
    current=head
    while current:
        if current.random:
            current.next.random=current.random.next
        current=current.next.next
    copied_head=head.next if head else None
    current=head
    while current:
        copy=current.next
        current.next=copy.next
        copy.next=copy.next.next if copy.next else None
        current=current.next
    return copied_head
''',[({"head":[]},[]),({"head":[[1,0]]},[[1,0]]),({"head":[[2,1],[2,0]]},[[2,1],[2,0]])],["Why must pass 2 finish before pass 3 starts?","Pass 2 finds the copy of a random target with target.next. Once a pair is separated, target.next is the next original again, so a later random that points back to it would get the wrong node."])
LESSONS[138]['brute_name']='Hash map'

add(146,"Simulate LRU cache get/put operations with a fixed positive capacity; return one response per operation.",{"capacity":2,"operations":[["put",1,1],["put",2,2],["get",1],["put",3,3],["get",2],["put",4,4],["get",1],["get",3],["get",4]]},[None,None,1,None,-1,None,-1,3,4],
["Getting an existing key makes it most recently used.","Updating an existing key must not evict another key.","A new key at full capacity evicts the least recently used key."],
"Keep values in a dictionary and keys in an ordered list. Moving a key to the end may require a linear removal.",
"Keep the entries in a doubly linked list from least recently used to most recently used, and a map from key to node. Every use moves the node to the recent end. When the cache is full, remove the node at the old end.",
"O(capacity) worst-case time per get/put due to list removal; O(capacity) storage.","O(1) expected time per get/put; O(capacity) storage.",
'''
def simulate_lru(capacity,operations):
    values={}
    order=[]
    results=[]
    for operation in operations:
        action,key=operation[:2]
        if action=="get":
            if key not in values:
                results.append(-1)
                continue
            order.remove(key)
            order.append(key)
            results.append(values[key])
        else:
            value=operation[2]
            if key in values:
                order.remove(key)
            elif len(order)==capacity:
                oldest=order.pop(0)
                del values[oldest]
            values[key]=value
            order.append(key)
            results.append(None)
    return results
''','''
def simulate_lru(capacity,operations):
    head,tail=ListNode("LRU"),ListNode("MRU")
    head.next=tail
    tail.prev=head
    nodes={}
    results=[]
    def unlink(node):
        node.prev.next=node.next
        node.next.prev=node.prev
        node.prev=node.next=None
    def append(node):
        previous=tail.prev
        previous.next=node
        node.prev=previous
        node.next=tail
        tail.prev=node
    for operation in operations:
        action,key=operation[:2]
        if action=="get":
            if key not in nodes:
                results.append(-1)
                continue
            node=nodes[key]
            unlink(node)
            append(node)
            results.append(node.val)
        else:
            value=operation[2]
            if key in nodes:
                node=nodes[key]
                unlink(node)
                node.val=value
            else:
                if len(nodes)==capacity:
                    oldest=head.next
                    unlink(oldest)
                    del nodes[oldest.key]
                node=ListNode(value)
                node.key=key
                nodes[key]=node
            append(node)
            results.append(None)
    return results
''',[({"capacity":1,"operations":[["put",1,5],["put",1,7],["get",1],["put",2,3],["get",1]]},[None,None,7,None,-1])],["Why combine a map and doubly linked list?","The map finds the node straight away, and the list moves or removes it without looking at the other nodes."])

add(155,"Support stack push, pop, top and getMin, returning one response per operation.",{"operations":[["push",-2],["push",0],["push",-3],["getMin"],["pop"],["top"],["getMin"]]},[None,None,None,-3,None,0,-2],
["Duplicate minimum values must remain valid after one is popped.","Negative values need no special handling.","Test calls top/getMin/pop only when nonempty."],
"Use a normal stack and scan its current elements to answer getMin.",
"Keep a second stack with the minimum at every height of the main stack. Push and pop both together, so the top of the second stack is always the current minimum.",
"O(1) push/pop/top, O(n) getMin, O(n) storage.","O(1) all operations, O(n) storage.",
'''
def simulate_stack(operations):
    stack=[]
    results=[]
    for operation in operations:
        action=operation[0]
        if action=="push":
            stack.append(operation[1])
            results.append(None)
        elif action=="pop":
            stack.pop()
            results.append(None)
        elif action=="top":
            results.append(stack[-1])
        else:
            results.append(min(stack))
    return results
''','''
def simulate_stack(operations):
    stack=[]
    min_stack=[]
    results=[]
    for operation in operations:
        action=operation[0]
        if action=="push":
            value=operation[1]
            stack.append(value)
            min_stack.append(min(value,min_stack[-1]) if min_stack else value)
            results.append(None)
        elif action=="pop":
            stack.pop()
            min_stack.pop()
            results.append(None)
        elif action=="top":
            results.append(stack[-1])
        else:
            results.append(min_stack[-1])
    return results
''',[({"operations":[["push",2],["push",2],["pop"],["getMin"]]},[None,None,None,2])],["Why store minima at every depth rather than only the current minimum?","Popping the current minimum may reveal the previous minimum, including duplicates."])

add(394,"Decode a valid nested repetition string like 3[a2[c]].",{"s":"3[a2[c]]"},"accaccacc",
["Multi-digit counts are possible.","Nested groups must decode inside-out.","Literal text outside a bracket remains in order."],
"Repeatedly find the innermost opening bracket and its closing bracket, extract preceding count, and replace that group with repeated decoded text.",
"Read left to right. At an opening bracket, save the text so far and the repeat count on a stack. At a closing bracket, repeat the inner text and add it to the saved text.",
"O(nL) conservative time for repeated scans/replacements, O(L) working space; L decoded length.","O(nL) conservative worst case with nested repeated string copies, O(n+L) space; each nesting level may copy output characters.",
'''
def decodeString(s):
    while "[" in s:
        left=s.rfind("[")
        right=s.find("]",left)
        start=left
        while start>0 and s[start-1].isdigit():
            start-=1
        count=int(s[start:left])
        decoded=s[left+1:right]*count
        s=s[:start]+decoded+s[right+1:]
    return s
''','''
def decodeString(s):
    stack=[]
    current=""
    count=0
    for index,char in enumerate(s):
        if char.isdigit():
            count=count*10+int(char)
        elif char=="[":
            stack.append((current,count))
            current=""
            count=0
        elif char=="]":
            prefix,repetition=stack.pop()
            current=prefix+current*repetition
        else:
            current+=char
    return current
''',[({"s":"2[abc]3[cd]ef"},"abcabccdcdcdef"),({"s":"10[a]"},"aaaaaaaaaa")],["Why save the prefix when entering a bracket?","The decoded inner group must be appended to the text that appeared before it."])

add(75,"Sort an array containing only 0, 1 and 2 in place.",{"nums":[2,0,2,1,1,0]},[0,0,1,1,2,2],
["All equal values remain unchanged.","A swapped-in value from the right must still be examined."],
"Count how many of each color occur, then overwrite the array with that many zeros, ones and twos.",
"Keep three boundaries: low is where the next 0 goes, mid is the value being checked, and high is where the next 2 goes. Swap 0s left, swap 2s right, and step over 1s.",
"O(n) time over two passes and O(1) auxiliary space for three counts. n is the number of values.","O(n) time over one partition pass and O(1) auxiliary space for three indices. n is the number of values.",
'''
def sortColors(nums):
    counts=[0,0,0]
    for index,number in enumerate(nums):
        counts[number]+=1
    write=0
    for color,count in enumerate(counts):
        for step in range(count):
            nums[write]=color
            write+=1
''','''
def sortColors(nums):
    low=mid=0
    high=len(nums)-1
    while mid<=high:
        if nums[mid]==0:
            nums[low],nums[mid]=nums[mid],nums[low]
            low+=1
            mid+=1
        elif nums[mid]==2:
            nums[mid],nums[high]=nums[high],nums[mid]
            high-=1
        else:
            mid+=1
''',[({"nums":[2,0,1]},[0,1,2]),({"nums":[1]},[1])],["Why not increment mid when swapping with high?","The value moved from high has not been examined yet."])

add(153,"Find the minimum of a rotated sorted array of distinct integers.",{"nums":[3,4,5,1,2]},1,
["An unrotated array has its minimum at index zero.","A one-element array returns that value."],
"Scan all values and keep the smallest.",
"Binary search. If mid exceeds the right endpoint, the minimum lies strictly to the right of mid. Otherwise mid may be the minimum, so retain mid and discard its right side.",
"O(n) time, O(1) space.","O(log n) time, O(1) space.",
'''
def findMin(nums):
    best=nums[0]
    for index,number in enumerate(nums):
        best=min(best,number)
    return best
''','''
def findMin(nums):
    left,right=0,len(nums)-1
    while left<right:
        mid=(left+right)//2
        if nums[mid]>nums[right]:
            left=mid+1
        else:
            right=mid
    return nums[left]
''',[({"nums":[11,13,15,17]},11),({"nums":[2,1]},1)],["Why retain mid when it is <= right?","Mid itself could be the minimum, so excluding it would be unsafe."])

add(33,"Return the index of target in a rotated ascending array of distinct integers, or -1.",{"nums":[4,5,6,7,0,1,2],"target":0},4,
["An absent target returns -1.","One-element input needs a direct comparison."],
"Scan each index until the target matches.",
"Check the middle value. At least one side of it is always in sorted order. If the target fits between the ends of that side, search there; otherwise search the other side.",
"O(n) time and O(1) auxiliary space, where n is the array length.","O(log(n+1)) time and O(1) auxiliary space, where n is the array length.",
'''
def search(nums,target):
    for index,number in enumerate(nums):
        if number==target:
            return index
    return -1
''','''
def search(nums,target):
    left,right=0,len(nums)-1
    while left<=right:
        mid=(left+right)//2
        if nums[mid]==target:
            return mid
        if nums[left]<=nums[mid]:
            if nums[left]<=target<nums[mid]:
                right=mid-1
            else:
                left=mid+1
        else:
            if nums[mid]<target<=nums[right]:
                left=mid+1
            else:
                right=mid-1
    return -1
''',[({"nums":[4,5,6,7,0,1,2],"target":3},-1),({"nums":[1],"target":1},0)],["Why can we discard half?","A sorted half has known min/max, so we can determine if target may lie within it."])

add(875,"Find the smallest integer eating speed so all banana piles finish in h hours.",{"piles":[3,6,7,11],"h":8},4,
["One pile consumes at least one hour.","When h equals number of piles, speed must equal the largest pile."],
"Try every speed from 1 through the largest pile. Compute total hours as the sum of ceiling divisions; return first feasible speed.",
"If one speed is fast enough, every higher speed is too. So the speeds split into too slow and fast enough, and binary search finds the first one that is fast enough.",
"O(nM) time, O(1) space, M=max(piles).","O(n log M) time, O(1) space.",
'''
def minEatingSpeed(piles,h):
    for speed in range(1,max(piles)+1):
        hours=sum((pile+speed-1)//speed for pile in piles)
        if hours<=h:
            return speed
''','''
def minEatingSpeed(piles,h):
    left,right=1,max(piles)
    while left<right:
        mid=(left+right)//2
        hours=sum((pile+mid-1)//mid for pile in piles)
        if hours<=h:
            right=mid
        else:
            left=mid+1
    return left
''',[({"piles":[30,11,23,4,20],"h":5},30),({"piles":[30,11,23,4,20],"h":6},23)],["Why binary search the answer rather than array indices?","We are looking for a speed, not a pile. The possible speeds run in order from too slow to fast enough, which is what binary search needs."])

add(22,"Generate every well-formed string containing n pairs of parentheses.",{"n":3},["((()))","(()())","(())()","()(())","()()()"],
["An opening bracket cannot be closed before it is opened.","Exactly n opening and n closing brackets are required."],
"Generate all length-2n strings of two bracket types and validate each using a balance counter.",
"Build the string one bracket at a time. Add an opener while fewer than n are used. Add a closer only when some opener is still unclosed. Every finished string is then valid.",
"O(n·4^n) time and O(n) auxiliary space excluding output, where n is the number of pairs. There are 4^n candidate strings of length 2n.","O(n·Cₙ) time, where n is the number of pairs and Cₙ is the number of valid strings. The O(n) recursive depth holds separate immutable prefixes of lengths up to 2n, for O(n²) auxiliary space excluding output.",
'''
def generateParenthesis(n):
    from itertools import product
    answer=[]
    for choices in product("()",repeat=2*n):
        balance=0
        for char in choices:
            balance+=1 if char=="(" else -1
            if balance<0:
                break
        else:
            if balance==0:
                answer.append("".join(choices))
    return answer
''','''
def generateParenthesis(n):
    answer=[]
    def backtrack(path,opened,closed):
        if len(path)==2*n:
            answer.append(path)
            return
        if opened<n:
            backtrack(path+"(",opened+1,closed)
        if closed<opened:
            backtrack(path+")",opened,closed+1)
    backtrack("",0,0)
    return answer
''',[({"n":1},["()"]),({"n":2},["(())","()()"])],["Why can we prune closed>opened?","No future character can repair an invalid prefix that has already closed too many brackets."])

add(78,"Return all subsets of a list of distinct integers.",{"nums":[1,2,3]},[[],[1],[1,2],[1,2,3],[1,3],[2],[2,3],[3]],
["Include the empty subset.","Distinct input values ensure no duplicate subsets."],
"Enumerate integer bitmasks from zero through 2^n−1; bit i decides whether to include nums[i].",
"Backtrack from the current starting index. Record the current subset, then extend it with each remaining element in strictly increasing index order.",
"O(n·2^n) time, O(n) working space excluding output.","O(n·2^n) output-size time, O(n) recursion stack/path excluding output.",
'''
def subsets(nums):
    answer=[]
    for mask in range(1<<len(nums)):
        current=[]
        for index,number in enumerate(nums):
            if mask&(1<<index):
                current.append(number)
        answer.append(current)
    return answer
''','''
def subsets(nums):
    answer=[]
    path=[]
    def backtrack(start):
        answer.append(path[:])
        for index in range(start,len(nums)):
            path.append(nums[index])
            backtrack(index+1)
            path.pop()
    backtrack(0)
    return answer
''',[({"nums":[0]},[[],[0]]),({"nums":[]},[[]])],["Why copy path when storing a subset?","The same mutable list is later changed during backtracking; stored subsets must be independent."])

add(215,"Find the kth largest element in an unsorted array, counting duplicates.",{"nums":[3,2,1,5,6,4],"k":2},5,
["k=1 means maximum.","Duplicates are counted individually."],
"Sort in descending order and select index k−1.",
"Maintain a min-heap of at most k largest values seen. Push each element; if the heap grows beyond k, remove its smallest value. The root is the kth largest.",
"O(n log(n+1)) time and O(n) auxiliary space for the sorted copy, where n is the number of values.","O(n log(k+1)) time and O(k) auxiliary space, where n is the number of values and k is the requested rank.",
'''
def findKthLargest(nums,k):
    ranked=sorted(nums,reverse=True)
    return ranked[k-1]
''','''
def findKthLargest(nums,k):
    import heapq
    heap=[]
    for index,number in enumerate(nums):
        heapq.heappush(heap,number)
        if len(heap)>k:
            heapq.heappop(heap)
    return heap[0]
''',[({"nums":[3,2,3,1,2,4,5,5,6],"k":4},4),({"nums":[1],"k":1},1)],["Why the min-heap root?","After retaining the k largest values, the smallest of them is precisely the kth largest."])

add(981,"Store timestamped values by key and query the latest value with timestamp <= query time.",{"operations":[["set","foo","bar",1],["get","foo",1],["get","foo",3],["set","foo","bar2",4],["get","foo",4],["get","foo",5]]},[None,"bar","bar",None,"bar2","bar2"],
["A missing key returns an empty string.","Set timestamps are strictly increasing.","A query before the earliest timestamp returns an empty string."],
"Store pairs of timestamp and value per key. For each get, scan until timestamps exceed the query.",
"Times are added in increasing order, so each key’s list is already sorted. Binary search finds the last time that is not later than the asked time.",
"Set O(1) amortized, get O(m), O(N) storage; m entries for key, N total entries.","Set O(1) amortized, get O(log m), O(N) storage.",
'''
def simulate_time_map(operations):
    storage={}
    results=[]
    for operation in operations:
        action,key=operation[:2]
        if action=="set":
            value,timestamp=operation[2:]
            storage.setdefault(key,[]).append((timestamp,value))
            results.append(None)
        else:
            timestamp=operation[2]
            answer=""
            for time,value in storage.get(key,[]):
                if time>timestamp:
                    break
                answer=value
            results.append(answer)
    return results
''','''
def simulate_time_map(operations):
    storage={}
    results=[]
    for operation in operations:
        action,key=operation[:2]
        if action=="set":
            value,timestamp=operation[2:]
            storage.setdefault(key,[]).append((timestamp,value))
            results.append(None)
        else:
            timestamp=operation[2]
            records=storage.get(key,[])
            left,right=0,len(records)-1
            answer=""
            while left<=right:
                mid=(left+right)//2
                if records[mid][0]<=timestamp:
                    answer=records[mid][1]
                    left=mid+1
                else:
                    right=mid-1
            results.append(answer)
    return results
''',[({"operations":[["get","x",1],["set","x","a",3],["get","x",2],["get","x",4]]},["",None,"","a"])],["Why search right after finding a usable timestamp?","A later timestamp may still be <= the query, and the latest one is required."])

add(23,"Merge k sorted linked lists into one sorted list.",{"lists":[[1,4,5],[1,3,4],[2,6]]},[1,1,2,3,4,4,5,6],
["Some or all input lists can be empty.","Equal-valued nodes are distinct references."],
"Collect every node value, sort the values and create a merged linked list.",
"Keep the first remaining node of each list in a min-heap. Take out the smallest, add it to the answer, and put its next node in the heap. The list number breaks ties between equal values.",
"O(k+N log(N+1)) time and O(N) auxiliary space for the value list, excluding new output nodes. N is the total node count and k is the number of input lists.","O(k+N log(k+1)) time and O(k) auxiliary space for the heap. N is the total node count and k is the number of input lists.",
'''
def mergeKLists(lists):
    values=[]
    for head in lists:
        current=head
        while current:
            values.append(current.val)
            current=current.next
    values.sort()
    dummy=ListNode(0)
    tail=dummy
    for value in values:
        tail.next=ListNode(value)
        tail=tail.next
    return dummy.next
''','''
def mergeKLists(lists):
    import heapq
    heap=[]
    serial=0
    for head in lists:
        if head:
            heapq.heappush(heap,(head.val,serial,head))
            serial+=1
    dummy=ListNode(0)
    tail=dummy
    while heap:
        _,_,node=heapq.heappop(heap)
        next_node=node.next
        tail.next=node
        tail=node
        tail.next=None
        if next_node:
            heapq.heappush(heap,(next_node.val,serial,next_node))
            serial+=1
    return dummy.next
''',[({"lists":[]},[]),({"lists":[[],[1],[]]},[1])],["Why only push one head per list?","Each list is sorted, so its smallest remaining node is always at its head."])

add(25,"Reverse nodes in groups of k; leave a trailing group shorter than k unchanged.",{"head":[1,2,3,4,5],"k":2},[2,1,4,3,5],
["k=1 leaves the list unchanged.","A final incomplete group must not be reversed.","Reverse actual node links, not values."],
"Collect node references, reverse each complete slice of k references, then reconnect in order.",
"Check that k nodes are left before changing anything. Reverse those k links, connect the group to the parts before and after it, then go on to the next group.",
"O(n) time, O(n) auxiliary references.","O(n) time, O(1) extra space.",
'''
def reverseKGroup(head,k):
    nodes=[]
    current=head
    while current:
        nodes.append(current)
        current=current.next
    for start in range(0,len(nodes)-k+1,k):
        nodes[start:start+k]=reversed(nodes[start:start+k])
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    if nodes:
        nodes[-1].next=None
    return nodes[0] if nodes else None
''','''
def reverseKGroup(head,k):
    dummy=ListNode(0,head)
    group_prev=dummy
    while True:
        kth_node=group_prev
        for index in range(k):
            kth_node=kth_node.next
            if not kth_node:
                return dummy.next
        group_next=kth_node.next
        previous=group_next
        current=group_prev.next
        while current is not group_next:
            next_node=current.next
            current.next=previous
            previous=current
            current=next_node
        old_start=group_prev.next
        group_prev.next=kth_node
        group_prev=old_start
''',[({"head":[1,2,3,4,5],"k":3},[3,2,1,4,5]),({"head":[1],"k":1},[1])],["Why locate the kth node before reversing?","If fewer than k nodes remain, the group must stay exactly as it is."])

add(295,"Maintain a data stream and return the median whenever requested.",{"operations":[["addNum",1],["addNum",2],["findMedian"],["addNum",3],["findMedian"]]},[None,None,1.5,None,2],
["Even count median is the average of two center values.","Duplicate and negative numbers are valid."],
"Keep a list of observed values. Sort it whenever median is requested.",
"Split the numbers in two: a max-heap holds the smaller half and a min-heap holds the larger half. Keep their sizes equal, or give the smaller half one extra. The middle values are then on top of the heaps.",
"Add O(1) amortized, median O(n log n), O(n) storage.","Add O(log n), median O(1), O(n) storage.",
'''
def simulate_median(operations):
    values=[]
    results=[]
    for operation in operations:
        if operation[0]=="addNum":
            values.append(operation[1])
            results.append(None)
        else:
            ranked=sorted(values)
            mid=len(ranked)//2
            results.append(ranked[mid] if len(ranked)%2 else (ranked[mid-1]+ranked[mid])/2)
    return results
''','''
def simulate_median(operations):
    import heapq
    lower=[]
    upper=[]
    results=[]
    for operation in operations:
        if operation[0]=="addNum":
            number=operation[1]
            heapq.heappush(lower,-number)
            heapq.heappush(upper,-heapq.heappop(lower))
            if len(upper)>len(lower):
                heapq.heappush(lower,-heapq.heappop(upper))
            results.append(None)
        elif len(lower)>len(upper):
            results.append(-lower[0])
        else:
            results.append((-lower[0]+upper[0])/2)
    return results
''',[({"operations":[["addNum",-2],["findMedian"],["addNum",-1],["findMedian"]]},[None,-2,None,-1.5])],["Why keep the two heaps almost the same size?","Only then are the values on top of the heaps the middle ones."])

add(4,"Find the median of two sorted arrays; at least one is nonempty.",{"nums1":[1,3],"nums2":[2]},2,
["One array may be empty.","For even total length, average the two central elements."],
"Merge the two sorted sequences then compute the middle value(s).",
"Choose how many values the shorter array gives to the left half; the longer array gives the rest. The cut is right when no value on the left is larger than a value on the right. Binary search finds that cut.",
"O(m+n) time and O(m+n) auxiliary space for the merged array, where m and n are the input lengths.","O(log(min(m,n)+2)) time and O(1) auxiliary space, where m and n are the input lengths.",
'''
def findMedianSortedArrays(nums1,nums2):
    merged=[]
    left=right=0
    while left<len(nums1) and right<len(nums2):
        if nums1[left]<=nums2[right]:
            merged.append(nums1[left])
            left+=1
        else:
            merged.append(nums2[right])
            right+=1
    merged.extend(nums1[left:])
    merged.extend(nums2[right:])
    mid=len(merged)//2
    return merged[mid] if len(merged)%2 else (merged[mid-1]+merged[mid])/2
''','''
def findMedianSortedArrays(nums1,nums2):
    if len(nums1)>len(nums2):
        nums1,nums2=nums2,nums1
    m,n=len(nums1),len(nums2)
    half=(m+n+1)//2
    left,right=0,m
    while left<=right:
        cut1=(left+right)//2
        cut2=half-cut1
        left1=nums1[cut1-1] if cut1 else -float("inf")
        right1=nums1[cut1] if cut1<m else float("inf")
        left2=nums2[cut2-1] if cut2 else -float("inf")
        right2=nums2[cut2] if cut2<n else float("inf")
        if left1<=right2 and left2<=right1:
            if (m+n)%2:
                return max(left1,left2)
            return (max(left1,left2)+min(right1,right2))/2
        if left1>right2:
            right=cut1-1
        else:
            left=cut1+1
''',[({"nums1":[1,2],"nums2":[3,4]},2.5),({"nums1":[],"nums2":[1]},1)],["Why binary search the shorter array?","It needs fewer steps, and the longer array always has enough values to fill the rest of the left half."])

add(21,"Merge two sorted linked lists into one sorted list.",{"list1":[1,2,4],"list2":[1,3,4]},[1,1,2,3,4,4],
["Either list may be empty.","Equal values may occur in both lists."],
"Collect references from both lists, sort by node value, then link the sorted nodes together.",
"Compare the two current heads. Attach the smaller one to a dummy-headed result, advance only its source pointer, and finally attach the remaining chain.",
"O((m+n) log(m+n)) time, O(m+n) reference storage.","O(m+n) time, O(1) auxiliary space. m,n are input lengths.",
'''
def mergeTwoLists(list1,list2):
    nodes=[]
    for head in (list1,list2):
        while head:
            nodes.append(head)
            head=head.next
    nodes.sort(key=lambda node:node.val)
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    if nodes:
        nodes[-1].next=None
    return nodes[0] if nodes else None
''','''
def mergeTwoLists(list1,list2):
    dummy=ListNode(0)
    tail=dummy
    while list1 and list2:
        if list1.val<=list2.val:
            tail.next=list1
            list1=list1.next
        else:
            tail.next=list2
            list2=list2.next
        tail=tail.next
    tail.next=list1 or list2
    return dummy.next
''',[({"list1":[],"list2":[0]},[0]),({"list1":[],"list2":[]},[])],["Why attach the remainder without further comparisons?","It is already sorted and the other list has no remaining candidates."])

add(704,"Find the index of target in an ascending sorted array of distinct integers, or -1.",{"nums":[-1,0,3,5,9,12],"target":9},4,
["The target may be missing.","Check both ends and one-element arrays."],
"Inspect every value from left to right until it matches.",
"Compare target to the middle of the remaining inclusive interval. Discard the left half if target is larger, or the right half if smaller.",
"O(n) time, O(1) space.","O(log n) time, O(1) space; n is input length.",
'''
def search(nums,target):
    for index,number in enumerate(nums):
        if number==target:
            return index
    return -1
''','''
def search(nums,target):
    left,right=0,len(nums)-1
    while left<=right:
        mid=(left+right)//2
        if nums[mid]==target:
            return mid
        if nums[mid]<target:
            left=mid+1
        else:
            right=mid-1
    return -1
''',[({"nums":[1],"target":1},0),({"nums":[1,3,5],"target":4},-1)],["Why is mid excluded after a failed comparison?","Its value is already known not to equal the target."])

add(160,"Find the actual shared node where two singly linked lists intersect, or null. In the input, prefixA and prefixB are the nodes that belong to only one list, and common is the shared ending.",{"prefixA":[4,1],"prefixB":[5,6,1],"common":[8,4,5]},8,
["Equal values are not sufficient; the node reference must be identical.","Lists can be disjoint or share their first node."],
"Compare each node in A against every node in B using identity, not value.",
"One pointer walks list A and then list B; the other walks B and then A. Both walk the same total distance, so they reach the first shared node together, or both reach the end.",
"O(mn) time, O(1) space.","O(m+n) time, O(1) space; m,n list lengths.",
'''
def getIntersectionNode(headA,headB):
    a=headA
    while a:
        b=headB
        while b:
            if a is b:
                return a
            b=b.next
        a=a.next
    return None
''','''
def getIntersectionNode(headA,headB):
    a,b=headA,headB
    while a is not b:
        a=a.next if a else headB
        b=b.next if b else headA
    return a
''',[({"prefixA":[1],"prefixB":[1],"common":[]},None),({"prefixA":[],"prefixB":[],"common":[2]},2)],["Why does switching heads cancel the length difference?","Each pointer walks both lists once, so the extra nodes of the longer list are walked by both before they meet."])

add(234,"Check whether a linked list's values read the same forward and backward.",{"head":[1,2,2,1]},True,
["One node is a palindrome.","Odd lengths have an irrelevant center.","Restore the original list after the check."],
"Copy values to an array and compare symmetric positions.",
"Find the midpoint with slow/fast pointers, reverse the second half, compare corresponding nodes, then reverse that half again to restore the list.",
"O(n) time, O(n) space.","O(n) time, O(1) extra space; n nodes.",
'''
def isPalindrome(head):
    values=[]
    while head:
        values.append(head.val)
        head=head.next
    return values==values[::-1]
''','''
def isPalindrome(head):
    def reverse(node):
        previous=None
        while node:
            next_node=node.next
            node.next=previous
            previous=node
            node=next_node
        return previous
    slow=fast=head
    while fast.next and fast.next.next:
        slow=slow.next
        fast=fast.next.next
    second=reverse(slow.next)
    left,right=head,second
    answer=True
    while right:
        if left.val!=right.val:
            answer=False
        left=left.next
        right=right.next
    slow.next=reverse(second)
    return answer
''',[({"head":[1,2]},False),({"head":[1,2,1]},True),({"head":[1]},True)],["Why compare only while right exists?","The second half is the shorter one when the length is odd, and the middle node has no partner to compare with."])

add(24,"Swap every adjacent pair of nodes, leaving an unpaired final node unchanged.",{"head":[1,2,3,4,5]},[2,1,4,3,5],
["Swap node links, not values.","An empty or single-node list is unchanged."],
"Collect node references, swap consecutive pairs in the reference list, then reconnect.",
"Start from a dummy node before the list. For each pair, link the node before it to the second node, the second to the first, and the first to what comes after.",
"O(n) time, O(n) space.","O(n) time, O(1) space.",
'''
def swapPairs(head):
    nodes=[]
    while head:
        nodes.append(head)
        head=head.next
    for index in range(0,len(nodes)-1,2):
        nodes[index],nodes[index+1]=nodes[index+1],nodes[index]
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    if nodes:
        nodes[-1].next=None
    return nodes[0] if nodes else None
''','''
def swapPairs(head):
    dummy=ListNode(0,head)
    previous=dummy
    while previous.next and previous.next.next:
        first=previous.next
        second=first.next
        first.next=second.next
        second.next=first
        previous.next=second
        previous=first
    return dummy.next
''',[({"head":[]},[]),({"head":[1]},[1])],["Why save both first and second before changing links?","Changing a next reference can otherwise lose the only route to a node."])

add(34,"Return the first and last index of target in a sorted array, or [-1,-1].",{"nums":[5,7,7,8,8,10],"target":8},[3,4],
["Target may be absent.","Duplicates require both boundaries."],
"Scan all values, remembering the first match and updating the final match.",
"Search twice: once for the first value that is at least the target, once for the first value that is larger. The last target stands just before the second one.",
"O(n) time, O(1) space.","O(log n) time, O(1) space.",
'''
def searchRange(nums,target):
    first=last=-1
    for index,number in enumerate(nums):
        if number==target:
            if first==-1:
                first=index
            last=index
    return [first,last]
''','''
def searchRange(nums,target):
    def boundary(strict):
        left,right=0,len(nums)
        while left<right:
            mid=(left+right)//2
            if nums[mid]<target or (strict and nums[mid]==target):
                left=mid+1
            else:
                right=mid
        return left
    first=boundary(False)
    if first==len(nums) or nums[first]!=target:
        return [-1,-1]
    return [first,boundary(True)-1]
''',[({"nums":[],"target":0},[-1,-1]),({"nums":[2,2,2],"target":2},[0,2])],["Why may right start one past the end?","If no value is larger than the target, the answer of the second search is one past the end."])

add(2,"Add two nonnegative integers represented by linked digits in reverse order.",{"l1":[2,4,3],"l2":[5,6,4]},[7,0,8],
["Unequal lengths are valid.","A final carry creates an extra node.","Zero is represented by one zero node."],
"Read each list as an integer using decimal place weights. Add the integers and form a reversed-digit result.",
"Walk both lists together and add the two digits and the carry. Write the last digit of the sum and carry the rest. Stop when both lists and the carry are used up.",
"O(m+n) digit visits, but large-integer arithmetic may be superlinear; O(m+n) digits of intermediate storage.","O(max(m,n)) time, O(1) extra space excluding result.",
'''
def addTwoNumbers(l1,l2):
    def number(node):
        total=0
        place=1
        while node:
            total+=node.val*place
            place*=10
            node=node.next
        return total
    total=number(l1)+number(l2)
    dummy=ListNode()
    tail=dummy
    for digit in reversed(str(total)):
        tail.next=ListNode(int(digit))
        tail=tail.next
    return dummy.next
''','''
def addTwoNumbers(l1,l2):
    dummy=ListNode()
    tail=dummy
    carry=0
    while l1 or l2 or carry:
        digit1=l1.val if l1 else 0
        digit2=l2.val if l2 else 0
        total=digit1+digit2+carry
        carry,digit=divmod(total,10)
        tail.next=ListNode(digit)
        tail=tail.next
        l1=l1.next if l1 else None
        l2=l2.next if l2 else None
    return dummy.next
''',[({"l1":[9,9],"l2":[1]},[0,0,1]),({"l1":[0],"l2":[0]},[0])],["Why continue when both list pointers are null?","A nonzero carry still represents a required digit."])

add(142,"Return the node where a linked-list cycle begins, or null. The displayed output is its zero-based input position.",{"head":[3,2,0,-4],"pos":1},1,
["Acyclic lists return null (displayed as -1).","The cycle may start at the first node."],
"Store visited node identities. The first repeated node is the cycle entry.",
"Move slow by one and fast by two until they meet inside the loop. Then start one pointer at the head and move both by one. They meet where the loop starts.",
"O(n) time, O(n) space.","O(n) time, O(1) space.",
'''
def detectCycle(head):
    seen=set()
    while head:
        if head in seen:
            return head
        seen.add(head)
        head=head.next
    return None
''','''
def detectCycle(head):
    slow=fast=head
    while fast and fast.next:
        slow=slow.next
        fast=fast.next.next
        if slow is fast:
            entry=head
            while entry is not slow:
                entry=entry.next
                slow=slow.next
            return entry
    return None
''',[({"head":[1,2],"pos":0},0),({"head":[1],"pos":-1},-1)],["Why reset one pointer to head?","The way from the head to the loop start is as long as the way from the meeting point to the loop start, apart from full laps."])

add(143,"Reorder a list as L0 → Ln → L1 → Ln−1 → … by changing links.",{"head":[1,2,3,4,5]},[1,5,2,4,3],
["Odd lengths leave the middle at the end.","Never change node values."],
"Collect references, alternate from both ends into a new ordering, then reconnect.",
"Find the middle, cut the list there, reverse the second half, then take nodes from the two halves in turn.",
"O(n) time, O(n) space.","O(n) time, O(1) auxiliary space.",
'''
def reorderList(head):
    nodes=[]
    current=head
    while current:
        nodes.append(current)
        current=current.next
    ordered=[]
    left,right=0,len(nodes)-1
    while left<=right:
        ordered.append(nodes[left])
        if left<right:
            ordered.append(nodes[right])
        left+=1
        right-=1
    for index in range(len(ordered)-1):
        ordered[index].next=ordered[index+1]
    if ordered:
        ordered[-1].next=None
    return head
''','''
def reorderList(head):
    slow=fast=head
    while fast.next and fast.next.next:
        slow=slow.next
        fast=fast.next.next
    second=slow.next
    slow.next=None
    previous=None
    while second:
        next_node=second.next
        second.next=previous
        previous=second
        second=next_node
    first,second=head,previous
    while second:
        next_first,next_second=first.next,second.next
        first.next=second
        second.next=next_first
        first,second=next_first,next_second
    return head
''',[({"head":[1,2,3,4]},[1,4,2,3]),({"head":[1]},[1])],["Why split the list before reversing?","The first half must end at None. Otherwise old links could form a cycle while the halves are joined."])

add(148,"Sort a singly linked list in ascending order.",{"head":[4,2,1,3]},[1,2,3,4],
["Empty and single-node lists are sorted.","Duplicates and negative values are valid."],
"Collect references, sort them by node value and reconnect.",
"Split the list in the middle, sort each half the same way, then merge the two sorted halves by changing links.",
"O(n log n) time, O(n) storage.","O(n log n) time, O(log n) recursion stack; iterative bottom-up merging can achieve O(1) auxiliary space.",
'''
def sortList(head):
    nodes=[]
    while head:
        nodes.append(head)
        head=head.next
    nodes.sort(key=lambda node:node.val)
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    if nodes:
        nodes[-1].next=None
    return nodes[0] if nodes else None
''','''
def sortList(head):
    def merge(left,right):
        dummy=ListNode()
        tail=dummy
        while left and right:
            if left.val<=right.val:
                tail.next=left
                left=left.next
            else:
                tail.next=right
                right=right.next
            tail=tail.next
        tail.next=left or right
        return dummy.next
    if not head or not head.next:
        return head
    slow,fast=head,head.next
    while fast and fast.next:
        slow=slow.next
        fast=fast.next.next
    right=slow.next
    slow.next=None
    return merge(sortList(head),sortList(right))
''',[({"head":[]},[]),({"head":[-1,5,3,4,0]},[-1,0,3,4,5])],["Why is merge sort suited to linked lists?","It only reads nodes one after another and changes links. It never needs to jump to a position."])

add(150,"Evaluate a valid reverse Polish notation expression using integer arithmetic.",{"tokens":["2","1","+","3","*"]},9,
["Subtraction and division operand order matters.","Division truncates toward zero."],
"Repeatedly find an operator with its two immediately preceding reduced operands, replace the three items with the computed result.",
"Read the tokens once. Put numbers on a stack. At an operator, take the right number and then the left number, and put the result back.",
"O(n²) time for repeated scans and list shifts, O(n) space.","O(n) time, O(n) stack; n tokens.",
'''
def evalRPN(tokens):
    work=tokens[:]
    while len(work)>1:
        for index,operator in enumerate(work):
            if operator in ("+","-","*","/"):
                left,right=int(work[index-2]),int(work[index-1])
                if operator=="+": value=left+right
                elif operator=="-": value=left-right
                elif operator=="*": value=left*right
                else: value=(abs(left)//abs(right))*(1 if left*right>=0 else -1)
                work[index-2:index+1]=[str(value)]
                break
    return int(work[0])
''','''
def evalRPN(tokens):
    stack=[]
    for index,token in enumerate(tokens):
        if token not in ("+","-","*","/"):
            stack.append(int(token))
        else:
            right=stack.pop()
            left=stack.pop()
            if token=="+": value=left+right
            elif token=="-": value=left-right
            elif token=="*": value=left*right
            else: value=(abs(left)//abs(right))*(1 if left*right>=0 else -1)
            stack.append(value)
    return stack[0]
''',[({"tokens":["4","13","5","/","+"]},6),({"tokens":["-7","3","/"]},-2)],["Which number is popped first?","The right operand, because it was pushed later."])

add(162,"Return any peak index, whose value exceeds its immediate neighbors.",{"nums":[1,2,3,1]},2,
["Adjacent values are distinct.","Treat nonexistent neighbors as negative infinity."],
"Scan until finding a number larger than both neighbors.",
"Compare the middle value with its right neighbor. If the values rise, there is a peak on the right. If they fall, there is a peak at the middle or to its left.",
"O(n) time, O(1) space.","O(log n) time, O(1) space.",
'''
def findPeakElement(nums):
    for index,number in enumerate(nums):
        left=nums[index-1] if index else -float("inf")
        right=nums[index+1] if index+1<len(nums) else -float("inf")
        if number>left and number>right:
            return index
''','''
def findPeakElement(nums):
    left,right=0,len(nums)-1
    while left<right:
        mid=(left+right)//2
        if nums[mid]<nums[mid+1]:
            left=mid+1
        else:
            right=mid
    return left
''',[({"nums":[1]},0),({"nums":[3,2,1]},0),({"nums":[1,2,3]},2)],["Why is a rising step enough?","Following the rise eventually reaches a decline or the right boundary, giving a peak."])

add(287,"Find the repeated integer in an immutable array of n+1 entries in [1,n].",{"nums":[1,3,4,2,2]},2,
["Only one distinct value repeats, possibly more than twice.","Do not alter the input."],
"Compare every pair of indices until their values match.",
"Read each value as an arrow to a position. Two equal values are two arrows into the same place, where a loop starts. Slow and fast pointers find the start of that loop.",
"O(n²) time, O(1) space.","O(n) time, O(1) space.",
'''
def findDuplicate(nums):
    for left in range(len(nums)):
        for right in range(left+1,len(nums)):
            if nums[left]==nums[right]:
                return nums[left]
''','''
def findDuplicate(nums):
    slow=fast=0
    while True:
        slow=nums[slow]
        fast=nums[nums[fast]]
        if slow==fast:
            break
    entry=0
    while entry!=slow:
        entry=nums[entry]
        slow=nums[slow]
    return entry
''',[({"nums":[3,1,3,4,2]},3),({"nums":[2,2,2,2,2]},2)],["Why is the start of the loop the repeated value?","Two arrows enter it: one from the straight part and one from inside the loop. So two positions hold its number."])

add(1011,"Find the minimum ship capacity that transports packages in order within days.",{"weights":[1,2,3,4,5,6,7,8,9,10],"days":5},15,
["Capacity must fit the heaviest package.","Package order cannot change.","One day requires the total weight."],
"Try every capacity from largest package through total weight. Greedily fill each day and return the first feasible capacity.",
"If one capacity is enough, every larger one is too. Binary search between the heaviest package and the total weight, counting the days for each capacity.",
"O(n(S-M+1)) time, O(1) space; S total weight, M maximum.","O(n log(S-M+1)) time, O(1) space.",
'''
def shipWithinDays(weights,days):
    for capacity in range(max(weights),sum(weights)+1):
        needed=1
        load=0
        for weight in weights:
            if load+weight>capacity:
                needed+=1
                load=0
            load+=weight
        if needed<=days:
            return capacity
''','''
def shipWithinDays(weights,days):
    left,right=max(weights),sum(weights)
    while left<right:
        capacity=(left+right)//2
        needed=1
        load=0
        for weight in weights:
            if load+weight>capacity:
                needed+=1
                load=0
            load+=weight
        if needed<=days:
            right=capacity
        else:
            left=capacity+1
    return left
''',[({"weights":[3,2,2,4,1,4],"days":3},6),({"weights":[1,2,3],"days":1},6)],["Why fill each day as much as possible?","Loading more today leaves less for later, so it never needs more days."])

add(17,"Return all letter combinations represented by digits 2 through 9.",{"digits":"23"},["ad","ae","af","bd","be","bf","cd","ce","cf"],
["An empty input returns an empty list.","Digits 7 and 9 have four letters."],
"Expand a list of partial strings by taking its Cartesian product with the letters of the next digit.",
"Build the text one digit at a time. Add one letter of the current digit, continue with the next digit, then remove the letter and try the next one.",
"O(n·4^n) worst-case time and space including output and intermediate strings.","O(n·4^n) worst-case output time, O(n) auxiliary path and stack excluding output.",
'''
def letterCombinations(digits):
    if not digits:
        return []
    letters={"2":"abc","3":"def","4":"ghi","5":"jkl","6":"mno","7":"pqrs","8":"tuv","9":"wxyz"}
    answer=[""]
    for digit in digits:
        expanded=[]
        for prefix in answer:
            for char in letters[digit]:
                expanded.append(prefix+char)
        answer=expanded
    return answer
''','''
def letterCombinations(digits):
    if not digits:
        return []
    letters={"2":"abc","3":"def","4":"ghi","5":"jkl","6":"mno","7":"pqrs","8":"tuv","9":"wxyz"}
    answer=[]
    path=[]
    def backtrack(index):
        if index==len(digits):
            answer.append("".join(path))
            return
        for char in letters[digits[index]]:
            path.append(char)
            backtrack(index+1)
            path.pop()
    backtrack(0)
    return answer
''',[({"digits":""},[]),({"digits":"7"},["p","q","r","s"])],["Why does the number of answers grow so fast?","Each digit multiplies the number of combinations by three or four, and every one must be written out."])

add(39,"Return all unique combinations of positive distinct candidates summing to target; candidates may repeat.",{"candidates":[2,3,6,7],"target":7},[[2,2,3],[7]],
["Reuse of a candidate is allowed.","Do not emit permutations of the same combination.","An impossible sum returns no combinations."],
"Enumerate each candidate's possible count, from zero to target divided by that candidate, and retain combinations whose weighted sum equals target.",
"Sort the candidates and build each sum one number at a time, never going back to a smaller number. Stop when a number is larger than what is left. The same number may be used again.",
"O(k·product(floor(T/c)+1)) time for k candidates, target T; O(k+T/min(c)) space excluding output.","Exponential output/search time, bounded by O(k^(T/min(c)+1)); O(T/min(c)) recursion/path excluding output.",
'''
def combinationSum(candidates,target):
    from itertools import product
    candidates=sorted(candidates)
    answer=[]
    ranges=[range(target//c+1) for c in candidates]
    for counts in product(*ranges):
        total=sum(c*count for c,count in zip(candidates,counts))
        if total==target:
            combination=[]
            for c,count in zip(candidates,counts):
                combination.extend([c]*count)
            answer.append(combination)
    return sorted(answer)
''','''
def combinationSum(candidates,target):
    candidates=sorted(candidates)
    answer=[]
    path=[]
    def backtrack(start,remaining):
        if remaining==0:
            answer.append(path[:])
            return
        for index in range(start,len(candidates)):
            number=candidates[index]
            if number>remaining:
                break
            path.append(number)
            backtrack(index,remaining-number)
            path.pop()
    backtrack(0,target)
    return answer
''',[({"candidates":[2,3,5],"target":8},[[2,2,2,2],[2,3,3],[3,5]]),({"candidates":[2],"target":1},[])],["Why continue from index and not from index + 1?","The chosen number may be used again. Never going back to smaller numbers avoids the same mix in another order."])

add(46,"Generate all permutations of distinct integers.",{"nums":[1,2,3]},[[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]],
["Every element must appear exactly once.","Input values are distinct."],
"Enumerate all length-n sequences of input elements, then reject sequences repeating any element.",
"Fill the places one at a time with a value that is not in use. A full list is one permutation. Then free the last value and try the next one.",
"O(n·n^n) time, O(n) auxiliary space excluding output.","O(n·n!) time including output; O(n) path, set and call stack excluding output.",
'''
def permute(nums):
    from itertools import product
    answer=[]
    for choices in product(nums,repeat=len(nums)):
        if len(set(choices))==len(nums):
            answer.append(list(choices))
    return answer
''','''
def permute(nums):
    answer=[]
    path=[]
    used=set()
    def backtrack():
        if len(path)==len(nums):
            answer.append(path[:])
            return
        for number in nums:
            if number in used:
                continue
            path.append(number)
            used.add(number)
            backtrack()
            used.remove(number)
            path.pop()
    backtrack()
    return answer
''',[({"nums":[0,1]},[[0,1],[1,0]]),({"nums":[1]},[[1]])],["Why remove a value from used after the recursive call?","The next choice for this place needs that value to be free."])

add(1482,"Find the earliest day to make m bouquets of k adjacent bloomed flowers, or -1.",{"bloomDay":[1,10,3,10,2],"m":3,"k":1},3,
["If m*k exceeds n, impossible.","Only adjacent flowers form each bouquet.","A flower can be used once."],
"Try each distinct bloom day in ascending order and count how many disjoint adjacent groups of k are available.",
"If the bouquets can be made on some day, they can also be made on any later day. Binary search the first such day, counting bouquets of neighboring open flowers.",
"O(n²+n log n) time, O(n) distinct days; n flowers.","O(n log(D+1)) time, O(1) space; D=max(bloomDay)-min(bloomDay).",
'''
def minDays(bloomDay,m,k):
    if m*k>len(bloomDay):
        return -1
    for day in sorted(set(bloomDay)):
        bouquets=consecutive=0
        for bloom in bloomDay:
            consecutive=consecutive+1 if bloom<=day else 0
            if consecutive==k:
                bouquets+=1
                consecutive=0
        if bouquets>=m:
            return day
''','''
def minDays(bloomDay,m,k):
    if m*k>len(bloomDay):
        return -1
    left,right=min(bloomDay),max(bloomDay)
    while left<right:
        day=(left+right)//2
        bouquets=consecutive=0
        for bloom in bloomDay:
            consecutive=consecutive+1 if bloom<=day else 0
            if consecutive==k:
                bouquets+=1
                consecutive=0
        if bouquets>=m:
            right=day
        else:
            left=day+1
    return left
''',[({"bloomDay":[1,10,3,10,2],"m":3,"k":2},-1),({"bloomDay":[7,7,7,7,12,7,7],"m":2,"k":3},12)],["Why reset consecutive when a bouquet is made?","Its flowers are used up and cannot be part of the next bouquet."])

add(131,"Partition a string into substrings that are all palindromes.",{"s":"aab"},[["a","a","b"],["aa","b"]],
["Single characters are palindromes.","Different split positions yield different partitions."],
"Enumerate every split mask over n−1 gaps, construct its pieces, and keep only partitions whose pieces are palindromes.",
"First record which parts of the string are palindromes. Then cut only palindromes off the front and repeat on what is left.",
"O(n·2^(n−1)) time, O(n) extra space excluding results.","O(n²+n·2^(n−1)) time including potential output, O(n²) table plus O(n) stack.",
'''
def partition(s):
    answer=[]
    for mask in range(1<<(len(s)-1)):
        parts=[]
        start=0
        for index in range(len(s)-1):
            if mask&(1<<index):
                parts.append(s[start:index+1])
                start=index+1
        parts.append(s[start:])
        if all(piece==piece[::-1] for piece in parts):
            answer.append(parts)
    return sorted(answer)
''','''
def partition(s):
    n=len(s)
    palindrome=[[False]*n for _ in range(n)]
    for left in range(n-1,-1,-1):
        for right in range(left,n):
            palindrome[left][right]=s[left]==s[right] and (right-left<2 or palindrome[left+1][right-1])
    answer=[]
    path=[]
    def backtrack(start):
        if start==n:
            answer.append(path[:])
            return
        for end in range(start,n):
            if palindrome[start][end]:
                path.append(s[start:end+1])
                backtrack(end+1)
                path.pop()
    backtrack(0)
    return answer
''',[({"s":"a"},[["a"]]),({"s":"aaa"},[["a","a","a"],["a","aa"],["aa","a"],["aaa"]])],["Why fill the table starting from the last letter?","To judge a part, the part inside it, which starts one letter later, must already be known."])

add(224,"Evaluate an expression of integers, plus, minus and parentheses, including unary minus.",{"s":"(1+(4+5+2)-3)+(6+8)"},23,
["Spaces can appear anywhere around tokens.","Unary minus may precede a number or parenthesis.","Nested parentheses must preserve outer signs."],
"Reduce each innermost parenthesized expression to its integer result, and finally evaluate the resulting flat signed sum.",
"Keep a running total and the current sign. At an opening parenthesis, save both on a stack and start from zero. At a closing one, combine the inner total with the saved values.",
"O(n²) time due to repeated string scans and replacements, O(n) intermediate space.","O(n) token-processing time, O(n) stack; n expression length.",
'''
def calculate(s):
    def flat(expression):
        total=0
        sign=1
        index=0
        while index<len(expression):
            char=expression[index]
            if char=="+":
                index+=1
            elif char=="-":
                sign=-sign
                index+=1
            else:
                start=index
                while index<len(expression) and expression[index].isdigit():
                    index+=1
                total+=sign*int(expression[start:index])
                sign=1
        return total
    expression=s.replace(" ","")
    while ")" in expression:
        right=expression.index(")")
        left=expression.rfind("(",0,right)
        value=flat(expression[left+1:right])
        expression=expression[:left]+str(value)+expression[right+1:]
    return flat(expression)
''','''
def calculate(s):
    stack=[]
    total=0
    sign=1
    index=0
    while index<len(s):
        char=s[index]
        if char.isdigit():
            start=index
            while index<len(s) and s[index].isdigit():
                index+=1
            total+=sign*int(s[start:index])
            continue
        if char=="+":
            sign=1
        elif char=="-":
            sign=-1
        elif char=="(":
            stack.append((total,sign))
            total,sign=0,1
        elif char==")":
            outer,outer_sign=stack.pop()
            total=outer+outer_sign*total
        index+=1
    return total
''',[({"s":" 2-1 + 2 "},3),({"s":"-(2-3)"},1),({"s":"1-(-2)"},3)],["Why save both the total and the sign at an opening parenthesis?","The part inside gets its own total. Afterwards it must be added to or subtracted from the total outside."])

add(232,"Implement a FIFO queue using only stacks.",{"operations":[["push",1],["push",2],["peek"],["pop"],["empty"]]},[None,None,1,1,False],
["Queue removal is first in, first out.","Peek does not remove an element."],
"Keep queue front at the top of one stack; on push, move all existing elements to a temporary stack, insert the new value, and restore them.",
"Use an input stack for pushes and an output stack for pops. Transfer the entire input stack only when output is empty.",
"Push O(n), pop/peek O(1), O(n) space.","Amortized O(1) each operation, O(n) space; a single transfer can take O(n).",
'''
def simulate_queue(operations):
    stack=[]
    results=[]
    for operation in operations:
        action=operation[0]
        if action=="push":
            temporary=[]
            while stack:
                temporary.append(stack.pop())
            stack.append(operation[1])
            while temporary:
                stack.append(temporary.pop())
            results.append(None)
        elif action=="pop":
            results.append(stack.pop())
        elif action=="peek":
            results.append(stack[-1])
        else:
            results.append(not stack)
    return results
''','''
def simulate_queue(operations):
    incoming=[]
    outgoing=[]
    results=[]
    for operation in operations:
        action=operation[0]
        if action=="push":
            incoming.append(operation[1])
            results.append(None)
        elif action=="empty":
            results.append(not incoming and not outgoing)
        else:
            if not outgoing:
                while incoming:
                    outgoing.append(incoming.pop())
            results.append(outgoing.pop() if action=="pop" else outgoing[-1])
    return results
''',[({"operations":[["empty"],["push",3],["pop"],["empty"]]},[True,None,3,True])],["Why is the transfer amortized constant time?","Each element moves from incoming to outgoing at most once before being removed."])

add(83,"Remove repeated values from a sorted linked list, keeping one original node per value.",{"head":[1,1,2,3,3]},[1,2,3],
["The list may be empty.","Equal values are contiguous."],
"Collect references to the first node of each distinct value, then reconnect them.",
"Walk the sorted list; if current and next share a value, bypass next. Otherwise advance current.",
"O(n) time, O(n) references.","O(n) time, O(1) auxiliary space.",
'''
def deleteDuplicates(head):
    unique=[]
    current=head
    while current:
        if not unique or unique[-1].val!=current.val:
            unique.append(current)
        current=current.next
    for index in range(len(unique)-1):
        unique[index].next=unique[index+1]
    if unique:
        unique[-1].next=None
    return unique[0] if unique else None
''','''
def deleteDuplicates(head):
    current=head
    while current and current.next:
        if current.val==current.next.val:
            current.next=current.next.next
        else:
            current=current.next
    return head
''',[({"head":[]},[]),({"head":[2,2,2]},[2])],["Why not advance after removing a duplicate?","The new next node may have the same value too."])

add(876,"Return the middle node of a linked list; for even lengths return the second middle. Output shows the suffix from that node.",{"head":[1,2,3,4,5,6]},[4,5,6],
["An even list has two candidate middle nodes.","One node is its own middle."],
"Count nodes, then advance floor(n/2) links from the head.",
"Start slow and fast at head. Advance slow one link and fast two links until fast reaches the end.",
"O(n) time, O(1) space, two traversals.","O(n) time, O(1) space, one traversal.",
'''
def middleNode(head):
    length=0
    current=head
    while current:
        length+=1
        current=current.next
    middle=head
    for index in range(length//2):
        middle=middle.next
    return middle
''','''
def middleNode(head):
    slow=fast=head
    while fast and fast.next:
        slow=slow.next
        fast=fast.next.next
    return slow
''',[({"head":[1,2,3,4,5]},[3,4,5]),({"head":[1]},[1])],["Why is the even result the second middle?","Fast completes n/2 two-link moves, so slow takes n/2 one-link moves from index zero."])

add(225,"Implement a LIFO stack using FIFO queues.",{"operations":[["push",1],["push",2],["top"],["pop"],["empty"]]},[None,None,2,2,False],
["Top does not remove an item.","Stack pop removes the most recent push."],
"Queue new elements normally. For pop/top, move all but the newest into another queue, then retrieve the newest and rebuild.",
"Rotate a single queue after each push, moving older elements behind the new item so newest stays at the front.",
"Push O(1), pop/top O(n), O(n) space.","Push O(n), pop/top O(1), O(n) space; tradeoff for frequently reading the top.",
'''
def simulate_stack(operations):
    from collections import deque
    queue=deque()
    results=[]
    for operation in operations:
        action=operation[0]
        if action=="push":
            queue.append(operation[1])
            results.append(None)
        elif action=="empty":
            results.append(not queue)
        else:
            temporary=deque()
            while len(queue)>1:
                temporary.append(queue.popleft())
            value=queue.popleft()
            if action=="top":
                temporary.append(value)
            queue=temporary
            results.append(value)
    return results
''','''
def simulate_stack(operations):
    from collections import deque
    queue=deque()
    results=[]
    for operation in operations:
        action=operation[0]
        if action=="push":
            queue.append(operation[1])
            for index in range(len(queue)-1):
                queue.append(queue.popleft())
            results.append(None)
        elif action=="pop":
            results.append(queue.popleft())
        elif action=="top":
            results.append(queue[0])
        else:
            results.append(not queue)
    return results
''',[({"operations":[["empty"],["push",9],["pop"],["empty"]]},[True,None,9,True])],["Why rotate len(queue)-1 times?","Exactly the older items must move behind the newly enqueued one."])

add(35,"Return the target index or its sorted insertion position.",{"nums":[1,3,5,6],"target":2},1,
["Target smaller than every value returns zero.","Target larger than all values returns len(nums)."],
"Scan for the first number greater than or equal to target.",
"Binary search the lower boundary: move left forward past values smaller than target, otherwise move right to mid.",
"O(n) time, O(1) space.","O(log n) time, O(1) space.",
'''
def searchInsert(nums,target):
    for index,number in enumerate(nums):
        if number>=target:
            return index
    return len(nums)
''','''
def searchInsert(nums,target):
    left,right=0,len(nums)
    while left<right:
        mid=(left+right)//2
        if nums[mid]<target:
            left=mid+1
        else:
            right=mid
    return left
''',[({"nums":[1,3,5,6],"target":7},4),({"nums":[1,3,5,6],"target":5},2)],["Why not return mid immediately for an equal value?","Keeping the lower-bound invariant handles both present and missing targets uniformly."])

add(69,"Return the floor of the square root of a nonnegative integer x.",{"x":26},5,
["Zero and one are their own square root.","For non-perfect squares return the lower integer."],
"Increase candidate from zero until the next square would exceed x.",
"Binary search for the largest candidate whose square is at most x.",
"O(sqrt(x)) time, O(1) space.","O(log(x+1)) time, O(1) space.",
'''
def mySqrt(x):
    candidate=0
    while (candidate+1)*(candidate+1)<=x:
        candidate+=1
    return candidate
''','''
def mySqrt(x):
    left,right=0,x
    best=0
    while left<=right:
        mid=(left+right)//2
        square=mid*mid
        if square<=x:
            best=mid
            left=mid+1
        else:
            right=mid-1
    return best
''',[({"x":0},0),({"x":16},4)],["Why can we discard larger candidates when mid² exceeds x?","Squaring nonnegative integers is monotonic."])

add(92,"Reverse nodes from one-based position left through right inclusive.",{"head":[1,2,3,4,5],"left":2,"right":4},[1,4,3,2,5],
["If left equals right, no change.","The reversed segment may include the first or last node."],
"Collect all node references, reverse the selected slice, then reconnect.",
"Find the predecessor of the segment. Repeatedly remove the node after the segment's original first node and insert it directly after the predecessor.",
"O(n) time, O(n) references.","O(n) time, O(1) auxiliary space.",
'''
def reverseBetween(head,left,right):
    nodes=[]
    current=head
    while current:
        nodes.append(current)
        current=current.next
    nodes[left-1:right]=reversed(nodes[left-1:right])
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    if nodes:
        nodes[-1].next=None
    return nodes[0] if nodes else None
''','''
def reverseBetween(head,left,right):
    dummy=ListNode(0,head)
    previous=dummy
    for index in range(left-1):
        previous=previous.next
    current=previous.next
    for index in range(right-left):
        moved=current.next
        current.next=moved.next
        moved.next=previous.next
        previous.next=moved
    return dummy.next
''',[({"head":[5],"left":1,"right":1},[5]),({"head":[1,2,3],"left":1,"right":3},[3,2,1])],["Why does current stay fixed during the loop?","It becomes the reversed segment's tail; its next always points at the next node to move forward."])

add(71,"Simplify an absolute Unix path by removing redundant separators, current and parent components.",{"path":"/a/./b/../../c/"}, "/c",
["Repeated slashes collapse.","Parent steps cannot go above root.","Names like ... are ordinary directory names."],
"Split the path into components and repeatedly delete empty, dot, or parent-plus-predecessor components.",
"Use a stack: ignore empty/dot, pop for parent if possible, otherwise push the name. Join the remaining components.",
"O(n²) time due to repeated list removal, O(n) space.","O(n) time, O(n) space; n characters.",
'''
def simplifyPath(path):
    parts=path.split("/")
    index=0
    while index<len(parts):
        if parts[index] in ("","."):
            parts.pop(index)
        elif parts[index]=="..":
            parts.pop(index)
            if index:
                parts.pop(index-1)
                index-=1
        else:
            index+=1
    return "/"+"/".join(parts)
''','''
def simplifyPath(path):
    stack=[]
    for part in path.split("/"):
        if part in ("","."):
            continue
        if part=="..":
            if stack:
                stack.pop()
        else:
            stack.append(part)
    return "/"+"/".join(stack)
''',[({"path":"/../"},"/"),({"path":"/...//a/"},"/.../a")],["Why ignore .. at an empty stack?","The stack represents root when empty; Unix simplification never moves above root."])

add(1249,"Remove the minimum number of parentheses to make a string valid while preserving other characters.",{"s":"lee(t(c)o)de)"}, "lee(t(c)o)de",
["Unmatched leading closers and trailing openers must be removed.","Non-parenthesis characters are never deleted."],
"Scan to find the first unmatched closer, or the last unmatched opener; delete it and repeat until balanced.",
"Store indices of unmatched opening parentheses on a stack. Mark unmatched closers, then mark any openings remaining; join unmarked characters.",
"O(n²) time for repeated scans/deletions, O(n) space.","O(n) time, O(n) space.",
'''
def minRemoveToMakeValid(s):
    chars=list(s)
    while True:
        balance=0
        bad=-1
        for index,char in enumerate(chars):
            if char=="(":
                balance+=1
            elif char==")":
                balance-=1
                if balance<0:
                    bad=index
                    break
        if bad>=0:
            chars.pop(bad)
        elif balance>0:
            for index in range(len(chars)-1,-1,-1):
                if chars[index]=="(":
                    chars.pop(index)
                    break
        else:
            return "".join(chars)
''','''
def minRemoveToMakeValid(s):
    stack=[]
    removed=set()
    for index,char in enumerate(s):
        if char=="(":
            stack.append(index)
        elif char==")":
            if stack:
                stack.pop()
            else:
                removed.add(index)
    removed.update(stack)
    return "".join(char for index,char in enumerate(s) if index not in removed)
''',[({"s":"a)b(c)d"},"ab(c)d"),({"s":"))(("},"")],["Why is removal of an unmatched closer necessary?","No earlier opener exists to match it, and later openers cannot repair the prefix."])

add(40,"Find unique combinations summing to target, using each candidate occurrence at most once.",{"candidates":[10,1,2,7,6,1,5],"target":8},[[1,1,6],[1,2,5],[1,7],[2,6]],
["Input contains duplicates.","Each index may be used once.","Combinations cannot repeat."],
"Enumerate subsets by bitmask, sort each target-sum subset and deduplicate with a set.",
"Sort and backtrack from a start index. Skip equal candidates at the same depth, stop when value exceeds remaining target, and recurse with index+1.",
"O(n·2^n+n log n) time when candidates are sorted first, O(n) working space plus unique output.","O(n·2^n) worst-case time, O(n) recursion/path excluding output.",
'''
def combinationSum2(candidates,target):
    candidates=sorted(candidates)
    unique=set()
    for mask in range(1<<len(candidates)):
        subset=[number for index,number in enumerate(candidates) if mask&(1<<index)]
        if sum(subset)==target:
            unique.add(tuple(subset))
    return [list(group) for group in sorted(unique)]
''','''
def combinationSum2(candidates,target):
    candidates=sorted(candidates)
    answer=[]
    path=[]
    def backtrack(start,remaining):
        if remaining==0:
            answer.append(path[:])
            return
        for index in range(start,len(candidates)):
            if index>start and candidates[index]==candidates[index-1]:
                continue
            number=candidates[index]
            if number>remaining:
                break
            path.append(number)
            backtrack(index+1,remaining-number)
            path.pop()
    backtrack(0,target)
    return answer
''',[({"candidates":[2,5,2,1,2],"target":5},[[1,2,2],[5]]),({"candidates":[3],"target":2},[])],["Why skip duplicates at the same depth only?","Choosing an identical sibling creates the same future combinations; choosing a later duplicate deeper is valid when distinct occurrences are available."])

add(61,"Rotate a linked list to the right by k positions.",{"head":[1,2,3,4,5],"k":2},[4,5,1,2,3],
["k may exceed list length.","An empty list or a full rotation is unchanged."],
"Collect references, rotate the reference array by k modulo length, then reconnect.",
"Count length and find tail. Reduce k modulo length, connect tail to head temporarily, and cut the link after the new tail at position n-k-1.",
"O(n) time, O(n) references.","O(n) time, O(1) space.",
'''
def rotateRight(head,k):
    nodes=[]
    while head:
        nodes.append(head)
        head=head.next
    if not nodes:
        return None
    k%=len(nodes)
    nodes=nodes[-k:]+nodes[:-k] if k else nodes
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    nodes[-1].next=None
    return nodes[0]
''','''
def rotateRight(head,k):
    if not head:
        return None
    tail=head
    length=1
    while tail.next:
        tail=tail.next
        length+=1
    k%=length
    if k==0:
        return head
    tail.next=head
    new_tail=head
    for index in range(length-k-1):
        new_tail=new_tail.next
    new_head=new_tail.next
    new_tail.next=None
    return new_head
''',[({"head":[0,1,2],"k":4},[2,0,1]),({"head":[],"k":4},[])],["Why use k modulo length?","A full-length rotation puts every node back in its original position."])

add(82,"Remove all values that occur more than once in a sorted linked list.",{"head":[1,2,3,3,4,4,5]},[1,2,5],
["Unlike LC 83, repeated values disappear entirely.","All nodes may be removed."],
"Count occurrences and collect only nodes with frequency one, then reconnect.",
"Use a dummy predecessor. Scan consecutive equal nodes; if the run has duplicates, bypass the entire run, otherwise advance the predecessor.",
"O(n) time, O(n) map/references.","O(n) time, O(1) auxiliary space.",
'''
def deleteDuplicates(head):
    counts={}
    current=head
    while current:
        counts[current.val]=counts.get(current.val,0)+1
        current=current.next
    unique=[]
    current=head
    while current:
        if counts[current.val]==1:
            unique.append(current)
        current=current.next
    for index in range(len(unique)-1):
        unique[index].next=unique[index+1]
    if unique:
        unique[-1].next=None
    return unique[0] if unique else None
''','''
def deleteDuplicates(head):
    dummy=ListNode(0,head)
    previous=dummy
    current=head
    while current:
        if current.next and current.val==current.next.val:
            duplicate=current.val
            while current and current.val==duplicate:
                current=current.next
            previous.next=current
        else:
            previous=current
            current=current.next
    return dummy.next
''',[({"head":[1,1,1,2,3]},[2,3]),({"head":[2,2]},[])],["Why use a dummy node?","A duplicate run can begin at the first node, so a predecessor is needed even before the head."])

add(86,"Partition a linked list around x while preserving relative order within both partitions.",{"head":[1,4,3,2,5,2],"x":3},[1,2,2,4,3,5],
["Values equal to x belong to the second partition.","Either partition may be empty."],
"Collect node references into two arrays by value, concatenate them and reconnect.",
"Maintain two dummy-headed chains. Detach each original node and append to the appropriate chain; connect the smaller chain to the larger chain at the end.",
"O(n) time, O(n) references.","O(n) time, O(1) space.",
'''
def partition(head,x):
    smaller=[]
    larger=[]
    while head:
        if head.val<x:
            smaller.append(head)
        else:
            larger.append(head)
        head=head.next
    nodes=smaller+larger
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    if nodes:
        nodes[-1].next=None
    return nodes[0] if nodes else None
''','''
def partition(head,x):
    small_dummy=ListNode()
    large_dummy=ListNode()
    small_tail,large_tail=small_dummy,large_dummy
    current=head
    while current:
        next_node=current.next
        current.next=None
        if current.val<x:
            small_tail.next=current
            small_tail=current
        else:
            large_tail.next=current
            large_tail=current
        current=next_node
    small_tail.next=large_dummy.next
    return small_dummy.next
''',[({"head":[2,1],"x":2},[1,2]),({"head":[],"x":1},[])],["Why append rather than prepend?","Appending preserves original order within each partition."])

add(445,"Add two integers represented as forward-order linked digits, without mutating the input lists.",{"l1":[7,2,4,3],"l2":[5,6,4]},[7,8,0,7],
["Different lengths and a final carry are possible.","Do not reverse the original lists."],
"Convert each list into an integer, add them and create result nodes in forward digit order.",
"Copy digits into stacks, pop from the least-significant end, and prepend each computed digit to the result.",
"O(m+n) digit visits, but large-integer arithmetic may be superlinear; O(m+n) intermediate digit storage.","O(m+n) time and O(m+n) auxiliary stack space; m,n list lengths.",
'''
def addTwoNumbers(l1,l2):
    def value(node):
        total=0
        while node:
            total=10*total+node.val
            node=node.next
        return total
    total=value(l1)+value(l2)
    dummy=ListNode()
    tail=dummy
    for digit in str(total):
        tail.next=ListNode(int(digit))
        tail=tail.next
    return dummy.next
''','''
def addTwoNumbers(l1,l2):
    first=[]
    second=[]
    while l1:
        first.append(l1.val)
        l1=l1.next
    while l2:
        second.append(l2.val)
        l2=l2.next
    head=None
    carry=0
    while first or second or carry:
        total=carry+(first.pop() if first else 0)+(second.pop() if second else 0)
        carry,digit=divmod(total,10)
        head=ListNode(digit,head)
    return head
''',[({"l1":[9,9],"l2":[1]},[1,0,0]),({"l1":[0],"l2":[0]},[0])],["Why prepend result digits?","The stacks provide least-significant digits first, while the result is stored most significant first."])

add(735,"Simulate asteroid collisions; magnitude is size and sign is direction.",{"asteroids":[5,10,-5]},[5,10],
["Only positive followed by negative can collide.","Equal magnitudes destroy both.","A surviving negative asteroid may collide repeatedly."],
"Repeatedly scan for an adjacent positive/negative pair, resolve it and restart until no collision remains.",
"Use a stack of survivors. For an incoming negative asteroid, compare repeatedly with positive top; pop smaller, remove both if equal, or discard incoming if smaller.",
"O(n²) time due to repeated scans/shifts, O(n) space.","O(n) time, O(n) stack.",
'''
def asteroidCollision(asteroids):
    survivors=asteroids[:]
    while True:
        collision=False
        for index in range(len(survivors)-1):
            left,right=survivors[index:index+2]
            if left>0 and right<0:
                if left>-right:
                    survivors.pop(index+1)
                elif left<-right:
                    survivors.pop(index)
                else:
                    del survivors[index:index+2]
                collision=True
                break
        if not collision:
            return survivors
''','''
def asteroidCollision(asteroids):
    stack=[]
    for asteroid in asteroids:
        alive=True
        while alive and stack and stack[-1]>0>asteroid:
            if stack[-1]<-asteroid:
                stack.pop()
            elif stack[-1]==-asteroid:
                stack.pop()
                alive=False
            else:
                alive=False
        if alive:
            stack.append(asteroid)
    return stack
''',[({"asteroids":[8,-8]},[]),({"asteroids":[10,2,-5]},[10]),({"asteroids":[-2,-1,1,2]},[-2,-1,1,2])],["Why is each asteroid popped at most once?","After destruction it never participates in a later collision."])

add(853,"Count car fleets arriving at a target; cars cannot pass and merge when catching a fleet.",{"target":12,"position":[10,8,0,5,3],"speed":[2,4,1,1,3]},3,
["Cars with equal arrival times merge.","Positions are distinct.","A faster trailing car cannot pass a slower lead fleet."],
"Order cars by distance to target; maintain explicit fleet representatives by scanning existing groups and determining whether the trailing car catches one.",
"Sort cars from closest to farthest. Track the latest fleet arrival time; a new fleet forms only when the next car's free-arrival time is strictly greater.",
"O(n²+n log n) time with explicit fleet scans, O(n) space.","O(n log n) sorting time, O(n) sorting storage, O(1) scan storage.",
'''
def carFleet(target,position,speed):
    from fractions import Fraction
    cars=sorted(zip(position,speed),reverse=True)
    fleets=[]
    for pos,velocity in cars:
        time=Fraction(target-pos,velocity)
        joined=False
        for arrival in reversed(fleets):
            if time<=arrival:
                joined=True
        if not joined:
            fleets.append(time)
    return len(fleets)
''','''
def carFleet(target,position,speed):
    from fractions import Fraction
    cars=sorted(zip(position,speed),reverse=True)
    fleets=0
    latest=Fraction(0)
    for pos,velocity in cars:
        time=Fraction(target-pos,velocity)
        if time>latest:
            fleets+=1
            latest=time
    return fleets
''',[({"target":10,"position":[3],"speed":[3]},1),({"target":100,"position":[0,2,4],"speed":[4,2,1]},1)],["Why compare to the fleet time rather than each speed?","Arrival time captures whether a trailing car can reach the lead fleet before or at the target; the fleet moves as its slowest constraint."])

add(81,"Check whether a target exists in a rotated sorted array that may contain duplicates.",{"nums":[2,5,6,0,0,1,2],"target":0},True,
["Duplicates can obscure the sorted half.","All-equal input can force linear time."],
"Scan each element for equality.",
"Use rotated binary search. When left, mid, and right all equal, shrink both ends; otherwise find the sorted half and keep the half that can contain target.",
"O(n) time, O(1) space.","O(log n) when comparisons distinguish halves; O(n) worst case with duplicates, O(1) space.",
'''
def search(nums,target):
    for index,number in enumerate(nums):
        if number==target:
            return True
    return False
''','''
def search(nums,target):
    left,right=0,len(nums)-1
    while left<=right:
        mid=(left+right)//2
        if nums[mid]==target:
            return True
        if nums[left]==nums[mid]==nums[right]:
            left+=1
            right-=1
        elif nums[left]<=nums[mid]:
            if nums[left]<=target<nums[mid]:
                right=mid-1
            else:
                left=mid+1
        else:
            if nums[mid]<target<=nums[right]:
                left=mid+1
            else:
                right=mid-1
    return False
''',[({"nums":[2,5,6,0,0,1,2],"target":3},False),({"nums":[1,0,1,1,1],"target":0},True)],["Why may duplicate-heavy input lose logarithmic performance?","Equal boundaries can hide the rotation point; shrinking one position at a time may be necessary."])

add(90,"Return every unique subset of integers, where input may contain duplicates.",{"nums":[1,2,2]},[[],[1],[1,2],[1,2,2],[2],[2,2]],
["Include the empty set.","Repeated input values can produce identical subsets."],
"Sort, enumerate selections by bitmask, and store tuples in a set to deduplicate.",
"Sort then backtrack through increasing indices, skipping equal values at the same recursion depth.",
"O(n·2^n+n log n) time, O(n·2^n) worst-case output/set space.","O(n·2^n) worst-case output time, O(n) auxiliary stack and path excluding output.",
'''
def subsetsWithDup(nums):
    nums=sorted(nums)
    unique=set()
    for mask in range(1<<len(nums)):
        subset=tuple(number for index,number in enumerate(nums) if mask&(1<<index))
        unique.add(subset)
    return [list(subset) for subset in sorted(unique)]
''','''
def subsetsWithDup(nums):
    nums=sorted(nums)
    answer=[]
    path=[]
    def backtrack(start):
        answer.append(path[:])
        for index in range(start,len(nums)):
            if index>start and nums[index]==nums[index-1]:
                continue
            path.append(nums[index])
            backtrack(index+1)
            path.pop()
    backtrack(0)
    return answer
''',[({"nums":[0]},[[],[0]]),({"nums":[2,2]},[[],[2],[2,2]])],["Why skip equal sibling choices but allow equal deeper choices?","Sibling choices represent the same subset branch, while a deeper choice uses a separate occurrence."])

add(973,"Return k points with the smallest squared Euclidean distances to the origin.",{"points":[[1,3],[-2,2],[2,-2]],"k":2},[[-2,2],[2,-2]],
["Squaring is sufficient; no square root is required.","Tied output order may vary."],
"Sort all points by squared distance, then take the first k.",
"Maintain a max-heap of k closest points by storing negative squared distances. Remove the farthest when the heap exceeds k.",
"O(n log n) time, O(n) sorted storage.","O(n log k) time, O(k) heap space; n points.",
'''
def kClosest(points,k):
    ranked=sorted(points,key=lambda p:p[0]*p[0]+p[1]*p[1])
    return sorted(ranked[:k])
''','''
def kClosest(points,k):
    import heapq
    heap=[]
    for index,(x,y) in enumerate(points):
        distance=x*x+y*y
        heapq.heappush(heap,(-distance,index,x,y))
        if len(heap)>k:
            heapq.heappop(heap)
    return sorted([[x,y] for _,_,x,y in heap])
''',[({"points":[[3,3],[5,-1],[-2,4]],"k":2},[[-2,4],[3,3]])],["Why keep a max-heap?","The farthest of the retained points is the next one to remove when a closer point appears."])

add(51,"Place n queens on an n×n board so no two attack each other.",{"n":4},[[".Q..","...Q","Q...","..Q."],["..Q.","Q...","...Q",".Q.."]],
["Each row and column has exactly one queen.","Both diagonal families must be unique.","n=2 and n=3 have no solution."],
"Enumerate all permutations of column positions, which guarantee unique rows and columns, and reject any pair on the same diagonal.",
"Backtrack row by row, maintaining used columns and both diagonal sets. Reject conflicting placements immediately and undo valid choices after exploring.",
"O(n!·n²) time for pairwise checks, O(n) extra space excluding output.","O(n!·n) search upper bound scanning columns, O(n) auxiliary path/sets excluding boards.",
'''
def solveNQueens(n):
    from itertools import permutations
    answer=[]
    for cols in permutations(range(n)):
        valid=True
        for row in range(n):
            for other in range(row):
                if abs(row-other)==abs(cols[row]-cols[other]):
                    valid=False
        if valid:
            answer.append(["."*col+"Q"+"."*(n-col-1) for col in cols])
    return answer
''','''
def solveNQueens(n):
    columns=set()
    descending=set()
    ascending=set()
    path=[]
    answer=[]
    def backtrack(row):
        if row==n:
            answer.append(["."*col+"Q"+"."*(n-col-1) for col in path])
            return
        for col in range(n):
            if col in columns or row-col in descending or row+col in ascending:
                continue
            path.append(col)
            columns.add(col)
            descending.add(row-col)
            ascending.add(row+col)
            backtrack(row+1)
            path.pop()
            columns.remove(col)
            descending.remove(row-col)
            ascending.remove(row+col)
    backtrack(0)
    return answer
''',[({"n":1},[["Q"]]),({"n":2},[])],["Why identify diagonals by row-col and row+col?","Cells on the same descending diagonal share their difference, and cells on the same ascending diagonal share their sum."])

add(203,"Remove all linked-list nodes having the target value.",{"head":[1,2,6,3,4,5,6],"val":6},[1,2,3,4,5],
["Target can occur at head, tail or consecutively.","All nodes may be removed."],
"Collect references to nodes not equal to val and reconnect them in original order.",
"Use a dummy predecessor. If its next contains val, bypass it; otherwise move predecessor forward.",
"O(n) time, O(n) auxiliary references.","O(n) time, O(1) space.",
'''
def removeElements(head,val):
    nodes=[]
    while head:
        if head.val!=val:
            nodes.append(head)
        head=head.next
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    if nodes:
        nodes[-1].next=None
    return nodes[0] if nodes else None
''','''
def removeElements(head,val):
    dummy=ListNode(0,head)
    previous=dummy
    while previous.next:
        if previous.next.val==val:
            previous.next=previous.next.next
        else:
            previous=previous.next
    return dummy.next
''',[({"head":[7,7,7],"val":7},[]),({"head":[],"val":1},[])],["Why keep previous after a deletion?","Its new next might also need removal."])

add(1047,"Repeatedly remove adjacent equal character pairs until no pair remains.",{"s":"abbaca"},"ca",
["Removals can create new adjacent equal pairs.","The result may be empty."],
"Repeatedly scan for the first adjacent duplicate pair and delete it, restarting after each removal.",
"Use a stack of surviving letters. If current matches top, pop; otherwise push current.",
"O(n²) time for repeated scans and string copying, O(n) space.","O(n) time, O(n) space.",
'''
def removeDuplicates(s):
    while True:
        for index in range(len(s)-1):
            if s[index]==s[index+1]:
                s=s[:index]+s[index+2:]
                break
        else:
            return s
''','''
def removeDuplicates(s):
    stack=[]
    for index,char in enumerate(s):
        if stack and stack[-1]==char:
            stack.pop()
        else:
            stack.append(char)
    return "".join(stack)
''',[({"s":"azxxzy"},"ay"),({"s":"aa"},"")],["Why is the stack enough to handle cascading removals?","After popping a pair, the top is exactly the last surviving character, so the next input sees the new adjacency."])

add(933,"For each increasing timestamp t, count calls within [t−3000,t].",{"times":[1,100,3001,3002]},[1,2,3,3],
["Both endpoints are inclusive.","Timestamps arrive in increasing order."],
"Append every timestamp and scan all stored timestamps to count the valid range.",
"Keep a queue of active timestamps. Append the new time, pop expired timestamps from the front, then return queue length.",
"O(n²) total time, O(n) storage for n calls.","O(n) total time; O(w) active queue storage, w is maximum calls within the window.",
'''
def recentCalls(times):
    history=[]
    results=[]
    for time in times:
        history.append(time)
        results.append(sum(old>=time-3000 for old in history))
    return results
''','''
def recentCalls(times):
    from collections import deque
    queue=deque()
    results=[]
    for time in times:
        queue.append(time)
        while queue and queue[0]<time-3000:
            queue.popleft()
        results.append(len(queue))
    return results
''',[({"times":[1,3001,3002]},[1,2,2]),({"times":[10]},[1])],["Why remove from the front only?","Timestamps are in increasing order, so expired calls form a prefix."])

add(1539,"Find the kth positive integer absent from a strictly increasing positive array.",{"arr":[2,3,4,7,11],"k":5},9,
["Missing values can appear before the first or after the last number.","k starts from one."],
"Walk positive integers, advancing an array pointer whenever a value exists. Count absent values until k.",
"At index i, arr[i]−(i+1) values are missing before arr[i]. Binary search the first index whose missing count reaches k; answer is index+k.",
"O(n+k) time, O(1) space.","O(log n) time, O(1) space.",
'''
def findKthPositive(arr,k):
    index=0
    candidate=1
    missing=0
    while missing<k:
        if index<len(arr) and arr[index]==candidate:
            index+=1
        else:
            missing+=1
            if missing==k:
                return candidate
        candidate+=1
''','''
def findKthPositive(arr,k):
    left,right=0,len(arr)
    while left<right:
        mid=(left+right)//2
        missing=arr[mid]-mid-1
        if missing<k:
            left=mid+1
        else:
            right=mid
    return left+k
''',[({"arr":[1,2,3,4],"k":2},6),({"arr":[5],"k":1},1)],["Why answer left+k?","Exactly left present positive integers precede the kth missing value, so its numerical position is the sum."])

add(703,"After each stream insertion, report the kth largest value including duplicates.",{"k":3,"nums":[4,5,8,2],"adds":[3,5,10,9,4]},[4,5,5,8,8],
["Duplicates count separately.","Each queried stream contains at least k elements."],
"Store all stream values; after each new value sort a copy and read the kth largest.",
"Initialize a min-heap of the largest k values. For each addition, push it, discard the smallest if over capacity, and return the root.",
"O(a·(n+a) log(n+a)) time, O(n+a) storage, n initial, a additions.","O((n+a) log k) time, O(k) auxiliary heap; O(1) per root query.",
'''
def kthLargest(k,nums,adds):
    values=nums[:]
    results=[]
    for number in adds:
        values.append(number)
        ranked=sorted(values,reverse=True)
        results.append(ranked[k-1])
    return results
''','''
def kthLargest(k,nums,adds):
    import heapq
    heap=[]
    results=[]
    for number in nums:
        heapq.heappush(heap,number)
        if len(heap)>k:
            heapq.heappop(heap)
    for number in adds:
        heapq.heappush(heap,number)
        if len(heap)>k:
            heapq.heappop(heap)
        results.append(heap[0])
    return results
''',[({"k":1,"nums":[],"adds":[-3,0,-2]},[-3,0,0])],["Why discard the heap minimum?","Only the largest k values matter; after inserting a candidate, exactly the smallest of k+1 is irrelevant."])

add(1046,"Smash the two heaviest stones until at most one remains, returning its weight or zero.",{"stones":[2,7,4,1,8,1]},1,
["Equal stones destroy each other.","A remaining stone is returned unchanged."],
"Repeatedly sort the stones descending, remove the top two, and insert their nonzero difference.",
"Use a max-heap represented by negative values; pop two heaviest, push their difference if nonzero.",
"O(n² log n) time, O(n) storage.","O(n log n) time, O(n) heap; n stones.",
'''
def lastStoneWeight(stones):
    work=stones[:]
    while len(work)>1:
        work.sort()
        heaviest=work.pop()
        second=work.pop()
        if heaviest!=second:
            work.append(heaviest-second)
    return work[0] if work else 0
''','''
def lastStoneWeight(stones):
    import heapq
    heap=[-stone for stone in stones]
    heapq.heapify(heap)
    while len(heap)>1:
        heaviest=-heapq.heappop(heap)
        second=-heapq.heappop(heap)
        if heaviest!=second:
            heapq.heappush(heap,-(heaviest-second))
    return -heap[0] if heap else 0
''',[({"stones":[2,2]},0),({"stones":[1]},1)],["Why does the number of heap operations remain O(n)?","Each smash consumes at least one stone permanently."])

add(946,"Determine whether a target pop sequence is possible under the given push sequence.",{"pushed":[1,2,3,4,5],"popped":[4,5,3,2,1]},True,
["Values are distinct and both sequences contain the same values.","Only the top can be popped."],
"Enumerate push/pop choices recursively, allowing a pop only if the top equals the next requested value; backtrack if needed.",
"Greedily push each input and pop repeatedly whenever top equals the next requested value.",
"O(2^(2n)·n) loose time bound for exploring operation choices, O(n) recursion/path excluding copied results.","O(n) time, O(n) stack.",
'''
def validateStackSequences(pushed,popped):
    stack=[]
    def search(push_index,pop_index):
        if pop_index==len(popped):
            return True
        if push_index<len(pushed):
            stack.append(pushed[push_index])
            if search(push_index+1,pop_index):
                return True
            stack.pop()
        if stack and stack[-1]==popped[pop_index]:
            value=stack.pop()
            if search(push_index,pop_index+1):
                return True
            stack.append(value)
        return False
    return search(0,0)
''','''
def validateStackSequences(pushed,popped):
    stack=[]
    pop_index=0
    for number in pushed:
        stack.append(number)
        while stack and pop_index<len(popped) and stack[-1]==popped[pop_index]:
            stack.pop()
            pop_index+=1
    return pop_index==len(popped)
''',[({"pushed":[1,2,3,4,5],"popped":[4,3,5,1,2]},False),({"pushed":[1],"popped":[1]},True)],["Why pop immediately when the top matches?","That is the required next output; delaying it by pushing more elements cannot create a better valid order."])

add(1472,"Support browser visit, back and forward history operations.",{"homepage":"leetcode.com","operations":[["visit","google.com"],["visit","facebook.com"],["visit","youtube.com"],["back",1],["back",1],["forward",1],["visit","linkedin.com"],["forward",2],["back",2],["back",7]]},[None,None,None,"facebook.com","google.com","facebook.com",None,"linkedin.com","google.com","leetcode.com"],
["Visiting a new page clears forward history.","Back or forward stops at the relevant boundary."],
"Keep back and forward stacks; move one page per requested step and clear the forward stack when visiting.",
"Maintain an array with current index and logical end. Visiting writes or appends at current+1 and truncates the logical forward range; back/forward clamp the index.",
"O(s) per back/forward, O(f) to clear forward history, O(n) space; s steps, f forward pages.","O(1) amortized visit and O(1) navigation, O(n) space for maximum history capacity.",
'''
def simulate_history(homepage,operations):
    back=[homepage]
    forward=[]
    results=[]
    for operation in operations:
        action,value=operation
        if action=="visit":
            back.append(value)
            forward.clear()
            results.append(None)
        elif action=="back":
            for _ in range(min(value,len(back)-1)):
                forward.append(back.pop())
            results.append(back[-1])
        else:
            for _ in range(min(value,len(forward))):
                back.append(forward.pop())
            results.append(back[-1])
    return results
''','''
def simulate_history(homepage,operations):
    history=[homepage]
    current=end=0
    results=[]
    for operation in operations:
        action,value=operation
        if action=="visit":
            current+=1
            if current==len(history):
                history.append(value)
            else:
                history[current]=value
            end=current
            results.append(None)
        elif action=="back":
            current=max(0,current-value)
            results.append(history[current])
        else:
            current=min(end,current+value)
            results.append(history[current])
    return results
''',[({"homepage":"a","operations":[["back",2],["visit","b"],["back",1],["forward",3]]},["a",None,"a","b"])],["Why track logical end separately from list length?","Old forward entries may remain physically allocated after a visit but are no longer reachable."])

add(1552,"Place m balls in baskets to maximize the minimum pairwise distance.",{"position":[1,2,3,4,7],"m":3},3,
["Each basket holds at most one ball.","m is at least two and does not exceed the number of baskets."],
"Try every m-basket combination and find the largest minimum adjacent separation in sorted order.",
"Sort baskets. For a candidate distance greedily place balls as early as possible; binary search the maximum feasible minimum distance.",
"O(n log n + C(n,m)·m) time, O(n+m) auxiliary space.","O(n log n+n log D) time, O(n) sorted storage; D=max position-min position.",
'''
def maxDistance(position,m):
    from itertools import combinations
    position=sorted(position)
    best=0
    for chosen in combinations(position,m):
        distance=min(chosen[index+1]-chosen[index] for index in range(m-1))
        best=max(best,distance)
    return best
''','''
def maxDistance(position,m):
    position=sorted(position)
    left,right=1,position[-1]-position[0]
    best=0
    while left<=right:
        mid=(left+right)//2
        placed=[position[0]]
        for basket in position[1:]:
            if basket-placed[-1]>=mid:
                placed.append(basket)
        if len(placed)>=m:
            best=mid
            left=mid+1
        else:
            right=mid-1
    return best
''',[({"position":[5,4,3,2,1,1000000000],"m":2},999999999),({"position":[1,2,3],"m":3},1)],["Why greedily place the earliest available ball?","An earlier placement leaves at least as many options for subsequent balls as any later placement."])

add(147,"Sort a singly linked list using insertion sort.",{"head":[4,2,1,3]},[1,2,3,4],
["Empty and single-node lists are sorted.","Repeated and negative values are valid."],
"Store nodes in a reference list and perform insertion sort by adjacent swaps, then reconnect.",
"Build a sorted linked prefix under a dummy node. If current is already at least the sorted tail, advance; otherwise detach it and insert it at the correct position.",
"O(n²) time, O(n) auxiliary references.","O(n²) worst-case time, O(n) best case for already sorted lists, O(1) extra space.",
'''
def insertionSortList(head):
    nodes=[]
    while head:
        nodes.append(head)
        head=head.next
    for index in range(1,len(nodes)):
        cursor=index
        while cursor>0 and nodes[cursor-1].val>nodes[cursor].val:
            nodes[cursor-1],nodes[cursor]=nodes[cursor],nodes[cursor-1]
            cursor-=1
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    if nodes:
        nodes[-1].next=None
    return nodes[0] if nodes else None
''','''
def insertionSortList(head):
    if not head:
        return None
    dummy=ListNode(0,head)
    sorted_tail=head
    while sorted_tail.next:
        current=sorted_tail.next
        if sorted_tail.val<=current.val:
            sorted_tail=current
        else:
            previous=dummy
            while previous.next.val<=current.val:
                previous=previous.next
            sorted_tail.next=current.next
            current.next=previous.next
            previous.next=current
    return dummy.next
''',[({"head":[-1,5,3,4,0]},[-1,0,3,4,5]),({"head":[]},[])],["Why keep sorted_tail when moving a node earlier?","The end of the sorted prefix does not advance; its new next is the next unsorted node."])

add(328,"Place nodes at odd positions first, followed by even-positioned nodes, preserving order within each group.",{"head":[1,2,3,4,5]},[1,3,5,2,4],
["Position parity is one-based, not value parity.","Zero, one or two nodes need no change."],
"Collect node references into two arrays by position, concatenate odd then even and reconnect.",
"Maintain odd and even tails, each advancing two original links. Preserve the even head, and join the last odd node to it.",
"O(n) time, O(n) references.","O(n) time, O(1) space.",
'''
def oddEvenList(head):
    odd=[]
    even=[]
    index=1
    while head:
        (odd if index%2 else even).append(head)
        head=head.next
        index+=1
    nodes=odd+even
    for index in range(len(nodes)-1):
        nodes[index].next=nodes[index+1]
    if nodes:
        nodes[-1].next=None
    return nodes[0] if nodes else None
''','''
def oddEvenList(head):
    if not head or not head.next:
        return head
    odd=head
    even=head.next
    even_head=even
    while even and even.next:
        odd.next=even.next
        odd=odd.next
        even.next=odd.next
        even=even.next
    odd.next=even_head
    return head
''',[({"head":[2,1,3,5,6,4,7]},[2,3,6,7,1,5,4]),({"head":[]},[])],["Why save even_head?","The even pointer advances, but the final odd tail must connect to the start of the even chain."])

add(622,"Implement a circular queue with fixed capacity k.",{"k":3,"operations":[["enQueue",1],["enQueue",2],["enQueue",3],["enQueue",4],["Rear"],["isFull"],["deQueue"],["enQueue",4],["Rear"]]},[True,True,True,False,3,True,True,True,4],
["Cannot add when full or remove when empty.","Front and rear return -1 when empty.","Wrap around after reaching the physical end."],
"Use a bounded array list; remove by shifting remaining entries left.",
"Use a fixed array with front and size. Insert at (front+size) modulo k; advance front modulo k on removal.",
"O(k) dequeue, O(1) other operations amortized, O(k) space.","O(1) per operation, O(k) fixed storage.",
'''
def simulate_queue(k,operations):
    queue=[]
    results=[]
    for operation in operations:
        action=operation[0]
        if action=="enQueue":
            success=len(queue)<k
            if success:
                queue.append(operation[1])
            results.append(success)
        elif action=="deQueue":
            success=bool(queue)
            if success:
                queue.pop(0)
            results.append(success)
        elif action=="Front":
            results.append(queue[0] if queue else -1)
        elif action=="Rear":
            results.append(queue[-1] if queue else -1)
        elif action=="isEmpty":
            results.append(not queue)
        else:
            results.append(len(queue)==k)
    return results
''','''
def simulate_queue(k,operations):
    buffer=[None]*k
    front=size=0
    results=[]
    for operation in operations:
        action=operation[0]
        if action=="enQueue":
            success=size<k
            if success:
                rear=(front+size)%k
                buffer[rear]=operation[1]
                size+=1
            results.append(success)
        elif action=="deQueue":
            success=size>0
            if success:
                buffer[front]=None
                front=(front+1)%k
                size-=1
            results.append(success)
        elif action=="Front":
            results.append(buffer[front] if size else -1)
        elif action=="Rear":
            results.append(buffer[(front+size-1)%k] if size else -1)
        elif action=="isEmpty":
            results.append(size==0)
        else:
            results.append(size==k)
    return results
''',[({"k":1,"operations":[["Front"],["deQueue"],["enQueue",9],["Rear"],["deQueue"],["isEmpty"]]},[-1,False,True,9,True,True])],["Why use size instead of comparing front and rear?","A circular buffer can have the same front and insertion index when empty or full; size distinguishes them."])

add(1209,"Repeatedly remove groups of k adjacent equal characters until no group remains.",{"s":"deeedbbcccbdaa","k":3},"aa",
["Removals can create new matching runs.","The result may be empty."],
"Repeatedly scan runs and delete k identical adjacent letters, restarting after every deletion.",
"Maintain a stack of character/count pairs. Increment the top run on a match; remove it immediately at count k.",
"O(n²) time for scans and string copying, O(n) space.","O(n) time, O(n) stack.",
'''
def removeDuplicates(s,k):
    while True:
        count=1
        for index in range(1,len(s)):
            count=count+1 if s[index]==s[index-1] else 1
            if count==k:
                s=s[:index-k+1]+s[index+1:]
                break
        else:
            return s
''','''
def removeDuplicates(s,k):
    stack=[]
    for index,char in enumerate(s):
        if stack and stack[-1][0]==char:
            stack[-1][1]+=1
        else:
            stack.append([char,1])
        if stack[-1][1]==k:
            stack.pop()
    return "".join(char*count for char,count in stack)
''',[({"s":"abcd","k":2},"abcd"),({"s":"pbbcggttciiippooaais","k":2},"ps")],["Why remove at exactly k?","Every run reaching k immediately disappears; the surviving stack represents the fully reduced prefix."])

add(341,"Iterate over nested lists of integers in their original left-to-right order.",{"nestedList":[[1,1],2,[1,1]]},[1,1,2,1,1],
["Nested empty lists contribute no values.","A nested list can be arbitrarily deep."],
"Flatten everything into an array using depth-first traversal during initialization, then serve each value in order.",
"Maintain a stack of iterators. A lazy traversal advances the top iterator, pushes an iterator for nested lists, and yields integers as requested.",
"O(N) initialization, O(1) next, O(N) space plus recursion; N total entries.","O(N) total traversal, O(d) stack for nesting depth d, excluding collected demonstration output.",
'''
def flatten(nestedList):
    answer=[]
    def visit(items):
        for item in items:
            if isinstance(item,int):
                answer.append(item)
            else:
                visit(item)
    visit(nestedList)
    return answer
''','''
def flatten(nestedList):
    stack=[(nestedList,0)]
    answer=[]
    while stack:
        items,index=stack[-1]
        if index==len(items):
            stack.pop()
            continue
        item=items[index]
        stack[-1]=(items,index+1)
        if isinstance(item,int):
            answer.append(item)
        else:
            stack.append((item,0))
    return answer
''',[({"nestedList":[1,[4,[6]]]},[1,4,6]),({"nestedList":[[],[[]]]},[])],["Why is the stack approach lazy?","Its state stores only the current traversal path and next indices; an iterator can pause after emitting one integer."])

add(856,"Compute the score of a balanced parenthesis string: ()=1, AB=A+B, (A)=2A.",{"s":"(()(()))"},6,
["Sibling groups add scores.","Every enclosing pair doubles an inner score."],
"Repeatedly reduce innermost parentheses to numerical scores, using a token list and replacing the group by its score.",
"Track nesting depth. Each primitive () contributes 2^depth after its closing bracket; add these contributions.",
"O(n²) time for repeated scans and list replacement, O(n) space.","O(n) time, O(1) extra space under bounded integer sizes.",
'''
def scoreOfParentheses(s):
    tokens=list(s)
    while "(" in tokens:
        right=tokens.index(")")
        left=right-1
        while tokens[left]!="(":
            left-=1
        inside=tokens[left+1:right]
        score=2*sum(inside) if inside else 1
        tokens[left:right+1]=[score]
    return sum(tokens)
''','''
def scoreOfParentheses(s):
    depth=0
    score=0
    for index,char in enumerate(s):
        if char=="(":
            depth+=1
        else:
            depth-=1
            if s[index-1]=="(":
                score+=1<<depth
    return score
''',[({"s":"()"},1),({"s":"()()"},2),({"s":"(())"},2)],["Why add score only for immediate () pairs?","They are the primitive leaves of the expression; all wrapping pairs merely multiply these contributions."])

add(1283,"Find the smallest positive divisor such that the sum of rounded-up divisions does not exceed threshold.",{"nums":[1,2,5,9],"threshold":6},5,
["Each positive value contributes at least one.","A feasible divisor is guaranteed."],
"Try divisors from one to maximum value until the ceiling sum fits.",
"Binary search the first feasible divisor: the sum never increases as divisor increases.",
"O(nM) time, O(1) space; M=max(nums).","O(n log M) time, O(1) space.",
'''
def smallestDivisor(nums,threshold):
    for divisor in range(1,max(nums)+1):
        total=sum((number+divisor-1)//divisor for number in nums)
        if total<=threshold:
            return divisor
''','''
def smallestDivisor(nums,threshold):
    left,right=1,max(nums)
    while left<right:
        divisor=(left+right)//2
        total=sum((number+divisor-1)//divisor for number in nums)
        if total<=threshold:
            right=divisor
        else:
            left=divisor+1
    return left
''',[({"nums":[44,22,33,11,1],"threshold":5},44),({"nums":[2,3,5,7,11],"threshold":11},3)],["Why not use floor division directly?","Each fractional quotient must round upward; adding divisor-1 before integer division implements the ceiling for positive integers."])

add(77,"Return all size-k combinations of numbers from 1 through n.",{"n":4,"k":2},[[1,2],[1,3],[1,4],[2,3],[2,4],[3,4]],
["Order within a combination is irrelevant.","k can equal n."],
"Enumerate all subsets by bitmask and retain those with exactly k elements; sort the output.",
"Backtrack in increasing order, stop when path has k numbers, and bound the loop so enough numbers remain to fill the path.",
"O(n·2^n) time, O(n) auxiliary space excluding output.","O(k·C(n,k)) time including output, O(k) recursion/path excluding results.",
'''
def combine(n,k):
    answer=[]
    for mask in range(1<<n):
        if mask.bit_count()==k:
            answer.append([index+1 for index in range(n) if mask&(1<<index)])
    return sorted(answer)
''','''
def combine(n,k):
    answer=[]
    path=[]
    def backtrack(start):
        if len(path)==k:
            answer.append(path[:])
            return
        needed=k-len(path)
        for number in range(start,n-needed+2):
            path.append(number)
            backtrack(number+1)
            path.pop()
    backtrack(1)
    return answer
''',[({"n":1,"k":1},[[1]]),({"n":4,"k":4},[[1,2,3,4]])],["Why bound the last choice at n-needed+1?","Choosing any larger number leaves too few larger values to complete the k selections."])

add(373,"Return k pairs (one from each sorted array) with the smallest sums.",{"nums1":[1,7,11],"nums2":[2,4,6],"k":3},[[1,2],[1,4],[1,6]],
["Duplicate values represent different index pairs.","Each row of pair sums is ascending."],
"Build every pair with its sum; sort by sum and index tie-breakers, then take k.",
"Treat each nums1 value as a sorted row of sums. Put the first pair from up to k rows into a min-heap; pop smallest and push the next pair in that same row.",
"O(mn log(mn)) time, O(mn) storage.","O(k log(min(m,k)+1)+min(m,k)) time, O(min(m,k)) heap excluding output.",
'''
def kSmallestPairs(nums1,nums2,k):
    pairs=[]
    for left,a in enumerate(nums1):
        for right,b in enumerate(nums2):
            pairs.append((a+b,left,right))
    pairs.sort()
    return [[nums1[left],nums2[right]] for _,left,right in pairs[:k]]
''','''
def kSmallestPairs(nums1,nums2,k):
    import heapq
    if not nums1 or not nums2:
        return []
    heap=[(nums1[left]+nums2[0],left,0) for left in range(min(k,len(nums1)))]
    heapq.heapify(heap)
    answer=[]
    while heap and len(answer)<k:
        _,left,right=heapq.heappop(heap)
        answer.append([nums1[left],nums2[right]])
        if right+1<len(nums2):
            heapq.heappush(heap,(nums1[left]+nums2[right+1],left,right+1))
    return answer
''',[({"nums1":[1,1,2],"nums2":[1,2,3],"k":2},[[1,1],[1,1]])],["Why does the heap need only the first pair per active row?","Later pairs in the same row cannot beat its current first unconsumed pair."])

add(378,"Find the kth smallest entry in a square matrix sorted along rows and columns.",{"matrix":[[1,5,9],[10,11,13],[12,13,15]],"k":8},13,
["Duplicates count individually.","k is one-based."],
"Flatten all entries, sort, then read position k−1.",
"Binary search the value range. Count entries <= mid using a staircase starting at bottom-left: if the cell fits, all above it fit; otherwise move up.",
"O(n² log n) time, O(n²) extra storage.","O(n log(R+1)) time, O(1) auxiliary space; n side length, R=max−min.",
'''
def kthSmallest(matrix,k):
    values=[]
    for row in matrix:
        values.extend(row)
    values.sort()
    return values[k-1]
''','''
def kthSmallest(matrix,k):
    n=len(matrix)
    left,right=matrix[0][0],matrix[-1][-1]
    while left<right:
        mid=(left+right)//2
        row,col=n-1,0
        count=0
        while row>=0 and col<n:
            if matrix[row][col]<=mid:
                count+=row+1
                col+=1
            else:
                row-=1
        if count<k:
            left=mid+1
        else:
            right=mid
    return left
''',[({"matrix":[[-5]],"k":1},-5),({"matrix":[[1,2],[2,3]],"k":3},2)],["Why can binary search return an exact matrix value even though mid may be absent?","The count changes only at actual entries, so the smallest value with count at least k is an entry."])

add(719,"Find the kth smallest absolute difference among distinct index pairs.",{"nums":[1,3,1],"k":1},0,
["Repeated values give distance zero.","Count distinct index pairs, not unique distance values."],
"Compute every pair distance, sort, and choose position k−1.",
"Sort nums. Binary search the smallest distance d with at least k pairs of difference <=d; count those pairs using a moving left boundary.",
"O(n² log n) time, O(n²) distance storage.","O(n log n+n log(D+1)) time, O(n) sorted storage; D=max−min.",
'''
def smallestDistancePair(nums,k):
    distances=[]
    for left in range(len(nums)):
        for right in range(left+1,len(nums)):
            distances.append(abs(nums[left]-nums[right]))
    distances.sort()
    return distances[k-1]
''','''
def smallestDistancePair(nums,k):
    nums=sorted(nums)
    low,high=0,nums[-1]-nums[0]
    while low<high:
        mid=(low+high)//2
        left=0
        count=0
        for right,number in enumerate(nums):
            while number-nums[left]>mid:
                left+=1
            count+=right-left
        if count<k:
            low=mid+1
        else:
            high=mid
    return low
''',[({"nums":[1,1,1],"k":2},0),({"nums":[1,6,1],"k":3},5)],["Why add right-left for each right endpoint?","All earlier indices from left through right-1 lie within the allowed distance in sorted order."])

add(1021,"Remove the outermost parentheses of every primitive balanced group.",{"s":"(()())(())"},"()()()",
["A primitive group cannot be split into two nonempty balanced strings.","A single () contributes nothing."],
"Find each primitive component using balance, slice off its endpoints and join.",
"Track nesting depth while streaming. Keep an opener only if already inside a group and a closer only if depth remains positive.",
"O(n) time, O(n) output/temporary storage.","O(n) time, O(1) auxiliary counters excluding output.",
'''
def removeOuterParentheses(s):
    pieces=[]
    start=depth=0
    for index,char in enumerate(s):
        depth+=1 if char=="(" else -1
        if depth==0:
            pieces.append(s[start+1:index])
            start=index+1
    return "".join(pieces)
''','''
def removeOuterParentheses(s):
    answer=[]
    depth=0
    for index,char in enumerate(s):
        if char=="(":
            if depth>0:
                answer.append(char)
            depth+=1
        else:
            depth-=1
            if depth>0:
                answer.append(char)
    return "".join(answer)
''',[({"s":"()()"},""),({"s":"(())"},"()")],["How does depth identify outer parentheses?","Only primitive-group boundaries transition between depth zero and one."])

add(1544,"Remove adjacent pairs that are the same letter in opposite cases until the string is good.",{"s":"leEeetcode"},"leetcode",
["Equal case does not qualify.","Deleting a pair can create a new bad pair."],
"Repeatedly scan for adjacent opposite-case matches, delete the first and restart.",
"Use a stack. A current character with opposite case of the top cancels both; otherwise push it.",
"O(n²) time, O(n) space.","O(n) time, O(n) stack.",
'''
def makeGood(s):
    while True:
        for index in range(len(s)-1):
            if s[index]!=s[index+1] and s[index].lower()==s[index+1].lower():
                s=s[:index]+s[index+2:]
                break
        else:
            return s
''','''
def makeGood(s):
    stack=[]
    for index,char in enumerate(s):
        if stack and stack[-1]!=char and stack[-1].lower()==char.lower():
            stack.pop()
        else:
            stack.append(char)
    return "".join(stack)
''',[({"s":"abBAcC"},""),({"s":"s"},"s")],["Why compare both lowercase equality and actual inequality?","A bad pair must involve the same letter but different cases."])

add(744,"Find the smallest sorted letter strictly greater than target, wrapping to the first letter if none exists.",{"letters":["c","f","j"],"target":"c"},"f",
["Equality does not count.","The search wraps after the largest letter."],
"Scan for the first letter greater than target, otherwise return the first.",
"Find the upper-bound insertion position using binary search; wrap index modulo array length.",
"O(n) time, O(1) space.","O(log n) time, O(1) space.",
'''
def nextGreatestLetter(letters,target):
    for index,char in enumerate(letters):
        if char>target:
            return char
    return letters[0]
''','''
def nextGreatestLetter(letters,target):
    left,right=0,len(letters)
    while left<right:
        mid=(left+right)//2
        if letters[mid]<=target:
            left=mid+1
        else:
            right=mid
    return letters[left%len(letters)]
''',[({"letters":["c","f","j"],"target":"j"},"c"),({"letters":["x","x","y","y"],"target":"z"},"x")],["Why use <= in the comparison?","We need a strictly larger letter and must discard equal letters."])

add(1760,"Minimize the largest bag size after at most maxOperations splits.",{"nums":[9],"maxOperations":2},3,
["One split creates two positive-sized bags.","For bag size x and limit p, required splits are floor((x−1)/p)."],
"Try every possible maximum bag size from one until the split count fits the budget.",
"Binary search the smallest feasible maximum size; required splits never increase as limit grows.",
"O(nM) time, O(1) space; M maximum bag size.","O(n log M) time, O(1) space.",
'''
def minimumSize(nums,maxOperations):
    for limit in range(1,max(nums)+1):
        operations=sum((number-1)//limit for number in nums)
        if operations<=maxOperations:
            return limit
''','''
def minimumSize(nums,maxOperations):
    left,right=1,max(nums)
    while left<right:
        limit=(left+right)//2
        operations=sum((number-1)//limit for number in nums)
        if operations<=maxOperations:
            right=limit
        else:
            left=limit+1
    return left
''',[({"nums":[2,4,8,2],"maxOperations":4},2),({"nums":[7,17],"maxOperations":2},7)],["Why subtract one before floor division?","A bag of size exactly divisible by the limit needs one fewer split than the number of resulting bags."])

add(1942,"Assign arriving friends the smallest available chair number and return the target friend's chair.",{"times":[[1,4],[2,3],[4,6]],"targetFriend":1},1,
["Chairs freed at the same time as an arrival are available.","Arrival times are distinct."],
"Sort arrivals and track departure times for each chair. Scan chairs from zero until finding a free one.",
"Use a min-heap of occupied chairs ordered by departure and a min-heap of freed chair numbers. Release finished chairs before assigning the smallest free one, or allocate a new number.",
"O(n²+n log n) time, O(n) space.","O(n log n) time, O(n) heaps.",
'''
def smallestChair(times,targetFriend):
    arrivals=sorted((a,b,index) for index,(a,b) in enumerate(times))
    departures=[]
    for arrival,leave,friend in arrivals:
        chair=0
        while chair<len(departures) and departures[chair]>arrival:
            chair+=1
        if chair==len(departures):
            departures.append(leave)
        else:
            departures[chair]=leave
        if friend==targetFriend:
            return chair
''','''
def smallestChair(times,targetFriend):
    import heapq
    arrivals=sorted((a,b,index) for index,(a,b) in enumerate(times))
    occupied=[]
    available=[]
    next_chair=0
    for arrival,leave,friend in arrivals:
        while occupied and occupied[0][0]<=arrival:
            _,freed=heapq.heappop(occupied)
            heapq.heappush(available,freed)
        if available:
            chair=heapq.heappop(available)
        else:
            chair=next_chair
            next_chair+=1
        heapq.heappush(occupied,(leave,chair))
        if friend==targetFriend:
            return chair
''',[({"times":[[3,10],[1,5],[2,6]],"targetFriend":0},2),({"times":[[1,2],[2,3]],"targetFriend":1},0)],["Why free chairs before assigning the arriving friend?","A chair whose occupant leaves at or before this arrival is available immediately."])

add(237,"Delete the given non-tail node without access to the list head. The input index identifies the node supplied to the function.",{"head":[4,5,1,9],"index":1},[4,1,9],
["The supplied node is guaranteed not to be the tail.","The physical predecessor is unavailable."],
"Shift all following values one position left, then remove the final node. This is valid but unnecessarily scans the suffix.",
"Copy the immediate successor's value into the supplied node and bypass that successor.",
"O(n) time for remaining suffix, O(1) auxiliary space.","O(1) time and space.",
'''
def deleteNode(node):
    current=node
    while current.next.next:
        current.val=current.next.val
        current=current.next
    current.val=current.next.val
    current.next=None
''','''
def deleteNode(node):
    node.val=node.next.val
    node.next=node.next.next
''',[({"head":[4,5,1,9],"index":2},[4,5,9]),({"head":[1,2],"index":0},[2])],["Why is this impossible for the tail under the same rules?","Without its predecessor you cannot redirect any incoming link to null."])

add(385,"Deserialize a string representing a nested list of integers, including negative values.",{"s":"[123,[456,[789]]]"},[123,[456,[789]]],
["The root may itself be a single integer.","Empty lists and negative numbers are valid."],
"Recursively identify top-level comma-separated pieces by tracking bracket depth, then parse each piece.",
"Scan tokens once with a stack of active nested lists and a pending integer string. Append completed integers; push new lists and pop their context on closing brackets.",
"O(n²) worst-case time/space from recursive substring copies; O(d) calls.","O(n) token-processing time, O(d) stack plus output and current number; d nesting depth.",
'''
def deserialize(s):
    if not s.startswith("["):
        return int(s)
    answer=[]
    start=1
    depth=0
    for index in range(1,len(s)-1):
        char=s[index]
        if char=="[":
            depth+=1
        elif char=="]":
            depth-=1
        elif char=="," and depth==0:
            answer.append(deserialize(s[start:index]))
            start=index+1
    if start<len(s)-1:
        answer.append(deserialize(s[start:-1]))
    return answer
''','''
def deserialize(s):
    if not s.startswith("["):
        return int(s)
    stack=[]
    number=""
    root=None
    for index,char in enumerate(s):
        if char=="[":
            current=[]
            if stack:
                stack[-1].append(current)
            else:
                root=current
            stack.append(current)
        elif char in ",]":
            if number:
                stack[-1].append(int(number))
                number=""
            if char=="]":
                stack.pop()
        else:
            number+=char
    return root
''',[({"s":"324"},324),({"s":"[[],[-1,2]]"},[[],[-1,2]])],["Why append a child list as soon as its opener appears?","The reference stays attached to its parent while later tokens fill the child."])

add(2187,"Find the earliest integer time for buses to finish at least totalTrips trips collectively.",{"time":[1,2,3],"totalTrips":5},3,
["Each bus works independently.","Time can be large; the upper bound uses the fastest bus alone."],
"Try time values from one upward until sum(t//bus_time) reaches totalTrips.",
"Binary search the earliest feasible time between one and fastest bus time times totalTrips.",
"O(nT) time, O(1) space; T=min(time)*totalTrips upper bound.","O(n log T) time, O(1) space.",
'''
def minimumTime(time,totalTrips):
    for candidate in range(1,min(time)*totalTrips+1):
        trips=sum(candidate//duration for duration in time)
        if trips>=totalTrips:
            return candidate
''','''
def minimumTime(time,totalTrips):
    left,right=1,min(time)*totalTrips
    while left<right:
        candidate=(left+right)//2
        trips=sum(candidate//duration for duration in time)
        if trips>=totalTrips:
            right=candidate
        else:
            left=candidate+1
    return left
''',[({"time":[2],"totalTrips":1},2),({"time":[2,3],"totalTrips":4},6)],["Why is min(time)*totalTrips a valid upper bound?","Even if every other bus did nothing, the fastest bus can complete all required trips by then."])

add(47,"Generate all unique permutations of an array that may contain duplicate numbers.",{"nums":[1,1,2]},[[1,1,2],[1,2,1],[2,1,1]],
["Duplicate values are indistinguishable in the output.","Use each occurrence once."],
"Generate permutations of all positions and deduplicate tuples in a set.",
"Maintain remaining frequency counts. At each position choose a value with positive count, decrement it, recurse, then restore the count.",
"O(n·n!) time, O(n·U) output/set space; U distinct permutations.","O(n·U·u) loose bound; U distinct permutations, u distinct values, O(n+u) path/counts excluding output.",
'''
def permuteUnique(nums):
    from itertools import permutations
    unique=set()
    for choices in permutations(nums):
        unique.add(choices)
    return [list(p) for p in sorted(unique)]
''','''
def permuteUnique(nums):
    counts={}
    for number in sorted(nums):
        counts[number]=counts.get(number,0)+1
    answer=[]
    path=[]
    def backtrack():
        if len(path)==len(nums):
            answer.append(path[:])
            return
        for number in counts:
            if counts[number]==0:
                continue
            counts[number]-=1
            path.append(number)
            backtrack()
            path.pop()
            counts[number]+=1
    backtrack()
    return answer
''',[({"nums":[1,2,3]},[[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]),({"nums":[2,2]},[[2,2]])],["Why does using frequencies avoid duplicate branches?","At a given position there is only one choice for a value, no matter how many identical copies remain."])

add(93,"Restore all valid IPv4 addresses by inserting three dots in a digit string.",{"s":"25525511135"},["255.255.11.135","255.255.111.35"],
["Each segment is 0–255.","Leading zero is invalid unless the segment is exactly zero.","Four segments must consume every character."],
"Try all triples of cut positions and validate the four pieces.",
"Backtrack selecting 1–3 digit pieces. Reject invalid numeric or leading-zero segments immediately; prune when remaining characters cannot fill remaining segment slots.",
"O(n³) candidate cuts (n≤12 for valid output), O(n) temporary pieces.","O(3^4) bounded search for four sections, O(1) path excluding output.",
'''
def restoreIpAddresses(s):
    answer=[]
    for a in range(1,len(s)):
        for b in range(a+1,len(s)):
            for c in range(b+1,len(s)):
                pieces=[s[:a],s[a:b],s[b:c],s[c:]]
                if all(len(p)<=3 and (len(p)==1 or p[0]!="0") and int(p)<=255 for p in pieces):
                    answer.append(".".join(pieces))
    return answer
''','''
def restoreIpAddresses(s):
    answer=[]
    path=[]
    def backtrack(start):
        slots=4-len(path)
        remaining=len(s)-start
        if not slots:
            if remaining==0:
                answer.append(".".join(path))
            return
        if remaining<slots or remaining>3*slots:
            return
        for length in range(1,4):
            piece=s[start:start+length]
            if len(piece)!=length:
                break
            if (length>1 and piece[0]=="0") or int(piece)>255:
                break
            path.append(piece)
            backtrack(start+length)
            path.pop()
    backtrack(0)
    return answer
''',[({"s":"0000"},["0.0.0.0"]),({"s":"101023"},["1.0.10.23","1.0.102.3","10.1.0.23","10.10.2.3","101.0.2.3"])],["Why prune remaining digits using slots and 3*slots?","Each remaining IPv4 segment needs one to three digits, so any outside count is impossible."])

add(216,"Find combinations of k distinct numbers from 1 to 9 whose sum is n.",{"k":3,"n":9},[[1,2,6],[1,3,5],[2,3,4]],
["Each number is used at most once.","Numbers are limited to 1–9."],
"Enumerate all subsets of nine numbers, keep exactly k entries with the required sum.",
"Backtrack in increasing order, prune when chosen value exceeds remaining sum or too few numbers remain.",
"O(9·2^9) time, O(9) temporary space excluding output.","O(k·C(9,k)) bounded search, O(k) stack/path excluding output.",
'''
def combinationSum3(k,n):
    answer=[]
    for mask in range(1<<9):
        if mask.bit_count()==k:
            subset=[number for number in range(1,10) if mask&(1<<(number-1))]
            if sum(subset)==n:
                answer.append(subset)
    return sorted(answer)
''','''
def combinationSum3(k,n):
    answer=[]
    path=[]
    def backtrack(start,remaining):
        if len(path)==k:
            if remaining==0:
                answer.append(path[:])
            return
        needed=k-len(path)
        for number in range(start,11-needed):
            if number>remaining:
                break
            path.append(number)
            backtrack(number+1,remaining-number)
            path.pop()
    backtrack(1,n)
    return answer
''',[({"k":3,"n":7},[[1,2,4]]),({"k":4,"n":1},[])],["Why choose numbers in increasing order?","It ensures each set of numbers is generated once and never reuses an occurrence."])

add(1353,"Attend the maximum number of events, at most one per day, within each event's inclusive start/end interval.",{"events":[[1,2],[2,3],[3,4]]},3,
["An event can be attended on any day in its interval.","Overlapping intervals do not imply only one can be attended."],
"Sort by end day and assign each event to its earliest unused day, scanning occupied days.",
"Sort by start day. Jump to the next arrival when no events are waiting; push active end days into a min-heap, discard expired events, attend the earliest-ending one and advance one day.",
"O(n log n+n²) time, O(n) space.","O(n log n) time, O(n) heap and sorted storage.",
'''
def maxEvents(events):
    attended=set()
    for start,end in sorted(events,key=lambda e:e[1]):
        day=start
        while day in attended and day<=end:
            day+=1
        if day<=end:
            attended.add(day)
    return len(attended)
''','''
def maxEvents(events):
    import heapq
    events=sorted(events)
    heap=[]
    index=day=answer=0
    while index<len(events) or heap:
        if not heap:
            day=max(day,events[index][0])
        while index<len(events) and events[index][0]<=day:
            heapq.heappush(heap,events[index][1])
            index+=1
        while heap and heap[0]<day:
            heapq.heappop(heap)
        if heap:
            end=heapq.heappop(heap)
            answer+=1
            day+=1
    return answer
''',[({"events":[[1,2],[2,3],[3,4],[1,2]]},4),({"events":[[1,1],[1,1]]},1)],["Why attend the earliest-ending available event?","It has the least flexibility; attending it leaves events with later deadlines available for later days."])

add(1642,"Find the farthest reachable building using bricks and ladders to climb positive height differences.",{"heights":[4,2,7,6,9,14,12],"bricks":5,"ladders":1},4,
["Downhill and flat moves are free.","A ladder covers any positive climb."],
"For each prefix, collect climbs and sort them; allocate ladders to the largest climbs and bricks to the rest. Stop on the first unaffordable prefix.",
"Keep a min-heap of ladder-funded climbs. Whenever more than ladders are stored, pay bricks for the smallest climb. Stop when bricks become negative.",
"O(n² log n) time, O(n) temporary space.","O(n log(ladders+1)) time, O(ladders) heap space; O(n) for zero ladders.",
'''
def furthestBuilding(heights,bricks,ladders):
    climbs=[]
    for index in range(1,len(heights)):
        difference=heights[index]-heights[index-1]
        if difference>0:
            climbs.append(difference)
        ranked=sorted(climbs,reverse=True)
        needed=sum(ranked[ladders:])
        if needed>bricks:
            return index-1
    return len(heights)-1
''','''
def furthestBuilding(heights,bricks,ladders):
    import heapq
    heap=[]
    for index in range(1,len(heights)):
        difference=heights[index]-heights[index-1]
        if difference<=0:
            continue
        heapq.heappush(heap,difference)
        if len(heap)>ladders:
            bricks-=heapq.heappop(heap)
        if bricks<0:
            return index-1
    return len(heights)-1
''',[({"heights":[4,12,2,7,3,18,20,3,19],"bricks":10,"ladders":2},7),({"heights":[5,4,3],"bricks":0,"ladders":0},2)],["Why assign ladders to the largest climbs?","Replacing a ladder on a smaller climb with one on a larger climb can only reduce brick usage."])

add(1801,"Match buy and sell orders by price and return the total remaining backlog amount modulo 10^9+7.",{"orders":[[10,5,0],[15,2,1],[25,1,1],[30,4,0]]},6,
["Buy matches lowest sell price <= buy price.","Sell matches highest buy price >= sell price.","Partial fills retain leftover amounts."],
"Keep lists of unmatched buy and sell orders. For each new order repeatedly scan for the best compatible opposing price and fill the minimum amount.",
"Use a max-heap of buy prices and min-heap of sell prices; match compatible top orders, reinserting partially filled orders and storing any incoming remainder.",
"O(n²) time for repeated best-price scans with O(n) total fill events, O(n) storage.","O(n log n) time, O(n) heap storage; each match removes at least one order.",
'''
def getNumberOfBacklogOrders(orders):
    buys=[]
    sells=[]
    for price,amount,kind in orders:
        own,opposite=(buys,sells) if kind==0 else (sells,buys)
        while amount and opposite:
            index=(min if kind==0 else max)(range(len(opposite)),key=lambda i:opposite[i][0])
            other_price,other_amount=opposite[index]
            if (kind==0 and other_price>price) or (kind==1 and other_price<price):
                break
            filled=min(amount,other_amount)
            amount-=filled
            other_amount-=filled
            if other_amount:
                opposite[index][1]=other_amount
            else:
                opposite.pop(index)
        if amount:
            own.append([price,amount])
    return sum(amount for _,amount in buys+sells)%1000000007
''','''
def getNumberOfBacklogOrders(orders):
    import heapq
    buys=[]
    sells=[]
    for price,amount,kind in orders:
        own,opposite=(buys,sells) if kind==0 else (sells,buys)
        while amount and opposite:
            key,other_amount=opposite[0]
            other_price=key if kind==0 else -key
            if (kind==0 and other_price>price) or (kind==1 and other_price<price):
                break
            heapq.heappop(opposite)
            filled=min(amount,other_amount)
            amount-=filled
            other_amount-=filled
            if other_amount:
                heapq.heappush(opposite,(key,other_amount))
        if amount:
            heapq.heappush(own,(-price if kind==0 else price,amount))
    return sum(amount for _,amount in buys+sells)%1000000007
''',[({"orders":[[7,1000000000,1],[15,3,0],[5,999999995,0],[5,1,1]]},999999984)],["Why use different heap orderings for buys and sells?","A buyer prefers the cheapest available sell, and a seller matches the highest-priced buy."])

add(1834,"Return the order in which a single CPU processes tasks by shortest duration, then smallest original index, among available tasks.",{"tasks":[[1,2],[2,4],[3,2],[4,1]]},[0,2,3,1],
["Tasks cannot be preempted.","CPU jumps to the next arrival when no tasks are ready.","Tie-break by original index."],
"At each completion scan all unfinished tasks, choose the smallest duration/index among arrived tasks, or jump to earliest remaining arrival.",
"Sort by enqueue time and insert arrived tasks into a min-heap of duration/index. Pop the next task and advance current time by its duration.",
"O(n²) time, O(n) unfinished storage.","O(n log n) time, O(n) heap and sorted storage.",
'''
def getOrder(tasks):
    remaining=set(range(len(tasks)))
    time=0
    answer=[]
    while remaining:
        available=[index for index in remaining if tasks[index][0]<=time]
        if not available:
            time=min(tasks[index][0] for index in remaining)
            continue
        index=min(available,key=lambda i:(tasks[i][1],i))
        time+=tasks[index][1]
        remaining.remove(index)
        answer.append(index)
    return answer
''','''
def getOrder(tasks):
    import heapq
    arrivals=sorted((enqueue,duration,index) for index,(enqueue,duration) in enumerate(tasks))
    heap=[]
    time=cursor=0
    answer=[]
    while cursor<len(arrivals) or heap:
        if not heap:
            time=max(time,arrivals[cursor][0])
        while cursor<len(arrivals) and arrivals[cursor][0]<=time:
            _,duration,index=arrivals[cursor]
            heapq.heappush(heap,(duration,index))
            cursor+=1
        duration,index=heapq.heappop(heap)
        time+=duration
        answer.append(index)
    return answer
''',[({"tasks":[[7,10],[7,12],[7,5],[7,4],[7,2]]},[4,3,2,0,1])],["Why does the heap sort by duration and index rather than arrival?","Arrival only decides eligibility; once eligible the CPU selects shortest processing time with index tie-break."])

add(2208,"Find the minimum number of operations to reduce the sum by at least half, halving one value per operation.",{"nums":[5,19,8,1]},3,
["A value can be halved repeatedly.","Fractions are allowed."],
"Repeatedly scan the current array for the largest value and halve it until the reduction target is reached.",
"Use a max-heap; each operation halves the largest current value, contributing the greatest possible immediate reduction.",
"O(n·p) time, O(n) storage; p operations.","O(n+p log n) time, O(n) heap space.",
'''
def halveArray(nums):
    values=list(map(float,nums))
    target=sum(values)/2
    removed=0
    operations=0
    while removed<target:
        index=max(range(len(values)),key=lambda i:values[i])
        values[index]/=2
        removed+=values[index]
        operations+=1
    return operations
''','''
def halveArray(nums):
    import heapq
    heap=[-float(number) for number in nums]
    heapq.heapify(heap)
    target=sum(nums)/2
    removed=0
    operations=0
    while removed<target:
        half=-heapq.heappop(heap)/2
        removed+=half
        heapq.heappush(heap,-half)
        operations+=1
    return operations
''',[({"nums":[3,8,20]},3),({"nums":[1]},1)],["Why choose the largest available value?","Halving it achieves the largest remaining reduction, and each number's possible future reductions decrease geometrically."])

add(154,"Find the minimum in a rotated nondecreasing array that may contain duplicates.",{"nums":[2,2,2,0,1]},0,
["All values can be equal.","Duplicate boundaries may obscure the pivot."],
"Scan every value and keep the smallest.",
"Compare midpoint with right endpoint. If greater, move left past mid; if smaller, keep mid; if equal, discard rightmost since an equal copy remains.",
"O(n) time, O(1) space.","O(log n) when informative comparisons dominate, O(n) worst-case time with duplicates, O(1) space.",
'''
def findMin(nums):
    best=nums[0]
    for index,number in enumerate(nums):
        best=min(best,number)
    return best
''','''
def findMin(nums):
    left,right=0,len(nums)-1
    while left<right:
        mid=(left+right)//2
        if nums[mid]>nums[right]:
            left=mid+1
        elif nums[mid]<nums[right]:
            right=mid
        else:
            right-=1
    return nums[left]
''',[({"nums":[1,3,5]},1),({"nums":[2,2,2]},2)],["Why is it safe to remove right when values are equal?","If right is a minimum, mid has the same value, so a minimum remains in the retained interval."])

_SOLUTION=[list(x) for x in ["534678912","672195348","198342567","859761423","426853791","713924856","961537284","287419635","345286179"]]
_SUDOKU=[list(x) for x in ["53.678912","672195348","198342567","859761423","4268.3791","713924856","961537284","287419635","34528617."]]
add(37,"Fill a 9×9 Sudoku board so every row, column and 3×3 box contains digits 1–9 exactly once.",{"board":_SUDOKU},_SOLUTION,
["The supplied puzzle has a unique solution.","Dots denote empty cells.","Do not change given digits."],
"Fill the first empty cell recursively. For each candidate, scan its entire row, column and box; try legal digits and undo choices if they fail.",
"Create row, column and box sets of used digits. Choose the empty cell with fewest legal candidates, place candidates, update sets and backtrack when necessary.",
"O(9^E) worst-case time for E empty cells, O(E) recursion space.","O(9^E) worst-case time (pruning improves practical search), O(E+81) space.",
'''
def solveSudoku(board):
    def solve():
        for row in range(9):
            for col in range(9):
                if board[row][col]!=".":
                    continue
                for digit in "123456789":
                    legal=all(board[row][i]!=digit and board[i][col]!=digit for i in range(9))
                    legal=legal and all(board[row//3*3+a][col//3*3+b]!=digit for a in range(3) for b in range(3))
                    if legal:
                        board[row][col]=digit
                        if solve():
                            return True
                        board[row][col]="."
                return False
        return True
    solve()
''','''
def solveSudoku(board):
    rows=[set() for _ in range(9)]
    cols=[set() for _ in range(9)]
    boxes=[set() for _ in range(9)]
    empty=[]
    digits=set("123456789")
    for row in range(9):
        for col in range(9):
            digit=board[row][col]
            box=row//3*3+col//3
            if digit==".":
                empty.append((row,col))
            else:
                rows[row].add(digit)
                cols[col].add(digit)
                boxes[box].add(digit)
    def choices(cell):
        row,col=cell
        return digits-rows[row]-cols[col]-boxes[row//3*3+col//3]
    def solve():
        if not empty:
            return True
        cell=min(empty,key=lambda pos:len(choices(pos)))
        row,col=cell
        box=row//3*3+col//3
        candidates=sorted(choices(cell))
        empty.remove(cell)
        for digit in candidates:
            board[row][col]=digit
            rows[row].add(digit)
            cols[col].add(digit)
            boxes[box].add(digit)
            if solve():
                return True
            rows[row].remove(digit)
            cols[col].remove(digit)
            boxes[box].remove(digit)
            board[row][col]="."
        empty.append(cell)
        return False
    solve()
''',[({"board":_SOLUTION},_SOLUTION)],["Why choose the cell with the fewest legal digits?","It exposes contradictions earlier and reduces the branching factor, without discarding any valid solution."])

add(52,"Count all valid arrangements of n queens on an n×n board.",{"n":4},2,
["Each row and column must contain one queen.","Diagonal conflicts are forbidden."],
"Enumerate every column permutation and check whether any two queens share a diagonal.",
"Use bitmasks to represent occupied columns and attacked diagonals at the next row; select available bits recursively and count complete arrangements.",
"O(n!·n²) time, O(n) auxiliary space.","O(n!) search-node upper bound for permutations, O(n) recursion stack; bit operations assume fixed-width n.",
'''
def totalNQueens(n):
    from itertools import permutations
    answer=0
    for cols in permutations(range(n)):
        valid=True
        for row in range(n):
            for other in range(row):
                if abs(row-other)==abs(cols[row]-cols[other]):
                    valid=False
        if valid:
            answer+=1
    return answer
''','''
def totalNQueens(n):
    full=(1<<n)-1
    path=[]
    def search(columns,descending,ascending):
        if columns==full:
            return 1
        available=full&~(columns|descending|ascending)
        count=0
        while available:
            bit=available&-available
            available-=bit
            path.append(bit.bit_length()-1)
            count+=search(columns|bit,(descending|bit)<<1,(ascending|bit)>>1)
            path.pop()
        return count
    return search(0,0,0)
''',[({"n":1},1),({"n":3},0)],["Why shift diagonal masks on descent?","An attacked diagonal moves one column left or right when proceeding to the next row."])

add(2402,"Schedule meetings into numbered rooms; choose smallest free room, or delay until the earliest room frees. Return the most-used room, smallest index on ties.",{"n":2,"meetings":[[0,10],[1,5],[2,7],[3,4]]},0,
["Meeting duration is preserved when delayed.","Meetings are processed by original start time.","Room number breaks equal availability or usage ties."],
"Sort meetings by start, scan every room for available ones. If none free, scan for the earliest end time and smallest room index.",
"Keep a min-heap of free room numbers and a min-heap of (end time, room). Release rooms before assigning each meeting, or pop earliest ending room and delay.",
"O(m log m+mn) time, O(n+m) sorting/storage; m meetings, n rooms.","O(m log m+(m+n)log(n+1)) time, O(n+m) sorting and room storage.",
'''
def mostBooked(n,meetings):
    finish=[0]*n
    counts=[0]*n
    for start,end in sorted(meetings):
        available=[room for room in range(n) if finish[room]<=start]
        room=available[0] if available else min(range(n),key=lambda r:(finish[r],r))
        actual_start=max(start,finish[room])
        finish[room]=actual_start+end-start
        counts[room]+=1
    return counts.index(max(counts))
''','''
def mostBooked(n,meetings):
    import heapq
    free=list(range(n))
    busy=[]
    counts=[0]*n
    for start,end in sorted(meetings):
        while busy and busy[0][0]<=start:
            _,room=heapq.heappop(busy)
            heapq.heappush(free,room)
        if free:
            room=heapq.heappop(free)
            actual_start=start
        else:
            actual_start,room=heapq.heappop(busy)
        finish=actual_start+end-start
        heapq.heappush(busy,(finish,room))
        counts[room]+=1
    return counts.index(max(counts))
''',[({"n":3,"meetings":[[1,20],[2,10],[3,5],[4,9],[6,8]]},1),({"n":1,"meetings":[[0,5],[1,2]]},0)],["Why use time then room number in the busy heap?","A delayed meeting must choose the earliest released room; simultaneous releases are broken by smallest room number."])

# Later roadmap sheets register their lessons into this central catalog.
import lessons_trees
import lessons_advanced

from lessons import add

add(70,"Count ways to climb n stairs by taking one or two steps at a time.",{"n":5},8,
["Order matters.","One stair has one route."],
"Recursively branch into the final one-step and two-step choices.",
"Use the recurrence ways(i)=ways(i−1)+ways(i−2), retaining only the last two counts.",
"O(2^n) time, O(n) stack.","O(n) time, O(1) auxiliary space.",
'''
def climbStairs(n):
    if n<=1:return 1
    return climbStairs(n-1)+climbStairs(n-2)
''','''
def climbStairs(n):
    previous=current=1
    for step in range(2,n+1):
        previous,current=current,previous+current
    return current
''',[({"n":1},1),({"n":2},2)],["Why add the two counts?","Every route ends with either a one-step or a two-step move, and the sets are disjoint."])

add(62,"Count paths from the top-left to bottom-right of an m×n grid moving only right or down.",{"m":3,"n":7},28,
["A single row or column has one path.","No obstacles."],
"Recursively enumerate right/down choices.",
"Fill a one-dimensional DP row; each cell receives paths from above and left, with the first row and column initialized to one.",
"O(2^(m+n)) loose time, O(m+n) recursion.","O(mn) time, O(n) DP space.",
'''
def uniquePaths(m,n):
    def visit(row,col):
        if row==m-1 or col==n-1:return 1
        return visit(row+1,col)+visit(row,col+1)
    return visit(0,0)
''','''
def uniquePaths(m,n):
    dp=[1]*n
    for row in range(1,m):
        for col in range(1,n):
            dp[col]+=dp[col-1]
    return dp[-1]
''',[({"m":1,"n":5},1),({"m":3,"n":2},3)],["Why can dp reuse one row?","Before update dp[col] is the count above; dp[col−1] is the already updated count to the left."])

add(72,"Find minimum insertions, deletions and replacements to transform word1 into word2.",{"word1":"horse","word2":"ros"},3,
["An empty prefix needs one edit per remaining character.","Equal last letters require no extra edit."],
"Recursively try all three edit operations when the next characters differ.",
"Fill a DP table of minimum costs for every pair of prefixes. Matching characters inherit the diagonal; otherwise add one to the minimum of deletion, insertion, replacement.",
"O(3^(m+n)) loose time, O(m+n) recursion.","O(mn) time and space; m,n word lengths.",
'''
def minDistance(word1,word2):
    def visit(i,j):
        if i==len(word1):return len(word2)-j
        if j==len(word2):return len(word1)-i
        if word1[i]==word2[j]:return visit(i+1,j+1)
        return 1+min(visit(i+1,j),visit(i,j+1),visit(i+1,j+1))
    return visit(0,0)
''','''
def minDistance(word1,word2):
    m,n=len(word1),len(word2)
    dp=[[0]*(n+1) for _ in range(m+1)]
    for row in range(m+1):dp[row][0]=row
    for col in range(n+1):dp[0][col]=col
    for row in range(1,m+1):
        for col in range(1,n+1):
            if word1[row-1]==word2[col-1]:
                dp[row][col]=dp[row-1][col-1]
            else:
                dp[row][col]=1+min(dp[row-1][col],dp[row][col-1],dp[row-1][col-1])
    return dp[m][n]
''',[({"word1":"","word2":"abc"},3),({"word1":"a","word2":"a"},0)],["What does dp[i][j] mean?","The minimum edits to turn the first i letters of word1 into the first j letters of word2."])

add(91,"Count decodings of digits into letters using 1→A through 26→Z.",{"s":"226"},3,
["A zero cannot stand alone.","Only 10–26 are valid two-digit codes."],
"Recursively try valid one-digit and two-digit codes at each position.",
"Compute suffix DP from right to left; add the count at index+1 and, if valid, index+2.",
"O(2^n) time, O(n) recursion.","O(n) time, O(n) DP space; two rolling values can reduce it to O(1).",
'''
def numDecodings(s):
    def visit(index):
        if index==len(s):return 1
        if s[index]=="0":return 0
        count=visit(index+1)
        if index+1<len(s) and 10<=int(s[index:index+2])<=26:
            count+=visit(index+2)
        return count
    return visit(0)
''','''
def numDecodings(s):
    dp=[0]*(len(s)+1)
    dp[-1]=1
    for index in range(len(s)-1,-1,-1):
        if s[index]!="0":
            dp[index]=dp[index+1]
            if index+1<len(s) and 10<=int(s[index:index+2])<=26:
                dp[index]+=dp[index+2]
    return dp[0]
''',[({"s":"06"},0),({"s":"10"},1)],["Why dp[n]=1?","An already fully consumed valid decoding contributes one completed interpretation."])

add(139,"Check whether a string can be segmented into dictionary words, allowing reuse.",{"s":"leetcode","wordDict":["leet","code"]},True,
["Matching words may share prefixes.","Words can be reused."],
"Try every possible dictionary prefix and recurse on the remainder.",
"Use DP of reachable prefix endpoints. From each reachable endpoint, mark every dictionary word that matches there.",
"O(b^n) loose branching bound, O(n) recursion; b dictionary size.","O(n·D·L) time, O(n) DP; D number of words, L max word length.",
'''
def wordBreak(s,wordDict):
    def visit(start):
        if start==len(s):return True
        return any(s.startswith(word,start) and visit(start+len(word)) for word in wordDict)
    return visit(0)
''','''
def wordBreak(s,wordDict):
    dp=[False]*(len(s)+1)
    dp[0]=True
    for start in range(len(s)):
        if not dp[start]:continue
        for word in wordDict:
            if s.startswith(word,start):
                dp[start+len(word)]=True
    return dp[-1]
''',[({"s":"catsandog","wordDict":["cats","dog","sand","and","cat"]},False),({"s":"appleapple","wordDict":["apple"]},True)],["Why mark prefix endpoints rather than store full segmentations?","Only existence of a valid prefix matters for subsequent choices."])

add(198,"Maximize stolen money without selecting adjacent houses.",{"nums":[2,7,9,3,1]},12,
["Skipping all houses is allowed.","A single house can be robbed."],
"Branch between robbing each house and skipping it, recursively maximizing the remaining suffix.",
"Track the best totals for the previous two prefixes. Current best is max(skip previous, rob current plus two-back).",
"O(2^n) time, O(n) stack.","O(n) time, O(1) space.",
'''
def rob(nums):
    def visit(index):
        if index>=len(nums):return 0
        return max(visit(index+1),nums[index]+visit(index+2))
    return visit(0)
''','''
def rob(nums):
    two_back=previous=0
    for index,number in enumerate(nums):
        current=max(previous,two_back+number)
        two_back,previous=previous,current
    return previous
''',[({"nums":[1,2,3,1]},4),({"nums":[5]},5)],["Why use two_back for robbery?","Robbing the current house excludes its immediate predecessor."])

add(300,"Find the length of the longest strictly increasing subsequence.",{"nums":[10,9,2,5,3,7,101,18]},4,
["Subsequence preserves original order but may skip values.","Equal values cannot extend a strictly increasing sequence."],
"Use DP: for every endpoint compare all earlier smaller values and extend their best sequence.",
"Maintain smallest possible tail for every subsequence length. Binary search the first tail at least current and replace it, or append.",
"O(n²) time, O(n) DP.","O(n log n) time, O(n) tails.",
'''
def lengthOfLIS(nums):
    dp=[1]*len(nums)
    for right in range(len(nums)):
        for left in range(right):
            if nums[left]<nums[right]:
                dp[right]=max(dp[right],dp[left]+1)
    return max(dp)
''','''
def lengthOfLIS(nums):
    from bisect import bisect_left
    tails=[]
    for index,number in enumerate(nums):
        position=bisect_left(tails,number)
        if position==len(tails):
            tails.append(number)
        else:
            tails[position]=number
    return len(tails)
''',[({"nums":[7,7,7]},1),({"nums":[0,1,0,3,2,3]},4)],["Why replace a tail with a smaller value?","A smaller ending preserves the existing length and leaves more opportunities to extend it."])

add(322,"Find the fewest coins needed to reach amount using unlimited coins, or -1.",{"coins":[1,3,4],"amount":6},2,
["Amount zero needs zero coins.","Some amounts are impossible."],
"Recursively try all coin choices until reaching zero or an invalid negative remainder.",
"Bottom-up DP stores the minimum coins for each smaller amount; extend reachable amounts by each coin.",
"O(c^A) loose time, O(A) stack; c coin types, A amount.","O(cA) time, O(A) space.",
'''
def coinChange(coins,amount):
    def visit(remaining):
        if remaining==0:return 0
        if remaining<0:return float("inf")
        return 1+min(visit(remaining-coin) for coin in coins)
    answer=visit(amount)
    return -1 if answer==float("inf") else answer
''','''
def coinChange(coins,amount):
    dp=[float("inf")]*(amount+1)
    dp[0]=0
    for total in range(1,amount+1):
        for coin in coins:
            if coin<=total:
                dp[total]=min(dp[total],1+dp[total-coin])
    return -1 if dp[amount]==float("inf") else dp[amount]
''',[({"coins":[2],"amount":3},-1),({"coins":[1],"amount":0},0)],["Why isn't greedy largest coin always correct?","Coin denominations may force extra smaller coins; DP considers every possible final denomination."])

add(416,"Check whether the array can be split into two subsets with equal sums.",{"nums":[1,5,11,5]},True,
["Odd total sum is impossible.","Each element can be used once."],
"Enumerate all index subsets; check whether any sums to half the total.",
"Use boolean 0/1-knapsack DP up to target. Process sums backward to avoid using the same element repeatedly.",
"O(n·2^n) time, O(n) temporary space.","O(nT) time, O(T) space; T half the sum.",
'''
def canPartition(nums):
    total=sum(nums)
    if total%2:return False
    for mask in range(1<<len(nums)):
        selected=sum(number for index,number in enumerate(nums) if mask&(1<<index))
        if selected==total//2:return True
    return False
''','''
def canPartition(nums):
    total=sum(nums)
    if total%2:return False
    target=total//2
    dp=[False]*(target+1)
    dp[0]=True
    for number in nums:
        for subtotal in range(target,number-1,-1):
            dp[subtotal]=dp[subtotal] or dp[subtotal-number]
    return dp[target]
''',[({"nums":[1,2,3,5]},False),({"nums":[2,2]},True)],["Why iterate sums descending?","The source state must come from before this item, otherwise the item could be reused."])

add(494,"Count assignments of plus/minus signs to all nums so the final sum equals target.",{"nums":[1,1,1,1,1],"target":3},5,
["Zeros double choices without changing sum.","Different sign assignments count separately."],
"Recursively branch into plus and minus for each element.",
"Track a dictionary of sum→assignment count. For every number, distribute each prior count to both new signed sums.",
"O(2^n) time, O(n) recursion.","O(nS) time, O(S) state; S=sum(nums)+1, using possible signed totals.",
'''
def findTargetSumWays(nums,target):
    def visit(index,total):
        if index==len(nums):return int(total==target)
        return visit(index+1,total+nums[index])+visit(index+1,total-nums[index])
    return visit(0,0)
''','''
def findTargetSumWays(nums,target):
    counts={0:1}
    for number in nums:
        following={}
        for total,count in counts.items():
            following[total+number]=following.get(total+number,0)+count
            following[total-number]=following.get(total-number,0)+count
        counts=following
    return counts.get(target,0)
''',[({"nums":[0,0,1],"target":1},4),({"nums":[1],"target":2},0)],["Why use counts instead of a set?","Several sign assignments may reach the same sum; all their multiplicities must be preserved."])

add(516,"Find the length of the longest palindromic subsequence.",{"s":"bbbab"},4,
["A single letter is always palindromic.","Subsequence does not require adjacent characters."],
"Recursively compare endpoints: matching endpoints contribute two; otherwise explore dropping either endpoint.",
"Fill interval DP by increasing length, taking two plus interior length for equal endpoints or max of the shorter intervals.",
"O(2^n) time, O(n) recursion.","O(n²) time and space.",
'''
def longestPalindromeSubseq(s):
    def visit(left,right):
        if left>right:return 0
        if left==right:return 1
        if s[left]==s[right]:return 2+visit(left+1,right-1)
        return max(visit(left+1,right),visit(left,right-1))
    return visit(0,len(s)-1)
''','''
def longestPalindromeSubseq(s):
    n=len(s)
    dp=[[0]*n for _ in range(n)]
    for left in range(n-1,-1,-1):
        dp[left][left]=1
        for right in range(left+1,n):
            if s[left]==s[right]:
                dp[left][right]=2+(dp[left+1][right-1] if right-left>1 else 0)
            else:
                dp[left][right]=max(dp[left+1][right],dp[left][right-1])
    return dp[0][-1]
''',[({"s":"cbbd"},2),({"s":"a"},1)],["Why fill left from right to left?","The recurrence reads intervals starting at left+1, which must already be calculated."])

add(55,"Determine whether the last index is reachable using each value as maximum jump length.",{"nums":[2,3,1,1,4]},True,
["A zero may block further movement.","A one-element array is already at the goal."],
"Recursively try every possible forward jump.",
"Scan indices in order, tracking farthest reachable index; never process a position beyond that frontier.",
"O(2^n) time, O(n) recursion.","O(n) time, O(1) space.",
'''
def canJump(nums):
    def visit(index):
        if index>=len(nums)-1:return True
        for jump in range(1,nums[index]+1):
            if visit(index+jump):return True
        return False
    return visit(0)
''','''
def canJump(nums):
    farthest=0
    for index,number in enumerate(nums):
        if index>farthest:return False
        farthest=max(farthest,index+number)
        if farthest>=len(nums)-1:return True
    return True
''',[({"nums":[3,2,1,0,4]},False),({"nums":[0]},True)],["Why only track farthest?","From a reachable index, every position up to its maximum jump is also reachable."])

add(122,"Maximize profit with unlimited stock transactions, holding at most one share.",{"prices":[7,1,5,3,6,4]},7,
["No transaction is required.","A share must be sold before another purchase."],
"Branch at every day into hold, buy or sell when legal; maximize final profit.",
"Collect every positive adjacent price difference. Together these represent buying at each valley and selling at each peak.",
"O(2^n) time, O(n) recursion.","O(n) time, O(1) space.",
'''
def maxProfit(prices):
    def visit(day,holding):
        if day==len(prices):return 0 if not holding else -float("inf")
        if holding:return max(visit(day+1,True),prices[day]+visit(day+1,False))
        return max(visit(day+1,False),-prices[day]+visit(day+1,True))
    return visit(0,False)
''','''
def maxProfit(prices):
    profit=0
    for day in range(1,len(prices)):
        profit+=max(0,prices[day]-prices[day-1])
    return profit
''',[({"prices":[1,2,3,4,5]},4),({"prices":[7,6,4,3,1]},0)],["Why can positive adjacent gains be added?","The gains telescope across an ascending run, equaling one purchase at its start and one sale at its end."])

add(621,"Find minimum CPU intervals to execute tasks with cooldown n between identical tasks.",{"tasks":["A","A","A","B","B","B"],"n":2},8,
["Different task types may run consecutively.","Idle intervals may be required."],
"Simulate scheduling with remaining counts and next-available times, choosing the available task with greatest remaining count.",
"Count frequencies. Let f be the maximum count and c the number of tasks tied at f. Minimum time is max(total tasks,(f−1)(n+1)+c).",
"O(T·U) time with scan and jumps over idle chunks, O(U) state; T tasks, U types.","O(T+U) time, O(U) frequency storage.",
'''
def leastInterval(tasks,n):
    from collections import Counter
    counts=Counter(tasks)
    ready={task:0 for task in counts}
    time=0
    while any(counts.values()):
        available=[task for task in counts if counts[task] and ready[task]<=time]
        if not available:
            time=min(ready[task] for task in counts if counts[task])
            continue
        task=max(available,key=lambda x:counts[x])
        counts[task]-=1
        ready[task]=time+n+1
        time+=1
    return time
''','''
def leastInterval(tasks,n):
    from collections import Counter
    counts=Counter(tasks)
    maximum=max(counts.values())
    tied=sum(value==maximum for value in counts.values())
    frame=(maximum-1)*(n+1)+tied
    return max(len(tasks),frame)
''',[({"tasks":["A","B","C"],"n":2},3),({"tasks":["A","A","A"],"n":0},3)],["Why count the frequency ties?","Each most-frequent type must occupy one position in the final group."])

add(208,"Implement insertion, exact search and prefix search over lowercase words.",{"operations":[["insert","apple"],["search","apple"],["search","app"],["startsWith","app"],["insert","app"],["search","app"]]},[None,True,False,True,None,True],
["A prefix may exist without being a complete word.","Duplicate insertions are harmless."],
"Store complete words in a set; prefix queries scan all stored words.",
"Use a trie of nested maps, with a terminal marker distinguishing full words from prefixes.",
"Insert/search O(L) expected, prefix O(NL) worst case; N stored words, L relevant length.","O(L) expected time per operation, O(total inserted characters) nodes.",
'''
def simulate_trie(operations):
    words=set()
    results=[]
    for action,word in operations:
        if action=="insert":
            words.add(word);results.append(None)
        elif action=="search":results.append(word in words)
        else:results.append(any(other.startswith(word) for other in words))
    return results
''','''
def simulate_trie(operations):
    root={}
    results=[]
    for action,word in operations:
        node=root
        if action=="insert":
            for char in word:
                node=node.setdefault(char,{})
            node["#"]=True
            results.append(None)
        else:
            found=True
            for char in word:
                if char not in node:
                    found=False;break
                node=node[char]
            results.append(found and (action=="startsWith" or "#" in node))
    return results
''',[({"operations":[["search","a"],["insert","a"],["startsWith","a"],["search","a"]]},[False,None,True,True])],["Why is a terminal marker necessary?","A path such as app can exist because apple was inserted, even if app was never inserted."])

add(739,"For every daily temperature return days until a strictly warmer future day, or zero.",{"temperatures":[73,74,75,71,69,72,76,73]},[1,1,4,2,1,1,0,0],
["Equal temperatures do not count.","Days with no warmer future return zero."],
"Scan future days for each starting day until finding the first warmer value.",
"Maintain a decreasing stack of unresolved indices. A warmer incoming day resolves every smaller temperature on top.",
"O(n²) time, O(1) auxiliary space excluding result.","O(n) time, O(n) stack.",
'''
def dailyTemperatures(temperatures):
    answer=[0]*len(temperatures)
    for left in range(len(temperatures)):
        for right in range(left+1,len(temperatures)):
            if temperatures[right]>temperatures[left]:
                answer[left]=right-left;break
    return answer
''','''
def dailyTemperatures(temperatures):
    answer=[0]*len(temperatures)
    stack=[]
    for index,temperature in enumerate(temperatures):
        while stack and temperatures[stack[-1]]<temperature:
            previous=stack.pop()
            answer[previous]=index-previous
        stack.append(index)
    return answer
''',[({"temperatures":[30,60,90]},[1,1,0]),({"temperatures":[30,30]},[0,0])],["Why pop each resolved day permanently?","The current day is the first warmer day; later temperatures cannot improve that waiting time."])

add(56,"Merge all overlapping intervals.",{"intervals":[[1,3],[2,6],[8,10],[15,18]]},[[1,6],[8,10],[15,18]],
["Touching endpoints count as overlapping.","Input can be unsorted."],
"Repeatedly find any overlapping pair and replace it by its union until no pair overlaps.",
"Sort intervals by start. Merge into the last output interval if its end reaches the next start; otherwise append a new interval.",
"O(n³) worst-case repeated pair scans, O(n) storage.","O(n log n) time, O(n) sorted/output storage.",
'''
def merge(intervals):
    work=[x[:] for x in intervals]
    changed=True
    while changed:
        changed=False
        for left in range(len(work)):
            for right in range(left+1,len(work)):
                a,b=work[left],work[right]
                if max(a[0],b[0])<=min(a[1],b[1]):
                    work[left]=[min(a[0],b[0]),max(a[1],b[1])]
                    work.pop(right);changed=True;break
            if changed:break
    return sorted(work)
''','''
def merge(intervals):
    answer=[]
    for start,end in sorted(intervals):
        if answer and start<=answer[-1][1]:
            answer[-1][1]=max(answer[-1][1],end)
        else:
            answer.append([start,end])
    return answer
''',[({"intervals":[[1,4],[4,5]]},[[1,5]]),({"intervals":[[1,4],[2,3]]},[[1,4]])],["Why is comparison with only the last interval sufficient?","Sorted starts ensure any older merged interval already ends before the current start."])

add(253,"Find the minimum meeting rooms needed for half-open meeting intervals.",{"intervals":[[0,30],[5,10],[15,20]]},2,
["A room is reusable when a meeting starts exactly at previous end.","Zero meetings need zero rooms."],
"Sort meetings by start; scan the room end-time list for a room that can be reused, or allocate another.",
"Sort start and end arrays. Sweep starts and ends, releasing meetings ending before or at the next start, tracking maximum concurrency.",
"O(n²+n log n) time, O(n) room storage.","O(n log n) time, O(n) sorted endpoints.",
'''
def minMeetingRooms(intervals):
    rooms=[]
    for start,end in sorted(intervals):
        for index,finish in enumerate(rooms):
            if finish<=start:
                rooms[index]=end;break
        else:rooms.append(end)
    return len(rooms)
''','''
def minMeetingRooms(intervals):
    starts=sorted(start for start,end in intervals)
    ends=sorted(end for start,end in intervals)
    active=best=finish=0
    for start in starts:
        while finish<len(ends) and ends[finish]<=start:
            active-=1;finish+=1
        active+=1
        best=max(best,active)
    return best
''',[({"intervals":[[7,10],[2,4]]},1),({"intervals":[]},0)],["Why release before processing equal start times?","Intervals are half-open, so an ending meeting no longer occupies its room at that moment."])

add(84,"Find largest rectangular area within a histogram of unit-width bars.",{"heights":[2,1,5,6,2,3]},10,
["Rectangle height is limited by the shortest bar it spans.","Zero-height bars split candidates."],
"Enumerate every interval and track its minimum height, calculating width times minimum.",
"Use an increasing stack of bar indices. When a shorter bar arrives, pop each taller bar and compute its maximal width between smaller boundaries; append a sentinel zero.",
"O(n²) time, O(1) auxiliary space.","O(n) time, O(n) stack.",
'''
def largestRectangleArea(heights):
    best=0
    for left in range(len(heights)):
        minimum=float("inf")
        for right in range(left,len(heights)):
            minimum=min(minimum,heights[right])
            best=max(best,minimum*(right-left+1))
    return best
''','''
def largestRectangleArea(heights):
    stack=[]
    best=0
    for index,height in enumerate(heights+[0]):
        while stack and heights[stack[-1]]>height:
            bar=stack.pop()
            left=stack[-1]+1 if stack else 0
            right=index-1
            best=max(best,heights[bar]*(right-left+1))
        stack.append(index)
    return best
''',[({"heights":[2,4]},4),({"heights":[0]},0)],["Why compute width after popping?","The current index is the first shorter right boundary; the new stack top identifies the preceding allowable left boundary."])

add(239,"Return the maximum of every contiguous window of length k.",{"nums":[1,3,-1,-3,5,3,6,7],"k":3},[3,3,5,5,6,7],
["k=1 returns input values.","Indices distinguish duplicates."],
"Scan all k values of every window to find its maximum.",
"Maintain a deque of decreasing candidate values' indices. Evict expired front indices and remove smaller/equal back indices before appending current.",
"O(nk) time, O(1) auxiliary excluding result.","O(n) time, O(k) deque.",
'''
def maxSlidingWindow(nums,k):
    answer=[]
    for left in range(len(nums)-k+1):
        right=left+k-1
        answer.append(max(nums[left:right+1]))
    return answer
''','''
def maxSlidingWindow(nums,k):
    from collections import deque
    queue=deque()
    answer=[]
    for right,number in enumerate(nums):
        left=right-k+1
        while queue and queue[0]<left:queue.popleft()
        while queue and nums[queue[-1]]<=number:queue.pop()
        queue.append(right)
        if left>=0:answer.append(nums[queue[0]])
    return answer
''',[({"nums":[1],"k":1},[1]),({"nums":[4,4,1],"k":2},[4,4])],["Why discard smaller back indices?","The newer larger value outlives each older smaller value, making it useless as a future maximum."])

add(496,"For each nums1 value, find its first greater value to the right in nums2, or -1.",{"nums1":[4,1,2],"nums2":[1,3,4,2]},[-1,3,-1],
["Values are distinct.","nums1 is a subset of nums2."],
"Find each requested value in nums2, scan its suffix for first greater value.",
"Scan nums2 once with a decreasing stack; when a larger value arrives, it resolves smaller earlier values. Store answers in a map.",
"O(mn) time, O(1) auxiliary excluding output.","O(m+n) expected time, O(n) stack/map.",
'''
def nextGreaterElement(nums1,nums2):
    answer=[]
    for number in nums1:
        index=nums2.index(number)
        greater=-1
        for candidate in nums2[index+1:]:
            if candidate>number:
                greater=candidate;break
        answer.append(greater)
    return answer
''','''
def nextGreaterElement(nums1,nums2):
    stack=[]
    greater={}
    for number in nums2:
        while stack and stack[-1]<number:
            greater[stack.pop()]=number
        stack.append(number)
    return [greater.get(number,-1) for number in nums1]
''',[({"nums1":[2,4],"nums2":[1,2,3,4]},[3,-1])],["Why can stack pop resolved values?","The first bigger arrival is the nearest greater value; later arrivals cannot be nearer."])

add(435,"Remove the fewest intervals so remaining intervals never overlap.",{"intervals":[[1,2],[2,3],[3,4],[1,3]]},1,
["Touching endpoints are allowed.","Choose the maximum number of compatible intervals."],
"Enumerate retained subsets, sort by start and verify adjacent compatibility.",
"Sort by earliest end and greedily keep each interval starting at or after the previous kept endpoint.",
"O(n·2^n·log n) loose time, O(n) temporary space.","O(n log n) time, O(n) sorted storage.",
'''
def eraseOverlapIntervals(intervals):
    best=0
    for mask in range(1<<len(intervals)):
        selected=sorted(interval for index,interval in enumerate(intervals) if mask&(1<<index))
        if all(selected[i-1][1]<=selected[i][0] for i in range(1,len(selected))):
            best=max(best,len(selected))
    return len(intervals)-best
''','''
def eraseOverlapIntervals(intervals):
    end=-float("inf")
    kept=0
    for start,finish in sorted(intervals,key=lambda x:x[1]):
        if start>=end:
            kept+=1
            end=finish
    return len(intervals)-kept
''',[({"intervals":[[1,2],[1,2],[1,2]]},2),({"intervals":[[1,2],[2,3]]},0)],["Why earliest finish?","It leaves the greatest possible remaining time for future intervals; replacing the first choice by this one cannot hurt."])

add(503,"Find each element's next strictly greater value in a circular array.",{"nums":[1,2,1]},[2,-1,2],
["Wrap around once.","The same index cannot count as a greater answer."],
"Scan up to n−1 following circular positions for every index.",
"Scan indices twice using modulo n and a decreasing stack of original unresolved indices; push only during the first pass.",
"O(n²) time, O(1) auxiliary excluding output.","O(n) time, O(n) stack.",
'''
def nextGreaterElements(nums):
    answer=[-1]*len(nums)
    for index,number in enumerate(nums):
        for offset in range(1,len(nums)):
            candidate=nums[(index+offset)%len(nums)]
            if candidate>number:
                answer[index]=candidate;break
    return answer
''','''
def nextGreaterElements(nums):
    n=len(nums)
    answer=[-1]*n
    stack=[]
    for step in range(2*n):
        index=step%n
        while stack and nums[stack[-1]]<nums[index]:
            answer[stack.pop()]=nums[index]
        if step<n:stack.append(index)
    return answer
''',[({"nums":[1,2,3,4,3]},[2,3,4,-1,4]),({"nums":[2]},[-1])],["Why push only during first pass?","The second pass only resolves earlier indices through wrapping; no additional copies of unresolved indices are needed."])

add(63,"Count right/down paths from the top-left to bottom-right while avoiding obstacle cells.",{"obstacleGrid":[[0,0,0],[0,1,0],[0,0,0]]},2,
["Blocked start or destination yields zero.","An obstacle contributes no paths."],
"Recursively explore right/down paths, returning zero at blocked or out-of-range cells.",
"Fill a DP table; blocked cells stay zero, other cells add paths from above and left.",
"O(2^(R+C)) loose time, O(R+C) recursion.","O(RC) time and space; one row suffices with compression.",
'''
def uniquePathsWithObstacles(obstacleGrid):
    rows,cols=len(obstacleGrid),len(obstacleGrid[0])
    def visit(row,col):
        if row==rows or col==cols or obstacleGrid[row][col]:return 0
        if (row,col)==(rows-1,cols-1):return 1
        return visit(row+1,col)+visit(row,col+1)
    return visit(0,0)
''','''
def uniquePathsWithObstacles(obstacleGrid):
    rows,cols=len(obstacleGrid),len(obstacleGrid[0])
    dp=[[0]*cols for _ in range(rows)]
    dp[0][0]=1-obstacleGrid[0][0]
    for row in range(rows):
        for col in range(cols):
            if obstacleGrid[row][col] or (row,col)==(0,0):continue
            dp[row][col]=(dp[row-1][col] if row else 0)+(dp[row][col-1] if col else 0)
    return dp[-1][-1]
''',[({"obstacleGrid":[[1]]},0),({"obstacleGrid":[[0,0],[0,0]]},2)],["Why initialize the start to 1 only if unblocked?","There is one empty path to a valid starting position, but none if blocked."])

add(64,"Find the minimum sum along a right/down path through a nonnegative grid.",{"grid":[[1,3,1],[1,5,1],[4,2,1]]},7,
["Include both endpoint values.","Only right/down moves."],
"Recursively try both outgoing directions and retain the smaller total.",
"Build a prefix DP; each cell is its value plus the smaller valid predecessor cost.",
"O(2^(R+C)) loose time, O(R+C) stack.","O(RC) time and space.",
'''
def minPathSum(grid):
    rows,cols=len(grid),len(grid[0])
    def visit(row,col):
        if row==rows or col==cols:return float("inf")
        if (row,col)==(rows-1,cols-1):return grid[row][col]
        return grid[row][col]+min(visit(row+1,col),visit(row,col+1))
    return visit(0,0)
''','''
def minPathSum(grid):
    rows,cols=len(grid),len(grid[0])
    dp=[[float("inf")]*cols for _ in range(rows)]
    dp[0][0]=grid[0][0]
    for row in range(rows):
        for col in range(cols):
            if (row,col)==(0,0):continue
            above=dp[row-1][col] if row else float("inf")
            left=dp[row][col-1] if col else float("inf")
            dp[row][col]=grid[row][col]+min(above,left)
    return dp[-1][-1]
''',[({"grid":[[1,2,3],[4,5,6]]},12),({"grid":[[5]]},5)],["Why represent an absent predecessor as infinity?","It cannot be chosen over a valid path, preserving the minimum recurrence at boundaries."])

add(213,"Maximize money robbed from circular houses, where first and last are also adjacent.",{"nums":[2,3,2]},3,
["One house is a special case.","First and last cannot both be selected."],
"Enumerate subsets and reject any selected adjacent pair, including circular adjacency.",
"Reduce to two linear robbery problems: exclude last or exclude first, then choose the maximum.",
"O(n·2^n) time, O(1) auxiliary.","O(n) time, O(1) extra space.",
'''
def rob(nums):
    n=len(nums)
    if n==1:return nums[0]
    best=0
    for mask in range(1<<n):
        if any(mask&(1<<i) and mask&(1<<((i+1)%n)) for i in range(n)):continue
        total=sum(value for i,value in enumerate(nums) if mask&(1<<i))
        best=max(best,total)
    return best
''','''
def rob(nums):
    if len(nums)==1:return nums[0]
    def linear(start,end):
        two_back=previous=0
        for index in range(start,end):
            current=max(previous,two_back+nums[index])
            two_back,previous=previous,current
        return previous
    return max(linear(0,len(nums)-1),linear(1,len(nums)))
''',[({"nums":[1,2,3,1]},4),({"nums":[1]},1)],["Why are two cases sufficient?","Every valid circular selection excludes at least one of its first and last houses."])

add(279,"Find the fewest perfect squares whose sum equals n.",{"n":12},3,
["Squares may repeat.","1 is always available."],
"Recursively subtract each possible perfect square and return minimum remaining term count.",
"Use DP for each total, trying every square at most that total.",
"O(sqrt(n)^n) loose search bound, O(n) stack.","O(n√n) time, O(n) space.",
'''
def numSquares(n):
    def visit(remaining):
        if remaining==0:return 0
        best=remaining
        root=1
        while root*root<=remaining:
            best=min(best,1+visit(remaining-root*root))
            root+=1
        return best
    return visit(n)
''','''
def numSquares(n):
    dp=list(range(n+1))
    for total in range(1,n+1):
        root=1
        while root*root<=total:
            dp[total]=min(dp[total],1+dp[total-root*root])
            root+=1
    return dp[n]
''',[({"n":13},2),({"n":1},1)],["Why initialize dp[i]=i?","Using i copies of square 1 always gives a feasible upper bound."])

add(309,"Maximize stock profit with unlimited transactions and a one-day cooldown after selling.",{"prices":[1,2,3,0,2]},3,
["Cannot buy on the day after selling.","May choose no transactions."],
"Branch recursively each day, tracking whether a share is held and skipping the cooldown day after selling.",
"Maintain three states per day: hold, sold today, and rest. Buy only from previous rest; rest includes previous sold.",
"O(2^n) time, O(n) stack.","O(n) time, O(1) states.",
'''
def maxProfit(prices):
    def visit(day,holding):
        if day>=len(prices):return -float("inf") if holding else 0
        if holding:
            return max(visit(day+1,True),prices[day]+visit(day+2,False))
        return max(visit(day+1,False),-prices[day]+visit(day+1,True))
    return visit(0,False)
''','''
def maxProfit(prices):
    hold=-float("inf")
    sold=-float("inf")
    rest=0
    for day,price in enumerate(prices):
        hold,sold,rest=max(hold,rest-price),hold+price,max(rest,sold)
    return max(sold,rest)
''',[({"prices":[1]},0),({"prices":[2,1,4]},3)],["Why can hold use only previous rest?","Previous sold represents a just-completed sale, so buying today would violate cooldown."])

add(518,"Count combinations of unlimited coin denominations summing to amount.",{"amount":5,"coins":[1,2,5]},4,
["Order of selected coins does not matter.","Amount zero has one empty combination."],
"Recursively decide how many copies of each denomination to use, then move to the next denomination.",
"Use 1D DP; iterate coins outside and totals ascending inside to count combinations without counting permutations.",
"O(product(A/c+1)) loose branching bound, O(C) stack.","O(AC) time, O(A) space; A amount, C coins.",
'''
def change(amount,coins):
    def visit(index,remaining):
        if index==len(coins):return int(remaining==0)
        count=0
        for copies in range(remaining//coins[index]+1):
            count+=visit(index+1,remaining-copies*coins[index])
        return count
    return visit(0,amount)
''','''
def change(amount,coins):
    dp=[0]*(amount+1)
    dp[0]=1
    for coin in coins:
        for total in range(coin,amount+1):
            dp[total]+=dp[total-coin]
    return dp[amount]
''',[({"amount":3,"coins":[2]},0),({"amount":0,"coins":[1]},1)],["Why iterate coins outside?","Every combination is constructed in denomination order, so permutations of the same coin counts are not repeated."])

add(45,"Find the fewest jumps needed to reach the last array index; reachability is guaranteed.",{"nums":[2,3,1,1,4]},2,
["The jump length is at most nums[i], not exactly it.","One-element array needs zero jumps."],
"Recursively try all forward jump lengths and minimize total jumps.",
"Treat each jump count as a reachable interval. Scan the current interval to compute the next farthest boundary, incrementing jumps at the interval end.",
"O(2^n) time, O(n) recursion.","O(n) time, O(1) space.",
'''
def jump(nums):
    def visit(index):
        if index>=len(nums)-1:return 0
        return min((1+visit(index+step) for step in range(1,nums[index]+1)),default=float("inf"))
    return visit(0)
''','''
def jump(nums):
    jumps=end=farthest=0
    for index in range(len(nums)-1):
        farthest=max(farthest,index+nums[index])
        if index==end:
            jumps+=1
            end=farthest
    return jumps
''',[({"nums":[2,3,0,1,4]},2),({"nums":[0]},0)],["Why not jump immediately to the farthest index?","The best next jump may land earlier but provide farther reach; scan all indices in the current layer."])

add(134,"Return the starting gas station index for a complete circular trip, or -1.",{"gas":[1,2,3,4,5],"cost":[3,4,5,1,2]},3,
["More total cost than total gas makes any trip impossible.","A valid start is unique if it exists."],
"Try every starting station, simulating up to n steps and rejecting starts when fuel goes negative.",
"Scan net gas changes. When running tank becomes negative, discard every candidate since current start and restart after this station; total net must be nonnegative.",
"O(n²) time, O(1) space.","O(n) time, O(1) space.",
'''
def canCompleteCircuit(gas,cost):
    n=len(gas)
    for start in range(n):
        tank=0
        for offset in range(n):
            index=(start+offset)%n
            tank+=gas[index]-cost[index]
            if tank<0:break
        else:return start
    return -1
''','''
def canCompleteCircuit(gas,cost):
    total=tank=start=0
    for index,(fuel,expense) in enumerate(zip(gas,cost)):
        net=fuel-expense
        total+=net
        tank+=net
        if tank<0:
            start=index+1
            tank=0
    return start if total>=0 else -1
''',[({"gas":[2,3,4],"cost":[3,4,3]},-1)],["Why skip every station from start through failure?","All intermediate prefixes from start were nonnegative, so beginning later cannot improve the failed cumulative balance."])

add(678,"Check whether a bracket string can be valid when each * can represent (, ) or empty.",{"s":"(*))"},True,
["A prefix cannot have more closers than openers.","Star may be unused."],
"Branch into all three star meanings while tracking balance; reject negative prefixes.",
"Track minimum and maximum possible unmatched openers. Update range for each symbol, clamp minimum to zero, reject if maximum negative.",
"O(3^n) time, O(n) recursion.","O(n) time, O(1) space.",
'''
def checkValidString(s):
    def visit(index,balance):
        if balance<0:return False
        if index==len(s):return balance==0
        choices=(1,) if s[index]=="(" else (-1,) if s[index]==")" else (-1,0,1)
        return any(visit(index+1,balance+delta) for delta in choices)
    return visit(0,0)
''','''
def checkValidString(s):
    low=high=0
    for index,char in enumerate(s):
        if char=="(":
            low+=1;high+=1
        elif char==")":
            low-=1;high-=1
        else:
            low-=1;high+=1
        if high<0:return False
        low=max(0,low)
    return low==0
''',[({"s":"(*)"},True),({"s":")*"},False)],["Why clamp low to zero?","Negative unmatched-opener counts are invalid, but a larger feasible count in the range may still exist."])

add(763,"Partition a string into as many parts as possible so each letter appears in only one part.",{"s":"ababcbacadefegdehijhklij"},[9,7,8],
["Parts are contiguous.","Every occurrence of a letter must stay in one part."],
"From each new part start, repeatedly extend its end to the last occurrence of every letter encountered.",
"Precompute last indices in a map. Scan once, extend the current boundary and cut as soon as current index equals it.",
"O(n²) time if last occurrence is repeatedly scanned, O(1) auxiliary excluding result.","O(n) time, O(U) map, U distinct letters.",
'''
def partitionLabels(s):
    answer=[]
    start=0
    while start<len(s):
        end=s.rfind(s[start])
        index=start
        while index<=end:
            end=max(end,s.rfind(s[index]))
            index+=1
        answer.append(end-start+1)
        start=end+1
    return answer
''','''
def partitionLabels(s):
    last={char:index for index,char in enumerate(s)}
    start=end=0
    answer=[]
    for index,char in enumerate(s):
        end=max(end,last[char])
        if index==end:
            answer.append(end-start+1)
            start=index+1
    return answer
''',[({"s":"eccbbbbdec"},[10]),({"s":"abc"},[1,1,1])],["Why cut immediately at the farthest required endpoint?","All letters encountered in the part are fully contained, so an earlier safe cut is impossible and delaying reduces part count."])

add(1268,"Suggest up to three lexicographically smallest products for each prefix of the search word.",{"products":["mobile","mouse","moneypot","monitor","mousepad"],"searchWord":"mouse"},[["mobile","moneypot","monitor"],["mobile","moneypot","monitor"],["mouse","mousepad"],["mouse","mousepad"],["mouse","mousepad"]],
["No matches produces an empty suggestion list.","Each longer prefix has a subset of earlier matches."],
"Scan all products for each prefix, sort matching names and choose three.",
"Sort products once. Maintain left/right boundaries of matching products, shrinking both ends as the prefix grows; read first three remaining.",
"O(L·N·L+L·N log N) loose time, O(N) storage; L search length.","O(N log N+NL+L) time ignoring string comparison cost, O(N) sorted storage.",
'''
def suggestedProducts(products,searchWord):
    answer=[]
    for length in range(1,len(searchWord)+1):
        prefix=searchWord[:length]
        matches=sorted(product for product in products if product.startswith(prefix))
        answer.append(matches[:3])
    return answer
''','''
def suggestedProducts(products,searchWord):
    products=sorted(products)
    left,right=0,len(products)-1
    answer=[]
    for index,char in enumerate(searchWord):
        while left<=right and (len(products[left])<=index or products[left][index]!=char):
            left+=1
        while left<=right and (len(products[right])<=index or products[right][index]!=char):
            right-=1
        answer.append(products[left:min(left+3,right+1)])
    return answer
''',[({"products":["havana"],"searchWord":"havana"},[["havana"]]*6)],["Why do matching products form a contiguous interval?","Lexicographic order groups all strings sharing a common prefix together."])

add(402,"Remove exactly k digits to obtain the smallest possible integer string, without leading zeros.",{"num":"1432219","k":3},"1219",
["Removing all digits returns 0.","Leading zeros must be stripped."],
"Enumerate all kept index combinations of length n−k and compare resulting numbers.",
"Maintain an increasing digit stack; while current digit is smaller than top and removals remain, pop top. Spend leftover removals from the end.",
"O(C(n,k)·n) time, O(n) temporary space.","O(n) time, O(n) stack.",
'''
def removeKdigits(num,k):
    from itertools import combinations
    best=None
    for indices in combinations(range(len(num)),len(num)-k):
        candidate="".join(num[i] for i in indices)
        if best is None or candidate<best:best=candidate
    return best.lstrip("0") or "0"
''','''
def removeKdigits(num,k):
    stack=[]
    for index,char in enumerate(num):
        while k and stack and stack[-1]>char:
            stack.pop()
            k-=1
        stack.append(char)
    if k:stack=stack[:-k]
    return "".join(stack).lstrip("0") or "0"
''',[({"num":"10200","k":1},"200"),({"num":"10","k":2},"0")],["Why remove a larger previous digit before a smaller current digit?","The first differing digit is decisive for equal-length digit strings, so improving the earliest possible position minimizes the number."])

add(907,"Return the sum of minimum values of every nonempty contiguous subarray modulo 10^9+7.",{"arr":[3,1,2,4]},17,
["Duplicates require consistent tie-breaking.","Each subarray contributes one minimum value."],
"Enumerate all start/end pairs and maintain the minimum for each expanding interval.",
"Use a monotonic stack to find previous strictly smaller and next smaller-or-equal boundaries. Each value contributes arr[i] times its allowable left and right endpoint counts.",
"O(n²) time, O(1) space.","O(n) time, O(n) stack.",
'''
def sumSubarrayMins(arr):
    total=0
    for left in range(len(arr)):
        minimum=float("inf")
        for right in range(left,len(arr)):
            minimum=min(minimum,arr[right])
            total+=minimum
    return total%1000000007
''','''
def sumSubarrayMins(arr):
    stack=[]
    total=0
    n=len(arr)
    for right in range(n+1):
        while stack and (right==n or arr[stack[-1]]>=arr[right]):
            index=stack.pop()
            left=stack[-1] if stack else -1
            total+=arr[index]*(index-left)*(right-index)
        if right<n:stack.append(right)
    return total%1000000007
''',[({"arr":[11,81,94,43,3]},444),({"arr":[2,2]},6)],["Why use asymmetric strictness at boundaries?","Equal minima need a unique owner; one side including equality and the other excluding it prevents double counting."])

add(1143,"Find the length of the longest common subsequence of two strings.",{"text1":"abcde","text2":"ace"},3,
["Characters must preserve order but need not be contiguous.","An empty string shares no subsequence."],
"Recursively compare next letters, matching equal letters or skipping one side.",
"Use DP over prefix lengths; equal final letters extend diagonal by one, otherwise take max of neighboring prefix states.",
"O(2^(m+n)) loose time, O(m+n) recursion.","O(mn) time and space.",
'''
def longestCommonSubsequence(text1,text2):
    def visit(i,j):
        if i==len(text1) or j==len(text2):return 0
        if text1[i]==text2[j]:return 1+visit(i+1,j+1)
        return max(visit(i+1,j),visit(i,j+1))
    return visit(0,0)
''','''
def longestCommonSubsequence(text1,text2):
    m,n=len(text1),len(text2)
    dp=[[0]*(n+1) for _ in range(m+1)]
    for row in range(1,m+1):
        for col in range(1,n+1):
            if text1[row-1]==text2[col-1]:
                dp[row][col]=1+dp[row-1][col-1]
            else:
                dp[row][col]=max(dp[row-1][col],dp[row][col-1])
    return dp[m][n]
''',[({"text1":"abc","text2":"def"},0),({"text1":"abc","text2":"abc"},3)],["Why max rather than sum on a mismatch?","The objective is one longest valid subsequence; the two skip options may overlap."])

add(10,"Check full-string matching against a regex containing literal letters, dot and star.",{"s":"aab","p":"c*a*b"},True,
["Dot matches any single character.","Star repeats the immediately preceding atom zero or more times.","The whole string must match."],
"Recursively try skipping a star group or consuming one matching character while retaining the group.",
"Use suffix DP for string index and pattern index. Matching atom consumes one character; star combines skip-group and repeated-consume states.",
"O(2^(m+n)) loose time, O(m+n) recursion.","O(mn) time and space.",
'''
def isMatch(s,p):
    def visit(i,j):
        if j==len(p):return i==len(s)
        first=i<len(s) and p[j] in (s[i],".")
        if j+1<len(p) and p[j+1]=="*":
            return visit(i,j+2) or (first and visit(i+1,j))
        return first and visit(i+1,j+1)
    return visit(0,0)
''','''
def isMatch(s,p):
    m,n=len(s),len(p)
    dp=[[False]*(n+1) for _ in range(m+1)]
    dp[m][n]=True
    for i in range(m,-1,-1):
        for j in range(n-1,-1,-1):
            first=i<m and p[j] in (s[i],".")
            if j+1<n and p[j+1]=="*":
                dp[i][j]=dp[i][j+2] or (first and dp[i+1][j])
            else:
                dp[i][j]=first and dp[i+1][j+1]
    return dp[0][0]
''',[({"s":"mississippi","p":"mis*is*p*."},False),({"s":"ab","p":".*"},True)],["Why does consuming a star match keep pattern index j?","The same repeated atom may match additional characters; skipping it remains a separate option."])

add(115,"Count distinct subsequences of s equal to t.",{"s":"rabbbit","t":"rabbit"},3,
["Identical letters at distinct positions count as different selections.","Empty target has one subsequence."],
"Recursively skip or consume each source character if it matches next target character.",
"Use prefix DP: every source character can be skipped, and matching letters add counts from the previous shorter target prefix.",
"O(2^m) time, O(m) recursion.","O(mn) time and space; m,n string lengths.",
'''
def numDistinct(s,t):
    def visit(i,j):
        if j==len(t):return 1
        if i==len(s):return 0
        count=visit(i+1,j)
        if s[i]==t[j]:count+=visit(i+1,j+1)
        return count
    return visit(0,0)
''','''
def numDistinct(s,t):
    m,n=len(s),len(t)
    dp=[[0]*(n+1) for _ in range(m+1)]
    for row in range(m+1):dp[row][0]=1
    for row in range(1,m+1):
        for col in range(1,n+1):
            dp[row][col]=dp[row-1][col]
            if s[row-1]==t[col-1]:
                dp[row][col]+=dp[row-1][col-1]
    return dp[m][n]
''',[({"s":"babgbag","t":"bag"},5),({"s":"a","t":"aa"},0)],["Why add skipping and matching cases?","These selections are disjoint according to whether the current source index is used."])

add(212,"Find all dictionary words that can be formed by four-neighbor board paths without reusing cells.",{"board":[["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]],"words":["oath","pea","eat","rain"]},["eat","oath"],
["Each board path uses each cell at most once.","Return each matched word once."],
"For every word, perform a separate board DFS with prefix matching.",
"Build a trie of all words and search board paths once, pruning missing prefixes and removing terminal markers after finding words.",
"O(W·RC·4^L) loose time, O(L) stack per word.","O(S+RC·4^L) loose time, O(S+L) trie/path; S total word characters, W words, L maximum length.",
'''
def findWords(board,words):
    rows,cols=len(board),len(board[0])
    answer=[]
    for word in words:
        used=set()
        def visit(row,col,index):
            if not (0<=row<rows and 0<=col<cols) or (row,col) in used or board[row][col]!=word[index]:return False
            if index==len(word)-1:return True
            used.add((row,col))
            found=any(visit(r,c,index+1) for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)))
            used.remove((row,col))
            return found
        if any(visit(row,col,0) for row in range(rows) for col in range(cols)):
            answer.append(word)
    return sorted(answer)
''','''
def findWords(board,words):
    root={}
    for word in words:
        node=root
        for char in word:node=node.setdefault(char,{})
        node["#"]=word
    rows,cols=len(board),len(board[0])
    answer=[]
    used=set()
    def visit(row,col,node):
        if not (0<=row<rows and 0<=col<cols) or (row,col) in used:return
        char=board[row][col]
        if char not in node:return
        child=node[char]
        if "#" in child:answer.append(child.pop("#"))
        used.add((row,col))
        for r,c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1)):
            visit(r,c,child)
        used.remove((row,col))
    for row in range(rows):
        for col in range(cols):visit(row,col,root)
    return sorted(answer)
''',[({"board":[["a","b"],["c","d"]],"words":["ab","ac","abd","aaa"]},["ab","abd","ac"])],["Why use a trie rather than rerun DFS for each word?","Words sharing a prefix share the same grid exploration until their trie paths diverge."])

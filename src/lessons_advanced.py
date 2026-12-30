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

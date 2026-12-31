from lessons import add

add(70,"Count ways to climb n stairs by taking one or two steps at a time.",{"n":5},8,
["Order matters.","One stair has one route."],
"Recursively branch into the final one-step and two-step choices.",
"The last move to a step is either one step or two. So the ways to reach it are the ways for the previous step plus the ways for the one before. Only those two counts are kept.",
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
''',[({"n":1},1),({"n":2},2)],["Why add the two counts?","Every route ends with a one-step or a two-step move, and no route ends with both."])

add(62,"Count paths from the top-left to bottom-right of an m×n grid moving only right or down.",{"m":3,"n":7},28,
["A single row or column has one path.","No obstacles."],
"Recursively enumerate right/down choices.",
"A cell can be entered only from above or from the left, so its number of paths is the sum of those two cells. The first row and column are all 1. One row is enough, because it is updated in place.",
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
"Each cell holds the fewest edits between the start of one word and the start of the other. If the letters match, copy the diagonal cell. Otherwise take the smallest of the three neighbors and add one.",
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
"Work from the end of the string. The ways from a position are the ways after using one digit, plus the ways after using two digits when they form 10 to 26. A 0 cannot start a letter.",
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
''',[({"s":"06"},0),({"s":"10"},1)],["Why dp[n]=1?","When every digit is used, exactly one decoding has been completed."])

add(139,"Check whether a string can be segmented into dictionary words, allowing reuse.",{"s":"leetcode","wordDict":["leet","code"]},True,
["Matching words may share prefixes.","Words can be reused."],
"Try every possible dictionary prefix and recurse on the remainder.",
"Mark the positions where a split can end, starting with position 0. From each marked position, every dictionary word that fits there marks a new position. The answer is whether the end is marked.",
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
''',[({"s":"catsandog","wordDict":["cats","dog","sand","and","cat"]},False),({"s":"appleapple","wordDict":["apple"]},True)],["Why save only positions and not the full splits?","The rest of the string depends only on where we are, not on how we got there."])

add(198,"Maximize stolen money without selecting adjacent houses.",{"nums":[2,7,9,3,1]},12,
["Skipping all houses is allowed.","A single house can be robbed."],
"Branch between robbing each house and skipping it, recursively maximizing the remaining suffix.",
"Keep the best totals for the last two houses. For each house, choose the larger: skip it and keep the previous best, or rob it and add the best from two houses back.",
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
''',[({"nums":[1,2,3,1]},4),({"nums":[5]},5)],["Why use two_back for robbery?","Robbing this house rules out the house right before it."])

add(300,"Find the length of the longest strictly increasing subsequence.",{"nums":[10,9,2,5,3,7,101,18]},4,
["Subsequence preserves original order but may skip values.","Equal values cannot extend a strictly increasing sequence."],
"Use DP: for every endpoint compare all earlier smaller values and extend their best sequence.",
"For each length, keep the smallest last value of an increasing subsequence of that length. Each new number replaces the first last value that is not smaller, or is added at the end.",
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
"Find the fewest coins for every amount from 1 up. For each amount, try each coin as the last one and add 1 to the answer for what is left.",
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
''',[({"coins":[2],"amount":3},-1),({"coins":[1],"amount":0},0)],["Why isn't greedy largest coin always correct?","Taking the largest coin first can leave a remainder that needs many small coins. DP tries every coin as the last one."])

add(416,"Check whether the array can be split into two subsets with equal sums.",{"nums":[1,5,11,5]},True,
["Odd total sum is impossible.","Each element can be used once."],
"Enumerate all index subsets; check whether any sums to half the total.",
"Half of the total is the target. Mark which sums can be made, adding one number at a time. Go through the sums from high to low so a number is not used twice.",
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
''',[({"nums":[1,2,3,5]},False),({"nums":[2,2]},True)],["Why go through the sums from high to low?","The smaller sum we read must not include this number yet; otherwise it would be used twice."])

add(494,"Count assignments of plus/minus signs to all nums so the final sum equals target.",{"nums":[1,1,1,1,1],"target":3},5,
["Zeros double choices without changing sum.","Different sign assignments count separately."],
"Recursively branch into plus and minus for each element.",
"Keep a map from each sum to the number of ways to reach it. Each new number sends every sum to two new sums, one with plus and one with minus, and carries the ways along.",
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
''',[({"nums":[0,0,1],"target":1},4),({"nums":[1],"target":2},0)],["Why use counts instead of a set?","Several choices of signs can reach the same sum, and each of them must be counted."])

add(516,"Find the length of the longest palindromic subsequence.",{"s":"bbbab"},4,
["A single letter is always palindromic.","Subsequence does not require adjacent characters."],
"Recursively compare endpoints: matching endpoints contribute two; otherwise explore dropping either endpoint.",
"Solve short pieces of the string first. If the two ends match, take 2 plus the answer for the inside. Otherwise drop one end and keep the better answer.",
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
''',[({"s":"cbbd"},2),({"s":"a"},1)],["Why fill left from right to left?","A piece needs the answers of pieces that start one place later, so those must be ready first."])

add(55,"Determine whether the last index is reachable using each value as maximum jump length.",{"nums":[2,3,1,1,4]},True,
["A zero may block further movement.","A one-element array is already at the goal."],
"Recursively try every possible forward jump.",
"Go left to right and remember the farthest index that can be reached. If an index lies beyond it, that index and the end cannot be reached.",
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
"Add every rise from one day to the next and ignore every fall. A long climb is just the sum of its daily rises.",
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
''',[({"prices":[1,2,3,4,5]},4),({"prices":[7,6,4,3,1]},0)],["Why can positive adjacent gains be added?","The daily rises between a low and a high add up to exactly the high price minus the low price."])

add(621,"Find minimum CPU intervals to execute tasks with cooldown n between identical tasks.",{"tasks":["A","A","A","B","B","B"],"n":2},8,
["Different task types may run consecutively.","Idle intervals may be required."],
"Simulate scheduling with remaining counts and next-available times, choosing the available task with greatest remaining count.",
"The most frequent task sets the frame. If it appears f times, there are f−1 groups of n+1 slots, plus one final slot for each task that also appears f times. The answer is never less than the number of tasks.",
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
"Store words letter by letter in nested maps, so words with the same start share a path. Mark the place where a full word ends.",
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
''',[({"operations":[["search","a"],["insert","a"],["startsWith","a"],["search","a"]]},[False,None,True,True])],["Why mark where a word ends?","A path such as app can exist because apple was inserted, even if app was never inserted."])

add(739,"For every daily temperature return days until a strictly warmer future day, or zero.",{"temperatures":[73,74,75,71,69,72,76,73]},[1,1,4,2,1,1,0,0],
["Equal temperatures do not count.","Days with no warmer future return zero."],
"Scan future days for each starting day until finding the first warmer value.",
"Keep a stack of days still waiting for a warmer day. When a warmer day comes, it answers every colder day on top of the stack, and those days are removed.",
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

add(253,"Find the fewest meeting rooms needed for all meetings. A meeting that ends at 10 frees its room for one that starts at 10.",{"intervals":[[0,30],[5,10],[15,20]]},2,
["A room is reusable when a meeting starts exactly at previous end.","Zero meetings need zero rooms."],
"Sort meetings by start; scan the room end-time list for a room that can be reused, or allocate another.",
"Sort the start times and the end times. At each start, first free the rooms whose meetings have ended, then take one room. The largest number of rooms in use is the answer.",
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
''',[({"intervals":[[7,10],[2,4]]},1),({"intervals":[]},0)],["Why free rooms before giving one to a meeting that starts at the same time?","A meeting that ends at 10 no longer needs its room at 10, so a meeting starting at 10 can use it."])

add(84,"Find largest rectangular area within a histogram of unit-width bars.",{"heights":[2,1,5,6,2,3]},10,
["Rectangle height is limited by the shortest bar it spans.","Zero-height bars split candidates."],
"Enumerate every interval and track its minimum height, calculating width times minimum.",
"Keep a stack of bars with rising heights. When a shorter bar comes, each taller bar on the stack cannot extend further, so remove it and measure its rectangle. An extra bar of height 0 at the end clears the stack.",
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
''',[({"heights":[2,4]},4),({"heights":[0]},0)],["Why compute width after popping?","The current bar is the first shorter one on the right. After the pop, the new top is the nearest bar on the left that stops the rectangle."])

add(239,"Return the maximum of every contiguous window of length k.",{"nums":[1,3,-1,-3,5,3,6,7],"k":3},[3,3,5,5,6,7],
["k=1 returns input values.","Indices distinguish duplicates."],
"Scan all k values of every window to find its maximum.",
"Keep the positions of values that can still become the maximum, largest first. Remove the front when it leaves the window. Remove smaller values from the back before adding the new one.",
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
''',[({"nums":[1],"k":1},[1]),({"nums":[4,4,1],"k":2},[4,4])],["Why discard smaller back indices?","The newer value is larger and stays in the window longer, so the smaller one can never be the maximum again."])

add(496,"For each nums1 value, find its first greater value to the right in nums2, or -1.",{"nums1":[4,1,2],"nums2":[1,3,4,2]},[-1,3,-1],
["Values are distinct.","nums1 is a subset of nums2."],
"Find each requested value in nums2, scan its suffix for first greater value.",
"Keep a stack of values still waiting for something larger. A new larger value answers every smaller one on top. Save the answers in a map.",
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
''',[({"nums1":[2,4],"nums2":[1,2,3,4]},[3,-1])],["Why can an answered value leave the stack?","The first bigger arrival is the nearest greater value; later arrivals cannot be nearer."])

add(435,"Remove the fewest intervals so remaining intervals never overlap.",{"intervals":[[1,2],[2,3],[3,4],[1,3]]},1,
["Touching endpoints are allowed.","Choose the maximum number of compatible intervals."],
"Enumerate retained subsets, sort by start and verify adjacent compatibility.",
"Sort by end time. Keep an interval when it starts at or after the end of the last kept one; otherwise remove it.",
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
''',[({"intervals":[[1,2],[1,2],[1,2]]},2),({"intervals":[[1,2],[2,3]]},0)],["Why choose the one that ends first?","It leaves the most room for the intervals that follow, so it can never be a worse choice."])

add(503,"Find each element's next strictly greater value in a circular array.",{"nums":[1,2,1]},[2,-1,2],
["Wrap around once.","The same index cannot count as a greater answer."],
"Scan up to n−1 following circular positions for every index.",
"Walk around the circle twice. Keep a stack of positions still waiting for a larger value, and add positions only in the first round.",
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
''',[({"nums":[1,2,3,4,3]},[2,3,4,-1,4]),({"nums":[2]},[-1])],["Why add positions only in the first round?","The second round only finds answers for positions already waiting. Adding them again would do nothing new."])

add(63,"Count right/down paths from the top-left to bottom-right while avoiding obstacle cells.",{"obstacleGrid":[[0,0,0],[0,1,0],[0,0,0]]},2,
["Blocked start or destination yields zero.","An obstacle contributes no paths."],
"Recursively explore right/down paths, returning zero at blocked or out-of-range cells.",
"Each open cell gets the paths from above plus the paths from the left. A blocked cell stays at 0.",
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
"The cheapest way into a cell is its own cost plus the cheaper of the cell above and the cell to the left.",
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
''',[({"grid":[[1,2,3],[4,5,6]]},12),({"grid":[[5]]},5)],["Why treat a missing neighbor as infinity?","It is then never the cheaper choice, so the edge cells need no special rule."])

add(213,"Maximize money robbed from circular houses, where first and last are also adjacent.",{"nums":[2,3,2]},3,
["One house is a special case.","First and last cannot both be selected."],
"Enumerate subsets and reject any selected adjacent pair, including circular adjacency.",
"The first and last house are neighbors, so a plan leaves out at least one of them. Solve the row without the last house and the row without the first, and take the better.",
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
''',[({"nums":[1,2,3,1]},4),({"nums":[1]},1)],["Why are two cases sufficient?","Every allowed plan leaves out the first house or the last house, so one of the two rows contains it."])

add(279,"Find the fewest perfect squares whose sum equals n.",{"n":12},3,
["Squares may repeat.","1 is always available."],
"Recursively subtract each possible perfect square and return minimum remaining term count.",
"Solve every total from 1 up. For each total, try every square that fits and take one plus the answer for the rest.",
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
''',[({"n":13},2),({"n":1},1)],["Why initialize dp[i]=i?","Using only the square 1 always works, so i is a safe starting answer."])

add(309,"Maximize stock profit with unlimited transactions and a one-day cooldown after selling.",{"prices":[1,2,3,0,2]},3,
["Cannot buy on the day after selling.","May choose no transactions."],
"Branch recursively each day, tracking whether a share is held and skipping the cooldown day after selling.",
"At the end of each day only three cases matter: holding, just sold, or resting. Keep the best money for each. Buying is allowed only from resting.",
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
''',[({"prices":[1]},0),({"prices":[2,1,4]},3)],["Why can we buy only from resting?","The day after a sale is a rest day, so a purchase cannot follow a sale directly."])

add(518,"Count combinations of unlimited coin denominations summing to amount.",{"amount":5,"coins":[1,2,5]},4,
["Order of selected coins does not matter.","Amount zero has one empty combination."],
"Recursively decide how many copies of each denomination to use, then move to the next denomination.",
"Add one kind of coin at a time. For each amount, add the ways to pay the amount without that coin.",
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
''',[({"amount":3,"coins":[2]},0),({"amount":0,"coins":[1]},1)],["Why handle one coin after the other?","Each combination is then built in one fixed coin order, so 1 + 2 and 2 + 1 are not both counted."])

add(45,"Find the fewest jumps needed to reach the last array index; reachability is guaranteed.",{"nums":[2,3,1,1,4]},2,
["The jump length is at most nums[i], not exactly it.","One-element array needs zero jumps."],
"Recursively try all forward jump lengths and minimize total jumps.",
"Think in stretches: all positions reachable with one jump, then with two, and so on. While scanning a stretch, note the farthest position it can reach. At its end, count one jump.",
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
''',[({"nums":[2,3,0,1,4]},2),({"nums":[0]},0)],["Why not jump immediately to the farthest index?","A nearer landing place may allow a longer next jump, so check every position in the stretch."])

add(134,"Return the starting gas station index for a complete circular trip, or -1.",{"gas":[1,2,3,4,5],"cost":[3,4,5,1,2]},3,
["More total cost than total gas makes any trip impossible.","A valid start is unique if it exists."],
"Try every starting station, simulating up to n steps and rejecting starts when fuel goes negative.",
"Keep a running tank. When it drops below zero, no station since the start can work, so start again after this one. If the total gas covers the total cost, that start is the answer.",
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
''',[({"gas":[2,3,4],"cost":[3,4,3]},-1)],["Why skip every station from the start to the failure?","We reached each of them with zero or more gas. Starting there with an empty tank would fail at the same place or earlier."])

add(678,"Check whether a bracket string can be valid when each * can represent (, ) or empty.",{"s":"(*))"},True,
["A prefix cannot have more closers than openers.","Star may be unused."],
"Branch into all three star meanings while tracking balance; reject negative prefixes.",
"Keep the fewest and the most brackets that could be open. An opening bracket raises both, a closing one lowers both, and a star widens the range.",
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
''',[({"s":"(*)"},True),({"s":")*"},False)],["Why keep the lower number at zero or above?","A negative number of open brackets is not allowed, but a larger number in the range may still work."])

add(763,"Partition a string into as many parts as possible so each letter appears in only one part.",{"s":"ababcbacadefegdehijhklij"},[9,7,8],
["Parts are contiguous.","Every occurrence of a letter must stay in one part."],
"From each new part start, repeatedly extend its end to the last occurrence of every letter encountered.",
"Note the last position of every letter. Extend the current part to the last position of each letter in it, and cut when that end is reached.",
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
''',[({"s":"eccbbbbdec"},[10]),({"s":"abc"},[1,1,1])],["Why cut as soon as the end is reached?","No letter in the part appears later, so the cut is safe. Waiting longer would only give fewer parts."])

add(1268,"Suggest up to three lexicographically smallest products for each prefix of the search word.",{"products":["mobile","mouse","moneypot","monitor","mousepad"],"searchWord":"mouse"},[["mobile","moneypot","monitor"],["mobile","moneypot","monitor"],["mouse","mousepad"],["mouse","mousepad"],["mouse","mousepad"]],
["No matches produces an empty suggestion list.","Each longer prefix has a subset of earlier matches."],
"Scan all products for each prefix, sort matching names and choose three.",
"Sort the products. All products with the same beginning then stand next to each other. Move the two ends inward as letters are typed and read the first three.",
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
''',[({"products":["havana"],"searchWord":"havana"},[["havana"]]*6)],["Why do matching products stand next to each other?","Alphabetical order keeps words with the same beginning together."])

add(402,"Remove exactly k digits to obtain the smallest possible integer string, without leading zeros.",{"num":"1432219","k":3},"1219",
["Removing all digits returns 0.","Leading zeros must be stripped."],
"Enumerate all kept index combinations of length n−k and compare resulting numbers.",
"Keep digits on a stack. When a smaller digit arrives, remove the larger ones before it while removals are left. Use any leftover removals at the end.",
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
''',[({"num":"10200","k":1},"200"),({"num":"10","k":2},"0")],["Why remove a larger previous digit before a smaller current digit?","For numbers of the same length, the first digit that differs decides. So make the early digits as small as possible."])

add(907,"Return the sum of minimum values of every nonempty contiguous subarray modulo 10^9+7.",{"arr":[3,1,2,4]},17,
["Duplicates require consistent tie-breaking.","Each subarray contributes one minimum value."],
"Enumerate all start/end pairs and maintain the minimum for each expanding interval.",
"For each value, count the subarrays where it is the minimum: how far it can reach left times how far it can reach right. A stack finds both limits. Add value times count.",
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
''',[({"arr":[11,81,94,43,3]},444),({"arr":[2,2]},6)],["Why stop at an equal value on one side only?","With equal minimums, each subarray must be counted for exactly one of them."])

add(1143,"Find the length of the longest common subsequence of two strings.",{"text1":"abcde","text2":"ace"},3,
["Characters must preserve order but need not be contiguous.","An empty string shares no subsequence."],
"Recursively compare next letters, matching equal letters or skipping one side.",
"Compare two beginnings by their last letters. If they match, take the diagonal answer plus one. Otherwise take the better of dropping one letter from either string.",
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
''',[({"text1":"abc","text2":"def"},0),({"text1":"abc","text2":"abc"},3)],["Why take the larger and not the sum when letters differ?","We want one longest common subsequence, not the number of them."])

add(10,"Check full-string matching against a regex containing literal letters, dot and star.",{"s":"aab","p":"c*a*b"},True,
["Dot matches any single character.","Star repeats the immediately preceding atom zero or more times.","The whole string must match."],
"Recursively try skipping a star group or consuming one matching character while retaining the group.",
"For each place in the text and the pattern, note whether the rest matches. A star either skips its letter completely, or uses it once and stays for more.",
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
''',[({"s":"mississippi","p":"mis*is*p*."},False),({"s":"ab","p":".*"},True)],["Why stay on the same pattern place after a star matches?","The star may match the same letter again."])

add(115,"Count distinct subsequences of s equal to t.",{"s":"rabbbit","t":"rabbit"},3,
["Identical letters at distinct positions count as different selections.","Empty target has one subsequence."],
"Recursively skip or consume each source character if it matches next target character.",
"Each letter of the text can be skipped. If it equals the target letter, it can also be used, so add the ways for one target letter less.",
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
''',[({"s":"babgbag","t":"bag"},5),({"s":"a","t":"aa"},0)],["Why add the two cases?","Each way either uses this letter or skips it, never both."])

add(212,"Find all dictionary words that can be formed by four-neighbor board paths without reusing cells.",{"board":[["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]],"words":["oath","pea","eat","rain"]},["eat","oath"],
["Each board path uses each cell at most once.","Return each matched word once."],
"For every word, perform a separate board DFS with prefix matching.",
"Put all words into one letter tree and walk the board along it. Stop when no word continues with the next letter.",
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
''',[({"board":[["a","b"],["c","d"]],"words":["ab","ac","abd","aaa"]},["ab","abd","ac"])],["Why use one letter tree instead of a search for each word?","Words with the same beginning share that part of the walk."])

add(455,"Maximize the number of satisfied children by assigning each cookie to at most one child whose greed it meets.",{"g":[1,2,3],"s":[1,1]},1,
["Each child uses at most one cookie.","A cookie must be at least the child's greed."],
"Repeatedly find the least greedy unserved child and scan remaining cookies for the smallest adequate cookie.",
"Sort the children and the cookies. Give each child, starting with the least greedy, the smallest cookie that is big enough.",
"O(mn+n²) loose scan time, O(m+n) storage.","O(m log m+n log n) time, O(m+n) sorted storage.",
'''
def findContentChildren(g,s):
    greed=sorted(g)
    available=s[:]
    count=0
    for child in greed:
        choices=[index for index,value in enumerate(available) if value>=child]
        if not choices:break
        index=min(choices,key=lambda i:available[i])
        available.pop(index)
        count+=1
    return count
''','''
def findContentChildren(g,s):
    greed=sorted(g)
    cookies=sorted(s)
    child=0
    for index,cookie in enumerate(cookies):
        if child<len(greed) and cookie>=greed[child]:
            child+=1
    return child
''',[({"g":[1,2],"s":[1,2,3]},2),({"g":[1],"s":[]},0)],["Why give the smallest cookie that is enough?","It keeps the bigger cookies for greedier children."])

add(452,"Find the minimum arrows that burst all closed balloon intervals.",{"points":[[10,16],[2,8],[1,6],[7,12]]},2,
["One arrow bursts all intervals containing its position.","Touching endpoints can share an arrow."],
"Repeatedly choose the smallest right endpoint, then remove every balloon containing it by scanning the whole remaining set.",
"Sort the balloons by their right end. Shoot at the right end of the first balloon that is left, and skip every balloon this arrow also hits.",
"O(n²) time, O(n) working intervals.","O(n log n) time, O(n) sorted storage.",
'''
def findMinArrowShots(points):
    remaining=points[:]
    arrows=0
    while remaining:
        arrow=min(end for start,end in remaining)
        remaining=[p for p in remaining if not p[0]<=arrow<=p[1]]
        arrows+=1
    return arrows
''','''
def findMinArrowShots(points):
    arrows=0
    arrow=-float("inf")
    for start,end in sorted(points,key=lambda p:p[1]):
        if start>arrow:
            arrow=end
            arrows+=1
    return arrows
''',[({"points":[[1,2],[2,3],[3,4],[4,5]]},2)],["Why shoot at the right end that comes first?","This balloon needs an arrow, and its right end is the place that can also hit the most later balloons."])

add(211,"Support adding words and searching patterns where dot matches any single letter.",{"operations":[["addWord","bad"],["addWord","dad"],["addWord","mad"],["search","pad"],["search","bad"],["search",".ad"],["search","b.."]]},[None,None,None,False,True,True,True],
["A dot matches exactly one character.","A complete word must match length."],
"Store words in a set and scan all candidates of matching length for wildcard queries.",
"Store the words in a letter tree. A letter follows one branch; a dot tries all branches. At the end, check the mark for a full word.",
"Add O(L), search O(NL) worst case.","Add O(L), search O(26^d·L) worst-case loose bound with d dots, O(total characters) trie.",
'''
def simulate_words(operations):
    words=set()
    results=[]
    for action,pattern in operations:
        if action=="addWord":
            words.add(pattern);results.append(None)
        else:
            results.append(any(len(word)==len(pattern) and all(a=="." or a==b for a,b in zip(pattern,word)) for word in words))
    return results
''','''
def simulate_words(operations):
    root={}
    results=[]
    def search(node,index,pattern):
        if index==len(pattern):return "#" in node
        char=pattern[index]
        if char==".":
            return any(search(child,index+1,pattern) for key,child in node.items() if key!="#")
        return char in node and search(node[char],index+1,pattern)
    for action,pattern in operations:
        if action=="addWord":
            node=root
            for char in pattern:node=node.setdefault(char,{})
            node["#"]=True
            results.append(None)
        else:results.append(search(root,0,pattern))
    return results
''',[({"operations":[["addWord","a"],["search","."],["search",".."]]},[None,True,False])],["Why does only the dot try several branches?","A letter has at most one matching branch, but a dot can stand for any of them."])

add(307,"Support point updates and inclusive range-sum queries on an integer array.",{"nums":[1,3,5],"operations":[["sumRange",0,2],["update",1,2],["sumRange",0,2]]},[9,None,8],
["An update replaces an existing value.","Range endpoints are inclusive."],
"Keep the original array, update directly and sum every queried slice.",
"Keep totals of blocks of positions. An update changes only the blocks that contain the position. A sum joins a few blocks. This is a Fenwick tree.",
"Update O(1), query O(n), O(n) storage.","Initialization O(n log n), update/query O(log n), O(n) tree.",
'''
def simulate(nums,operations):
    results=[]
    for action,left,right in operations:
        if action=="update":
            nums[left]=right;results.append(None)
        else:results.append(sum(nums[left:right+1]))
    return results
''','''
def simulate(nums,operations):
    n=len(nums)
    bit=[0]*(n+1)
    def add(index,delta):
        index+=1
        while index<=n:
            bit[index]+=delta
            index+=index&-index
    def prefix(index):
        total=0
        index+=1
        while index>0:
            total+=bit[index]
            index-=index&-index
        return total
    for index,value in enumerate(nums):add(index,value)
    results=[]
    for action,left,right in operations:
        if action=="update":
            delta=right-nums[left]
            nums[left]=right
            add(left,delta)
            results.append(None)
        else:results.append(prefix(right)-prefix(left-1))
    return results
''',[({"nums":[-2],"operations":[["sumRange",0,0],["update",0,7],["sumRange",0,0]]},[-2,None,7])],["Why add the difference in an update?","The block totals already contain the old value, so only the change is missing."])

add(729,"Accept each booking only if it does not overlap an accepted one. The end time is not included, so [10, 20] and [20, 30] do not overlap.",{"operations":[[10,20],[15,25],[20,30]]},[True,False,True],
["Touching endpoints are legal.","Rejected bookings leave calendar unchanged."],
"Scan every accepted interval for overlap before inserting new booking.",
"Keep the bookings sorted by start. Find where the new one belongs and compare it only with the booking before it and the one after it.",
"O(n²) total for n bookings, O(n) storage.","O(log n) overlap check, O(n) Python list insertion; O(n) storage. Balanced ordered maps reduce insertion to O(log n).",
'''
def simulate_calendar(operations):
    booked=[]
    results=[]
    for start,end in operations:
        allowed=all(end<=a or start>=b for a,b in booked)
        if allowed:booked.append((start,end))
        results.append(allowed)
    return results
''','''
def simulate_calendar(operations):
    from bisect import bisect_left
    booked=[]
    results=[]
    for start,end in operations:
        index=bisect_left(booked,(start,end))
        allowed=(index==0 or booked[index-1][1]<=start) and (index==len(booked) or end<=booked[index][0])
        if allowed:booked.insert(index,(start,end))
        results.append(allowed)
    return results
''',[({"operations":[[1,5],[2,3],[5,6]]},[True,False,True])],["Why are the two neighbors enough?","The bookings do not overlap and are in order, so anything farther away cannot touch the new one first."])

add(97,"Check whether s3 is an interleaving of s1 and s2 preserving internal order.",{"s1":"aabcc","s2":"dbbca","s3":"aadbbcbcac"},True,
["Lengths must add up.","Repeated letters may create multiple valid choices."],
"Recursively consume the next matching character from either source.",
"Mark whether the first i letters of s1 and the first j letters of s2 can form the first i + j letters of s3. The last letter comes from s1 or from s2.",
"O(2^(m+n)) loose time, O(m+n) stack.","O(mn) time and space.",
'''
def isInterleave(s1,s2,s3):
    if len(s1)+len(s2)!=len(s3):return False
    def visit(i,j):
        if i+j==len(s3):return True
        return (i<len(s1) and s1[i]==s3[i+j] and visit(i+1,j)) or (j<len(s2) and s2[j]==s3[i+j] and visit(i,j+1))
    return visit(0,0)
''','''
def isInterleave(s1,s2,s3):
    m,n=len(s1),len(s2)
    if m+n!=len(s3):return False
    dp=[[False]*(n+1) for _ in range(m+1)]
    dp[0][0]=True
    for row in range(m+1):
        for col in range(n+1):
            if row:
                dp[row][col]|=dp[row-1][col] and s1[row-1]==s3[row+col-1]
            if col:
                dp[row][col]|=dp[row][col-1] and s2[col-1]==s3[row+col-1]
    return dp[m][n]
''',[({"s1":"aabcc","s2":"dbbca","s3":"aadbbbaccc"},False),({"s1":"","s2":"","s3":""},True)],["Why is the letter to match at row + col − 1?","With row and col letters used, row + col letters are written, and counting starts at 0."])

add(120,"Find minimum top-to-bottom path sum in a triangle, moving to adjacent elements in next row.",{"triangle":[[2],[3,4],[6,5,7],[4,1,8,3]]},11,
["Adjacent choices are same column or column+1.","Negative values are valid."],
"Recursively try both child positions for every path.",
"Start at the bottom row. For each number above, add the cheaper of the two results below it. The top then holds the answer.",
"O(2^R) time, O(R) stack.","O(R²) time, O(R) DP space; R rows.",
'''
def minimumTotal(triangle):
    def visit(row,col):
        if row==len(triangle)-1:return triangle[row][col]
        return triangle[row][col]+min(visit(row+1,col),visit(row+1,col+1))
    return visit(0,0)
''','''
def minimumTotal(triangle):
    dp=triangle[-1][:]
    for row in range(len(triangle)-2,-1,-1):
        for col,number in enumerate(triangle[row]):
            dp[col]=number+min(dp[col],dp[col+1])
    return dp[0]
''',[({"triangle":[[-10]]},-10),({"triangle":[[1],[2,3]]},3)],["Why start at the bottom?","Each number only needs the two results directly below it."])

add(221,"Find area of largest all-ones square in a binary matrix.",{"matrix":[["1","0","1","0","0"],["1","0","1","1","1"],["1","1","1","1","1"],["1","0","0","1","0"]]},4,
["Return area, not side length.","All zeros yields zero."],
"Try each top-left and candidate side length, checking all cells in the square.",
"For each cell with a 1, find the largest square that ends there: one plus the smallest of the squares above, to the left and diagonally above-left.",
"O(RC·min(R,C)^4) loose upper bound, O(1) auxiliary.","O(RC) time and space.",
'''
def maximalSquare(matrix):
    rows,cols=len(matrix),len(matrix[0])
    best=0
    for row in range(rows):
        for col in range(cols):
            for side in range(1,min(rows-row,cols-col)+1):
                if all(matrix[r][c]=="1" for r in range(row,row+side) for c in range(col,col+side)):
                    best=max(best,side)
                else:break
    return best*best
''','''
def maximalSquare(matrix):
    rows,cols=len(matrix),len(matrix[0])
    dp=[[0]*(cols+1) for _ in range(rows+1)]
    best=0
    for row in range(1,rows+1):
        for col in range(1,cols+1):
            if matrix[row-1][col-1]=="1":
                dp[row][col]=1+min(dp[row-1][col],dp[row][col-1],dp[row-1][col-1])
                best=max(best,dp[row][col])
    return best*best
''',[({"matrix":[["0"]]},0),({"matrix":[["1","1"],["1","1"]]},4)],["Why is the diagonal neighbor needed?","The squares above and to the left can leave the far corner uncovered."])

add(377,"Count ordered sequences of positive distinct numbers summing to target.",{"nums":[1,2,3],"target":4},7,
["Different orderings count separately.","Numbers may repeat."],
"Recursively choose every next number that fits the remaining total.",
"For each total, add up the ways for total minus each number. That number is then the last one in the order.",
"O(b^T) loose branching bound, O(T) stack.","O(nT) time, O(T) space; T target.",
'''
def combinationSum4(nums,target):
    def visit(remaining):
        if remaining==0:return 1
        return sum(visit(remaining-number) for number in nums if number<=remaining)
    return visit(target)
''','''
def combinationSum4(nums,target):
    dp=[0]*(target+1)
    dp[0]=1
    for total in range(1,target+1):
        for number in nums:
            if number<=total:
                dp[total]+=dp[total-number]
    return dp[target]
''',[({"nums":[9],"target":3},0),({"nums":[1],"target":3},1)],["Why go through the totals first and the numbers inside?","Different orders count separately here, and each order has exactly one last number."])

add(474,"Find largest subset of binary strings using at most m zeros and n ones.",{"strs":["10","0001","111001","1","0"],"m":5,"n":3},4,
["Each string can be selected once.","Both capacities must fit."],
"Enumerate subsets and count total zeros and ones, retaining largest feasible cardinality.",
"For each string, update the best count for every budget of zeros and ones: skip it, or use it and add one to the count for the budget that is left.",
"O(k·2^k·L) loose time, O(k) auxiliary; k strings, L max string length.","O(kmn+kL) time, O(mn) space.",
'''
def findMaxForm(strs,m,n):
    best=0
    for mask in range(1<<len(strs)):
        chosen=[word for index,word in enumerate(strs) if mask&(1<<index)]
        zeros=sum(word.count("0") for word in chosen)
        ones=sum(word.count("1") for word in chosen)
        if zeros<=m and ones<=n:best=max(best,len(chosen))
    return best
''','''
def findMaxForm(strs,m,n):
    dp=[[0]*(n+1) for _ in range(m+1)]
    for word in strs:
        zeros=word.count("0")
        ones=len(word)-zeros
        for row in range(m,zeros-1,-1):
            for col in range(n,ones-1,-1):
                dp[row][col]=max(dp[row][col],1+dp[row-zeros][col-ones])
    return dp[m][n]
''',[({"strs":["10","0","1"],"m":1,"n":1},2)],["Why go through both budgets from high to low?","The smaller budgets must not include this string yet, or it would be used twice."])

add(376,"Find the maximum length of a subsequence with alternating positive and negative differences.",{"nums":[1,7,4,9,2,5]},6,["Equal neighbors do not count.","One element is valid."],"Enumerate subsequences and check alternating signs.","Keep two lengths: the best ending with a rise and the best ending with a fall. A rise makes the first one the second plus one, and a fall does the reverse.","O(n·2^n) time, O(n) space.","O(n) time, O(1) space.",
'''
def wiggleMaxLength(nums):
    from itertools import combinations
    best=1
    for length in range(2,len(nums)+1):
        for candidate in combinations(nums,length):
            differences=[b-a for a,b in zip(candidate,candidate[1:])]
            if all(differences) and all(a*b<0 for a,b in zip(differences,differences[1:])):
                best=length
    return best
''','''
def wiggleMaxLength(nums):
    up=down=1
    for index in range(1,len(nums)):
        if nums[index]>nums[index-1]:
            up=down+1
        elif nums[index]<nums[index-1]:
            down=up+1
    return max(up,down)
''',[({"nums":[1,1,1]},1),({"nums":[1,2,3]},2)],["Why may a later value replace the end of the same direction?","A higher top or a lower bottom leaves at least as much room for the next turn."])

add(659,"Partition a sorted array into consecutive subsequences, each of length at least three.",{"nums":[1,2,3,3,4,5]},True,["Duplicate values belong to separate sequences.","Every value must be consumed."],"Backtrack assigning each occurrence to a compatible existing sequence or a new one.","Count the numbers and go from small to large. Add a number to a run that ends just before it if there is one. Otherwise start a new run with the next two numbers.","Exponential time, O(n) recursion and sequences.","O(n) expected time and O(n) counts.",
'''
def isPossible(nums):
    groups=[]
    def visit(index):
        if index==len(nums):return all(len(g)>=3 for g in groups)
        number=nums[index]
        for group in groups:
            if group[-1]+1==number:
                group.append(number)
                if visit(index+1):return True
                group.pop()
        groups.append([number])
        if visit(index+1):return True
        groups.pop()
        return False
    return visit(0)
''','''
def isPossible(nums):
    from collections import Counter
    remaining=Counter(nums)
    ends=Counter()
    for number in nums:
        if not remaining[number]:continue
        remaining[number]-=1
        if ends[number-1]:
            ends[number-1]-=1
            ends[number]+=1
        elif remaining[number+1] and remaining[number+2]:
            remaining[number+1]-=1
            remaining[number+2]-=1
            ends[number+2]+=1
        else:return False
    return True
''',[({"nums":[1,2,3,4,4,5]},False)],["Why add to an existing run first?","It uses only this one number, while a new run also needs the next two."])

add(846,"Rearrange cards into groups of exactly groupSize consecutive values.",{"hand":[1,2,3,6,2,3,4,7,8],"groupSize":3},True,["Card multiplicity matters.","Total size must be divisible by group size."],"Repeatedly remove the smallest remaining card and its required successors from a list.","Count the copies of each value. The smallest value left must start a run, so take the next values for it as well. If one is missing, the answer is False.","O(n²) time, O(n) list.","O(n+u log u) time, O(u) counts; u distinct cards.",
'''
def isNStraightHand(hand,groupSize):
    remaining=hand[:]
    while remaining:
        start=min(remaining)
        for value in range(start,start+groupSize):
            if value not in remaining:return False
            remaining.remove(value)
    return True
''','''
def isNStraightHand(hand,groupSize):
    from collections import Counter
    if len(hand)%groupSize:return False
    counts=Counter(hand)
    for start in sorted(counts):
        copies=counts[start]
        if copies:
            for value in range(start,start+groupSize):
                if counts[value]<copies:return False
                counts[value]-=copies
    return True
''',[({"hand":[1,2,3,4,5],"groupSize":4},False)],["Why must the smallest value start a run?","No smaller card is left to stand before it."])

add(316,"Return the lexicographically smallest subsequence containing each distinct letter exactly once.",{"s":"cbacdcbc"},"acdb",["Preserve original position order.","Every distinct letter appears exactly once."],"Enumerate all length-u subsequences and retain the smallest with u unique letters.","Keep letters on a stack. Remove a larger letter on top when a smaller one arrives, but only if the larger one appears again later.","O(2^n·n) loose time, O(n) space.","O(n) time, O(u) stack and map.",
'''
def removeDuplicateLetters(s):
    from itertools import combinations
    size=len(set(s))
    best=None
    for candidate in combinations(s,size):
        if len(set(candidate))==size:
            word="".join(candidate)
            if best is None or word<best:best=word
    return best
''','''
def removeDuplicateLetters(s):
    last={char:index for index,char in enumerate(s)}
    stack=[]
    used=set()
    for index,char in enumerate(s):
        if char in used:continue
        while stack and stack[-1]>char and last[stack[-1]]>index:
            used.remove(stack.pop())
        stack.append(char)
        used.add(char)
    return "".join(stack)
''',[({"s":"bcabc"},"abc"),({"s":"aaaa"},"a")],["Why check that it appears again?","Every letter must appear once, so a letter can be removed only if it can be added later."])

add(456,"Detect indices i<j<k with nums[i]<nums[k]<nums[j].",{"nums":[3,1,4,2]},True,["Inequalities are strict.","Indices must be increasing."],"Try every ordered triple.","Read from right to left. Keep the best middle value, which has a larger value before it. A smaller value further left completes the pattern.","O(n³) time, O(1) space.","O(n) time, O(n) stack.",
'''
def find132pattern(nums):
    for i in range(len(nums)):
        for j in range(i+1,len(nums)):
            for k in range(j+1,len(nums)):
                if nums[i]<nums[k]<nums[j]:return True
    return False
''','''
def find132pattern(nums):
    stack=[]
    middle=-float("inf")
    for index in range(len(nums)-1,-1,-1):
        number=nums[index]
        if number<middle:return True
        while stack and number>stack[-1]:
            middle=stack.pop()
        stack.append(number)
    return False
''',[({"nums":[1,2,3,4]},False),({"nums":[1,1,1]},False)],["What does middle stand for?","A value that has a larger one to its left. It only needs a smaller value further left."])

add(901,"For each incoming price, count consecutive days ending today whose prices are at most today's.",{"prices":[100,80,60,70,60,75,85]},[1,1,1,2,1,4,6],["Equal prices are included.","Only contiguous preceding days count."],"Scan backwards from each price until a higher price blocks it.","Keep earlier prices on a stack together with their spans. A new price removes every price that is not higher and adds their spans to its own.","O(n²) total, O(n) history.","O(n) total amortized time, O(n) stack.",
'''
def stockSpan(prices):
    answer=[]
    for index,price in enumerate(prices):
        span=1
        while index-span>=0 and prices[index-span]<=price:
            span+=1
        answer.append(span)
    return answer
''','''
def stockSpan(prices):
    stack=[]
    answer=[]
    for price in prices:
        span=1
        while stack and stack[-1][0]<=price:
            span+=stack.pop()[1]
        stack.append((price,span))
        answer.append(span)
    return answer
''',[({"prices":[5,5,5]},[1,2,3])],["Why can a whole span be added at once?","All days in it had prices no higher than that price, which is no higher than today."])

add(123,"Maximize profit with at most two nonoverlapping stock transactions.",{"prices":[3,3,5,0,0,3,1,4]},6,["May make zero transactions.","Sell before buying again."],"Try splitting the timeline and independently test every buy-sell pair in each side.","Keep four values: the most cash after the first buy, the first sale, the second buy and the second sale. Update all four every day.","O(n³) time, O(1) extra excluding slices.","O(n) time, O(1) space.",
'''
def maxProfit(prices):
    def single(start,end):
        best=0
        for buy in range(start,end):
            for sell in range(buy+1,end):
                best=max(best,prices[sell]-prices[buy])
        return best
    best=0
    for split in range(len(prices)+1):
        best=max(best,single(0,split)+single(split,len(prices)))
    return best
''','''
def maxProfit(prices):
    buy1=buy2=-float("inf")
    sell1=sell2=0
    for price in prices:
        buy1=max(buy1,-price)
        sell1=max(sell1,buy1+price)
        buy2=max(buy2,sell1-price)
        sell2=max(sell2,buy2+price)
    return sell2
''',[({"prices":[7,6,4,3,1]},0),({"prices":[1,2,3,4,5]},4)],["Why does the second buy start from sell1?","It is paid with the profit of the first trade."])

add(329,"Find the longest strictly increasing path through four-neighbor matrix cells.",{"matrix":[[9,9,4],[6,6,8],[2,1,1]]},4,["No diagonal moves.","Strict increase prevents cycles."],"DFS from each cell, recomputing every increasing suffix.","Find the longest rising path from each cell once and store it. A neighbor’s stored answer is reused.","O(RC·4^(RC)) loose time, O(RC) stack.","O(RC) time and space.",
'''
def longestIncreasingPath(matrix):
    rows,cols=len(matrix),len(matrix[0])
    def visit(row,col):
        best=1
        for dr,dc in [(1,0),(-1,0),(0,1),(0,-1)]:
            r,c=row+dr,col+dc
            if 0<=r<rows and 0<=c<cols and matrix[r][c]>matrix[row][col]:
                best=max(best,1+visit(r,c))
        return best
    return max(visit(r,c) for r in range(rows) for c in range(cols))
''','''
def longestIncreasingPath(matrix):
    rows,cols=len(matrix),len(matrix[0])
    dp=[[0]*cols for _ in range(rows)]
    def visit(row,col):
        if dp[row][col]:return dp[row][col]
        best=1
        for dr,dc in [(1,0),(-1,0),(0,1),(0,-1)]:
            r,c=row+dr,col+dc
            if 0<=r<rows and 0<=c<cols and matrix[r][c]>matrix[row][col]:
                best=max(best,1+visit(r,c))
        dp[row][col]=best
        return best
    return max(visit(r,c) for r in range(rows) for c in range(cols))
''',[({"matrix":[[1]]},1)],["Why are visited cells not marked?","The values always rise, so a path can never come back to a cell."])

add(315,"For each number count strictly smaller values to its right.",{"nums":[5,2,6,1]},[2,1,1,0],["Equal values are not smaller.","Return counts in original order."],"Scan the suffix of every index.","Go from right to left and keep the values seen so far in blocks of the sorted order. Before adding a value, count how many seen values are smaller.","O(n²) time, O(1) working space excluding output.","O(n log n) time, O(n) space.",
'''
def countSmaller(nums):
    answer=[]
    for index,value in enumerate(nums):
        count=0
        for right in range(index+1,len(nums)):
            if nums[right]<value:count+=1
        answer.append(count)
    return answer
''','''
def countSmaller(nums):
    ranks={value:index+1 for index,value in enumerate(sorted(set(nums)))}
    bit=[0]*(len(ranks)+1)
    answer=[0]*len(nums)
    for index in range(len(nums)-1,-1,-1):
        rank=ranks[nums[index]]
        position=rank-1
        count=0
        while position:
            count+=bit[position]
            position-=position&-position
        answer[index]=count
        position=rank
        while position<len(bit):
            bit[position]+=1
            position+=position&-position
    return answer
''',[({"nums":[-1,-1]},[0,0])],["Why count only up to rank − 1?","The rank itself stands for equal values, and those are not smaller."])

add(85,"Find maximum area of an all-ones rectangle in a binary matrix.",{"matrix":[["1","0","1","0","0"],["1","0","1","1","1"],["1","1","1","1","1"],["1","0","0","1","0"]]},6,["Rectangles need not be square.","Zero breaks a vertical run."],"Enumerate opposite corners and verify every cell.","For each row, count how many 1s stand above each column. These counts are bars, so the largest rectangle in the bars gives the best one ending at this row.","O(R³C³) loose time, O(1) extra.","O(RC) time, O(C) extra.",
'''
def maximalRectangle(matrix):
    rows,cols=len(matrix),len(matrix[0])
    best=0
    for top in range(rows):
        for left in range(cols):
            for bottom in range(top,rows):
                for right in range(left,cols):
                    if all(matrix[r][c]=="1" for r in range(top,bottom+1) for c in range(left,right+1)):
                        best=max(best,(bottom-top+1)*(right-left+1))
    return best
''','''
def maximalRectangle(matrix):
    heights=[0]*len(matrix[0])
    best=0
    for row in matrix:
        for col,value in enumerate(row):
            heights[col]=heights[col]+1 if value=="1" else 0
        stack=[]
        for index,height in enumerate(heights+[0]):
            start=index
            while stack and stack[-1][1]>height:
                start,previous=stack.pop()
                best=max(best,previous*(index-start))
            stack.append((start,height))
    return best
''',[({"matrix":[["0"]]},0),({"matrix":[["1","1"]]},2)],["Why solve bars for every row?","Every rectangle has a bottom row, and the bars show how far it can reach up from there."])

add(648,"Replace each sentence word with the shortest dictionary root that is its prefix.",{"dictionary":["cat","bat","rat"],"sentence":"the cattle was rattled by the battery"},"the cat was rat by the bat",["Unmatched words stay unchanged.","Shortest matching root wins."],"Scan every root for each word.","Put the roots into a letter tree. Follow each word letter by letter and stop at the first root you reach.","O(W·D·L) time, O(output) space; W words, D roots, L max length.","O(total root + sentence characters) time and O(total root characters) trie.",
'''
def replaceWords(dictionary,sentence):
    answer=[]
    for word in sentence.split():
        matches=[root for root in dictionary if word.startswith(root)]
        answer.append(min(matches,key=len) if matches else word)
    return " ".join(answer)
''','''
def replaceWords(dictionary,sentence):
    root={}
    for word in dictionary:
        node=root
        for char in word:
            node=node.setdefault(char,{})
        node["#"]=True
    answer=[]
    for word in sentence.split():
        node=root
        prefix=""
        for char in word:
            if char not in node:break
            prefix+=char
            node=node[char]
            if "#" in node:break
        answer.append(prefix if "#" in node else word)
    return " ".join(answer)
''',[({"dictionary":["a","aa"],"sentence":"aaa b"},"a b")],["Why stop at the first root?","The walk meets shorter roots first, and the shortest one is wanted."])

add(731,"Accept each booking unless three bookings would then overlap at the same time. The end time is not included, so [10, 20] and [20, 30] do not overlap.",{"operations":[[10,20],[50,60],[10,40],[5,15],[5,10],[25,55]]},[True,True,True,False,True,True],["Rejected bookings must not change the calendar.","Touching endpoints do not overlap."],"For every proposed booking, test every pair of previous bookings for a nonempty triple intersection.","Keep all bookings and the parts that are booked twice. If a new booking touches a part booked twice, reject it.","O(n³) total, O(n) storage.","O(n²) total scanning, O(n²) loose storage bound; accepted double-booked intervals cannot overlap internally.",
'''
def simulate(operations):
    booked=[]
    results=[]
    for start,end in operations:
        allowed=True
        for i,(a,b) in enumerate(booked):
            for c,d in booked[i+1:]:
                if max(start,a,c)<min(end,b,d):allowed=False
        if allowed:booked.append((start,end))
        results.append(allowed)
    return results
''','''
def simulate(operations):
    booked=[]
    doubles=[]
    results=[]
    for start,end in operations:
        if any(max(start,a)<min(end,b) for a,b in doubles):
            results.append(False)
            continue
        for a,b in booked:
            left,right=max(start,a),min(end,b)
            if left<right:doubles.append((left,right))
        booked.append((start,end))
        results.append(True)
    return results
''',[({"operations":[[1,3],[1,3],[1,3]]},[True,True,False])],["Why keep the parts booked twice?","One more booking there would make three at the same time."])

add(343,"Split integer n into at least two positive integers to maximize product.",{"n":10},36,["Must make at least one split.","For n=2 the answer is one."],"Recursively try every first part and either keep or further split the remainder.","Find the best product for every total from small to large. For each first piece, keep the rest whole or use its saved best, whichever is larger.","O(2^n) loose time, O(n) stack.","O(n²) time, O(n) space.",
'''
def integerBreak(n):
    def visit(value):
        best=0
        for first in range(1,value):
            best=max(best,first*max(value-first,visit(value-first)))
        return best
    return visit(n)
''','''
def integerBreak(n):
    dp=[0]*(n+1)
    for value in range(2,n+1):
        for first in range(1,value):
            dp[value]=max(dp[value],first*max(value-first,dp[value-first]))
    return dp[n]
''',[({"n":2},1),({"n":3},2)],["Why compare the whole rest with its saved best?","Splitting further can make the product smaller, as with 2 or 3."])

add(368,"Return a largest subset of distinct positive integers with each pair divisible in one direction.",{"nums":[1,2,4,8]},[1,2,4,8],["Any maximum subset is valid.","Positive distinct values."],"Enumerate sorted subsets and check consecutive divisibility.","Sort the numbers. For each one, find the longest chain it can extend, and remember the number before it.","O(n·2^n) time, O(n) working space.","O(n²) time, O(n) space.",
'''
def largestDivisibleSubset(nums):
    from itertools import combinations
    best=[]
    for length in range(1,len(nums)+1):
        for candidate in combinations(sorted(nums),length):
            if all(b%a==0 for a,b in zip(candidate,candidate[1:])):
                best=list(candidate)
                break
    return best
''','''
def largestDivisibleSubset(nums):
    nums=sorted(nums)
    dp=[1]*len(nums)
    parent=[-1]*len(nums)
    for right in range(len(nums)):
        for left in range(right):
            if nums[right]%nums[left]==0 and dp[left]+1>dp[right]:
                dp[right]=dp[left]+1
                parent[right]=left
    index=max(range(len(nums)),key=lambda i:dp[i])
    answer=[]
    while index!=-1:
        answer.append(nums[index])
        index=parent[index]
    return answer[::-1]
''',[({"nums":[7]},[7]),({"nums":[3,9,27]},[3,9,27])],["Why check only the last number of a chain?","If it divides the new number, all numbers before it do too."])

add(738,"Find the greatest integer at most n whose digits never decrease.",{"n":332},299,["Zero is valid.","Repeated digits are allowed."],"Count down and test digit order.","Read the digits from right to left. If a digit is larger than the one after it, lower it by one and make everything after it 9.","O(n·d) worst-case time, O(d) space, d decimal digits.","O(d) time and space.",
'''
def monotoneIncreasingDigits(n):
    for candidate in range(n,-1,-1):
        digits=str(candidate)
        if all(a<=b for a,b in zip(digits,digits[1:])):return candidate
''','''
def monotoneIncreasingDigits(n):
    digits=list(str(n))
    boundary=len(digits)
    for index in range(len(digits)-1,0,-1):
        if digits[index-1]>digits[index]:
            digits[index-1]=str(int(digits[index-1])-1)
            boundary=index
    for index in range(boundary,len(digits)):
        digits[index]="9"
    return int("".join(digits))
''',[({"n":10},9),({"n":1234},1234)],["Why fill the rest with 9?","The number is already smaller than n, so the rest may be as large as possible."])

add(870,"Reorder nums1 to maximize positions where its value strictly exceeds nums2.",{"nums1":[2,7,11,15],"nums2":[1,10,4,11]},[2,11,7,15],["Ties do not win.","Any optimum permutation is valid."],"Try all permutations and count wins.","Take the targets from largest to smallest. If the largest value left can win, use it. If not, give away the smallest.","O(n·n!) time, O(n) recursion.","O(n log n) time, O(n) space.",
'''
def advantageCount(nums1,nums2):
    from itertools import permutations
    best=-1
    answer=[]
    for candidate in permutations(nums1):
        wins=sum(a>b for a,b in zip(candidate,nums2))
        if wins>best:
            best=wins
            answer=list(candidate)
    return answer
''','''
def advantageCount(nums1,nums2):
    values=sorted(nums1)
    order=sorted(range(len(nums2)),key=lambda i:nums2[i],reverse=True)
    left,right=0,len(values)-1
    answer=[0]*len(values)
    for index in order:
        if values[right]>nums2[index]:
            answer[index]=values[right]
            right-=1
        else:
            answer[index]=values[left]
            left+=1
    return answer
''',[({"nums1":[2],"nums2":[3]},[2])],["Why give away the smallest value?","The place is lost anyway, so keep the stronger values for the other targets."])

add(677,"Support key insertion or replacement and sums over keys sharing a prefix.",{"operations":[["insert","apple",3],["sum","ap"],["insert","app",2],["sum","ap"],["insert","apple",1],["sum","ap"]]},[None,3,None,5,None,3],["Overwriting replaces old value.","Prefix can be an entire key."],"Keep key-value map and scan all keys during queries.","Keep a letter tree in which every node stores the sum of all words below it. When a word gets a new value, add only the difference along its path.","Insert O(1) expected ignoring hashing, sum O(KL), O(total key length).","O(L) per operation, O(total key characters), L operation word length.",
'''
def simulate(operations):
    values={}
    results=[]
    for action,key,*rest in operations:
        if action=="insert":
            values[key]=rest[0]
            results.append(None)
        else:results.append(sum(value for word,value in values.items() if word.startswith(key)))
    return results
''','''
def simulate(operations):
    values={}
    root={"total":0}
    results=[]
    for action,key,*rest in operations:
        node=root
        if action=="insert":
            delta=rest[0]-values.get(key,0)
            values[key]=rest[0]
            node["total"]+=delta
            for char in key:
                node=node.setdefault(char,{"total":0})
                node["total"]+=delta
            results.append(None)
        else:
            for char in key:
                if char not in node:
                    node={"total":0}
                    break
                node=node[char]
            results.append(node["total"])
    return results
''',[({"operations":[["sum","a"],["insert","a",2],["insert","a",0],["sum","a"]]},[0,None,None,0])],["Why add only the difference?","The old value is already part of the sums."])

add(962,"Find maximum j−i with i≤j and nums[i]≤nums[j].",{"nums":[6,0,8,2,1,5]},4,["Equal values qualify.","Width may be zero."],"Try every left and right endpoint.","From left to right keep positions that hold a new smallest value. Then go from the right end and remove every position that is not larger than the current value.","O(n²) time, O(1) space.","O(n) time and space.",
'''
def maxWidthRamp(nums):
    best=0
    for left in range(len(nums)):
        for right in range(left+1,len(nums)):
            if nums[left]<=nums[right]:best=max(best,right-left)
    return best
''','''
def maxWidthRamp(nums):
    stack=[]
    for index,value in enumerate(nums):
        if not stack or value<nums[stack[-1]]:stack.append(index)
    best=0
    for right in range(len(nums)-1,-1,-1):
        while stack and nums[stack[-1]]<=nums[right]:
            left=stack.pop()
            best=max(best,right-left)
    return best
''',[({"nums":[3,2,1]},0),({"nums":[1,1]},1)],["Why keep only new smallest values as starts?","An earlier value that is no larger always gives a wider ramp."])

add(1019,"For each list node return the first later node value strictly larger, or zero.",{"head":[2,7,4,3,5]},[7,0,5,5,0],["Equal nodes do not qualify.","No greater successor yields zero."],"Walk ahead from each node until a greater one is found.","Keep the nodes that still wait for a larger value on a stack. A larger value answers all smaller ones on top.","O(n²) time, O(n) output.","O(n) time, O(n) stack and output.",
'''
def nextLargerNodes(head):
    answer=[]
    current=head
    while current:
        future=current.next
        while future and future.val<=current.val:
            future=future.next
        answer.append(future.val if future else 0)
        current=current.next
    return answer
''','''
def nextLargerNodes(head):
    stack=[]
    answer=[]
    current=head
    while current:
        index=len(answer)
        answer.append(0)
        while stack and stack[-1][1]<current.val:
            previous,_=stack.pop()
            answer[previous]=current.val
        stack.append((index,current.val))
        current=current.next
    return answer
''',[({"head":[1,1]},[0,0])],["Why is the first larger value the answer?","Everything between the waiting node and it was not larger."])

add(2104,"Sum maximum minus minimum over every contiguous subarray.",{"nums":[1,3,3]},4,["Single-element ranges are zero.","Equal values need a consistent tie rule."],"Extend each subarray while maintaining its minimum and maximum.","For each number, count the pieces in which it is the largest and those in which it is the smallest. Add and subtract the number that many times.","O(n²) time, O(1) space.","O(n) time and O(n) stack.",
'''
def subArrayRanges(nums):
    total=0
    for left in range(len(nums)):
        low=high=nums[left]
        for right in range(left,len(nums)):
            low=min(low,nums[right])
            high=max(high,nums[right])
            total+=high-low
    return total
''','''
def subArrayRanges(nums):
    def contribution(sign):
        stack=[]
        total=0
        for right in range(len(nums)+1):
            while stack and (right==len(nums) or sign*nums[stack[-1]]>sign*nums[right]):
                index=stack.pop()
                left=stack[-1] if stack else -1
                total+=nums[index]*(index-left)*(right-index)
            stack.append(right)
        return total
    return contribution(-1)-contribution(1)
''',[({"nums":[1,2,3]},4),({"nums":[-1,-1]},0)],["Why do equal numbers need care?","A piece with two equal largest values must be counted for only one of them."])

add(630,"Maximize number of courses taken by their deadlines with no overlapping study time.",{"courses":[[100,200],[200,1300],[1000,1250],[2000,3200]]},3,["Each course has duration and deadline.","Course order is free."],"Enumerate subsets, schedule each by deadline and check feasibility.","Sort the courses by deadline and take each one. If the total time passes the deadline, drop the longest course taken so far.","O(n·2^n) after sorting, O(n) space.","O(n log n) time, O(n) heap.",
'''
def scheduleCourse(courses):
    from itertools import combinations
    courses=sorted(courses,key=lambda c:c[1])
    best=0
    for size in range(1,len(courses)+1):
        for candidate in combinations(courses,size):
            time=0
            valid=True
            for duration,deadline in candidate:
                time+=duration
                if time>deadline:valid=False
            if valid:best=size;break
    return best
''','''
def scheduleCourse(courses):
    import heapq
    heap=[]
    time=0
    for duration,deadline in sorted(courses,key=lambda c:c[1]):
        heapq.heappush(heap,-duration)
        time+=duration
        if time>deadline:
            time+=heapq.heappop(heap)
    return len(heap)
''',[({"courses":[[3,2],[4,3]]},0)],["Why drop the longest course?","The number of courses drops by one either way, and this frees the most time."])

add(140,"Return all sentences formed by splitting s into dictionary words.",{"s":"catsanddog","wordDict":["cat","cats","and","sand","dog"]},["cat sand dog","cats and dog"],["Words may be reused.","Return an empty list when no split exists."],"Explore all matching word boundaries recursively.","For each position, find all sentences that can be made from there to the end, and save them for later use.","Exponential time and output, O(n) stack excluding results.","O(n² + total intermediate sentence characters) time and space, output may be exponential.",
'''
def wordBreak(s,wordDict):
    words=set(wordDict)
    answer=[]
    def visit(start,path):
        if start==len(s):
            answer.append(" ".join(path))
            return
        for end in range(start+1,len(s)+1):
            if s[start:end] in words:
                visit(end,path+[s[start:end]])
    visit(0,[])
    return answer
''','''
def wordBreak(s,wordDict):
    words=set(wordDict)
    memo={len(s):[""]}
    def visit(start):
        if start in memo:return memo[start]
        sentences=[]
        for end in range(start+1,len(s)+1):
            word=s[start:end]
            if word in words:
                for suffix in visit(end):
                    sentences.append(word+(" "+suffix if suffix else ""))
        memo[start]=sentences
        return sentences
    return visit(0)
''',[({"s":"a","wordDict":["b"]},[])],["Why save all sentences and not only yes or no?","The question asks for the sentences themselves."])

add(174,"Find the minimum initial health needed to reach the bottom-right alive, moving right or down.",{"dungeon":[[-2,-3,3],[-5,-10,1],[10,30,-5]]},7,["Health must stay at least one at every cell.","Positive rooms restore health."],"Try every path, tracking its minimum running balance.","Start at the last room. The health needed on entering a room is the smaller need of the next rooms minus the room’s value, but at least 1.","O(2^(R+C)) time, O(R+C) stack.","O(RC) time and space.",
'''
def calculateMinimumHP(dungeon):
    rows,cols=len(dungeon),len(dungeon[0])
    def visit(row,col,balance,lowest):
        balance+=dungeon[row][col]
        lowest=min(lowest,balance)
        if row==rows-1 and col==cols-1:return 1-lowest
        best=float("inf")
        if row+1<rows:best=min(best,visit(row+1,col,balance,lowest))
        if col+1<cols:best=min(best,visit(row,col+1,balance,lowest))
        return best
    return visit(0,0,0,0)
''','''
def calculateMinimumHP(dungeon):
    rows,cols=len(dungeon),len(dungeon[0])
    dp=[[float("inf")]*(cols+1) for _ in range(rows+1)]
    dp[rows][cols-1]=dp[rows-1][cols]=1
    for row in range(rows-1,-1,-1):
        for col in range(cols-1,-1,-1):
            dp[row][col]=max(1,min(dp[row+1][col],dp[row][col+1])-dungeon[row][col])
    return dp[0][0]
''',[({"dungeon":[[5]]},1),({"dungeon":[[-5]]},6)],["Why work from the end?","What a room needs depends only on what comes after it."])

add(188,"Maximize stock trading profit using at most k completed transactions.",{"k":2,"prices":[3,2,6,5,0,3]},7,["Cannot hold two shares.","Zero transactions gives zero."],"Recursively choose buy, sell or skip each day and count completed sales.","For each trade keep two numbers: the most money after buying and the most money after selling. Update them every day.","O(2^n) loose time, O(n) stack.","O(n·min(k,n)) time, O(min(k,n)) space.",
'''
def maxProfit(k,prices):
    def visit(day,left,holding):
        if day==len(prices) or left==0:return 0
        best=visit(day+1,left,holding)
        if holding:return max(best,prices[day]+visit(day+1,left-1,False))
        return max(best,-prices[day]+visit(day+1,left,True))
    return visit(0,k,False)
''','''
def maxProfit(k,prices):
    k=min(k,len(prices)//2)
    buy=[-float("inf")]*(k+1)
    sell=[0]*(k+1)
    for price in prices:
        for transaction in range(1,k+1):
            buy[transaction]=max(buy[transaction],sell[transaction-1]-price)
            sell[transaction]=max(sell[transaction],buy[transaction]+price)
    return sell[k]
''',[({"k":0,"prices":[1,3]},0),({"k":1,"prices":[3,2,1]},0)],["Why does the second purchase start from the first sale?","It is paid with the money the first trade left."])

add(312,"Burst all balloons in an order maximizing neighbor-product coins.",{"nums":[3,1,5,8]},167,["Missing neighbors count as one.","Neighbor identities change after each burst."],"Recursively try every next balloon and remove it from the remaining list.","For each gap between two walls, choose the balloon that bursts last. Add its coins to the best of the left part and the best of the right part.","O(n!·n) loose time, O(n²) recursion lists.","O(n³) time, O(n²) space.",
'''
def maxCoins(nums):
    def visit(remaining):
        best=0
        for index,value in enumerate(remaining):
            left=remaining[index-1] if index else 1
            right=remaining[index+1] if index+1<len(remaining) else 1
            best=max(best,left*value*right+visit(remaining[:index]+remaining[index+1:]))
        return best
    return visit(nums)
''','''
def maxCoins(nums):
    values=[1]+nums+[1]
    size=len(values)
    dp=[[0]*size for _ in values]
    for width in range(2,size):
        for left in range(size-width):
            right=left+width
            for last in range(left+1,right):
                dp[left][right]=max(dp[left][right],dp[left][last]+dp[last][right]+values[left]*values[last]*values[right])
    return dp[0][-1]
''',[({"nums":[1,5]},10),({"nums":[0]},0)],["Why choose the last balloon and not the first?","Until the end it separates both sides, so they do not affect each other."])

add(354,"Find maximum envelopes nesting with both width and height strictly increasing.",{"envelopes":[[5,4],[6,4],[6,7],[2,3]]},3,["No rotation.","Equal width cannot nest."],"Sort and compute pairwise longest increasing chain.","Sort by width, and for equal widths put the larger height first. Then find the longest rising sequence of heights.","O(n²) time, O(n) space.","O(n log n) time, O(n) tails.",
'''
def maxEnvelopes(envelopes):
    envelopes=sorted(envelopes)
    dp=[1]*len(envelopes)
    for right,(w,h) in enumerate(envelopes):
        for left in range(right):
            a,b=envelopes[left]
            if a<w and b<h:dp[right]=max(dp[right],dp[left]+1)
    return max(dp,default=0)
''','''
def maxEnvelopes(envelopes):
    from bisect import bisect_left
    tails=[]
    for width,height in sorted(envelopes,key=lambda e:(e[0],-e[1])):
        index=bisect_left(tails,height)
        if index==len(tails):tails.append(height)
        else:tails[index]=height
    return len(tails)
''',[({"envelopes":[[1,1],[1,2]]},1)],["Why put the larger height first for equal widths?","The heights then fall, so two envelopes of the same width cannot both be chosen."])

add(403,"Determine whether a frog can reach the last stone, first jump one and subsequent jumps k−1,k,k+1.",{"stones":[0,1,3,5,6,8,12,17]},True,["Jump lengths must be positive.","Must land on a stone."],"Recursively try legal next jumps from the current stone.","For each stone, keep the lengths of all jumps that can land on it. From each length k, try k − 1, k and k + 1.","O(3^n) loose time, O(n) stack and membership.","O(n²) time and space; at most n possible jump lengths per stone.",
'''
def canCross(stones):
    positions=set(stones)
    def visit(position,jump):
        if position==stones[-1]:return True
        for step in (jump-1,jump,jump+1):
            if step>0 and position+step in positions and visit(position+step,step):return True
        return False
    return visit(0,0)
''','''
def canCross(stones):
    jumps={stone:set() for stone in stones}
    jumps[0].add(0)
    for position in stones:
        for jump in jumps[position]:
            for step in (jump-1,jump,jump+1):
                destination=position+step
                if step>0 and destination in jumps:
                    jumps[destination].add(step)
    return bool(jumps[stones[-1]])
''',[({"stones":[0,1,2,3,4,8,9,11]},False)],["Why keep the last jump and not only the stone?","It decides which jumps are allowed next."])

add(472,"Find words that are concatenations of at least two other dictionary words.",{"words":["cat","cats","dog","catsdog","dogcat","rat"]},["catsdog","dogcat"],["A component can repeat.","A word cannot count as itself alone."],"For each word recursively test every matching split using all shorter dictionary words.","Take the words from short to long. Mark which front parts can be built from stored words. If the whole word can be built, it counts.","O(N·2^L·L) loose time, O(total characters + L) space.","O(N log N + N·L³) with Python substring copying, O(total characters + L).",
'''
def findAllConcatenatedWordsInADict(words):
    dictionary=set(words)
    answer=[]
    for word in words:
        def visit(start):
            if start==len(word):return True
            for end in range(start+1,len(word)+1):
                part=word[start:end]
                if part!=word and part in dictionary and visit(end):return True
            return False
        if word and visit(0):answer.append(word)
    return answer
''','''
def findAllConcatenatedWordsInADict(words):
    dictionary=set()
    found=set()
    for word in sorted(words,key=len):
        if not word:continue
        dp=[False]*(len(word)+1)
        dp[0]=True
        for end in range(1,len(word)+1):
            for start in range(end):
                if dp[start] and word[start:end] in dictionary:
                    dp[end]=True
                    break
        if dp[-1]:found.add(word)
        dictionary.add(word)
    return [word for word in words if word in found]
''',[({"words":["a","aa","aaa"]},["aa","aaa"])],["Why go from short to long?","The pieces of a word are always shorter, so they are already stored."])

add(327,"Count subarrays whose sum lies inside inclusive bounds lower and upper.",{"nums":[-2,5,-1],"lower":-2,"upper":2},3,["Negative values prevent ordinary sliding window.","Both bounds are inclusive."],"Extend every start and accumulate sums.","The sum of a piece is a later running sum minus an earlier one. Split the running sums in halves, count matching pairs across the middle, then sort the half.","O(n²) time, O(1) extra.","O(n log n) time, O(n) auxiliary.",
'''
def countRangeSum(nums,lower,upper):
    count=0
    for left in range(len(nums)):
        total=0
        for right in range(left,len(nums)):
            total+=nums[right]
            if lower<=total<=upper:count+=1
    return count
''','''
def countRangeSum(nums,lower,upper):
    prefix=[0]
    for number in nums:prefix.append(prefix[-1]+number)
    def visit(values):
        if len(values)<=1:return 0,values
        mid=len(values)//2
        a,left=visit(values[:mid])
        b,right=visit(values[mid:])
        count=a+b
        low=high=0
        for value in left:
            while low<len(right) and right[low]-value<lower:low+=1
            while high<len(right) and right[high]-value<=upper:high+=1
            count+=high-low
        merged=[]
        i=j=0
        while i<len(left) and j<len(right):
            if left[i]<=right[j]:merged.append(left[i]);i+=1
            else:merged.append(right[j]);j+=1
        return count,merged+left[i:]+right[j:]
    return visit(prefix)[0]
''',[({"nums":[0],"lower":0,"upper":0},1)],["Why count before the halves are merged?","Until then, everything in the left half is still earlier than everything in the right half."])

add(493,"Count pairs i<j with nums[i]>2·nums[j].",{"nums":[1,3,2,3,1]},2,["Negative numbers are permitted.","Strict comparison."],"Inspect every ordered pair.","Split the numbers in halves. For each number on the left, count the numbers on the right that are less than half of it. Then sort the half.","O(n²) time, O(1) extra.","O(n log n) time, O(n) extra.",
'''
def reversePairs(nums):
    count=0
    for left in range(len(nums)):
        for right in range(left+1,len(nums)):
            if nums[left]>2*nums[right]:count+=1
    return count
''','''
def reversePairs(nums):
    def visit(values):
        if len(values)<=1:return 0,values
        mid=len(values)//2
        a,left=visit(values[:mid])
        b,right=visit(values[mid:])
        count=a+b
        j=0
        for value in left:
            while j<len(right) and value>2*right[j]:j+=1
            count+=j
        merged=[]
        i=j=0
        while i<len(left) and j<len(right):
            if left[i]<=right[j]:merged.append(left[i]);i+=1
            else:merged.append(right[j]);j+=1
        return count,merged+left[i:]+right[j:]
    return visit(nums)[0]
''',[({"nums":[-5,-5]},1),({"nums":[2,4,3,5,1]},3)],["Why count before the halves are merged?","Until then, every number in the left half stands before every number in the right half."])

add(1475,"Apply the first later price at most the current price as its discount.",{"prices":[8,4,6,2,3]},[4,2,4,2,3],["Equal prices qualify.","No later qualifying item means no discount."],"Scan later prices from each position until first qualifying price.","Keep items that still wait for a discount on a stack. A new price gives the discount to every waiting item that costs the same or more.","O(n²) time, O(n) output.","O(n) time, O(n) stack and output.",
'''
def finalPrices(prices):
    answer=prices[:]
    for left in range(len(prices)):
        for right in range(left+1,len(prices)):
            if prices[right]<=prices[left]:
                answer[left]-=prices[right]
                break
    return answer
''','''
def finalPrices(prices):
    answer=prices[:]
    stack=[]
    for index,price in enumerate(prices):
        while stack and prices[stack[-1]]>=price:
            previous=stack.pop()
            answer[previous]-=price
        stack.append(index)
    return answer
''',[({"prices":[1,2,3]},[1,2,3]),({"prices":[5,5]},[0,5])],["Does an equal price count as a discount?","Yes. The rule says less than or equal, so the item becomes free."])

add(820,"Return minimum length of a reference string encoding each word as a suffix ending in #.",{"words":["time","me","bell"]},10,["Duplicate words count once.","A word that is a suffix of another needs no separate encoding."],"Deduplicate and test each word against every longer word's suffix.","Turn every word round and put it into a letter tree. Only words that end at the tip of a branch need to be written, each with a # after it.","O(N²L) time, O(NL) storage.","O(NL) time and space, N words of maximum length L.",
'''
def minimumLengthEncoding(words):
    words=list(set(words))
    total=0
    for word in words:
        if not any(other!=word and other.endswith(word) for other in words):
            total+=len(word)+1
    return total
''','''
def minimumLengthEncoding(words):
    root={}
    for word in words:
        node=root
        for char in reversed(word):
            node=node.setdefault(char,{})
    def visit(node,depth):
        if not node:return depth+1
        total=0
        for child in node.values():
            total+=visit(child,depth+1)
        return total
    return visit(root,0)
''',[({"words":["t"]},2),({"words":["me","me","time"]},5)],["Why turn the words round?","A word that is the ending of another then becomes its beginning, and beginnings share a branch."])

add(1124,"Find the longest interval containing more days over eight working hours than other days.",{"hours":[9,9,6,0,6,6,9]},3,["Exactly eight hours is not tiring.","Strict majority is required."],"Check each interval with running tiring-minus-other balance.","Count +1 for a tiring day and −1 for any other day. If the total is above 0, everything so far counts. Otherwise look for the first place where the total was one lower.","O(n²) time, O(1) extra.","O(n) expected time and O(n) space.",
'''
def longestWPI(hours):
    best=0
    for left in range(len(hours)):
        balance=0
        for right in range(left,len(hours)):
            balance+=1 if hours[right]>8 else -1
            if balance>0:best=max(best,right-left+1)
    return best
''','''
def longestWPI(hours):
    first={}
    balance=0
    best=0
    for index,hours_today in enumerate(hours):
        balance+=1 if hours_today>8 else -1
        if balance>0:
            best=index+1
        else:
            if balance-1 in first:
                best=max(best,index-first[balance-1])
            first.setdefault(balance,index)
    return best
''',[({"hours":[6,6,6]},0),({"hours":[9,9]},2)],["Why look for a total that is exactly one lower?","The days in between then add up to +1. A still lower total appears only later, so it would give a shorter stretch."])

add(264,"Return the nth positive integer whose only prime factors are 2, 3 and 5.",{"n":10},12,["One is the first ugly number.","Repeated generation of the same number counts once."],"Test each positive integer by dividing out 2, 3 and 5.","Every ugly number is an earlier one times 2, 3 or 5. Compare the next number each of the three can offer, and take the smallest.","O(U log U) loose time for scanning to answer U, O(1) auxiliary.","O(n) time and O(n) sequence space.",
'''
def nthUglyNumber(n):
    candidate=0
    count=0
    while count<n:
        candidate+=1
        remaining=candidate
        for prime in (2,3,5):
            while remaining%prime==0:remaining//=prime
        if remaining==1:count+=1
    return candidate
''','''
def nthUglyNumber(n):
    values=[1]
    i=j=k=0
    while len(values)<n:
        a,b,c=2*values[i],3*values[j],5*values[k]
        next_value=min(a,b,c)
        values.append(next_value)
        if next_value==a:i+=1
        if next_value==b:j+=1
        if next_value==c:k+=1
    return values[-1]
''',[({"n":1},1),({"n":7},8)],["Why move two pointers when both offer the same number?","6 is 2 × 3 and also 3 × 2. If only one pointer moved, 6 would be listed twice."])

add(649,"Determine which party wins the circular senate voting game with optimal bans.",{"senate":"RDD"},"Dire",["Banned senators cannot act.","Survivors act again next round."],"Maintain active circular list; each senator removes the next opposing senator.","Keep one queue of turns for each party. The senator with the earlier turn bans the other one and lines up again for the next round.","O(n²) time, O(n) space.","O(n) time, O(n) queues.",
'''
def predictPartyVictory(senate):
    active=list(senate)
    index=0
    while len(set(active))>1:
        opponent=next((index+offset)%len(active) for offset in range(1,len(active)) if active[(index+offset)%len(active)]!=active[index])
        active.pop(opponent)
        if opponent<index:index-=1
        index=(index+1)%len(active)
    return "Radiant" if active[0]=="R" else "Dire"
''','''
def predictPartyVictory(senate):
    from collections import deque
    radiant=deque(i for i,c in enumerate(senate) if c=="R")
    dire=deque(i for i,c in enumerate(senate) if c=="D")
    size=len(senate)
    while radiant and dire:
        r,d=radiant.popleft(),dire.popleft()
        if r<d:
            radiant.append(r+size)
        else:
            dire.append(d+size)
    return "Radiant" if radiant else "Dire"
''',[({"senate":"RD"},"Radiant"),({"senate":"DDD"},"Dire")],["Why ban the opponent whose turn is next?","That opponent would be the first to ban one of us."])

add(720,"Find the longest word that can be built one letter at a time using dictionary prefixes, breaking ties lexicographically.",{"words":["a","banana","app","appl","ap","apply","apple"]},"apple",["Every nonempty prefix must exist.","Return empty string if no valid word."],"For every word test all prefixes in a set.","Sort the words. A word can be built if it is one letter long, or if the word without its last letter can be built. Keep the longest.","O(NL²) slicing time, O(NL) storage.","O(NL log N) worst-case sorting, O(NL) storage; O(L) per prefix check.",
'''
def longestWord(words):
    dictionary=set(words)
    best=""
    for word in words:
        if all(word[:length] in dictionary for length in range(1,len(word)+1)):
            if len(word)>len(best) or len(word)==len(best) and word<best:
                best=word
    return best
''','''
def longestWord(words):
    buildable={""}
    best=""
    for word in sorted(words):
        if word[:-1] in buildable:
            buildable.add(word)
            if len(word)>len(best):best=word
    return best
''',[({"words":["w","wo","wor","worl","world"]},"world"),({"words":["abc"]},"")],["Why check only the word without its last letter?","That shorter word was checked in the same way, so all its beginnings are fine too."])

add(1673,"Select the lexicographically smallest length-k subsequence.",{"nums":[3,5,2,6],"k":2},[2,6],["Preserve relative order.","Must retain exactly k values."],"Enumerate every combination of k positions.","Keep the answer on a stack. While enough numbers are left to fill it, remove larger numbers from the top when a smaller one comes.","O(k·C(n,k)) time, O(k) space.","O(n) time and O(n) stack.",
'''
def mostCompetitive(nums,k):
    from itertools import combinations
    best=None
    for candidate in combinations(nums,k):
        if best is None or candidate<best:best=candidate
    return list(best)
''','''
def mostCompetitive(nums,k):
    stack=[]
    remaining=len(nums)-k
    for number in nums:
        while remaining and stack and stack[-1]>number:
            stack.pop()
            remaining-=1
        stack.append(number)
    return stack[:k]
''',[({"nums":[2,4,3,3,5,4,9,6],"k":4},[2,3,3,4])],["Why is the number of removals limited?","Exactly k numbers must remain, so only n − k may be removed."])

add(2289,"Count simultaneous rounds removing every element strictly smaller than its immediate left neighbor until nondecreasing.",{"nums":[5,3,4,4,7,3,6,11,8,5,11]},3,["All deletions in a round use previous-round neighbors.","Equal neighbors remain."],"Simulate rounds by filtering all descending adjacent pairs simultaneously.","For each number find the round in which it is removed. It has to wait until everything between it and a larger number on its left is gone.","O(n²) worst-case time, O(n) arrays.","O(n) time and O(n) stack.",
'''
def totalSteps(nums):
    work=nums[:]
    rounds=0
    while True:
        following=[value for index,value in enumerate(work) if index==0 or work[index-1]<=value]
        if len(following)==len(work):return rounds
        work=following
        rounds+=1
''','''
def totalSteps(nums):
    stack=[]
    best=0
    for number in nums:
        wait=0
        while stack and stack[-1][0]<=number:
            wait=max(wait,stack.pop()[1])
        wait=wait+1 if stack else 0
        stack.append((number,wait))
        best=max(best,wait)
    return best
''',[({"nums":[4,5,7,7,13]},0),({"nums":[10,1,2,3]},3)],["What if no larger number stands on the left?","Then nothing ever removes it, and its round is 0."])

add(2866,"Choose positive tower heights bounded by maxHeights that rise then fall around one peak, maximizing their sum.",{"maxHeights":[5,3,4,1,1]},13,["Equal adjacent heights allowed.","Peak may be at either endpoint."],"For every peak, greedily clip heights outward by preceding height.","For each position work out the best total if the towers rise up to it from the left, and the same from the right. Add the two and subtract the peak once.","O(n²) time, O(1) auxiliary.","O(n) time and O(n) arrays and stacks.",
'''
def maximumSumOfHeights(maxHeights):
    best=0
    for peak,height in enumerate(maxHeights):
        total=height
        limit=height
        for index in range(peak-1,-1,-1):
            limit=min(limit,maxHeights[index])
            total+=limit
        limit=height
        for index in range(peak+1,len(maxHeights)):
            limit=min(limit,maxHeights[index])
            total+=limit
        best=max(best,total)
    return best
''','''
def maximumSumOfHeights(maxHeights):
    def sums(values):
        stack=[]
        total=0
        answer=[]
        for height in values:
            count=1
            while stack and stack[-1][0]>height:
                old,width=stack.pop()
                total-=old*width
                count+=width
            stack.append((height,count))
            total+=height*count
            answer.append(total)
        return answer
    left=sums(maxHeights)
    right=sums(maxHeights[::-1])[::-1]
    return max(a+b-h for a,b,h in zip(left,right,maxHeights))
''',[({"maxHeights":[3,2,5,5,2,3]},18),({"maxHeights":[7]},7)],["Why subtract the peak once?","It is part of the left total and of the right total, so it was counted twice."])

add(732,"After each booking, return the largest number of bookings that overlap at one time so far. The end time is not included, so [10, 20] and [20, 30] do not overlap.",{"operations":[[10,20],[50,60],[10,40],[5,15],[5,10],[25,55]]},[1,1,2,3,3,3],["Endpoints touching do not overlap.","All bookings are accepted."],"At every start endpoint count all bookings covering that point.","At each start add 1 and at each end subtract 1. Go through the times in order; the highest running count is the answer.","O(n³) total time, O(n) bookings.","O(n² log n) total using sorted Python keys, O(n) endpoints.",
'''
def simulate(operations):
    booked=[]
    answer=[]
    for start,end in operations:
        booked.append((start,end))
        best=0
        for point,_ in booked:
            active=sum(a<=point<b for a,b in booked)
            best=max(best,active)
        answer.append(best)
    return answer
''','''
def simulate(operations):
    from collections import defaultdict
    changes=defaultdict(int)
    answer=[]
    for start,end in operations:
        changes[start]+=1
        changes[end]-=1
        active=best=0
        for point in sorted(changes):
            active+=changes[point]
            best=max(best,active)
        answer.append(best)
    return answer
''',[({"operations":[[1,2],[2,3],[1,3]]},[1,1,2])],["What happens when one booking ends at 10 and another starts at 10?","They do not overlap. The −1 and the +1 at time 10 cancel out."])

add(330,"Given sorted positive nums, add the fewest numbers so every sum from one through n is constructible.",{"nums":[1,3],"n":6},1,["Each input number can be used once per subset.","New numbers may repeat input values."],"Maintain all reachable subset sums, adding the smallest missing positive value when existing values cannot cover it.","Track the smallest total that cannot be made yet. If the next number is not larger than it, use the number. Otherwise add exactly that total.","O(n·(m+log n)) loose time and O(n) reachable sums, m input length.","O(m+log n) time, O(1) space.",
'''
def minPatches(nums,n):
    reachable={0}
    patches=0
    for number in nums:
        reachable.update(value+number for value in list(reachable) if value+number<=n)
    for missing in range(1,n+1):
        if missing not in reachable:
            patches+=1
            reachable.update(value+missing for value in list(reachable) if value+missing<=n)
    return patches
''','''
def minPatches(nums,n):
    missing=1
    index=patches=0
    while missing<=n:
        if index<len(nums) and nums[index]<=missing:
            missing+=nums[index]
            index+=1
        else:
            missing+=missing
            patches+=1
    return patches
''',[({"nums":[1,5,10],"n":20},2),({"nums":[],"n":7},3)],["Why add exactly the missing total?","A larger number could not make it, and a smaller one would extend the covered range less."])

add(765,"Find minimum swaps to seat each couple adjacent in fixed seat pairs; partners have IDs differing only in the low bit.",{"row":[0,2,1,3]},1,["Any two seats can be swapped.","Seats (0,1), (2,3), etc. form pairs."],"Search swap choices recursively, fixing the first mismatched pair by moving either occupant's partner.","Go through the seats two at a time. If the partner is not there, find them with the map and swap them in.","O(2^(n/2)·n) loose time, O(n²) recursion storage.","O(n) time and O(n) positions.",
'''
def minSwapsCouples(row):
    def visit(seats,index):
        if index==len(seats):return 0
        a,b=seats[index:index+2]
        if a^1==b:return visit(seats,index+2)
        best=len(seats)
        for position,partner in [(index+1,a^1),(index,b^1)]:
            candidate=seats[:]
            other=candidate.index(partner)
            candidate[position],candidate[other]=candidate[other],candidate[position]
            best=min(best,1+visit(candidate,index+2))
        return best
    return visit(row,0)
''','''
def minSwapsCouples(row):
    positions={person:index for index,person in enumerate(row)}
    swaps=0
    for index in range(0,len(row),2):
        partner=row[index]^1
        if row[index+1]!=partner:
            other=positions[partner]
            displaced=row[index+1]
            row[index+1],row[other]=row[other],row[index+1]
            positions[partner]=index+1
            positions[displaced]=other
            swaps+=1
    return swaps
''',[({"row":[3,2,0,1]},0),({"row":[0,2,4,1,3,5]},2)],["Why does a swap never break a finished couple?","The missing partner always sits further right, and only that seat and the current one change."])

add(857,"Choose k workers minimizing total pay when pay is proportional to quality and meets each minimum wage.",{"quality":[10,20,5],"wage":[70,50,30],"k":2},105.0,["All selected workers share one wage-to-quality ratio.","Must meet individual minimum wages."],"Enumerate k-worker groups and multiply total quality by maximum required ratio.","Sort workers by wage per quality. The newest worker sets the pay rate. Among everyone so far keep the k with the lowest quality.","O(k·C(n,k)) time, O(k) space.","O(n log n + n log k) time, O(n+k) storage.",
'''
def mincostToHireWorkers(quality,wage,k):
    from itertools import combinations
    best=float("inf")
    for group in combinations(range(len(quality)),k):
        ratio=max(wage[i]/quality[i] for i in group)
        cost=ratio*sum(quality[i] for i in group)
        best=min(best,cost)
    return best
''','''
def mincostToHireWorkers(quality,wage,k):
    import heapq
    workers=sorted((w/q,q) for q,w in zip(quality,wage))
    heap=[]
    total=0
    best=float("inf")
    for ratio,q in workers:
        heapq.heappush(heap,-q)
        total+=q
        if len(heap)>k:
            total+=heapq.heappop(heap)
        if len(heap)==k:
            best=min(best,total*ratio)
    return best
''',[({"quality":[3,5],"wage":[6,15],"k":1},6.0)],["Why does the highest rate in the group decide the pay?","All are paid at the same rate, and any lower rate would leave that worker below their minimum wage."])

add(745,"Answer prefix-and-suffix queries with the highest index of a matching word, or −1.",{"words":["apple","apply","apple"],"queries":[["a","e"],["app","ly"],["b","e"]]},[2,1,-1],["Duplicates prefer latest index.","Prefix and suffix may overlap."],"Scan words backwards for every query.","For every word store each pairing of a beginning with an ending, together with the word’s number. A question is then one look-up.","O(QNL) time, O(1) extra excluding output.","O(NL³) preprocessing with Python substring copies, O(NL³) worst-case key storage, expected O(L) query hashing.",
'''
def simulate(words,queries):
    answer=[]
    for prefix,suffix in queries:
        index=len(words)-1
        while index>=0 and not (words[index].startswith(prefix) and words[index].endswith(suffix)):
            index-=1
        answer.append(index)
    return answer
''','''
def simulate(words,queries):
    lookup={}
    for index,word in enumerate(words):
        for p in range(len(word)+1):
            for s in range(len(word)+1):
                lookup[(word[:p],word[len(word)-s:])]=index
    answer=[]
    for prefix,suffix in queries:
        answer.append(lookup.get((prefix,suffix),-1))
    return answer
''',[({"words":["a","a"],"queries":[["a","a"],["b","a"]]},[1,-1])],["Why may a later word overwrite an earlier one?","If several words fit, the largest number is asked for, and later words have larger numbers."])

add(715,"Support adding a range, removing a range, and asking whether a range is fully covered. The left end is included and the right end is not.",{"operations":[["addRange",10,20],["removeRange",14,16],["queryRange",10,14],["queryRange",13,15],["queryRange",16,17]]},[None,None,True,False,True],["Queries require full coverage.","Adjacent intervals can merge; endpoints are integer."],"Track each covered unit interval in a set (useful only for small integer domains).","Keep the covered ranges sorted and apart. Adding joins the ranges it touches, removing cuts pieces out, and a question looks at one range only.","O(U) per range operation, O(U) covered units; U width or domain size.","O(t) add/remove and O(log t) query, O(t) interval storage for t ranges.",
'''
def simulate(operations):
    covered=set()
    answer=[]
    for action,left,right in operations:
        if action=="addRange":
            covered.update(range(left,right))
            answer.append(None)
        elif action=="removeRange":
            covered.difference_update(range(left,right))
            answer.append(None)
        else:
            answer.append(all(x in covered for x in range(left,right)))
    return answer
''','''
def simulate(operations):
    from bisect import bisect_right
    intervals=[]
    answer=[]
    for action,left,right in operations:
        if action=="addRange":
            following=[]
            for a,b in intervals:
                if b<left:following.append((a,b))
                elif right<a:
                    following.append((left,right))
                    left,right=a,b
                else:
                    left,right=min(left,a),max(right,b)
            following.append((left,right))
            intervals=following
            answer.append(None)
        elif action=="removeRange":
            following=[]
            for a,b in intervals:
                if b<=left or right<=a:following.append((a,b))
                else:
                    if a<left:following.append((a,left))
                    if right<b:following.append((right,b))
            intervals=following
            answer.append(None)
        else:
            index=bisect_right(intervals,(left,float("inf")))-1
            answer.append(index>=0 and intervals[index][1]>=right)
    return answer
''',[({"operations":[["addRange",1,3],["addRange",3,5],["queryRange",1,5],["removeRange",2,4],["queryRange",1,5]]},[None,None,True,None,False])],["Why join ranges that touch?","10 to 20 and 20 to 30 cover the same numbers as 10 to 30, so one range is enough."])

add(1944,"For each person, count visible people to their right when every intermediate height is below both endpoints.",{"heights":[10,6,8,5,11,9]},[3,1,2,1,1,0],["Heights are distinct.","A taller person blocks every person behind them."],"Scan rightward, tracking tallest intermediate until a taller person blocks further visibility.","Read from right to left and keep on a stack the people who can still be seen. Count and remove everyone shorter, then count the first taller one.","O(n²) time, O(n) output.","O(n) time and O(n) stack.",
'''
def canSeePersonsCount(heights):
    answer=[0]*len(heights)
    for left,height in enumerate(heights):
        highest=0
        for right in range(left+1,len(heights)):
            if heights[right]>highest:
                answer[left]+=1
                highest=heights[right]
            if highest>height:break
    return answer
''','''
def canSeePersonsCount(heights):
    stack=[]
    answer=[0]*len(heights)
    for index in range(len(heights)-1,-1,-1):
        height=heights[index]
        while stack and stack[-1]<height:
            stack.pop()
            answer[index]+=1
        if stack:answer[index]+=1
        stack.append(height)
    return answer
''',[({"heights":[5,1,2,3,10]},[4,1,1,1,0])],["Why count only one taller person?","The nearest taller person can be seen, but hides everyone behind."])

add(2281,"Sum minimum value times sum of every contiguous subarray, modulo 1,000,000,007.",{"strength":[1,3,1,2]},44,["Duplicate minima require consistent ownership.","All subarrays, including singletons, contribute."],"Extend every subarray while updating sum and minimum.","For each wizard find all groups in which they are the weakest. Running totals of running totals give the sum of all those groups at once.","O(n²) time, O(1) extra.","O(n) time and O(n) prefix arrays and stack.",
'''
def totalStrength(strength):
    total=0
    mod=10**9+7
    for left in range(len(strength)):
        minimum=strength[left]
        running=0
        for right in range(left,len(strength)):
            minimum=min(minimum,strength[right])
            running+=strength[right]
            total=(total+minimum*running)%mod
    return total
''','''
def totalStrength(strength):
    mod=10**9+7
    n=len(strength)
    prefix=[0]
    for value in strength:
        prefix.append((prefix[-1]+value)%mod)
    double=[0]
    for value in prefix:
        double.append((double[-1]+value)%mod)
    stack=[]
    total=0
    for right in range(n+1):
        while stack and (right==n or strength[stack[-1]]>=strength[right]):
            index=stack.pop()
            left=stack[-1] if stack else -1
            right_sum=double[right+1]-double[index+1]
            left_sum=double[index+1]-double[left+1]
            ranges=right_sum*(index-left)-left_sum*(right-index)
            total=(total+strength[index]*ranges)%mod
        stack.append(right)
    return total
''',[({"strength":[5,4,6]},213),({"strength":[2,2]},16)],["Why take running totals twice?","Once gives the sum of one group. Twice gives the sums of many groups added together."])

add(2355,"Take books from a contiguous shelf range with strictly increasing picked counts, never exceeding available books; maximize total.",{"books":[8,5,2,7,9]},19,["Each selected shelf contributes positive books.","Picked counts may differ from availability."],"For every right endpoint, greedily take as many as possible while walking left and decreasing count by at least one.","Take all books from the last shelf and one fewer on each shelf to the left. Where a shelf holds too few, stop and add the best total that ends there.","O(n²) time, O(1) extra.","O(n) time and O(n) stack and DP.",
'''
def maximumBooks(books):
    best=0
    for right,value in enumerate(books):
        total=0
        limit=value
        for left in range(right,-1,-1):
            limit=min(limit,books[left])
            if limit<=0:break
            total+=limit
            limit-=1
        best=max(best,total)
    return best
''','''
def maximumBooks(books):
    stack=[]
    dp=[0]*len(books)
    for index,value in enumerate(books):
        while stack and books[stack[-1]]-stack[-1]>=value-index:
            stack.pop()
        previous=stack[-1] if stack else -1
        count=min(value,index-previous)
        segment=count*(2*value-count+1)//2
        dp[index]=segment+(dp[previous] if previous>=0 else 0)
        stack.append(index)
    return max(dp,default=0)
''',[({"books":[7,0,3,4,5]},12),({"books":[0]},0)],["Why compare books − position?","Going down one per shelf keeps this number the same. A shelf where it is smaller holds too few books."])

add(1425,"Find maximum nonempty subsequence sum where consecutive selected indices differ by at most k.",{"nums":[10,2,-10,5,20],"k":2},37,["May skip negative numbers.","All-negative input returns its largest value."],"DP checks every eligible predecessor within distance k.","For each position the best sum is its number plus the best sum within the last k positions, if that is above 0. A queue keeps the best one in front.","O(nk) time, O(n) DP.","O(n) time, O(n) DP and O(k) deque.",
'''
def constrainedSubsetSum(nums,k):
    dp=nums[:]
    for index,number in enumerate(nums):
        for previous in range(max(0,index-k),index):
            dp[index]=max(dp[index],number+dp[previous])
    return max(dp)
''','''
def constrainedSubsetSum(nums,k):
    from collections import deque
    dp=nums[:]
    queue=deque()
    for index,number in enumerate(nums):
        while queue and queue[0]<index-k:queue.popleft()
        dp[index]=number+max(0,dp[queue[0]] if queue else 0)
        while queue and dp[queue[-1]]<=dp[index]:queue.pop()
        if dp[index]>0:queue.append(index)
    return max(dp)
''',[({"nums":[-1,-2,-3],"k":1},-1),({"nums":[10,-2,-10,-5,20],"k":2},23)],["Why never continue from a sum of 0 or less?","Starting fresh at the current number is at least as good."])

add(2454,"For each element, find the second later element strictly greater than it, or −1.",{"nums":[2,4,0,9,6]},[9,6,6,-1,-1],["Greater elements need not be consecutive.","Equal values do not count."],"Scan suffix until seeing two strictly greater values.","Use two stacks: one for numbers waiting for their first larger number, one for those waiting for their second. A new number serves the second stack first, then moves numbers over from the first.","O(n²) time, O(n) output.","O(n) time and O(n) stacks.",
'''
def secondGreaterElement(nums):
    answer=[-1]*len(nums)
    for left,value in enumerate(nums):
        count=0
        for right in range(left+1,len(nums)):
            if nums[right]>value:
                count+=1
                if count==2:
                    answer[left]=nums[right]
                    break
    return answer
''','''
def secondGreaterElement(nums):
    first=[]
    second=[]
    answer=[-1]*len(nums)
    for index,value in enumerate(nums):
        while second and nums[second[-1]]<value:
            answer[second.pop()]=value
        transfer=[]
        while first and nums[first[-1]]<value:
            transfer.append(first.pop())
        second.extend(reversed(transfer))
        first.append(index)
    return answer
''',[({"nums":[3,3]},[-1,-1]),({"nums":[1,2,3]},[3,-1,-1])],["Why serve the second stack first?","Otherwise a number that just moved over would count the same larger number twice."])

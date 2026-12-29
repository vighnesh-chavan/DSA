"""Pedagogical algorithm events. Raw Python traces are only an internal verification source.

An event is one completed algorithm action or a candidate evaluation. It is not a
Python line. Patterns select semantic checkpoints; initialization, branch tests,
temporary assignment and the bookkeeping needed to complete a candidate are
collapsed into one frame. Only event snapshots and natural-language logic are
serialized into the interactive, never executable Python or line numbers.
"""
import re, copy, json

# Entries: checkpoint (normalized Python whitespace removed) => plain-language
# phase and explanation. Conditions are evaluated from actual trace state; for
# modifications, use the next recorded snapshot after the operation completes.
def rule(prefix, title, reason):
    return (prefix, title, reason)
def R(prefix,title,reason):return rule(prefix,title,reason)

A={
1:([R('ifnums[left]+nums[right]==target','Try a pair','Add the two selected values; see if they equal the target.')],[R('ifcomplementinseen','Look up the complement','Ask whether an earlier number supplies the missing amount; if not, remember this number.')]),
242:([R('sorted_s=','Sort first word','Group its letters in alphabetical order.'),R('sorted_t=','Sort second word','Matching sorted letters means matching multiplicities.')],[R('counts[char]=','Count a letter','Record one occurrence from the first word.'),R('counts[char]-=','Consume a letter','Match one occurrence from the second word; the remaining counts must stay nonnegative.')]),
125:([R('ifchar.isalnum','Inspect character','Keep only letters and digits, ignoring case.')],[R('ifnots[left]','Check outer pair','Ignore punctuation, then compare the two meaningful characters before moving inward.'),R('elifnots[right]','Skip right punctuation','Skip this endpoint if it is not a letter or digit.'),R('elifs[left].lower','Compare letters','The two normalized endpoint characters must agree.')]),
121:([R('max_profit=max','Try a buy/sell pair','Compare the gain for this pair with the best earlier gain.')],[R('min_price=min','Process a selling day','Measure the gain using the cheapest earlier purchase; keep the best gain and lowest price.')]),
49:([R('group.append','Join anagram group','Place this word with a group having the same sorted letters.'),R('groups.append','Create group','No existing group has that letter arrangement.')],[R('groups.setdefault','Group by letter counts','Words with identical frequency signatures belong together.')]),
238:([R('product*=','Multiply another value','Multiply all values except the selected output position.'),R('answer.append','Finish a product','Store the completed product.')],[R('prefix*=','Record left product','Store the product to the left, then include this value for later positions.'),R('suffix*=','Combine right product','Multiply the saved left product by the suffix; then extend the suffix.')]),
128:([R('max_length=max','Measure consecutive run','Starting here, follow consecutive integers and keep the longest run.')],[R('ifnumber-1notin','Find a run start','Only numbers without a predecessor start a new run.'),R('max_length=max','Measure run','Count the sequence from its smallest value and update the maximum.')]),
560:([R('ifcurrent_sum==k','Check subarray sum','Extend the candidate and count it if its sum equals the target.')],[R('prefix_counts[prefix_sum]=','Match earlier prefixes','Find how many earlier prefix sums differ by k, count those subarrays, and remember this prefix.')]),
15:([R('ifnums[first]+nums[left]+nums[right]==0','Try three values','Add the selected three numbers and check for zero.')],[R('iftotal<0','Compare the triplet','If the sum is too small, move left toward larger values; if too large, move right toward smaller values; otherwise record the triplet.')]),
11:([R('max_area=max','Measure container','Use the shorter wall and distance between walls; retain the greatest area.')],[R('max_area=max','Measure and eliminate','Measure the current container; then discard the shorter wall because retaining it with less width cannot help.')]),
3:([R('ifs[right]inseen','Check next character','Stop expanding this start when a repeated character appears.'),R('max_length=max','Extend valid substring','Record the length of the distinct-character candidate.')],[R('max_length=max','Process next character','Move left past a repeated character if necessary; keep the longest unique window.')]),
424:([R('ifright-left+1-max_frequency<=k','Evaluate replacement budget','Compare window length minus its most frequent character count against k.')],[R('max_length=max','Adjust window','Add the next letter and shrink if the replacement budget is exceeded; update the best length.')]),
209:([R('ifcurrent_sum>=target','Evaluate current sum','When the total reaches target, record its length and move to the next start.')],[R('whilecurrent_sum>=target','Check target','When the sum reaches target, record its length and shrink from the left to test a shorter candidate.')]),
53:([R('max_sum=max','Measure candidate sum','Extend the subarray and retain the largest total.')],[R('max_sum=max','Choose extend or restart','Compare starting at this value against extending the previous subarray, then retain the overall best.')]),
48:([R('matrix[col][n-1-row]=','Move a cell','Place the original cell in its rotated destination.')],[R('matrix[row][col],matrix[col][row]=','Transpose a pair','Swap cells mirrored across the main diagonal.'),R('matrix[row].reverse','Reverse a row','Reverse the transposed row to finish the clockwise rotation.')]),
5:([R('ifcandidate==candidate[::-1]','Check palindrome','Compare the candidate from both ends; retain it only if it is a longer palindrome.')],[R('iflength>best_length','Expand palindrome','Matching endpoints extend the palindrome; keep its length if it beats the current best.')]),
347:([R('counts[number]=','Count occurrence','Record the frequency of the current value.'),R('ranked=','Rank frequencies','Order distinct values by frequency and take the first k.')],[R('counts[number]=','Count occurrence','Count each value.'),R('buckets[frequency].append','Group equal frequencies','Place the number in the bucket for its occurrence count.'),R('answer.append','Take most frequent value','Visit higher frequency buckets first until k values have been selected.')]),
380:([R('results.append','Complete operation','Show the dense list after insertion/removal or the random choice result.')],[R('results.append','Complete operation','The map stores each value’s index; removal moves the last value into the vacant slot before shrinking the list.')]),
42:([R('total_water+=water','Count water at index','The shorter of the tallest left and right boundaries limits this cell’s water level.')],[R('total_water+=water','Count safe endpoint','Process the side with the smaller known boundary; the opposite side guarantees enough height.')]),
76:([R('ifall(counts.get','Check coverage','The candidate must contain every required letter in sufficient quantity.')],[R('whilesatisfied==len(required)','Check coverage','When all required counts are satisfied, record a shorter answer if possible and remove the leftmost character.')]),
387:([R('ifs.count(char)==1','Check frequency','Find the first letter occurring exactly once.')],[R('counts[char]=','Count letter','Build a frequency table.'),R('ifcounts[char]==1','Find unique letter','Scan from left to right and stop at the first frequency of one.')]),
217:([R('ifnums[left]==nums[right]','Compare pair','A matching pair proves a duplicate.')],[R('ifnumberinseen','Check visited values','A value already seen proves a duplicate; otherwise remember it.')]),
283:([R('ifnumber!=0','Inspect value','Keep nonzero values in their original order.'),R('nums[:]=','Place values','Put the kept values first and fill remaining slots with zeros.')],[R('ifnums[read]!=0','Inspect read position','Copy a nonzero value to the next output slot; skip zeros.'),R('nums[write]=0','Fill zero','Set remaining positions after the kept prefix to zero.')]),
88:([R('nums1[:]=','Merge and sort','Combine the occupied prefix of the first array with the second and sort.')],[R('nums1[write]=','Place larger tail','Fill the next output slot from the right using the larger remaining element.')]),
169:([R('ifcount>','Test majority','A majority occurs more than half the time.')],[R('count+=','Support candidate','The current value supports the candidate.'),R('count-=','Cancel vote','A different value cancels one candidate vote.')]),
14:([R('prefix.append','Confirm shared letter','All words have the same letter at this position.'),R('ifindex>=len(word)','Check word','Stop if a word ends or its next letter differs.')],[R('smallest=','Find first extreme','Find the lexicographically smallest word.'),R('largest=','Find second extreme','Only the common prefix of the two extremes is needed.'),R('index+=','Extend prefix','The two extreme words share another character.')]),
28:([R('ifhaystack[index:','Try alignment','Compare the needle against the substring starting at this index.')],[R('lps[index]=','Store prefix length','Reuse a proper matching prefix when a mismatch occurs.'),R('length=lps','Fallback prefix','Reuse a shorter previously computed prefix.'),R('ifchar==needle[matched]','Compare next letter','Extend the matched prefix when the letters agree; otherwise fall back.')]),
167:([R('ifnumbers[left]+numbers[right]==target','Try pair','Compare the sum with target.')],[R('iftotal==target','Compare pair','If the sum is too small, move the left pointer right; if too large, move the right pointer left.')]),
189:([R('nums.insert','Rotate once','Move the last value to the front.')],[R('nums.reverse','Reverse all values','Reverse the entire order.'),R('nums[left],nums[right]=','Reverse a segment','Swap endpoints of the current segment to restore its internal order.')]),
36:([R('iflen(values)!=','Check region','Compare the number of populated cells with the number of distinct values.')],[R('boxes[box].add','Register digit','Record this digit for its row, column and box; duplicates would invalidate the board.')]),
438:([R('ifsorted(s[left:','Compare window','Compare sorted letters with the target word.')],[R('ifright-left+1==len(p)','Evaluate window','A full window with matching character counts is an anagram.')]),
525:([R('ifbalance==0','Check balance','A zero balance means equal zeros and ones.')],[R('ifbalanceinfirst_index','Match prefix balance','A repeated balance identifies an interval containing equal zeros and ones.')]),
713:([R('ifproduct>=k','Check candidate product','If the product reaches k, stop this expansion; otherwise count the subarray.')],[R('total+=right-left+1','Count valid suffixes','After shrinking until the product is below k, count every suffix ending here.')]),
567:([R('ifsorted(s2[left:','Compare candidate','A fixed-length substring is a permutation when the sorted letters match.')],[R('ifright-left+1==len(s1)','Compare window counts','A full window with equal frequencies is a permutation.')]),
152:([R('max_product=max','Measure candidate','Multiply the selected subarray values and retain the greatest product.')],[R('max_product=max','Track both extremes','A negative value can turn the smallest product into the largest; retain both before choosing the best.')]),
73:([R('zero_cols.add','Mark zero','Remember the row and column containing an original zero.'),R('matrix[row][col]=0','Clear marked cell','Set cells in marked rows or columns to zero.')],[R('matrix[0][col]=0','Mark column and row','Use the first row and column as marker storage.'),R('matrix[row][col]=0','Clear marked cell','Use markers to set the cell to zero.'),R('matrix[row][0]=0','Clear first column','Apply the original first-column flag.')]),
54:([R('answer.append','Visit spiral cell','Collect this cell and continue around the boundary.')],[R('answer.append','Visit boundary cell','Read the next cell on the active boundary before shrinking that boundary.')]),
74:([R('ifmatrix[row][col]==target','Inspect cell','Compare this cell with the target.')],[R('ifvalue==target','Binary-search midpoint','Compare the flattened midpoint; discard the half that cannot contain the target.')]),
151:([R('words=s.split','Separate words','Discard extra whitespace while extracting words.'),R('words.reverse','Reverse words','Reverse word order while keeping each word intact.')],[R('words.append','Collect next word','Scan from the end and collect the next complete word.')]),
1004:([R('ifzeros>k','Check flip budget','A candidate with at most k zeros can be converted to all ones.')],[R('max_length=max','Update valid window','Add the next number, shrink until at most k zeros remain, and keep the longest window.')]),
303:([R('answer.append','Answer range query','Add all values between the requested endpoints.')],[R('prefix.append','Build prefix totals','Each new prefix equals the prior total plus the current number.'),R('answer.append','Answer range query','Subtract the prefix before the range from the prefix at its end.')]),
268:([R('ifnumbernotinnums','Check possible value','Try each number in the expected range.')],[R('missing^=','Cancel matching numbers','XOR cancels equal values; only the missing value remains.')]),
680:([R('ifcandidate==','Try one deletion','Remove the selected character and compare the resulting string with its reverse.')],[R('high=','Try skipping endpoint','At the first mismatch, test deleting one of the two endpoints.'),R('low+=','Compare remaining endpoints','Matching endpoints validate the remaining candidate.')]),
383:([R('available.remove','Consume letter','Remove one occurrence from the available characters.')],[R('counts[char]=','Count supply','Record available letters.'),R('counts[char]-=','Consume letter','Reduce its available count; an exhausted count means failure.')]),
205:([R('if(s[index]==','Compare relationships','Equal source letters must correspond to equal target letters and vice versa.')],[R('backward[target]=','Record mapping','Both directions must remain one-to-one.')]),
724:([R('ifleft_sum==right_sum','Compare sides','The pivot excludes its own value; compare the sums before and after it.')],[R('ifleft_sum==right_sum','Compare sides','Derive the right sum from the total and the running left sum.')]),
26:([R('ifnotunique','Inspect sorted value','Keep it only if it differs from the last retained value.'),R('nums[:len(unique)]=','Write unique prefix','Copy the retained values into the front.')],[R('ifnums[read]!=','Check next value','Move a new distinct value into the next output slot; skip repeated values.')]),
977:([R('squares=','Square values','Square each number.'),R('squares.sort','Sort squares','Order all squared values.')],[R('answer[write]=','Place largest square','Compare the squares of both endpoints and fill from the right.')]),
392:([R('ifcandidate==s','Try subsequence','Compare the selected positions with the target string.')],[R('ifleft<len(s)','Compare next letter','Advance the target pointer only when the current source letter matches.')]),
643:([R('max_sum=max','Measure window','Calculate the complete length-k candidate sum.')],[R('max_sum=current_sum','Measure first window','Calculate the first k values.'),R('max_sum=max','Slide one position','Replace outgoing value with incoming value; keep the largest sum.')]),
647:([R('ifcandidate==candidate[::-1]','Check palindrome','Count the selected substring if it reads the same both ways.')],[R('total+=1','Count palindrome','Matching endpoints expand a valid palindrome around this center.')]),
523:([R('ifright-left+1>=2','Evaluate interval','The length must be at least two and its sum divisible by k.')],[R('ifremainderinfirst_index','Look up remainder','Equal earlier remainders identify a sum divisible by k; require distance at least two.')]),
451:([R('counts[char]=','Count letter','Record each occurrence.'),R('ranked=','Rank letters','Order letters by descending frequency.')],[R('counts[char]=','Count letter','Record each occurrence.'),R('buckets[frequency].append','Group by frequency','Place letters in their corresponding frequency bucket.'),R('answer.append','Emit letter group','Append the letter repeated by its count, highest frequency first.')]),
16:([R('ifabs(total-target)<','Measure candidate distance','Compare the triplet sum’s distance from the target.')],[R('iftotal==target','Compare candidate','Retain the closest sum, then move toward the target according to whether the current sum is too high or low.')]),
986:([R('ifstart<=end','Check intersection','The intersection starts at the later start and ends at the earlier end.')],[R('ifstart<=end','Check intersection','Record any overlap, then advance the interval that ends first.')]),
18:([R('ifnums[first]+nums[second]','Try four values','Check whether the four selected values sum to target.')],[R('iftotal<0','Compare quadruplet','Evaluate the selected four numbers.'),R('iftotal<target','Compare quadruplet','Move the lower or upper pointer toward the target; record exact matches.')]),
904:([R('iflen(basket)>2','Check basket capacity','At most two fruit types can remain in this window.')],[R('max_length=max','Adjust two-type window','Add the right fruit and remove left fruits until at most two types remain.')]),
918:([R('best=max','Measure circular candidate','Extend the candidate, wrapping around at the array end; never use more than n positions.')],[R('total+=number','Update circular candidates','Track maximum subarray, minimum subarray and total; a wrap equals total minus the minimum subarray.')]),
8:([R('digits.append','Collect digit','Read consecutive decimal digits; stop at the first other character.'),R('value=min','Form number','Extend the decimal magnitude and clamp at the maximum.')],[R('value=value*10','Consume digit','Extend the magnitude by one decimal digit, respecting the signed limit.')]),
6:([R('rows[row].append','Place letter','Move down and up the row pattern while writing letters.')],[R('answer.append','Read zigzag row','Collect the next vertical or diagonal position in this row.')]),
290:([R('if(pattern[index]==','Compare pattern relationships','Equal pattern symbols must have equal words, and different ones must have different words.')],[R('backward[word]=','Record bijection','Map the symbol to its word and the word back to the symbol.')]),
844:([R('stack.pop','Apply backspace','Remove the most recent character if one exists.'),R('stack.append','Keep character','Append a character to the current text.'),R('texts.append','Finish text','Store the backspace-processed text.')],[R('left-=1','Move left pointer','Process the current character or pending backspace from the end.'),R('right-=1','Move right pointer','Process the current character or pending backspace from the end.'),R('ifs[left]!=','Compare surviving characters','After skipping erased characters, compare the two remaining endpoints.')]),
349:([R('ifnumber==nums2[right]','Check match','A matching value belongs to the distinct intersection.')],[R('ifnumberinavailable','Check available match','A matching number from the set is included once and removed from future consideration.')]),
350:([R('available.remove','Consume match','Remove only one matching occurrence from the second array.')],[R('counts[number]=','Count supply','Count occurrences in the first array.'),R('answer.append','Consume match','Record a matching occurrence and decrement its available frequency.')]),
448:([R('ifnumbernotinnums','Look for candidate','Check whether this value appears in the input.')],[R('nums[marker]=','Mark presence','Use the absolute value to locate its presence marker.'),R('nums[index]=abs','Check marker and restore','A positive unmarked location is a missing number; restore the original sign afterward.')]),
27:([R('ifnumber!=val','Check filter','Keep only values that differ from the unwanted value.'),R('nums[:len(kept)]=','Copy kept values','Write retained values at the front.')],[R('ifnums[read]!=val','Check value','Write it into the retained prefix only if it is not the value being removed.')]),
66:([R('number=number*10','Build decimal value','Append one digit to the magnitude.'),R('answer.append','Extract digit','Take the lowest digit of the incremented value.'),R('answer.reverse','Restore digit order','Reverse extracted digits.')],[R('digits[index]+=','Increment digit','A non-nine digit absorbs the carry.'),R('digits[index]=0','Pass carry','Turn nine to zero and carry one to the next higher position.')]),
67:([R('first=int','Convert first value','Read the first binary string as a number.'),R('second=int','Convert second value','Read the second binary string as a number.'),R('total=first+second','Add values','Combine magnitudes and convert to binary.')],[R('carry=total//2','Complete binary column','Add both input bits and incoming carry, store the current bit, and pass overflow to the next column.')]),
2461:([R('iflen(set(window))==k','Evaluate candidate','All k values must be distinct; compare its sum against the best.')],[R('ifright-left+1==k','Evaluate fixed window','Keep a length-k window and compare its sum only when all values are distinct.')]),
1438:([R('ifmaximum-minimum>limit','Check spread','Compare maximum minus minimum with the limit.')],[R('best=max','Adjust valid window','Maintain max/min candidates in monotonic queues and shrink until the difference meets the limit.')]),
1423:([R('best=max','Evaluate card split','Take the specified number from the left and remaining picks from the right.')],[R('best=current_sum','Measure initial picks','Start with k cards from the left.'),R('best=max','Exchange a card','Replace one left card with one right card and compare the score.')]),
1358:([R('iflen(seen)==3','Check substring','Count the current substring once it contains all three characters.')],[R('total+=earliest+1','Count valid beginnings','Each start at or before the earliest last-seen required character produces a valid substring ending here.')]),
1456:([R('best=max','Measure vowels','Count vowels in this exact length-k window and retain the maximum.')],[R('ifright-left+1==k','Measure vowels','Add the new character, remove the old one, and evaluate only full windows.')]),
1493:([R('remaining=','Try deletion','Remove the chosen position, then find the longest run of ones.')],[R('best=max','Evaluate one-deletion window','Keep at most one zero and subtract one for the required deletion.')]),
1838:([R('ifcost>k','Check increment cost','The number of increments must not exceed the budget.')],[R('best=max','Evaluate feasible window','Raise the selected sorted numbers to the rightmost value; shrink when the total increment cost is too high.')]),
240:([R('ifmatrix[row][col]==target','Inspect cell','Compare the active cell with target.')],[R('ifvalue==target','Compare current corner','If larger, remove the column; if smaller, remove the row.')]),
229:([R('counts[number]=','Count occurrences','Record frequency; only values above one third qualify.')],[R('count_first+=','Support first candidate','Increase the first candidate’s vote.'),R('count_second+=','Support second candidate','Increase the second candidate’s vote.'),R('first,count_first=','Choose first candidate','Use a vacant vote slot.'),R('second,count_second=','Choose second candidate','Use a vacant vote slot.'),R('count_second-=','Cancel both votes','A third distinct value cancels both candidate votes.'),R('answer.append','Verify candidate','Check its real count before accepting it.')]),
930:([R('ifcurrent_sum==goal','Check interval','Count the candidate if its sum is the goal.')],[R('prefix_counts[prefix_sum]=','Match prefix sums','Count earlier prefixes differing by goal, then record the new prefix.')]),
443:([R('left=right','Finish run','Write the character and its count if greater than one.')],[R('count=read-start','Finish run','Measure the run and write its character and count into the compressed prefix.'),R('write+=1','Write compressed symbol','Advance the output after writing a character or count digit.')]),
165:([R('ifa!=b','Compare version component','Compare numeric components and ignore leading zeros; omitted trailing components are zero.')],[R('ifa!=b','Compare version component','Compare the current numeric components after scanning their digits.')]),
}

def normalized(line):
    # Used only at build time; no source statement is included in the generated event payload.
    return re.sub(r'\s+','',line.split(' # ',1)[0])

def state_key(state):
    return json.dumps(state,sort_keys=True,ensure_ascii=False)

def event_frames(id,kind,code,raw,args,lesson):
    rules=A.get(id,([],[]))[kind=='fast']
    lines=code.splitlines()
    frames=[{'state':copy.deepcopy(args),'title':'Start with the input','logic':lesson['brute_reason' if kind=='brute' else 'fast_reason'], 'phase':'start'}]
    if id==42:frames[0]['counted']=[]
    if raw and 'graph' in raw[0]:
        frames[0]['graph']=raw[0]['graph'];frames[0]['state']=copy.deepcopy(raw[0]['state'])
    best_pair=None
    for i,p in enumerate(raw[:-1]):
        line=lines[p['line']-1].strip() if p.get('line') else ''
        norm=normalized(line)
        matched=next((r for r in rules if norm.startswith(r[0])),None)
        if not matched:continue
        _,title,why=matched
        is_decision=line.startswith(('if ','elif ','while ','break'))
        take=p if is_decision else raw[i+1]
        state=copy.deepcopy(take['state'])
        # A few checkpoints have stale temporary scan coordinates unrelated to the
        # completed event; remove them from the digest/display.
        if id==42:
            state.pop('scan_left',None);state.pop('scan_right',None)
        f={'state':state,'title':title,'logic':why,'phase':'action'}
        if is_decision and 'condition' in p:f['decision']=p['condition']
        if 'graph' in take:f['graph']=take['graph']
        if 'call_path' in take:f['call_path']=take['call_path']
        if id==42:f['counted']=take.get('counted',[])
        if id==11:
            l,r=state['left'],state['right'];h=args['height']
            area=(r-l)*min(h[l],h[r]);prior=frames[-1]['state'].get('max_area',0)
            if best_pair is None or area>prior:best_pair=[l,r]
            f['logic']=f'Walls {l} and {r}: distance {r-l} × shorter height {min(h[l],h[r])} = {area}. '+('New best container! ' if area>prior else 'The best area stays unchanged. ')+(f'Next, move the {"left" if h[l]<h[r] else "right"} wall inward because it is shorter or equal.' if kind=='fast' else 'Next, try another pair of walls.')
            f['bestPair']=best_pair
        if id==42:
            idx=state.get('index',state.get('left') if 'left += 1' in (lines[raw[i+1]['line']-1] if raw[i+1].get('line') else '') else state.get('right'))
            f['logic']=f'At index {idx}, count {state.get("water",0)} newly measured unit(s). Running total: {state.get("total_water",0)}. '+why
        if state_key(state)==state_key(frames[-1]['state']) and f.get('counted')==frames[-1].get('counted') and f.get('graph')==frames[-1].get('graph') and f.get('call_path')==frames[-1].get('call_path'):
            continue
        frames.append(f)
    # Fallback for future lessons without dedicated rules: coalesce into
    # completed iterations at loop boundaries, not individual statements.
    # Future authors should supply explicit meaningful rules.
    if not rules or len(frames)==1:
        pending=None
        for i,p in enumerate(raw[:-1]):
            line=lines[p['line']-1].strip() if p.get('line') else ''
            if line.startswith(('for ','while ')) and pending is not None:
                state=copy.deepcopy(p['state'])
                if state_key(state)!=state_key(frames[-1]['state']):
                    frames.append({'state':state,'title':'Complete a candidate','logic':'Finish the current candidate and inspect the updated working data before considering the next one.','phase':'action'})
            pending=p
    finish=raw[-1]
    final={'state':copy.deepcopy(finish['state']),'phase':'finish','title':'Result','logic':'The search is complete; the best valid answer is shown.','done':True,'result':finish['result']}
    if id==42:final['counted']=finish.get('counted',[])
    if 'graph' in finish:final['graph']=finish['graph']
    if id==11 and best_pair:
        final['bestPair']=best_pair
        final['state']['left'],final['state']['right']=best_pair
        final['state']['width']=best_pair[1]-best_pair[0]
        final['state']['limiting_height']=min(args['height'][best_pair[0]],args['height'][best_pair[1]])
        final['state']['area']=finish['result']
        final['state']['max_area']=finish['result']
        final['logic']='Highlight the winning pair: no tested or safely eliminated candidate can produce a larger area.'
    frames.append(final)
    return frames

A.update({
594:([R('ifupper:','Evaluate neighboring values','A valid harmonious subsequence uses two values exactly one apart; include every occurrence of both.')],[R('counts[number]=','Count value','Build frequencies.'),R('ifnumber+1incounts','Evaluate neighboring keys','Combine counts of consecutive values.')]),
58:([R('words=s.split','Separate words','Ignore repeated and trailing spaces, then identify the final word.')],[R('index-=1','Scan backward','Skip trailing spaces or count the final word’s letters until its left boundary.')]),
344:([R('reversed_copy=','Create reverse order','Collect all characters in reverse order.'),R('s[:]=','Replace original','Use the reversed ordering in the original list.')],[R('s[left],s[right]=','Swap outer characters','Swap the current endpoints, then move inward.')]),
345:([R('collected=','Collect vowels','Remember vowels in original order.'),R('chars[index]=','Replace vowel','Write the next vowel from the reverse order.')],[R('chars[left],chars[right]=','Swap vowels','Only the next vowel at each boundary is exchanged; nonvowels stay in place.')]),
557:([R('answer.append','Reverse a word','Reverse the current word, preserving its position in the sentence.')],[R('chars[left],chars[right]=','Reverse within word','Swap selected characters inside the current word, leaving spaces fixed.')]),
696:([R('ifright-middle==length','Check adjacent runs','Count one substring if the second run supplies exactly the needed matching length.')],[R('total+=min','Finish run pair','Count every equal-length suffix/prefix from the two adjacent runs.'),R('current+=','Extend bit run','The same bit extends the current run.')]),
459:([R('ifcandidate==s','Try period','Repeat a candidate prefix and compare the result with the original string.')],[R('doubled=','Double the text','A repeated smaller pattern makes a nontrivial rotation identical.'),R('interior=','Exclude trivial matches','Remove the ends so only proper rotation matches remain.')]),
13:([R('s=s.replace','Expand subtractive pair','Replace subtractive notation by an equivalent additive sequence.'),R('total+=values','Add symbol value','Sum the expanded symbols.')],[R('total-=value','Subtract smaller symbol','A smaller symbol before a larger one is subtractive.'),R('total+=value','Add symbol','No larger symbol follows, so add its value.')]),
409:([R('counts[char]=','Count occurrence','Record the frequency of each letter.'),R('length+=','Use symmetric pairs','Take the largest even count of this letter.')],[R('length+=2','Complete a pair','A matching waiting letter contributes two palindrome positions.'),R('unmatched.add','Remember unpaired letter','Hold this occurrence until another copy appears; at most one leftover can be the center.')]),
454:([R('ifa+b+c+d==0','Check four selections','Add one number from each array and count a zero total.')],[R('counts[pair_sum]=','Record pair sum','Remember the multiplicity of each first-two-array sum.'),R('total+=counts.get','Match opposite sum','Look up the count of earlier pair sums that cancel this pair.')]),
2486:([R('ifmatched==length','Evaluate prefix','Check if the chosen target prefix appears in source order.')],[R('ifmatched<len(t)','Compare next required letter','Match the next target letter when possible; remaining letters need appending.')]),
1052:([R('best_extra=max','Evaluate suppression period','Compare additional recovered customers for the chosen window.')],[R('ifright-left+1==minutes','Evaluate current period','Compare the extra satisfied customers in this full window with the best extra.')]),
1208:([R('ifcost>maxCost','Check conversion cost','Stop this start if the selected interval costs more than budget.')],[R('best=max','Update affordable window','Expand right, shrink left when over budget, and retain the longest affordable interval.')]),
978:([R('ifsign==0','Check alternating sign','A zero or repeated comparison sign breaks the turbulent interval.')],[R('best=max','Update rising and falling lengths','Extend the opposite-sign ending if possible; equality resets the run.')]),
791:([R('rank=','Create rank ordering','Assign relative positions to the required characters.'),R('chars=sorted','Order letters','Reorder by specified rank, leaving unspecified characters afterward.')],[R('counts[char]=','Count occurrence','Record character frequencies.'),R('answer.append','Emit character group','Take all copies in specified order; append remaining groups at the end.')]),
12:([R('answer.append','Translate a decimal place','Choose the Roman segment for the current decimal digit.')],[R('num-=value','Emit Roman token','Choose the largest allowed token fitting the remainder, and subtract its value.')]),
43:([R('partial[left+right+1]=','Build partial product','Multiply the selected digits and carry to form the shifted partial product.'),R('answer[index]=','Add partial product','Combine the partial product with the accumulated result digit by digit.')],[R('answer[left+right]+=','Multiply digit pair','Add the digit product into the two corresponding output positions, including carry.')]),
38:([R('next_term+=','Describe digit run','Append its run length and digit.'),R('term=next_term','Finish sequence term','Use the completed term as the next input.')],[R('pieces.append','Describe digit run','Store count followed by repeated digit.'),R('term="".join','Finish sequence term','Join all run descriptions to construct the next term.')]),
2444:([R('ifminimum==minK','Check exact bounds','Count the interval only when its min and max equal the required values.')],[R('total+=max','Count valid beginnings','Count starts after the latest invalid value and no later than the earlier of the latest min and max indices.')]),
273:([R('answer.extend(chunk_words','Translate number group','Read a nonzero three-digit chunk and attach its magnitude scale.')],[R('groups.append','Translate and store group','Convert the current three-digit group and attach its scale before moving to the next group.')]),
})

A.update({
206:([R('nodes.append','Collect node reference','Remember the current original node before following the next arrow.'),R('nodes[index].next=','Reverse an arrow','Reconnect this node to its predecessor in the collected list.'),R('nodes[0].next=None','Finish the reversed tail','The old head becomes the last node and must point to null.')],[R('current.next=previous','Reverse current arrow','Save the original next reference, redirect the current node toward the already-reversed chain and then advance to the saved node.')]),
141:([R('ifcurrentinseen','Inspect node identity','A previously visited reference proves the traversal has entered a cycle.'),R('seen.add','Remember node','Record the current node identity before following its next arrow.')],[R('ifslowisfast','Compare pointer positions','Slow moved one link and fast moved two; meeting at the same node proves a cycle.')]),
20:([R('shortened=s.replace','Remove matched pairs','Reduce adjacent valid bracket pairs; unmatched or misnested brackets cannot all disappear.')],[R('stack.append','Push opener','An opening bracket must wait for its matching closer.'),R('stack.pop','Match and pop','The closer matches the topmost opener, so remove that pair.')]),
19:([R('length+=','Count a node','Walk the whole list to determine its length.'),R('previous=previous.next','Locate predecessor','Move toward the node just before the requested deletion.'),R('previous.next=previous.next.next','Bypass target','Redirect the predecessor’s next arrow around the target.')],[R('fast=fast.next','Move fast pointer','Advance fast to create or preserve the n+1-link gap.'),R('slow=slow.next','Move both pointers','Keep the gap while moving toward the predecessor.'),R('slow.next=slow.next.next','Bypass target','Redirect slow’s next arrow around the target.')]),
138:([R('copies.append','Create matching clone','Allocate a new node with the original value.'),R('copies[index].next=','Connect cloned next','Connect neighboring cloned nodes.'),R('copies[index].random=','Connect cloned random','Find the referenced original’s position and connect to its clone.')],[R('clones[current]=','Create identity mapping','Associate each original node with its separate copy.'),R('clone.random=','Connect both clone links','Map the original next and random references to cloned nodes.')]),
146:([R('results.append','Complete cache operation','Maintain least-to-most-recent key order; a full cache evicts the oldest key.')],[R('results.append','Complete cache operation','Use the map for lookup and the linked list to move accessed nodes to MRU or remove the LRU.')]),
155:([R('results.append','Complete stack operation','Push, pop, inspect the top or scan to find the minimum.')],[R('results.append','Complete stack operation','Synchronize the value stack and minimum-at-depth stack.')]),
394:([R('s=s[:start]+decoded','Decode innermost group','Replace this complete group with its repeated decoded text.')],[R('stack.append','Save outer context','Opening a group saves its prefix and repeat count.'),R('current=prefix+current*repetition','Complete group','Repeat the decoded inner group and attach it to the saved prefix.'),R('current+=char','Add literal character','Include this letter in the active group.')]),
})

A.update({
75:([R('counts[number]+=','Count a color','Record one occurrence of the selected color.'),R('nums[write]=','Fill next position','Write the next color in sorted order.')],[R('nums[low],nums[mid]=','Move zero left','Swap the zero into the left partition.'),R('nums[mid],nums[high]=','Move two right','Swap the two into the right partition; the incoming value still needs inspection.'),R('else:','Keep one in the middle','The current one is already in the middle partition; move the scan forward.')]),
153:([R('best=min','Inspect candidate minimum','Compare this value with the smallest seen so far.')],[R('ifnums[mid]>nums[right]','Choose the remaining half','When the middle exceeds the right boundary, the minimum is to its right. Otherwise retain the middle and left half.')]),
33:([R('ifnumber==target','Inspect selected value','Compare this number with the target.')],[R('ifnums[mid]==target','Inspect middle of search range','If not a match, use the sorted half to decide which half could contain the target.')]),
875:([R('ifhours<=h','Evaluate eating speed','Sum hours for every pile and compare with the time limit.')],[R('ifhours<=h','Test middle speed','If all piles finish in time, retain this speed and search lower; otherwise search higher.')]),
22:([R('break','Reject invalid candidate','The prefix has more closers than openers, so this string cannot be valid.'),R('ifbalance==0','Check completed candidate','A full candidate must end with no unmatched bracket.'),R('answer.append','Save valid combination','The completed candidate has balanced brackets and no invalid prefix.')],[R('ifopened<n','Consider another opener','An opener is legal only if fewer than n have been used.'),R('ifclosed<opened','Consider a closer','A closer is legal only when an unmatched opener remains.'),R('answer.append','Save balanced combination','This valid prefix has reached its required length.')]),
78:([R('answer.append','Save selected subset','The mask selects one independent subset.')],[R('answer.append','Record current subset','Store a copy of this path, then explore extensions.'),R('path.pop','Backtrack','Remove the latest choice before exploring the next branch.')]),
215:([R('ranked=','Sort by descending value','Position k−1 of this ordering is the kth largest.')],[R('heapq.heappush','Consider incoming element','Insert this value into the retained candidates.'),R('heapq.heappop','Discard smallest candidate','Remove the smallest so only the k largest values remain.')]),
981:([R('answer=value','Remember eligible record','This timestamp is no later than the query, so it replaces the earlier answer.'),R('results.append','Complete requested operation','Store the result of this set or get.')],[R('ifrecords[mid][0]<=timestamp','Check middle timestamp','A usable timestamp may have a later usable neighbor; otherwise search earlier records.'),R('results.append','Complete requested operation','Save the set or get result.')]),
23:([R('values.append','Collect next value','Read one node from the input lists.'),R('values.sort','Sort all values','Order all collected values before creating the result.'),R('tail.next=ListNode','Append next sorted node','Create and link the next node of the result.')],[R('heapq.heappush','Add next candidate head','Insert the smallest remaining head from an input list.'),R('tail.next=None','Append smallest node','Detach the selected head and attach it to the end of the merged list.')]),
25:([R('nodes.append','Collect node reference','Remember the next original node.'),R('nodes[start:start+k]=','Reverse complete group','Reverse the order of the selected k references.'),R('nodes[index].next=','Rewire next arrow','Join this node to the next reference in the new order.'),R('nodes[-1].next=None','Terminate the list','The last reference points to null.')],[R('kth_node=kth_node.next','Check group length','Advance one node to confirm a full group exists before changing links.'),R('current.next=previous','Reverse arrow','Point the selected node toward its new successor.'),R('group_prev.next=kth_node','Reconnect group','Link the previous group to the newly reversed group.')]),
295:([R('results.append','Process stream operation','Add the new value or sort and select the middle value(s).')],[R('results.append','Process stream operation','Rebalance the two heaps after an insertion, or read the root(s) for the median.')]),
4:([R('merged.append','Choose smaller front','Append the smallest unmerged value.'),R('merged.extend','Append remaining values','One sequence is exhausted; append the other sequence’s sorted remainder.')],[R('ifleft1<=right2andleft2<=right1','Evaluate partition','Check both cross-array boundaries; if either crosses incorrectly, move the partition of the shorter array.')]),
})

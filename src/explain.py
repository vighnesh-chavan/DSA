"""Turn actual solution statements into a logic walkthrough, separate from the dry run."""
import re
import html
def human(name):
    return name.replace("_"," ")
ROLE={
 "seen":"Remember values already visited so later checks can avoid scanning the entire prefix.",
 "counts":"Track multiplicities; a repeated occurrence changes the count, not the number of distinct keys.",
 "prefix_counts":"Remember how many times each earlier prefix sum occurred; start with the empty prefix.",
 "prefix_sum":"Track the cumulative sum up to the active position.",
 "required_sum":"Find the earlier prefix whose subtraction from the current prefix gives the target sum.",
 "complement":"Find the value that must accompany the current value to reach target.",
 "left_max":"Remember the highest known elevation on the left side.",
 "right_max":"Remember the highest known elevation on the right side.",
 "water":"Use the limiting boundary height, subtract the current elevation, and count the difference.",
 "max_area":"Retain the greatest valid container area encountered.",
 "area":"Compute the width multiplied by the shorter wall height.",
 "width":"Measure horizontal separation between the current walls.",
 "limiting_height":"The shorter wall limits the water level before overflow.",
 "min_price":"Keep the cheapest buy price available so far.",
 "profit":"Evaluate the gain from buying at the saved price and selling at the current price.",
 "max_profit":"Retain the highest nonnegative profit found.",
 "max_length":"Keep the longest valid candidate measured so far.",
 "best_length":"Keep the best interval length to recover the final answer.",
 "min_length":"Keep the shortest qualifying interval found so far.",
 "last_seen":"Record the latest occurrence of each character for the next window decision.",
 "first_index":"Keep the earliest occurrence of each prefix state; it gives the greatest interval length.",
 "current_sum":"Maintain a running sum instead of recomputing the entire candidate.",
 "max_sum":"Keep the largest candidate sum measured so far.",
 "current_max":"Remember the strongest candidate ending at the current index.",
 "current_min":"Remember the smallest candidate ending at the current index; it can become useful after a negative multiplier or in circular sums.",
 "max_frequency":"Track the largest occurrence count used in the window decision.",
 "required":"Record target constraints before scanning the source.",
 "satisfied":"Track how many distinct requirements currently meet their needed counts.",
 "prefix":"Remember information strictly before the current index.",
 "suffix":"Remember information strictly after the current index.",
 "positions":"Map each stored value to its current dense-array index.",
 "last_value":"Save the tail value to fill a removed slot without shifting the array.",
 "buckets":"Group values by their count, allowing high frequencies to be visited first.",
 "forward":"Enforce a consistent mapping from the source to the target.",
 "backward":"Enforce that different source elements cannot share one target.",
 "zeros":"Count zeros currently inside the window.",
 "max_indices":"Maintain candidates for the maximum in order, discarding dominated or expired indices.",
 "min_indices":"Maintain candidates for the minimum in order, discarding dominated or expired indices.",
 "lps":"Store the length of a reusable proper prefix that is also a suffix.",
 "matched":"Track how many initial pattern characters match the text ending here.",
 "candidate":"Keep a possible answer after the comparison/cancellation logic.",
 "best":"Retain the strongest valid candidate seen so far.",
 "answer":"Collect the answer as each valid candidate is found.",
 "left":"Mark the left boundary of the current candidate or unprocessed range.",
 "right":"Mark the right boundary of the current candidate or unprocessed range.",
 "write":"Track the next position where an output value must be placed.",
 "read":"Track the next input position to inspect.",
 "carry":"Keep the overflow from the current digit for the next higher digit.",
 "balance":"Represent the difference between the two contributing counts.",
 "remainder":"Represent the prefix sum modulo k; equal remainders give a divisible difference.",
 "row":"Identify the current matrix row.",
 "col":"Identify the current matrix column.",
 "mid":"Select the midpoint to compare, dividing the remaining search space.",
 "box":"Identify the Sudoku box containing this cell.",
 "total_water":"Accumulate the water already counted; do not confuse this with the physical water visible initially.",
 "total":"Accumulate the result or compute the candidate total used by the next condition.",
 "window":"Represent the current contiguous candidate.",
 "outgoing":"Identify the value that is being removed from the left boundary.",
}
def logic(line):
    s=line.strip()
    if not s:return ""
    if " # " in s:return s.split(" # ",1)[1].strip().capitalize()+"."
    if s.startswith("def "):return "Define the function; inputs are already available."
    if s.startswith(("from ","import ")):return "Use the required standard-library helper for this implementation."
    if s.startswith("for "):
        m=re.match(r"for (.*?) in (.*):",s)
        if m:
            target,source=m.groups()
            if source.startswith("range("):return f"Visit the candidate positions selected by {source}; expose {human(target)} on each iteration."
            if source.startswith("enumerate("):return f"Visit each item of {source[10:-1]} in order, keeping its index and value."
            return f"Process each item in {source}, assigning {human(target)} for this iteration."
    if s.startswith(("if ","elif ","while ")):
        condition=s.split(" ",1)[1].rstrip(":")
        if "left < right" in condition or "left<right" in condition:return "Continue only while two distinct boundary positions remain."
        if "left <= right" in condition or "left<=right" in condition:return "Continue while the remaining interval still contains a candidate."
        if "in seen" in condition:return "Check whether an earlier value already supplies the needed match."
        if "current_sum" in condition and (">=" in condition or "<=" in condition):return "Check whether the active sum satisfies the threshold; adjust the window only when the condition holds."
        if "== target" in condition or "==target" in condition:return "Check whether the current candidate exactly meets the target."
        if "left_max <= right_max" in condition:return "Process the smaller known boundary: the other side guarantees at least that level."
        return f"Test {condition}; the result determines the next branch or whether the loop continues."
    if s=="else:":return "Use the alternative path because the preceding condition did not apply."
    if s.startswith("return"):
        value=s[6:].strip()
        return f"Finish and return {value}." if value else "Finish after performing the requested in-place update."
    if s=="break":return "End this candidate scan; later values in the same scan cannot improve its validity."
    if s=="continue":return "Skip this candidate and move to the next loop iteration."
    if s.startswith("del "):return "Remove the stale key so the structure describes only current values."
    if ".append(" in s:return "Add the new candidate or value to the end of the collection; earlier entries stay in order."
    if ".popleft(" in s:return "Expire the oldest candidate from the front of the deque."
    if ".pop(" in s:return "Remove the candidate that is no longer needed."
    if ".add(" in s:return "Record this value in the set; duplicate values do not create duplicate entries."
    if ".reverse(" in s:return "Reverse this collection in place to restore the required ordering."
    if ".remove(" in s:return "Consume a matched occurrence so it cannot be reused."
    if ".sort(" in s:return "Order the values so the next scan can exploit sorted order."
    if re.match(r"left\s*\+=\s*1",s):return "Move left inward by one, discarding the outgoing position."
    if re.match(r"right\s*-=\s*1",s):return "Move right inward by one, discarding the outgoing position."
    if re.match(r"right\s*\+=\s*1",s):return "Extend the current search or window one position to the right."
    if re.match(r"left\s*-=\s*1",s):return "Expand or scan one position to the left."
    if s.startswith("total_water") and "+=" in s:return "Add the newly counted water units to the running answer."
    if "=" in s:
        left=s.split("=",1)[0].strip().rstrip("+-*/^ ").split("[",1)[0].strip()
        if left in ROLE:return ROLE[left]
        if "get(" in s and "+1" in s.replace(" ",""):return "Increase the occurrence count, using zero for a value not yet seen."
        if "sorted(" in s:return "Order the input values before running the next search."
        if re.search(r"\b\w+\[.*\]\s*=\s*",s):return "Write this value to the indicated position; compare the structure before and after."
        return f"Compute the next {human(left)} value using the expression on the right; inspect it in the next state."
    return "Perform this operation and inspect how the working data changes."

def authored_walkthrough(code, sections):
    lines = code.splitlines()
    starts = []
    first = 0
    for anchor, _ in sections:
        index = next((i for i in range(first, len(lines)) if lines[i].strip().startswith(anchor)), None)
        if index is None:
            raise ValueError(f'Code breakdown section not found: {anchor!r}')
        starts.append(index)
        first = index + 1
    starts[0] = 0
    output = '<h3>Code breakdown</h3>'
    for number, ((_, explanation), start, end) in enumerate(zip(sections, starts, starts[1:] + [len(lines)]), 1):
        snippet = html.escape('\n'.join(lines[start:end]))
        output += (f'<details class="code-part" open><summary>Part {number} · lines {start + 1}–{end}</summary>'
                   f'<pre><code>{snippet}</code></pre><p>{html.escape(explanation)}</p></details>')
    return output


def walkthrough(code, sections=None):
    if sections:
        return authored_walkthrough(code, sections)
    lines=code.splitlines()
    groups=[]
    # Keep the snippets small and avoid breaking a single statement in the middle.
    active=[];start=2
    for i,line in enumerate(lines[1:],2):
        if not line.strip():continue
        if active and (len(active)>=4 or (len(active)>=2 and len(line)-len(line.lstrip())<=4)):
            groups.append((start,active));active=[];start=i
        if not active:start=i
        active.append((i,line))
    if active: groups.append((start,active))
    output='<h3>Code breakdown</h3><p class="muted">Read the implementation in small parts. The interactive above focuses on the algorithm flow; here each snippet is explained separately.</p>'
    for idx,(start,items) in enumerate(groups,1):
        snippet="\n".join(line for _,line in items)
        reasons=[]
        for i,line in items:
            reason=logic(line)
            if reason and reason not in reasons:reasons.append(reason)
        output+=f'<details class="code-part" open><summary>Part {idx} · lines {items[0][0]}–{items[-1][0]}</summary><pre><code>{html.escape(snippet)}</code></pre><ul>'+''.join('<li>'+html.escape(reason)+'</li>' for reason in reasons)+'</ul></details>'
    return output

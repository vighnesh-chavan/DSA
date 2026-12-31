# Learner test findings (live site, commit e470150)

**Status, 31 December 2026:** the findings below were worked through for all groups, A to E, on all four sheets.
Left as they are on purpose: long walkthroughs, rows that scroll sideways inside a phone diagram, dry runs with the
same answer as the example, the small cells in 909, the slanted old link in 21, the close edge labels in 518 and the
"empty" slots in 230. After the fixes, changed lessons were looked at in sampled steps, not every step.
ALL | 10,197 step questions use 6 wordings, picked by diagram type; on all 800 walkthroughs the step before "Done" asks what is next although nothing is
242 F | the tally entry that changes is not highlighted
49 B | picture never shows the sorted letters of each group, though they are what is compared
125 F | green = "left" pointer and also "matched" (two meanings)
125 B | puzzle stops at a dull step (keep n -> keep i)
READ: 1 242 125 121 49 238
128 F | purple cell (= the value just below is present) has no legend; 100 and 200 take 3 steps each to say "length 1"
15 F | dry run is the walkthrough example minus one -1, same answer
15 F | step 16 says "For each a": no such name; "anchor" never explained; moving from first=0 to first=1 is not narrated
53 F | first number (-2) is never shown being taken; step 2 already talks about "carried sum -2"
209 B,F | min_length shows "7 (none yet)" while target is also 7: looks like a real length
PUZZLE dull | 128F 5B 424B 11B 48B
CARDS | key-idea cards use much harder English than the lesson (frequency vectors, historical/stale maximum, optimal interval)
READ: 128 560 15 11 3 424 209 53 48 5 347 380 42 76
4 B12 | TEXT BUG "left plain merge carries on regardless" (should be "A plain merge")
READ (text): sheet B group A all
MAP not highlighted (entry that changed): 242F 560F 347B 347F 36F 451B 451F 2461F 1358F 981B 981F 437F 947F 659F 316F 140F 1124F
104 B | text says "pile", value card says "stack"
236 F | walk from 3 to 5 to 6 (and 5 to 2 to 7) is not narrated; step 2 is already "Found 6"
236 | dry run reuses the walkthrough tree with other targets
787 | dry run is the walkthrough map minus one flight; wording "too dear"
743 684 | cards count an unused slot 0 ("distance=5 entries" for 4 nodes, "parent=7 entries" for 6): never explained
READ (text): sheet C group A all
84 F11 | "The final 0" appears without ever saying a 0 was added at the end
253 | problem says "half-open" without explaining it
416 F | 45 steps, most say "still out of reach": repetitive
DRY RUN too close: 15 494 930 75 37 621 678 10 659 97 946 (same answer) 236 787 827 239 (nearly the same input)
CARDS | 151 lessons use a term on the card that appears nowhere else in the lesson
READ (text): sheet D group A all. PICTURES seen: sheet A group A 1 242 125 121 49 238 128 560 15 209 53 48 5 347; B 206 21 141 20 155 394 75 153 33 875 4 23 215 295; C 104 543 103 105 199 236 (bar hid parts of 23 103 105 199)

## Added after resume
- 543 B/F: last step colours whole tree green, longest path never highlighted (seen at 1366x768).
- 206 B step 16: text about node 1, orange rewire pointer still on node 2 (seen at 1366x768).
- Button bar over tall diagrams = capture artifact only (checked 543 206 103 21 105 at laptop+phone).
- Similar dry-runs also: 649 155 48 856 63.
- Group A TEXT: all 80 read. 141 card uses "modulo the cycle length"; 141 F step 4 fine.
## Sheet A Group B (text read in full, 20 lessons)
- 151: narration says "double space"/"Two spaces in a row" - check that the example shows it
- 167: dry-run answer [3,4] is identical to the worked example's answer.
- 567 F step 2: "counts as a surplus of −1" - debt/surplus with negative numbers confuses.
- 152 F: first value (2) never shown being taken; step 2 starts at position 1 (same as 53).
- 1004 B 35 steps, 525 B 30 steps: long, repetitive.
- 151 and 58 (sheet A): CONFIRMED: example input has double/edge spaces but the page collapses them (HTML white-space), so the learner sees " sky is blue " while the walkthrough talks about "the double space". 58 same.
## Sheet B Group B (text read in full, 20 lessons)
- 46 F: only release of slot 1 is shown; releases of slots 2 and 3 (e.g. steps 8->9, 11->12) happen silently. Plan uses "Recurse". 14 of 35 steps are "Skip N".
- 160: example keys "prefixA/prefixB/common" are test-fixture words, unexplained to a learner.
- 142 F step 6 / 287 F step 8: "a whole number of laps" is the hardest idea and is asserted, not shown.
- 34 F: value card "strict=False/True" unexplained. 39 B 45 steps mostly the same sentence; 131 card "mask".
- (39 B skips 5 mixes but says so in an "In between, not drawn" note: OK)
## Sheet C Group B (text read in full, 20 lessons) - reads clearly overall
- 572 F: card shows "token=None" while text says the item is "#". Step 4 "Prepare for mismatches" compresses the whole KMP table idea into one sentence. Dry-run uses the same pattern tree [4,1,2] as the example.
- 721 F: "leader" is used from step 6 without being introduced. 399 F: card named "potential" unexplained.
- 1631 B: going back to an earlier cell is not narrated (13->14).
## Sheet D Group B (text read in full, 20 lessons)
- 212 F: steps come in the wrong order for a reader: "oat found" (4) then "Follow t" (5); "oath found" (6) then "Follow h" (7).
- 678 B: step 2 already sits at position 3 with the star read as ")"; reading positions 0-2 is never shown. Wording "stars read as nothing and nothing".
- 435 dry-run: same answer (2) and nearly the same intervals as the example.
- Long/repetitive: 213 B 34, 435 B 34, 518 B 34, 402 B 37, 763 B 32, 763 F 29, 279 F 27.
GROUP B TEXT: all 80 read. Pictures of Group B: none yet.
## Sheet A Group C (text read in full, 20 lessons)
- 268 F: XOR is used from step 2 ("6 XOR 0 XOR 5 = 3") with no explanation of how a XOR is worked out; a beginner cannot check any line. (check picture for bits)
- 643 B: card max_sum=2 is shown from step 2, before that sum has been worked out (step 6). 16 B same idea: best=11 before the first triple is added.
- 26: problem text has test wording "Tests display [returned k, mutated array[:k]]".
- Long: 918 B 45 steps, 643 B 27.
## Sheet B Group C (text read in full, 20 lessons) - clear overall
- 69: dry-run x=30 has the same answer (5) as the example x=26.
- 973 F last step: "about log k work". Complexity/work wording in the walkthrough's closing steps: see cx.txt scan (rule says keep complexity and work counters out).
- 40 B 43 steps, 40 F 37 steps: long; 1249 B 27.
## Sheet C Group C (text read in full, 20 lessons)
- 1319 B: 32 steps, about 25 of them "Cable x-y adds nothing": tiring, little learned. 1971 B: 23 steps, 13 are "both ends already reached"/"no use yet".
- 437 F: removing totals for 2 and 1 is not shown (step 8 says "were already removed"); clean-up after 11 also not shown.
- 437 B step 3: two different paths found in one step.
- 1971 F steps 9-10: step 9 says all neighbours of 3 are marked before step 10 checks them.
- Cards: 437 "prefix", 332 "Hierholzer / Euler trail", 1584 "dense Prim / cut property", 337 "postorder tree DP", 1293 "dominance pruning", 752 "frontier": harder than the lesson.
## Complexity / work wording inside the walkthrough (scan of all 400): 93 sentences in 70 lessons (cx.txt), e.g. 15, 16, 53, 238 "n x n", 368 "2 to the power n", 18 "fourth power", 973 "log k", 329 B "3 visits for this start" in the calculation line of nearly every step. AGENTS.md says complexity is stated only below, with the code. (Scan also catches a few harmless lines: 221, 51, 49, 189.)
## Sheet D Group C (text read in full, 20 lessons)
- 211 B: words are added bat, bad, cow but compared in the order bad, bat, cow; step 1 calls it a "list" while the plan says "set". Order looks wrong to a beginner.
- 315 F: Fenwick tree/"blocks" used without explaining which columns a block covers (307 explains it, 315 does not).
- 307 F: block rule ("largest power of two that divides its number") is dense for a beginner.
- 123 F step 2: all four values change in one step; labels are code names buy1/sell1/buy2/sell2.
- 329 B: work counter in calculation line; 25 steps, mostly repeats.
- 474 B card "mask=0001" unexplained. 729 "half-open" in problem text unexplained.
- Long: 85 F 43, 474 F 31, 221 B 25.
- Dry-run same answer as example: 97 (true), 659 (true, near-same numbers), 846 (true), 456 (true), 376 (4).
## Sheet A Group D (text read in full, 20 lessons) - clear overall
- 443: DRY-RUN IS A CLONE: xxx y zz is the worked example aaa b cc with other letters, answer the same.
- Dry-run same answer: 290 (false), 165 (-1), 240 (true), 844 (true), 1493 (5), 1456 (3).
- 27 and 443: problem text has test wording "Tests display [returned k, mutated array[:k]]"; 1493: "nonempty-or-zero run of ones" unclear.
- 349 B: 23 steps, mostly "no match". 1838 B 20.
- 1438 F step 12: "candidates it dominates" - hard word.
## Sheet B Group D (text read in full, 20 lessons) - clear overall
- 1552 F: step 2 compares with 6 but no step says "first guess = 6 (middle of 1..12)"; first ball at 1 is never shown being placed. Every later guess (3, 4, 5) also starts without being announced. 26 steps.
- 378 F: first guess 8 is not introduced, and k is also 8, so "12 > 8" reads as comparing with k. 24 steps.
- 719 F: numbers get sorted without a step for it (input 9,1,4,6); 21 steps.
- 1046 dry-run same answer (1).
## Sheet C Group D (text read in full, 20 lessons) - clear overall
- 1254: problem never says 0 = land, 1 = water, but the steps speak of land and water from step 1.
- 1514: expected output 0.140625, walkthrough shows 0.1406 (rounding not mentioned). B has 30 steps, 21 of them "changes nothing".
- 404 B, 700 B, 841 F: text says "pile", value card says "stack" (same as 104).
- 886 B: value card "mask=00001 (B: 1)" unexplained.
- Long/repetitive: 433 B 30, 909 B 27, 909 F 25, 886 B 26, 530 B 23.
- Dry-run same answer: 653, 886 (true), 841, 990 (false; 990 is also nearly the same input).
## Sheet D Group D (text read in full, 20 lessons)
- 738 B: 36 steps, 33 of them "13xx fails" one number at a time: most tedious walkthrough so far.
- 312 B 43 steps and 188 B 17: step 2 starts at the very end of the recursion ("Row 8: burst 8 now", "Day 3, free, 2 trades left") without saying how we got there. Beginner is lost at once.
- 327 F: the list of running sums (0, -2, 3, 2, 4) is never worked out in a step; step 2 already says "Start at sum 0". 327 F/493 F: splitting into halves is not shown as a step, only merges.
- 870 F: sorting nums1 and ordering the targets has no step of its own.
- 2104 F: hard; counting "1 place to start, 2 to end" comes with little lead-in.
- 731: "[10, 20)" notation / "half-open" not explained.
- Long: 312 B 43, 343 B 33, 962 B 30, 870 B 26.
## Sheet A Group E (text read in full, 20 lessons) - clear overall
- 38: brute force and optimized walkthroughs are step-for-step identical (13 steps, same words); only the last line differs. Second tab teaches nothing new.
- 58: double-space collapse bug (already logged; "2 leading spaces" not visible in the input).
- 791 F: value card shows an empty "" piece after "No z to write" (answer=[cc, bb, ""]).
- Long: 13 B 23 (15 plain "Add the X"), 978 B 23.
- Dry-run same answer: 696 (4), 409 (5), 459 (true).
## Sheet B Group E (text read in full, 20 lessons)
- 1760 F, 2187 F: words say "high = 6" / "Low and high meet", but the value cards call them left and right. Learner cannot match the names.
- 385 B: step 12->13 jumps into the inner list "[-3,6]" without saying so, and positions restart at 1, so "Read - at position 1" looks wrong. 25 steps.
- 52 F: cards columns/descending/ascending/available are raw 0101 bit patterns, never explained; placing a queen has no step of its own. Closing "17 positions visited" is a work counter. Dry-run n=5 => 10 is too big to do by hand.
- 1801: brute force and optimized are step-for-step identical (12 steps), like 38.
- 216 F 45 steps, 93 F 34, 52 B 26, 47 F 25: mostly repeats. 216 B says 512 subsets but numbers them "of 511"; card "mask".
- 2402 F closing: "log of the number of rooms" (complexity wording).
- 1353 F: card talks about jumping over empty days, never happens in the example.
- Dry-run same answer: 1834, 1942, 2402, 1642, 154.
## Sheet C Group E (text read in full, 20 lessons)
- Too many near-identical steps: 1334 F 41, 847 B 40 / F 36, 1579 B 34, 924 B 34, 1722 B 24, 1557 B 24.
- 1579 B: set numbers jump 16 -> 41 (check note); 924 F closing "constant time" (complexity wording).
- 669 B: starts at the deepest node 1 with no word on why (same as 312 B, 188 B).
- 847: "state" and mask bits carry the idea, only half explained; beginner-hard.
- Dry-run same answer: 1368 (1), 1334 (3).
## Sheet D Group E (text read in full, 20 lessons)
- 765 B: after "All couples together" it tries another repair without saying the earlier swaps were undone (steps 5, 8, 11).
- 264 F: the first ugly number 1 is never shown being placed; walkthrough opens with "ugly number 2".
- 1425 B: best sum at position 0 never shown, step 2 already uses it.
- 2281 F: "double" row (running totals of running totals) never worked out, and it is the whole trick. 2355 F: "books minus position" rule hard, no picture of why.
- 857 F, 720 F: sorting has no step.
- 649 F "constant time", 2281 B "grows with the square" (complexity wording).
- Long: 732 F 42 / B 29, 1124 B 38, 1673 B 37, 2866 B 27, 330 B 25 (18 plain "Total N is covered").
- Dry-run same answer: 649, 1124, 330, 765.
TEXT READING COMPLETE: 400/400.
## Layout check by script, every step of all 400 (1366x768 and 390x844)
- No page errors, no page scrolling sideways, no text outside a diagram.
- Phone: 140 lessons have a row that needs sideways scrolling inside the diagram. Laptop: only 23 and 637.
- Phone text overlap: 206 F steps 1-2 (current / previous labels), 433 F steps 2-3 (gene labels).
- 85 walkthroughs (74 lessons) end on "Done" with a side panel reading "empty"/"none yet" (3 B, 264 B, 847 F).
## Pictures (4 sampled frames per walkthrough, button bar hidden)
- 847: "at 0: 012" state chips are cryptic (means at node 0, seen 0,1,2).
- 264 F: first frame already has 1 placed, never explained.
- 76 B/F: at Done the text row still highlights the last window tried (C / ANC), not the answer BANC.
- 525 F: map chips '0 → −1' and '−1 → 0' look like a riddle (balance and position are both small negative numbers).
- **349 B: a match is drawn in RED** (4=4 step 2, 6=6 step 17), same colour as "no match". Its twin 350 uses green. Wrong colour, misleading.
- Final picture has no highlight at all in many walkthroughs; matters where there is one specific answer: 16 B/F (which three numbers?), 205 B/F (which letters clash?).
- 791 F: the answer being built is never drawn, only the letters left. 273 F: finished groups end in reverse order on screen, the final join is not drawn.
- 443, 349, 38, 240, 1838 etc otherwise clear. SHEET A pictures 1-25 (all 100 lessons) looked at.
### Sheet B pictures (sheets 26-33 looked at)
- Labels drawn on top of arrows, arrow hard to see: 21 B steps 11 and 14 ("from", "head"), 143 F step 8 ("first"), 160 B/F (a, b on the joining link, which also has no arrowhead), 25 F step 26.
- 21 F step 3: slanted old link passes behind node 4, looks like it points to 4.
- 142 B step 7: "head" label cut off at the bottom edge.
- 22 B Done: picture still shows the last rejected candidate "))))))".
### Sheets 34-41
- 39 B, 46 B: at Done the top row is just empty boxes (a blank picture above the answer).
- 131 F Done: a leftover single table row ("a 0") stays under the finished tree.
### Sheets 42-49
- 2208 B MISLEADING: bars are rescaled every step, so after halving everything the last picture looks as tall as the start (6 drawn as high as 12 was). Learner cannot see the shrinking.
- 876 F step 2: slow (node 2) is drawn ahead of fast (node 1), because slow moves first and fast second in separate steps; "fast" behind "slow" looks wrong.
- 1046 B steps 2,4,8: two stones are highlighted, but the row "The two being smashed" says none.
- 47 B Done shows "? ? ?"; 47 F Done all grey, saved orderings not marked in the tree (93 F and 216 F do mark them).
- 2187 F step 9: "left 13" label touches the "right 14" arrow.
### Sheets 50-57
- 37 B/F: sudoku rows 6-8 hidden behind the button bar in the capture (TO CHECK at real laptop/phone size).
- 787 F Done: winning route 0-2-3 not marked on the graph (B marks it). 743 B Done nothing marked.
- 133 B/F: address labels (A1, A2, B1, B2) sit on top of the link lines; step 12 F hides the 1'-4' arrowhead.
- 543, 98, 124: labels under nodes cross the branch lines (readable, crowded).
- 994 F Done: one orange still purple "waiting in the queue" and the queue is not empty.
### Sheets 58-65
- 108 B/F: half-built pieces float side by side (root 0 is drawn to the right of -10 at the same height, not above it), so the tree seems to jump; B and F pictures are almost the same.
- 310 F steps 2+: "0 links" under nodes whose links are drawn (counting not done yet), reads as false; node 2's label is above it while the header says "Under each vertex".
- 337 B: "solved 2x" under nodes is a work counter (rule: none in the interactive).
- 437 F Done: the found paths are neither listed nor marked in the tree (B lists them).
- 752 F Done: the meeting code 0900 not highlighted in the two lists. 
- 947 B/F: "shares a row/column" is two-way but drawn with one-way arrows, and B and F arrows point opposite ways.
- 1293 B/F: cells like "square 0" and "1, 0" hard to decode.
- 547 B/F: big blank matrix row at the start and at Done.
- 1631 F Done: winning path not marked (B marks it).
### Sheets 66-73
- CORRECTION: 1254 DOES say "0 = land, 1 = water" above the grid (only the problem text/steps don't). Drop to minor.
- 515 B Done: answer row not in the picture, only "queue empty / row empty".
- 1129 B/F: red and blue arrows are drawn grey with letters R/B, never red/blue.
- 1722 B/F: allowed swaps drawn as one-way arrows.
- 909 B/F: "20->7" and "9:2" cramped in cells, hard to decode.
- 959 F: triangles of a cell drawn as separate circles, no slash visible; hard to link to the input.
- 1462 F Done: questions and yes/no answers not in the picture (B has the table).
- 1514: header says "under node" but some numbers are above/left.
### Sheets 74-81
- 2115 B step 2 BUG?: status column already says "missing bun" / "missing eggs" for burger and cake before they are checked; card "changed" stays False on the steps that make something (4, 7, 10) and turns True one step late.
- 84 F Done: the best rectangle is not drawn (B draws it).
- 122 F Done: the collected rises are not marked. 300 F Done: nothing marked.
- 300 B/F: calls the answer an increasing "run"; the numbers need not be next to each other, and "run" suggests they are.
- 62 F: header says faded values are overwritten, but at Done they all come back.
- 847 F Done: states row says "none yet".
- 1579 B/F: the 2-3 link passes right behind nodes 1 and 4, looks joined to them.
- 63 B Done: whole tree grey, answer 3 not marked. 72 B / 122 B Done: tree collapses to the top two levels.
### Sheets 82-89
- 120 B: header says "Number below each circle" but the numbers are drawn above (F draws them below).
- 402 B Done: result row reads 0219 while the answer is 219 (F shows both).
- 212 F: green means "word still NOT found" in the tree, opposite of B where green = found.
- 45 F Done: the jumps taken are not shown. 846 F: finished groups never drawn (B lists them).
- 64 B Done: grey, cheapest path not marked (F marks it).
### Sheets 90-100
- 85 F, 2866 B: bars rescaled between steps (85 F: height 1 in row 0 drawn as tall as height 3 later; 2866 B: 5 drawn as tall as 6), same fault as 2208 B.
- 327 F "high" and 493 F "j" point at empty space past the last box; "j" is unexplained as a label.
- 174 B/F Done: best route not marked on the dungeon.
- 720 F Done: apple and apply both green, answer (apple) not singled out.
- 472 B/F, 264 B, 327 F, 493 F Done: leftover "empty"/"none yet"/"no candidate yet" panels.
- 343 B, 188 B, 312 B start at the deepest call.
- 1944 F Done: 10 and 11 stay blue with no meaning.
- 630, 715, 732: time scale changes between steps (minor).
- 37 at 1366x768 and 390x844: board, text and buttons all fit together; the hidden rows were a capture effect only. NOT a bug.

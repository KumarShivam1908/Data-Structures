# DSA Revision

Problems grouped by pattern. Cover the "Key idea" column and try to recall it first.

## Boyer-Moore Voting

**Spot it:** "appears more than n/2 (or n/3) times", a majority is guaranteed, O(1) space wanted.

| Problem | Key idea | Don't forget | My attempt | Optimal | Notes |
|---|---|---|---|---|---|
| Majority Element-I (LC 169) | Different values cancel each other out, and the majority survives | If a majority isn't guaranteed, count the candidate in a second pass | Hash map: O(n) time, O(n) space | O(n) time, O(1) space | [PDF](Reviews/Majority%20Element-I.pdf) |

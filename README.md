# DSA Revision

## Problems

| # | Problem | Pattern | Solution |
|---|---|---|---|
| 1 | [Majority Element-I](https://leetcode.com/problems/majority-element/) | [Boyer-Moore Voting](#boyer-moore-voting) | [PDF](Reviews/Majority%20Element-I.pdf) |

# Patterns

Cover the "Key idea" column and try to recall it first.

## Boyer-Moore Voting

**Spot it:** "appears more than n/2 (or n/3) times", a majority is guaranteed, O(1) space wanted.

| Problem | Key idea | Don't forget | My attempt | Optimal |
|---|---|---|---|---|
| Majority Element-I | Different values cancel each other out, and the majority survives | If a majority isn't guaranteed, count the candidate in a second pass | Hash map: O(n) time, O(n) space | O(n) time, O(1) space |

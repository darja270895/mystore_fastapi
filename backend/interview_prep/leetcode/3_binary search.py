'''
Given an array of integers nums which is sorted in ascending order, and an integer target,
write a function to search target in nums. If target exists, then return its index. Otherwise, return -1.
'''
import pytest


class Solution:
    ''' Time complexity - O(log n). Space - O(1)'''
    def search(self, nums: list[int], target: int) -> int:
        start, end = 0, len(nums)-1 #fixing start and end position
        while start <= end: #whiltewe haven't reached the end
            mid = start + end // 2 #cut to mid - optimal for binary search
            if nums[mid] == target:
                return mid
            elif nums[mid] > target:
                end = mid -1 #moving search to the right of the mid
            else:
                start = mid + 1 # moving search to the left of the mid
        return -1
class Solution_bisect:
    def search(self, nums: list[int], target: int) -> int:
        from bisect import bisect_left
        #returns the leftmost index where target can be inserted into a sorted list
        i = bisect_left(nums, target) #find the index of the first element that >= target
        return i if i < len(nums) and nums[i] == target else -1

@pytest.fixture
def get_solution():
    solution = Solution()
    return solution.search


@pytest.mark.parametrize("arr, target, result", [
    ([-1, 0, 3, 5, 9, 12], 9, 4),
    ([-1, 0, 3, 5, 9, 12], 2, -1)
])
def test_solution(arr, target, result, get_solution):
    funct_res = get_solution(nums=arr, target=target)
    assert funct_res == result, f"Test hasn't passed for array: {arr}"

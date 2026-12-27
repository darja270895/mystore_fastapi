'''
Given an integer array nums sorted in non-decreasing order,
remove the duplicates in-place such that each unique element appears only once.
Return the number of unique elements k. The first k elements of nums should hold the final result.
'''
import pytest
# [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]

def fast_slow_pointers(nums):
    s = set(nums)
    return list(s)

def fast_slow_pointers1(nums):
    pointers = {}
    for item in nums:
        if item not in pointers['slow']:
            pointers['slow'].append(item)
    return pointers['slow']



@pytest.fixture
def f_fast_slow_pointers():
    return fast_slow_pointers1

@pytest.mark.parametrize("nums, result", [
    ([0, 0, 1, 1, 1, 2, 2, 3, 3, 4], [0,1,2,3,4])
])
def test_fast_slow_pointers(nums, result, f_fast_slow_pointers):
    ex_res = fast_slow_pointers(nums)
    assert ex_res == result
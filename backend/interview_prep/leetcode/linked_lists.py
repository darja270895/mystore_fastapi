# Definition for singly-linked list.
import pytest
from pydantic_core.core_schema import custom_error_schema
from pymupdf import string_in_names_list


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def list_to_linked(nums):
    """Helper: converts a Python list [2, 4, 3] to a LinkedList 2 -> 4 -> 3."""
    dummy = ListNode()
    current = dummy
    for n in nums:
        current.next = ListNode(n)
        current = current.next
    return dummy.next

def linked_to_list(node):
    """Helper: converts a LinkedList 2 -> 4 -> 3 back to a Python list [2, 4, 3]."""
    result = []
    current = node
    while current is not None:
        result.append(current.val)
        current = current.next
    return result



class Solution3:
    def addTwoNumbers(self, l1: ListNode | None, l2: ListNode | None) -> ListNode | None:
        dummy_head = currentnode = ListNode(0)
        carry = 0 #0 or 1
        while l1 or  l2 or carry:
            if l1:
                carry += l1.val
                l1 = l1.next
            if l2:
                carry += l2.val
                l2 = l2.next
            currentnode.next = ListNode(carry % 10)
            currentnode = currentnode.next
            carry = carry // 10
        return dummy_head.next



class Solution:
    #O(max(m, n)) - complexity
    def addTwoNumbers(self, l1: ListNode | None, l2: ListNode | None) -> ListNode | None:
        new_listnode = currentnode =  ListNode(0) #empty placeholder node
        curr_summ = 0 #holds the leftover from prev digit
        while l1 or l2 or curr_summ:
            if l1:
                curr_summ += l1.val
                l1 = l1.next
            if l2:
                curr_summ += l2.val
                l2 = l2.next

            currentnode.next = ListNode(curr_summ % 10) #create next node and move value there
            currentnode = currentnode.next

            curr_summ = curr_summ // 10 # move to another member
        return new_listnode.next

@pytest.fixture
def addTwoNumbersfixture():
    solution = Solution3()
    return solution.addTwoNumbers
@pytest.mark.parametrize("numb_test, l1, l2, expected",[
    (1, [2,4,3], [5,6,4], [7,0,8]),
    (2, [5], [5], [0,1]),
    (3, [0], [3,2,1], [3,2,1])
])
def test_add_two_numbers (numb_test, l1, l2, expected,addTwoNumbersfixture):
        l1 = list_to_linked(l1)
        l2 = list_to_linked(l2)
        res_funct = addTwoNumbersfixture(l1, l2)
        actual = linked_to_list(res_funct)
        assert expected == actual, f"Test {numb_test} failed"





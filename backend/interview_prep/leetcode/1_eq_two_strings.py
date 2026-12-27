'''Даны две строки, состоящие из строчных латинских букв и символов удаления (#) backspace.
Проверить, равны ли эти строки с с примененными backspace.'''

import pytest


class Solution1:
    def backspaceCompare(self, str1, str2) -> bool:
        ''' O(n + m) time and O(n + m) space. n - len(str1), m - len(str2) '''

        def build(string: str) -> list[str]:
            stack = []
            for char in string:
                if char == '#':
                    if stack:
                        stack.pop()  # O(n)
                else:
                    stack.append(char)
            return stack

        return build(str1) == build(str2)


class Solution2:
    def backspaceCompare(self, str1, str2) -> bool:
        ''' Two pointers - O(n) time and O(1) space
            Solution - iterate backwards
        '''

        s1 = len(str1) - 1  # add last pointer to str1
        s2 = len(str2) - 1  ##add last pointer to str2

        while s1 >= 0 or s2 >= 0:  # iterate over 2 lists in one WhileLoop
            skip_str1 = 0  # flag to cut string in next iteration
            while s1 >= 0:  # while we hasn't reach end of string
                if str1[s1] == '#':
                    skip_str1 += 1  # if symbol # - mark flag to cut string in next iteration
                    s1 -= 1  # next symbol from end
                elif skip_str1 > 0:  # if flag
                    skip_str1 -= 1  # remove flag
                    s1 -= 1  # and cut string to 1 from end
                else:
                    break  # if letter is ok - break loop and compare

            skip_str2 = 0
            while s2 >= 0:
                if str2[s2] == '#':
                    skip_str2 += 1
                    s2 -= 1
                elif skip_str2 > 0:
                    skip_str2 -= 1
                    s2 -= 1
                else:
                    break

            if s1 >= 0 and s2 >= 0:
                if str1[s1] != str2[s2]:
                    return False  # first position where there is mismatch - return false and break loop
            elif s1 >= 0 or s2 >= 0:
                return False  # if length of 2 strings is not equal - consider it as False
            s1 -= 1  # decrement
            s2 -= 1  # decrement

        return True  # if we haven't received any False yet - these Strings are equal


@pytest.fixture(params=[Solution1, Solution2], ids=[Solution1, Solution2])
def solver(request):
    return request.param()


@pytest.mark.parametrize("first, second, result", [
    ('ab#c', 'ad#c', True),
    ('ab##', 'cd##', True),
    ('ab#c', 'ac#b', False),
    ("a#c", "b", False),
    ("a##c", "#a#c", True)
])
def test_two_strings_equal(solver, first, second, result):
    assert solver.backspaceCompare(first, second) == result, f"Test failed on {first} and {second}. Solution: {solver}"

'''На вход подаетса не пустая строка. Необходимо вернуть самый длинный палиндром в длинной строке'''
import pytest


def longest_palindrome(string: str) -> str:
    '''Main logic: итерируемся по строке посимвольно. Смещая центр правее.
    Вызываем ф-ию expand c 2 видами параметров (четная,нечетная длина) '''

    def expand(left: int, right:int) -> str:
        while left >= 0 and right < len(string) and string[left] == string[right]:
            #
            left -= 1
            right +=1
        return string[left+1 : right] #slicing string
    res = ""
    for i in range(len(string)):
        res = max(res, expand(i,i), expand(i, i+1), key=len)
    return res

@pytest.fixture
def solution():
    return longest_palindrome

@pytest.mark.parametrize("string, palindrome", [
    ('baac', 'aa'),
    ('abaababb', 'abaaba'),
    ('abcba', 'abcba')
])
def test_max_palindrome(solution, string, palindrome):
    assert solution(string) == palindrome
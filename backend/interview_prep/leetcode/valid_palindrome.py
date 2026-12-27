'''
Given a string s, return True if it is a palindrome after converting all uppercase letters to lowercase
and removing all non-alphanumeric characters.
'''
import pytest

def valid_palindrome(string: str) -> bool:
    '''complexity O(2n)'''
    converted = "".join(char for char in string.upper() if char.isalnum())
    flag = True
    for position in range(len(converted) // 2):
        if converted[position] != converted[-position-1]:
            flag = False
    return flag

@pytest.fixture
def palindrome_fixture():
    return valid_palindrome

@pytest.mark.parametrize("string, expected", [
    ("aba", True),
    ("5truurt5", True),
    ("4hth5", False),
    ("t-rrt", True),
    ("A man, a plan, a canal: Panama", True),
    ("race a car", False),
])
def test_palindrome(string, expected, palindrome_fixture):
    res = palindrome_fixture(string)
    assert res == expected, f"String {string} failed"



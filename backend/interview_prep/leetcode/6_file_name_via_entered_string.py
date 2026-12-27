'''написать ф-ию которая определит
является ли введенная строка подпоследовательностью названия файла
IDESearch('crdle', 'crocodile.txt') true
IDESearch('le', 'crocodile.txt') true
IDESearch('el', 'crocodile.txt') false
IDESearch('coco', 'crocodile.txt') true
IDESearch('crdleee', 'crocodile.txt') false
IDESearch('crkdl', 'crocodile.txt') false

'''

class Solution:
    def ide_search(self, subsequence: str, filename: str) -> bool:
        iterator = iter(filename)
        return all(char in iterator for char in subsequence)

class SolutionPointers:
    '''O(n) time complexity O(1) space complexity'''
    def ide_search(self, subsequence: str, filename: str) -> bool:
        if not subsequence:
            return False

        s_ind = 0
        s_len = len(subsequence)

        for char in filename:
            if char == subsequence[s_ind]: #if char from filename in subsequence
                s_ind += 1
                if s_ind == s_len: #if we finished the whole subsequence
                    return True
        return False

s = Solution()
print(s.ide_search('crdle', 'crocodile.txt'))
print(s.ide_search('cl', 'crocodile.txt'))
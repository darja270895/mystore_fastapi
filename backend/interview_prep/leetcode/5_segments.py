'''Дано множеcтво из N целочисленных отрезков на оси Ox.
Необходимо найти одну пару непересекающихся отрезков
Пример: [[20, 30], [19, 21], [20, 26], [29, 35]]
Ответ: [20, 26] [29, 35] или [19, 21] [29, 35]
'''

class Solution:
    '''O(n) Time complexity. O(1) Memory complexity'''
    def find_disjoint_parts(self, segments: list[list[int]]) -> tuple[list, list] | None:
        if len(segments) < 2:
            return None
        min_right_segment_border = min(segments, key = lambda n: n[1]) #min правая граница
        max_left_segment_border = max(segments, key = lambda n: n[0]) #max левая граница

        if min_right_segment_border[1] < max_left_segment_border[0]:
            return min_right_segment_border, max_left_segment_border
        return None

segments = [[20, 30], [19, 21], [20, 26], [29, 35]]
s = Solution()
print(s.find_disjoint_parts(segments))



'''
У Васи завалялись пакеты разного размера а(целые числа)
Известно что пакет размера Y можно засунуть в пакет размером X только если X>Y
Помогите Васе понять сможет ли он сделат удобную структуру пакетов для себя.
Васе бует удобно если у него останется всего 1 пакет а внутри каждого из пакетов будет не более 2 других пакетов
A = [4,3,2,1] true
A = [3,3,3,4] false
A = [3,2,2,1] true
'''


class Solution:
    def pack_packages(self, bags: list) -> bool:
        '''Time complexity O(n log n) Space complexity O(n) '''

        total = len(bags)
        if total <= 1:
            return False
        bags.sort(reverse=True) # O(n log n) ans space O(n)
        if bags[0] == bags[1]:
            return False

        available_slots = 2
        current_size = bags[1]
        current_count = 1

        for ind in range(2, total): #O(n) for single path
            size = bags[ind]
            if size == current_size:
                current_count += 1
                if current_count > available_slots:  # early exit if count > 2
                    return False
            else:
                available_slots += current_count
                current_count = 1
                current_size = size

        return True

class Solution2:
    def pack_packages(self, bags: int) -> bool:
        total = len(bags)
        if total <= 1:
            return False
        bags.sort(reversed=True)
        if bags[0] == bags[1]:
            return False
        #no 3 bags can have the same size
        for i in range(2, total):
            if bags[i] == bags[i-1] == bags[i-2]:
                False
        return True

from collections import Counter
class Solution3:
    ''' O(n) time complexity. Space complexity O(n) '''
    def pack_packages(self, bags: list) -> bool:
        if len(bags) <= 1:
            return False
        counts: dict = Counter(bags) #creates DICT of items counting every unique value
        max_size = max(counts)

        if counts[max_size] > 1:
            return False
        #every smaller size can appear at most twice
        return all(count <= 2 for count in counts.values())

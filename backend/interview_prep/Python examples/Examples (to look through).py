"""
https://peps.python.org/pep-0020/
https://peps.python.org/pep-0008/
    *Ctrl + Alt + L # all the spaces should be fixed (Pep 8)
    * F2, Shift + F2 (run through all the warnings)
    mypy pluggin in PyCharm - to install
"""

'''numbers operations'''

# a = 10
# exp = a ** 3
# modulo = 10 % 3
# floor_div = 10 // 3
#
# #XOR operator for binary
# aa = 5 #bin 101
# bb = 3 #bin 11
# print (aa ^ aa) #returns 0
# print (aa ^ bb) #returns 6
#
# ba = 2 # 0b10
# bb = 3 #0b11
# print (ba ^ bb) #1
#
# #flips every bit in computer's memory. Mind registry (32-bit, 64-bit...)
# numb = 3 #11
# print(~numb) #-4

'''Type hints'''
from typing import Optional, Any, Union, Tuple, Dict, Iterable, Literal, Final, final, overload
from typing import TypedDict

#
# y: int = 1
# p: list = [1,2,3]
#
# x: Optional[int] #variable can be None or int
# x = None
#
# z: Any = 'abc' #variable can be any type
# z = 1
#
# length: Union[int, float] #Union of types
# my_dict = Dict[int, str] #Dict int:str
# my_tuple: Tuple[int, ...] #Tuple from multiple int values
#
# pi: Final = 3.14
# pi=3 #will be an error

# def my_funct(min: int, max: int) -> Iterable[int]:
#     while True:
#         yield random.randint(min, max)

#______literal
# def open_file(path, mode: Literal['r', 'w', 'rw']):
#     ...
# open_file('c://', 't') #will be an error


#_____TypedDict
# class Animal(TypedDict):
#     type: str
#     height: int
#     voice: str
#
# dog: Animal = {'type': 'Bird', 'height': 50, 'voice': 'quick-quick'}
#
# #____overload() decorator (for linter to understand return type)
# @overload
# def print_value(a: int, b: int, is_string: Literal[False]) -> int: ...
# @overload
# def print_value(a: str, b: str, is_string: Literal[True]) -> str: ...
#
# def print_value(a: Union[int, str], b: Union[int, str], is_string: bool) -> Union[int, str]:
#     return (a+b) if is_string else (a+b)
#
# a = print_value('a', 'b', True)
# b = a + 'some string'
#
# c = print_value(1,2,False)
# d = c/3

'''Dunder methods'''
# print(help(list()))
# print(issubclass.__doc__)
# dir(list) #list of dunder methods
#
#
#
# print ("I'm a student and i'll become a \"strong\" programmer")
# print ("""I'm a student and i'll become a "strong" programmer""")
# name = 'Dara'
# str = f'My name is {name}'
# print(str)


'''Strings and String operations'''
# x = "My name is Agent Smith"
# print(x[3:-6:3]) #nesgt

# -----joining a list into a string +  replacing items---
# some_list = ["AnaP", "NickP", "TedP", 'DickP']
# new_str = ' '.join(some_list).replace('P', '') # result: "Ana Nick Ted Dick"

# import math, NumPy #for math functions
# # -----number formatting-----
# var = 12
# print("%.2f" % var) #output: 12.00
#
# string = ""
# if not string:
#     print('empty')
# else:
#     print('not empty')
#
# new_string = 'Hello world'
# var = new_string.split(' ')
# print(var)
#
# int_str = '12;13;14'
# spl = int_str.split(';')
# print(type(spl[0]))
#
#
# numb_pi = 3.1415
# print('Our PI is {pi:1.2f}'.format(pi = numb_pi))
# print('Our PI is {pi:5.2f}'.format(pi = numb_pi)) #with empty symbol before pi
#
#
# for a in range (5, 1,-1):
#     print(a)
# #
#-----walrus operator
# for i in range(walrus := int(input('Enter number of Strings: '))):
#     print('*'*(i+1))
#     print(f"We've got {walrus} strings")
#
# #string in bytes Encoding and Decoding
# string = 'Hello'
# string = string.encode('utf8') #----two equal strings
# print(string)
# print(type(string))

# back_to_str = str(string,'utf8') #----two equal strings
# back_to_str = string.decode('utf8') #----two equal strings
# print(back_to_str)

# # __zip__
# l_names = ['Masha', 'Alex', 'Pavel', 'Nikita']
# l_values = [1300, 1200, 900, 500]
# # d = dict(zip(l_names, l_values))
# #or
# for l_names, l_values in zip(l_names, l_values):
#     print(f'Name: {l_names} with value {l_values}')

'''Lists'''
import json

# some_list = ['fisrt', 'second', 'third']
# another_list = ['forth']
# new_list = some_list + another_list  #concat list
# new_list.append('fifth')
# popped_item = new_list.pop() #deletes the last item + returns popped element
# new_list.insert(4,5) #insert to exact position
# return_index = new_list.index(5,0) #returns index starting from position
# test_list = [1,2,3,4,1,1]
# print(test_list.count(1))

'''Linked lists '''
# #Singly linked
# class Node():
#     def __init__.py(self, element):
#         self.element = element
#         self.__next = None
#
#     @property
#     def next(self):
#         return self.__next
#
#     @next.setter
#     def next(self, next_el):
#         if next_el is not None:
#             self.__next = next_el
#         else:
#             raise Exception(f"next value shouldn't be None")
#
# def traverse(head_node):
#     current_node = head_node
#     while current_node:
#         print(current_node.element, end=" -> ")
#         current_node = current_node.next
#     print("null")
#
# def insert_element(head, node_to_insert, position):
#     current_node = head
#     while current_node:
#         if current_node == insert_after:
#             next = current_node.next
#             current_node.next = node_to_insert
#             current_node.next.next = next
#
# def sort_elements():
#     ...
#
#
#
#
# node1 = Node(1)
# node2 = Node(3)
# node3 = Node(6)
# node4 = Node(2)
#
# node1.next = node2
# node2.next = node3
# node3.next = node4
#
# traverse(node1)
#
# node5 = Node(5)
# insert_element(head=node1, node_to_insert=node5, position=2)
# traverse(node1)
#
# #Doubly



'''Dictionaries'''
# from collections import OrderedDict  #!
# players = dict(Masha=1, Dima=2, Petya=3)
# players.setdefault('Vanya')  # adds key with None value
# # del players['Masha']  #or players.pop('Masha')
# players.popitem() #deletes the last key-value pair + returns the deleted part
# keys_s = sorted(players.keys()) #sort KEYS from Dict
#
# for key, val in players.items():
#     print(key,val)


'''Tuples Кортежи'''
# person = ('Masha', 'Kalinina', 2) #неизменяемый тип данных
# # person[0] = 'Bob' #Error!!
#
from collections import namedtuple
Players = namedtuple('Info', 'Name, age, rating')
our_rating = [Players('Gain', 33, 1422), Players('Philip',44,5222)]
print(our_rating[0].Name) #access not ony 1st tuple element but it's field
print(our_rating[0]) #access not ony 1st tuple element but it's field
# t = [(1,2,3)]
# print(type(t))
# for (x,y,z) in t:
#     print(x)

# '''Set Множества'''
# # Уникальные данные
# mylist = [1,1,1,1,3]
# mylist = set(mylist) #{1,3}
# # print (1 in mylist)
# set1 = {'k','a','b','c'}
# set2 = {'a','b','c'}
# print(set2.issubset(set1))
# print(set1.issuperset(set2))
# print(set1.isdisjoint(mylist)) #set1 and mylist don't have the same data
# set3 = set1.union(set2)
# print(set2.symmetric_difference(set1)) #items that ... in both sets

'''...'''
# r = range(1,10)
#
# numbers = [1,2,3]
# for numb, ind in enumerate(numbers):
#     numbers[numb] = numbers[numb] ** 2

'''True-False hacks'''
# v = [True, False, False]
# if any(v): print("It's true")
# else: print('False')

# players = [('Mmaedov', 2842), ('Caruana', 2600), ('Ding', 2954)]
# outp = all(rating>2800 for _, rating in players) #returns False

# print(sum([True, False, False, False])) #returns 1


'''For - While'''
# people = [('mickael', 11), ('nick', 22), ('mary', 33)]
# for name, age in people:   #tuple unpacking
#     print(f'{name.capitalize()} is {age} yo')
#
# vars = [1,2,3,4,5,6,7,8,9]
# sum = 0
# for v in vars:
#     if v % 2 == 0:
#         continue
#     else:
#         if sum+v > 20:
#             break
#         else:
#             sum += v

'''-------List comprehension'''
# some_str = 'Hello'
# a = [i for i in some_str] #list comprehension
# a = [i for i in some_str if i != 'l']
#
# list1 = [2,4,-5,6,8,-2]
# list2 = [2,-6,8,3,5,-2]
# pairs = [(x, y) for x in list1 for y in list2 if x+y == 0] # 2 for inside


'''FUNCTIONS'''
###Default functions
# abs(-1) #returns 1

# sum([1,2,3,4,5]) #if more then 3 arguments than use List
#
# letters = 'abcd'
# numbers = (1,2,3)
# zipped = zip(letters, numbers) #creates 'lazy' zipped object returns nothing
# list(zipped) # returns [('a', 1), ('b', 2), ('c', 3)]



'''Copy and DeepCopy'''
# from copy import copy, deepcopy
# list = [1,2,3,[4,5]]
# list2 = copy(list)
# list2[3].append(6) #will add to both items (list and list2) as copy doesn't copying objects inside object
# list3 = deepcopy(list)
# list3[3].append(6) # will ad only to list3 item as it's a deep copy

'''--------------Default Python debugger pdb------'''
# import pdb
# pdb.set_trace() #the breakpoint

'''----------------Date Datetime functions--------'''
from datetime import date, time, datetime, timedelta

# dt = date.today()
# now = datetime.now()
# print(now.date().year) #current year
# print(datetime.max) #9999-12-31 23:59:999999
# new_dt = now.replace(year=2000) #replacing year, !new variable only

# ----parcing a date from string/to string
# str = '2019/12/12'
# mydt = datetime.strptime(str, '%Y/%d/%m') #if we have year like '19/12/12' then '%y/%d/%m'
# str2 = '20-01-01 13:00'
# mydt2 = datetime.strptime(str2, '%y-%d-%m %H:%M')
#
# mydt = datetime.now()
# outp: str = datetime.strftime(mydt, '%Y--%d--%m %H:%M (%a)')  #date to string

'''locale changing'''
# import locale
# locale.setlocale(locale.LC_ALL, "ru")
# n = datetime.now()
# print(n.strftime('%Y-%m-%d (%a)'))

'''Serialization (Pickling). Saving Object state to file'''
# import pickle
# class Character():
#     def __init__.py(self, health, armor, race):
#         self.health = health
#         self.armor = armor
#         self.race = race
#
#     def __getstate__(self): #what should be pickled
#         return {'health': self.health}
#
#     def __setstate__(self, state): #when recieving elements from pickled file
#         self.health = state.get('health', 100) #sets 100 if 'health' is not in file
#         self.armor = state.get('armor', 'default') #sets 'default' if 'armor' is not in file
#         self.race = state.get('race', 'default')
#
#     def hit(self, damage):
#         self.health -= damage
#
#     def is_dead(self):
#         return self.health <= 0
#
# c = Character(100, 'sword', 'ork')
# c.hit(50)
#
# with open('temp.bin', 'w+b') as file:
#     pickle.dump(c, file)
# with open('temp.bin', 'rb') as file:
#     new_c = pickle.load(file)
#
# print(new_c.__dict__)

'''JSON'''
#-----jsonplaceholder.typicode.com/todos
# import json
# json.dump(var), json.load(var) #serialize/deserialize to variable
# json.dumps(var, file), json.loads(var, file) #serialize/deserialize to a file

# json.dumps(var, default= lambda obj: obj.__dict__) # lambda function for PYTH to understand how to serialize the current object


'''Generators'''
# lazy evaluation, we can iterate only once
import random
import itertools
# def randoms(min, max, n):
#     for i in range(n):
#         yield random.randint(min, max)
# numbers = randoms(1, 10, 5)
# print(next(numbers))

'''Itertools'''
'''we can iterate only once'''
# list = [1,2,3]
# iterator = iter(list) # method __iter__ is called
# print(next(iterator)) #method __next__ is called
#____endless cycle
# pos_neg = itertools.cycle([1,-1]) #endless cycle
# print(list(next(pos_neg) for _ in range(10)))
#_____accumulate
# acc_list = list(itertools.accumulate(['A', 'B', 'C'])) # ['A' ,'AB', 'ABC']
# to_max = [1,9,4,5,6,7,8,7,6,9]
# acc_max = list(itertools.accumulate(to_max, max))
# #chain
# ch = itertools.chain('AB', 'CD') #from strings
# print(list(ch))
# ch2 = itertools.chain.from_iterable(['A', 'B', 'C', 'D']) #from list
# #dropwhile / takewhile
# dr = list(itertools.dropwhile(lambda x: x<3,[1,2,3,4]))
# tk = list(itertools.takewhile(lambda x: x<4,[1,2,3,4,5]))
# #filterfalse
# ff = list(itertools.filterfalse(lambda x: x%2==0, range(10)))
# #ziplongest (if some value is missing)
# names = ['Ana', 'Mary', 'Mikita']
# values = [12, 13]
# it = itertools.zip_longest(names, values)
# # or with default value
# it1 = itertools.zip_longest(names, values, fillvalue=0)
#groupby (example of complex groupby)
# def group_elements(iterable,key=None):
#     return itertools.groupby(sorted(iterable, key=key), key=key) #mind that iterable should be sorted to pass to groupby
# forecast = [
#     {'humidity':10, 'temperature':25, 'wind':'southwest'},
#     {'humidity':20, 'temperature':25, 'wind':'west'},
#     {'humidity':15, 'temperature':20, 'wind':'south'},
#     {'humidity':7, 'temperature':30, 'wind':'northwest'},
#     {'humidity':-1, 'temperature':20, 'wind':'north'}
# ]
# grouped_item = group_elements(forecast, lambda x: x['humidity'])
# for key, value in grouped_item:
#     print(f'{key} {list(value)}')
# #products (itersection) пример: Колода карт
# rank = ['6','7', '8', '9', '10', 'V', 'D', 'K', 'Q']
# suit = ['B', 'P', 'CH', 'X']
# game = list(itertools.product(rank, suit))
# comb = list(itertools.combinations(game, 2))
# print(list(itertools.combinations('ABCD', 2)))

'''DataFrames Pandas'''
#
# import pandas as pd
#
# def calc_sum(x):
#     return x.sum()
#
# data = {
#   "x": [50, 40, 30],
#   "y": [300, 1112, 42]
# }
#
# df = pd.DataFrame(data)
# x = df.apply(calc_sum)
# print(x)


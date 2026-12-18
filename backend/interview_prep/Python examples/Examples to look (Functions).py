#
# def calc(*args):
#     """Does some calculations"""   #that's a docstring
#     return sum(args)
#
# print (calc(1,2,3,4))
# print(calc.__doc__)  #from docstring
#
# def calc1(**kwargs):
#     for k, v in kwargs.items():
#         print(f'{k} has value {v}')
# calc1(Mamaev=1213, Kushin=234)

'''Map function. Maps function with arguments'''
from bson import decode

# def multiplier(arg):
#     return arg*arg
# args = [1,2,3]
# mapobj = map(multiplier,args) #returns Map object, Function inside is written without '()'
# print(list(mapobj))

'''Filter function. Filters Input variable'''
# def to_filter(arg):
#     return arg>=18 # for 'filter' function Statement should be True or False
# args = [18,20,15,13,27]
# filtered = filter(to_filter,args) #returns Filter object, Function inside is written without '()'
# print(list(filtered))

'''Lambda function. Written in 1 String only'''
# l = lambda x,y: x+y
# print(l(1,2))
#
# l = lambda *args: sum(args) #Returns Lambda object
# print(l(1,2,3,4))

'''Some more about functions'''
# def hello_world():
#     print('Hello, world!')
# hello = hello_world
# hello()

# def hello_world():
#     def internal():
#         print('Hello, world!')
#     return internal
# hello = hello_world()
# hello()


'''Passing function to function'''
# def say_smth(func):
#     func()
# def hello_world():
#     print('Hello, World!')
# say_smth(hello_world)

# __________________________________________________________________________________________________________________
'''Decorators'''
'''Simple - removes function's metadata. Original function is replaced on wrapper'''
# from timeit import default_timer as timer
# import math
# import time
#
# def measure_time(funct):
#     def inner(*args, **kwargs): #passing *args, **kwargs to initiate all variable variances fo function
#         start = timer()
#         funct(*args, **kwargs)
#         end = timer()
#         print(f'Function {funct.__name__} took {end-start} time to execute')
#     return inner
#
# @measure_time #that's a decorator
# def fact(var):
#     time.sleep(3)
#     return math.factorial(var)
# fact(100)

# То же самое что
# fact = measure_time(fact)

'''@wraps decorator
Main goal - work with main.py function but not with it's decorator. Do it would have all the function info'''
# from functools import wraps

# def some_decorator(funct: Callable):
#     @wraps(funct)
#     def wrap(*args, **kwargs): #args and kwargs for multiple value variances
#         print('Function started')
#         funct(*args, **kwargs)
#         print('Functions finished')
#     return wrap

# @some_decorator
# def hello():
#     print('Hello inside!')
#
# hello()
# help(hello)
# print(hello.__name__)
# print(hello.__doc__)

'''Parametrized decorator'''
# # 1 уровень: Принимает параметры ДЕКОРАТОРА
# def repeat(num_times):
#
#     # 2 уровень: Принимает саму ФУНКЦИЮ (это и есть обычный декоратор)
#     def decorator_repeat(func):
#
#         @wraps(func) # Сохраняет имя и docstring исходной функции
#         # 3 уровень: Принимает аргументы ФУНКЦИИ
#         def wrapper(*args, **kwargs):
#             result = None
#             for _ in range(num_times):
#                 result = func(*args, **kwargs)
#             return result # Возвращаем результат последнего выполнения
#
#         return wrapper
#     return decorator_repeat

# @repeat(num_times=3) # Передаем параметр
# def greet(name):
#     print(f"Привет, {name}!")

'''Class decorator'''
# Analogue ->> foo = MyDecorator(foo)

class SomeClass:
    def __init__(self, funct):
        self.funct = funct
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls +=1
        return self.funct(*args, **kwargs)

@SomeClass
def some_method(user_id):
    return f'user {user_id}'

some_method(1)
some_method(1)
print(some_method.calls)

'''Exceptions'''
# import math
# def sqrfunction(arg):
#     try:
#         sq = math.sqrt(arg)
#         return sq
#     except ValueError as error:
#         return error
#     finally: #is being called every time
#         print('Function has been called')
# sq = sqrfunction(-1)
# print(sq)


'''Raising our own exception'''
# class MyException (Exception):
#     '''My own exception of division'''
# def myfunc(arg1,arg2):
#     if arg1 <=0 or arg2<=0:
#         raise MyException("Please enter a positive number")
#     result = arg1/arg2
#     return result
#
# try:
#     myresult = myfunc(-1,2)
#     print(myresult)
# except MyException as ex:
#     print(f'An exception occured: {ex}')


'''Python 3.8 No Key arguments possibility
    e.g. when you're not sure about the function argument names for now, so in future when changing 
    names in source function it won't destroy all the rest code
    P.S. we can use both '/' and '*' in one code'''
# def somefunct(a,b,c,/): # !!!
#     return a+b+c
# val = somefunct(a=1,b=2,c=3) #will be an error as we banned key arguments by adding '/' at the end
# val1 = somefunct(1,2,3) #it's ok
#
# def mixed_position(a,b,/,c=1): #we can assign only to 'c' variable
#     return a+b+c
#
# # ____another example to pass arguments in any case
# def copyfuct(*, source, destination, flag):
#     return ...
#
# copy = copyfuct('c://', 'd://', True) #will be the error as we should pass values with their names
# copy = copyfuct(source='c://', destination='d://', flag=True)

# #____example using  both
# def copyfunct(source, destination,/, *, flag):
#     ...
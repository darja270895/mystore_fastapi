'''Dataclasses vs. Pydantic vs. TypedDict '''
# from dataclasses import dataclass
# @dataclass
# class Product:
#     name: str
#     description: str
#     price: int
# p = Product('name', 'desc', 120)
# p1 = Product(123, 'desc', 120) #just Linter warning
#
# from pydantic import BaseModel
# class Order(BaseModel):
#     order_id: int
#     order_price: int
#     products: list
# ord = Order(order_id=1, order_price=100, products=[1,2,3])
# ord1 = Order(order_id='1', order_price=100, products=[1,2,3]) #Error in Interpreter Level class won't be created.
#
# from typing import TypedDict
# class User(TypedDict):
#     id: int
#     name: str
#
# us = User(1, 'name')

'''Classes and variables inside. Examples'''
from typing import Protocol, List

# class Game():
#     DEAD_HEALTH = 0 #Const variable, name convention,
#                     #all internal variables should be named using CAPS
#
#     def __init__.py(self, char_name, race, health = 100):
#         self.char_name = char_name
#         self.__race = race #private variable (name convention)
#         self._health = health #protected variable (name convention)
#         Game.DEATH_HEALTH  #calling static class variable
#
#     def __init__.py(self, char_name = 'default', race = 'default', health = 100):
#         self.char_name = char_name
#         self.__race = race
#         self._health = health
#
#     def shot(self, damage):
#         self._health -= damage
#
#     def is_dead(self):
#         return self._health == Game.DEAD_HEALTH    #we can use DEAD_HEALTH instead of Game.DEAD_HEALTH
#
# game1 = Game('Moma', 'Ork')
# game2 = Game() #using default constructor
#
# game1.shot(100)
# # print(game1.is_dead())
# # Game.DEAD_HEALTH          #class static variable
# # game1._Game__race         #__race is a private class variable
# # game1._health             # _health is a protected class variable
#
'''property'''
# class MyClass:
#     def __init__.py(self, health, race):
#         self.__health = health                  #convention to name private variable
#         self._health_left = 500 - self.__health #convention to name protected variables
#         self.race = race

#     def get_health(self):
#         # print(self.__health)
#         return self.__health

#     def set_health(self, new_health):
#         self.__health = new_health
#     property(get_health, set_health)
#
# o = MyClass(100, 'ork')
# o1 = MyClass(150, 'elf')
#
# print(o.get_health())
# o.set_health(300)
# print(o.get_health())

'''@property and setter/getter property'''
# class MyShop():
#     def __init__.py(self, sum, available_money):
#         self.sum = sum
#         self.available_money = available_money
#     @property  # свойства. Для защиты переменной от записи
#     def available_money(self):
#         return self.__available_money
#     @available_money.setter  # setter method. Better to be used with some logic inside
#     def available_money(self, amount):
#         if amount < 0:
#             self.__available_money = 0
#         elif amount > 1000:
#             self.__available_money = 1000
#         else:
#             self.__available_money = amount
#
# shopping = MyShop(10, 100)
# print(shopping.available_money)  # that's a property, the same as getter
# shopping.available_money = 1000  # that's a property setter, as a rule protects from failure sets
# print(shopping.available_money)
'''______________________________________________________________
_____________some usefull methods to use (Introspection)_________
_________________________________________________________________'''
# print(isinstance(shopping, MyShop))
# print(issubclass(MyShop, Game))
# hasattr(game1, 'char_name')
# setattr(game1, 'char_name', 'Popa')
# getattr(game1, 'char_name')


'''@staticmethod, @classmethod'''

# class Date():
#     def __init__.py(self, day, month=12, year=1999):
#         self.day = day
#         self.month = month
#         self.year = year
#
#     def showdate(self):
#         return f'{self.day} - {self.month} - {self.year}'
#
#     @classmethod
#     def millenium(cls,day, month): #class info inside, being called when inheritance
#         return cls(day, month, 2000)
#
#     @staticmethod
#     def millenium_s(day, month): #no class info inside, static class method
#         return Date(day, month, 2000)
#
# class DateTime(Date): #inheritance
#     def showdate(self):
#         return f'{self.day} - {self.month} - {self.year} - "00-00-00"'
#
#
# d1 = Date.millenium(2, 12)
# print(d1.showdate())
# #-----Inheritance-----
# d2 = DateTime.millenium(3, 3)
# print(d2.showdate())
# d3 = DateTime.millenium_s(4,4) #we call Date class static init method
# print(d3.showdate())    #we can't redefine showdate method through static init constructor,
#                         # main.py class method will be called

'''final decorator (for class not to be implemented)'''
# @final
# class Dog():
#     def __init__.py(self):
#         self.type = 'Dog'
#         self.voice = 'woof-woof'
# class SuperDog(Dog): #will be an error as Super class is @final
#     ...
'''
!!! NOTES !!!
Полиморфизм - возможность реализовывать только необходимый функционал для конкретного объекта 
- абстрактные методы. Создание общей модели объектов без необходимости создавать конкретные объекты
В Python реализуется с помощью:
- модуля ABC
- @abstractmethod'''

'''Duck typing concept (polymorphism)'''
'''If anything walks like a duck and swims like a duck then it must be a duck'''

# class Animal():
#     def __init__.py(self):
#         print('Initialising animal')
#     def swim(self):
#         print('Animal is swimming')
#
# class Duck(Animal):
#     def __init__.py(self, name = 'Duck'):
#         Animal.__init__.py(self)
#         self.name = name
#         print('Initializing a Duck')
#     def swim(self):
#         print(f'{self.name} is swimming')
#
# for animal in Animal(), Duck():
#     animal.swim()

# ____another example using Protocol
# class Bird():
#     def fly(self):
#         print('fly with wings')
#
#
# class Airplane():
#     def fly(self):
#         print('fly on fuel')
#
#
# class Dog():
#     def run(self):
#         print('running like a dog')
#
#
# class Flyable(Protocol):
#     def fly(self): ...
#
#
# def process_flyables(flyables: List[Flyable]):
#     for obj in flyables:
#         obj.fly()
#
#
# process_flyables([Bird(), Airplane(), Dog()])

'''Abstract parent class example'''
# class Shape (): #abstract parent class example, it's methods can't be called without exception
#     def __init__.py(self):
#         print('Shape created')
#     def draw(self):
#         raise NotImplementedError("Can't be called'")
#     def perimeter(self):
#         raise NotImplementedError("Can't be called")
# class Triangle(Shape):
#     def __init__.py(self, a,b,c):
#         Shape.__init__.py(self)
#         self.a = a
#         self.b = b
#         self.c = c
#     def draw(self):
#         print('Drawing a triangle')
#     def perimeter(self):
#         return self.a+self.b+self.c
#
# triangle = Triangle(1,2,3)
# triangle.draw()
# print(triangle.perimeter())

'''Abstract class example. ! Better experience - Module ABC'''
# from abc import ABC     #ABC - abstract base class
# from abc import abstractmethod
# import math
#
# class Shape(ABC): #initializing abstract class
#     def __init__.py(self):
#         #!!!Mandantory Implemention
#         super().__init__.py() #or ABC().__init__.py()
#     @abstractmethod #every abstract method should be re-initialized in inherited class
#     def draw(self):
#         pass
#     @abstractmethod
#     def perimeter(self):
#         print('Calc perimeter') #some base elements can be also implemented here
#         pass
#     @abstractmethod
#     def area(self):
#         pass
#     def shape_descr(self): #not an abstract method, not necessary to implement it in child class
#         print('This is a description')
#
# class Triangle(Shape):
#     def __init__.py(self, a, b, c):
#         self.a = a
#         self.b = b
#         self.c = c
#     def draw(self):
#         print(f'Drawing a triangle with sides: {self.a}, {self.b}, {self.c}')
#     def area(self):
#         s = (self.a+self.b+self.c)/2
#         area = math.sqrt(s*(s-self.a)*(s-self.b)*(s-self.c))
#         return area
#     def perimeter(self):
#         super().perimeter() #some parent class base functionality
#         return self.a+self.b+self.c
#
# triangle = Triangle(10,10,10)
# triangle.draw()
# print(triangle.perimeter())
# print(triangle.area())

'''Dunder Methods (__* methods) or magic methods'''
# __str__ --> __str__ is called when print()
# __repr__ --> __repr__ is called when calling a variable (also when __str__ is not defined)
# __init__.py and __new__ and __del__
# __eq__(self, other) and __ne__ --> equal and not equal. In python 2 should be implemented together
#__call__ позволяет объектам класса вести себя как функция
#__slots__ - оптимизация экземпляра класса
# eval () #runs a string. e.g. eval(repr(...)) !!!Be careful with this method

# class Example:
#     #Practically __new__ can be created when Singleton pattern is implemented
#     def __new__(cls): #Static method, firstly called when object is created
#         obj = Example.__new__(cls)
#         return obj
#     def __init__.py(self): #constructor (initialization)
#         ...

'''Multiple inheritance !!!Bad practice, too hard to read this code'''
'''Method resolution order (MRO)'''
# class Animal():
#     def __init__.py(self):
#         print('Initializing Animal')
#         self.health = 100
# class Mammal(Animal):
#     def __init__.py(self):
#         super().__init__.py() #super class constructor (Animal)
#         print('Initializing the Mammal')
# class Predator(Animal):
#     def __init__.py(self):
#         super().__init__.py()
#         print('Initializing the Predator')
# class Tiger(Predator, Mammal): #Output order: Animal->Mammal->Predator->Tiger (from the deepest)
#     def __init__.py(self):
#         super().__init__.py()
#         print('Initializing the Tiger')
#     def hit(self, points):
#         self.health -= points
#         return self.health
#
# tiger = Tiger()
# tiger.hit(10)

'''
NOTES:
A mixin bundles a set of methods for reuse. 
Each mixin should have a single specific behavior, implementing closely related methods.
A mixin class is like an interface in Java and C# with implementation.

The Reason to use Mixins instead of multiple inheritance:
- You want to provide a lot of optional features for a class.
- You want to use one particular feature in a lot of different classes.
'''

'''Mixins (!!!Multiple Inheritance better experience)'''
'''Adds more functionality to the class. Not the hierarchy class'''
# class Vehicle():
#     def __init__.py(self):
#         print('Initializing a vehicle')
# class RadioMixin():
#     def __init__.py(self, station = 'Minsk FM'):
#         self.station = station
#         self.radio = Radio()
#     def turn_on_radio(self, station):
#         self.station = station
#         self.radio.set_station(self.station)
#         self.radio.play()
#     def turn_off_radio(self):
#         print('Radio has been turned off')
#
# class Radio():
#     def set_station(self, station):
#         self.station = station
#     def play(self):
#         print(f'Playing {self.station}')
#
# class Car (Vehicle, RadioMixin):
#     def __init__.py(self):
#         Vehicle.__init__.py(self) #!!! Mind the syntaxis
#         RadioMixin.__init__.py(self)
#
# mycar = Car()
# mycar.turn_on_radio('Europa plus')

#____________Another example______
# class TelMixin:
#     def telfunc(self):
#         print("I can make calls")
# class SMSMixin:
#     def smsfunc(self):
#         print("I can send text messages")
# class SongMixin:
#     def songfunc(self):
#         print("I can play music")
#
# class Phone(TelMixin, SMSMixin, SongMixin): #! If we inherit Mixin and another class we firstly add Mixin to a list
#     def __init__.py(self, sn):
#         self.sn = sn
#     def welcome(self):
#         print("welcome {}".format(self.sn))
#
# class Ipod(SongMixin):
#     def __init__.py(self):
#         Phone.__init__.py(self)
#
# ipod1 = Ipod()
# ipod.smsfunct()
# ipod.talfunct()
# ipod.songfunc()




'''Enum class (enumeration) перечисления'''
'''main.py goal is to use when you have logically connected CONST variables'''
# from enum import Enum
# # class Priority(Enum):
# #     LOW = 3
# #     MEDIUM = 2
# #     HIGH = 1
# #
# # print(Priority.LOW) # !!! Priority.LOW
# # print(Priority.LOW.name)
# # print(Priority.LOW.value)
# # # print(Priority.LOW > Priority.MEDIUM) # !will be an error
# #
# # from enum import IntEnum
# # class PriorityInt(IntEnum):
# #     LOW = 3
# #     MEDIUM = 2
# #     HIGH = 1
# # print(PriorityInt.LOW)  # !!! 3
# # print(PriorityInt.LOW > PriorityInt.MEDIUM) # true
#
# class Planet(Enum):
#     EARTH = (3.303e+23, 2.4397e6)
#     MERCURY = (5.976e+24, 6.37814e6)
#     JUPITER = (1.9e+27, 7.1492e7)
#
#     def __init__.py(self, mass, radius):
#         self.mass = mass
#         self.radius = radius
#     @property
#     def surface_gravity(self):
#         G = 6.67300E-11
#         return G * self.mass*(self.radius * self.radius)
#
# print(Planet.JUPITER.surface_gravity)


'''Dataclasses similar to named tuple'''
# class SomeData():
#     def __init__.py(self, name, value, descr):
#         self.name = name
#         self.value = value
#         self.descr = descr
#
# # !!! The same functionality
# from dataclasses import dataclass
# @dataclass (frozen=True) # frozen argument means that we can't change the value
# class SomeDataClass():
#     name: str
#     value: int
#     descr: str = 'some default description'
#
# d = SomeData('Nikita', 97, 'some descr')
# d1 = SomeDataClass ('Natasha', 100, 'another descr')
# # d.value = 1
# # d1.value = 2 #will be an error as 'frozen' param is True
#
# # again, named Tuple example. named Tuples are more resource effective
# from collections import namedtuple
# MyTuple = namedtuple('DataTuple', 'Name, value, descr')
# t = MyTuple('Nikita', 97, 'descr')
# print(t.Name)

''' Protocols PEP 544 Python 3.8+'''
'''это способ описать интерфейс объекта через его поведение, а не через наследование'''
''' Alternative of Abstract Base class, ABC'''
'''Solution of ABC classes problems like: 
1) importing Base classes from other projects 
2)no possibility to change public Base class '''

from typing import Protocol

class Bird(Protocol):
    def fly(self):pass

class Duck:
    def fly(self):
        print("I am a duck and i'm flying")

def fly (obj: Bird):
    obj.fly()

fly(Duck())


# Generics
# !!! Subtype Polymorphism
from typing import TypeVar, Generic, List, Dict, Any

# Define a placeholder for any structural model (User, Product, Order, etc.)
ModelType = TypeVar('ModelType')

# A Generic Base Repository
class BaseRepository[ModelType]:
    def __init__(self):
        self._db: List[ModelType] = []

    def save(self, entity: ModelType) -> None:
        self._db.append(entity)
        print(f"Saved entity successfully.")

    def get_all(self) -> List[ModelType]:
        return self._db

# --- Example Implementation ---
class User:
    def __init__(self, name: str):
        self.name = name

class Product:
    def __init__(self, price: float):
        self.price = price

# The Factory creates repositories but locks them to a specific Type
user_repo = BaseRepository[User]()        # Type safety: This repo ONLY accepts User objects
product_repo = BaseRepository[Product]()  # Type safety: This repo ONLY accepts Product objects

# This works fine
user_repo.save(User("Bob"))

# Your IDE / Mypy will throw an immediate error here because product_repo expects a Product, not a User
product_repo.save(Product(100))
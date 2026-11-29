
// callback function
// '''Usage - run this function only after some event'''
function somefunct(name, somefunct){
    console.log(`My name is ${name}`);
    somefunct();
}

// Анонимная ф-ия
somefunct('Dasha', function() {console.log('I live in Belarus')})
somefunct('Dasha', done)

function done() {
    console.log(`done`)
}

// Objects
const objt = new Object(); //old syntaxis

//new syntaxis
const options = {
    name: 'test',
    width: 1024,
    height:1024,
    colors: {
        border: 'black',
        background: 'red'
    }
}

//delete
delete options.name;

//деструктуризация
const {border, bg} = options.colors

//Цикл
for (let key in options) {}

//Цикл (массивы)
arr = [1,2,3,4,5]
for (let value of arr) {}

//forEach - перебирающий метод
arr.forEach(function(item, ind, arr) {

})

//map ИЗМЕНЯЮЩИЕ МЕТОДЫ
arr.map()
arr.every()
arr.some()
arr.filter()
arr.reduce()

//Псевдомассивы - нет методов

//Spread оператор - разворачивает структуру ( ES-9 standart)
const video = ['youtube', 'vimeo', 'rutube']
    blogs = ['wordpress', 'livejournal', 'blogger']
    internet = [...video, ...blogs, 'vk', 'facebook']





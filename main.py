import psycopg2
from datetime import datetime
import asyncio
from aiogram import Bot ,Dispatcher ,types,F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardButton,InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.fsm.state import State,StatesGroup

conn=psycopg2.connect(
    host="localhost",
    database="products",
    port=5432,
    user="postgres",
    password="918230757u"

)

cursor=conn.cursor()


cursor.execute('''create table if not exists products(
id serial primary key, 
name varchar(50),
description varchar(50),
price numeric(10,2),
quantity int,
created_at date                                                       
)
''')

conn.commit()

bot=Bot(token='8315762140:AAGNa-1mLsBeDpvIyDetZOX8XHDALwduAYI')
dp=Dispatcher()


key1 = KeyboardButton(text='/create')
key2 = KeyboardButton(text='/read')
key3 = KeyboardButton(text='/update')
key4 = KeyboardButton(text='/delete')

keys = ReplyKeyboardMarkup(keyboard=[[key1, key2], [key3, key4]], resize_keyboard=True)

class ProductState(StatesGroup):
    name = State()
    description = State()
    price = State()
    quantity = State() 

class ProductStateUpdate(StatesGroup):
    id = State()
    name = State()
    description = State()
    price = State()
    quantity = State()
    created_at = State()

class ProductStateDelete(StatesGroup):
    id = State()
    name = State()
    description = State()
    price = State()
    quantity = State()
    created_at = State()


class Products():
    def __init__(self, id = None, name = None, description = None, price = None, quantity = None, date = None):
        self.id = id
        self.name = name
        self.description = description
        self.price = price 
        self.quantity = quantity
        self.date = date

    async def save(self):
        cursor.execute('''insert into products (name, description, price, quantity, created_at) values (%s, %s, %s, %s, %s) returning id''', (self.name, self.description, self.price, self.quantity, self.date))
        conn.commit()

    
    async def new_update(self):
        cursor.execute('''update products set name=%s, description=%s, price=%s, quantity=%s, created_at=%s where id=%s''', (self.name, self.description, self.price, self.quantity, self.date, self.id))
        conn.commit()

    async def delete(self):    
        cursor.execute('delete from products where id=%s', (self.id,))
        conn.commit()    


    @staticmethod
    def get_all():
        data=None
        cursor.execute('select * from products')
        data=cursor.fetchall()
        return data   


@dp.message(Command('start'))
async def start(message:types.Message):
    await message.answer('hello choose your button',reply_markup=keys)



@dp.message(Command('create'))
async def add(message:types.Message,state:FSMContext):
    await message.answer('enter name')
    await state.set_state(ProductState.name)   

@dp.message(ProductState.name)
async def get_name(message:types.Message,state:FSMContext):
    await state.update_data(name=message.text)
    await message.answer('enter description of product')
    await state.set_state(ProductState.description)

@dp.message(ProductState.description)
async def get_desc(message:types.Message,state:FSMContext):
    await state.update_data(description=message.text)
    await message.answer('enter price of product')
    await state.set_state(ProductState.price)

@dp.message(ProductState.price)
async def get_price(message:types.Message,state:FSMContext):
    await state.update_data(price=message.text)
    await message.answer('enter quantity of product')
    await state.set_state(ProductState.quantity)

@dp.message(ProductState.quantity)
async def get_price(message:types.Message,state:FSMContext):
    await state.update_data(quantity=message.text)
    data = await state.get_data()
    created_at = datetime.now()
    try:
        product = Products(name=data['name'], description=data['description'], price=data['price'], quantity=data['quantity'], date=created_at)
        await product.save()
        await message.answer('product add, enter /read for show products or enter /update for update')
        await state.clear() 
    except:
        await message.answer('ne rabotaet')    


@dp.message(Command('read'))
async def get_all_product(message:types.Message):
    data=Products.get_all()
    for i in data:
        await message.answer(f'Product id: {i[0]} \n Product: {i[1]} \n Description: {i[2]}\n Price: {i[3]}$ \n Quantity: {i[4]}psc. \n Created at: {i[5]}', reply_markup=keys)




@dp.message(Command('update'))
async def update(message:types.message,state:FSMContext):
    await message.answer("enter id of product:")
    await state.set_state(ProductStateUpdate.id)

@dp.message(ProductStateUpdate.id)
async def get_id(message:types.Message,state:FSMContext):
    await state.update_data(id=message.text)
    await message.answer('enter new name')
    await state.set_state(ProductStateUpdate.name)
    

@dp.message(ProductStateUpdate.name)
async def get_name(message:types.Message,state:FSMContext):
    await state.update_data(name=message.text)
    await message.answer('enter new description')
    await state.set_state(ProductStateUpdate.description)

@dp.message(ProductStateUpdate.description)
async def get_desc(message:types.Message,state:FSMContext):
    await state.update_data(description=message.text)
    await message.answer('enter new price')
    await state.set_state(ProductStateUpdate.price)

@dp.message(ProductStateUpdate.price)
async def get_price(message:types.Message,state:FSMContext):
    await state.update_data(price=message.text)
    await message.answer('enter new quantity')
    await state.set_state(ProductStateUpdate.quantity)

@dp.message(ProductStateUpdate.quantity)
async def get_quan(message: types.Message, state: FSMContext):
    await state.update_data(quantity=message.text)
    data = await state.get_data()
    created_at = datetime.now()
    product = Products(id=data['id'],name=data['name'],description=data['description'], price=data['price'],quantity=data['quantity'], date=created_at)
    try:
        await product.new_update()
        await message.answer('product updated, enter /read for show products', reply_markup=keys)
        await state.clear()
    except:
        await message.answer('ne rabotaet')        



@dp.message(Command('delete'))
async def delete_start(message: types.Message, state: FSMContext):
    await message.answer("enter id to delete:")
    await state.set_state(ProductStateDelete.id)

@dp.message(ProductStateDelete.id)
async def get_id(message:types.Message,state:FSMContext):
    await state.update_data(id=message.text)
    data = await state.get_data()
    product = Products(id=data['id'])
    try:
        await product.delete()
        await message.answer('product deleted, enter /read for show products', reply_markup=keys)
        await state.clear()
    except:
        await message.answer('ne rabotaet')   

@dp.message()
async def delete_start(message: types.Message):
    await message.answer("not found, try this commands: /create, /read, /update, /delete")


if __name__=='__main__':
    dp.run_polling(bot)    



import telebot
from telebot import types
from request import gpt_request
from config import *
import pickle
import os
from mathgenerator import mathgen
import random
from learn import init_learning_module, start_learning_session,learning_sessions, send_question_gpt

def load_user_data():
    if os.path.exists('user_data.pkl'):
        with open('user_data.pkl', 'rb') as f:
            return pickle.load(f)
    return{}

def save_user_data(data): #ОТКУДА БЕРЕТСЯ DATA?
    with open('user_data.pkl', 'wb') as f:
        pickle.dump(data, f)

def is_user_registered(user_id): # ОТКУДА БЕРЕТСЯ USER_ID, КАКОЙ ИСТОЧНИК И СХЕМА ПОЛУЧЕНИЯ ЭТОГО ПАРАМЕТРА?
    user_data = load_user_data()
    if str(user_id) in list(user_data.keys()): #У НАС ЕСТЬ СЛОВАРЬ, ГДЕ ОН ЗАДАН?

        return True
    else:
        return False
    

def giga(message): #ОТКУДА ПЕРЕМЕННАЯ MESSAGE, ГДЕ ОНА ЗАДАЕТСЯ?
     bot.send_message(message.chat.id, gpt_request(message.text))

bot = telebot.TeleBot(open('api.txt').read()) 
init_learning_module(bot)
user_progress = {}
math_levels = [[1,2],[3,4],[5,6]]
questions = []
admin_id = ['5695116914']

def show_menu(message): 
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(*main_menu.values())
    bot.send_message(message.from_user.id, "Выбери действие", 
                     reply_markup=markup) 
    
def show_questions(message):

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(*question_menu.values(), 'Меню')
    bot.send_message(message.chat.id, "Выбери действие", 
                     reply_markup=markup)    
  
    
def math_game(message):
    if message.text == 'MENU':
        show_menu(message)
        return
    user_id = str(message.from_user.id)
    global user_progress
    user_progress[user_id] = [0, 0, '']
    markup_line = types.InlineKeyboardMarkup()
    level_math = load_user_data()[user_id]['level_math']
    problem, answer = mathgen.genById(math_levels[level_math][random.randint(0,len(math_levels[level_math])-1)])
    problem = problem.replace(r'\cdot','*')
    problem = problem.replace(r'\div','/')
    problem = problem.replace(r'\sqrt','кв.корень')
    problem = problem.replace(r'$','')
    answer = answer.replace(r'$','')
    corr = random.randint(0,3)
    for i in range (4):
        _, fake = mathgen.genById(math_levels[level_math][random.randint(0,len(math_levels[level_math])-1)])
        fake = fake.replace(r'$','')
        btn = types.InlineKeyboardButton(
            text = f'{answer if i==corr else fake}',
            callback_data=f'math_{i}_{corr}_{problem}')
        
        markup_line.add(btn) 
    
    msg = bot.send_message(user_id, f'Решите пример: {problem}', reply_markup=markup_line)
    user_progress[user_id][2] = msg.message_id

def lesson_selection(message):
    if message.text == 'Меню': #если пользователь нажал меню - возвращаемся
        show_menu(message)
        return
    lesson = message.text #считываем урок, который ползователь выбрал
    lesson_folder = lessons[lesson] #считываем путь к конкретной папке
    try:
        # тут будет функция отправки файлов пользователю
        send_materials(message,lesson_folder)
        bot.send_message(message.chat.id, f'Файлы урока {lesson} успешно отправлены')
    except BaseException as exp:
        bot.send_message(message.chat.id, 'Ошибка при отправке файлов')
    show_menu(message)

def send_materials(message, folder_path):
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if filename.endswith('.txt'):
            with open(file_path, 'r',encoding='utf-8') as file:
                bot.send_message(message.from_user.id, f"Текст урока {file.read()}")
        elif filename.endswith(('.jpg', '.jpeg', '.png')):
            with open(file_path, 'rb') as photo:
                bot.send_photo(message.from_user.id, photo)                
        elif filename.endswith(('.mp4', '.mov')):
            with open(file_path, 'rb') as video:
                bot.send_video(message.from_user.id, video)
        elif filename.endswith('.pdf'):
            with open(file_path, 'rb') as pdf:
                bot.send_document(message.from_user.id, pdf)                  
        elif filename.endswith('.mp3'):
            with open(file_path, 'rb') as audio:
                bot.send_document(message.from_user.id, audio, caption='Аудио файл')    

def test_mode(message):
    if message.text == 'Меню': #если пользователь нажал меню - возвращаемся
        show_menu(message)
        return
    global questions, user_progress
    user_id = str(message.from_user.id)
    user_progress[user_id] = [0,0,'']
    markup = types.ReplyKeyboardMarkup()
    markup.add('Меню')
    lesson_name = list(lessons.keys())[int(message.text)-1]
    bot.send_message(user_id, f"Начинает тест по уроку {lesson_name}",reply_markup=markup)
    try:
        questions = open('test_'+str(message.text)+'.txt','r',encoding='utf-8').readlines()
    except BaseException:
        bot.send_message(user_id,'Ошибка чтения файла')
        show_menu(message)
        return
    send_question(message, questions[user_progress[user_id][0]])

def send_question(message, question):
    markup = types.InlineKeyboardMarkup()
    parts = question.split('_') 
    user_id = str(message.from_user.id)
    for i, answer in enumerate(parts[1:-1]):
        btn = types.InlineKeyboardButton(
            text = answer,
            callback_data=f'answer_{user_progress[user_id][0]}_{i}_{parts[-1]}'
        )
        markup.add(btn)
    msg = bot.send_message(user_id, f'{user_progress[user_id][0]+1}. Вопрос {parts[0]}', reply_markup=markup)
    user_progress[user_id][2] = msg.message_id

@bot.callback_query_handler(func=lambda call: call.data.startswith("answer_"))
def handle_answer(message):
    _,ques,answ,corr = message.data.split('_')
    user_id = str(message.from_user.id)
    bot.edit_message_text(
        chat_id=user_id,
        message_id=user_progress[user_id][2],
        text=f'{ques} \nНомер ответа - {int(answ)+1}',
        reply_markup=None
    )
    user_progress[user_id][0]+=1
    if int(answ) == int(corr):
        user_progress[user_id][1]+=1
    if user_progress[user_id][0] != len(questions):
        bot.send_message(user_id, 'Следующий вопрос')
        send_question(message, questions[user_progress[user_id][0]])
    else:
        bot.send_message(user_id, 'Тест завершён!')
        bot.send_message(user_id, f'Ты правильно ответил на {user_progress[user_id][1]}'
                         f' из {len(questions)} вопросов')
        user_data = load_user_data()
        score = round(user_progress[user_id][1]*100/len(questions),2)
        if score >= 60:
            user_data[user_id]['level']+=1
            bot.send_message(user_id, 'Вы прошли тест по этому модулю')
        else:
            bot.send_message(user_id, 'Вы не прошли тест, попробуйте снова')
        save_user_data(user_data)
        show_menu(message)
 

@bot.callback_query_handler(func=lambda call: call.data.startswith('math_'))
def math_answer(message):
    _, answ, corr, problem = message.data.split('_')
    user_id = str(message.from_user.id)
    bot.edit_message_text(
        chat_id=user_id,
        message_id=user_progress[user_id][2],
        text=f'Пример {problem}, ваш ответ №{answ}',
        reply_markup=None
    )

    user_data = load_user_data()
    user_id = str(message.from_user.id)
    if corr==answ:
        user_data[user_id]['score_math']+=1
        if user_data[user_id]['score_math']>=5:
            if user_data[user_id]['level_math'] <2:
                user_data[user_id]['level_math']+=1
            user_data[user_id]['score_math']=0   
        save_user_data(user_data)
        bot.send_message(user_id,'Правильно!')
    else:
        bot.send_message(user_id, 'Неверно')
    msg = bot.send_message(user_id,f'Продолжить? Ваши очки - {user_data[user_id]['score_math']}'
                           f', ваш уровень - {user_data[user_id]['level_math']}')
    bot.register_next_step_handler(msg, math_game)

 
@bot.message_handler(commands=['start']) #определение реакции бота
def send_wecome(message): #функция реакции на старт
    bot.reply_to(message, "Привет! Я тестовый бот Макса")
    if is_user_registered(message.from_user.id):
        bot.send_message(message.chat.id, f'Зарегестрирован {message.from_user.id}')
        if str(message.from_user.id) in admin_id:
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add(*admin_menu.values())
            bot.send_message(message.chat.id, "Вы администратор, выберите действие", 
                             reply_markup=markup)
        else:    
            show_menu(message)
    else:
        bot.send_message(message.chat.id, "Unregistered")
        Register_menu(message)

@bot.message_handler(commands=['register'])
def Register_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_phone = types.KeyboardButton('Отправить номер телефона', request_contact=True)
    markup.add(btn_phone)
    bot.send_message(message.chat.id, 'просьба пройти регистрацию, нажмите кнопку, введите ФИО', reply_markup=markup)

@bot.message_handler(content_types=['contact'])
def handle_contact(message):
   user_id = str(message.from_user.id)#
   phone = message.contact.phone_number
   user_data = load_user_data()
   if user_id not in user_data:
       user_data[user_id] = {}
   user_data[user_id]['phone'] = phone
   user_data[user_id]['level_math'] = 0 #уровень в математике
   user_data[user_id]['score_math'] = 0 #счет в математике
   user_data[user_id]['level'] = 0 #уровень урока который пройден
   save_user_data(user_data)
   bot.send_message(message.chat.id, "Вы зарегистрированы")
   show_menu(message) 

@bot.message_handler(func=lambda message:True)
def handle_buttons(message):
    if message.text == 'Расписание':
       ph = open('Raspisanie.jpg', 'rb')
       bot.send_photo(message.chat.id, ph, 'Расписание картинкой')
       url = 'https://ru.freepik.com/free-vector/back-school-timetable-concept_9676857.htm#fromView=keyword&page=1&position=0&uuid=2fb8a067-de3a-4ead-9e49-e82ce8f1df55&query=%D0%A0%D0%B0%D1%81%D0%BF%D0%B8%D1%81%D0%B0%D0%BD%D0%B8%D0%B5+%D0%A3%D1%80%D0%BE%D0%BA%D0%BE%D0%B2'
       bot.send_photo(message.chat.id, url, 'Расписание ссылкой')
       '''
        bot.reply_to(message, 'Сейчас лето, учатся только учителя')
        inline_markup = types.InlineKeyboardMarkup()
        btn = types.InlineKeyboardButton(
            text = 'Летние активности',
            url = 'https://leto.mos.ru/'
        )
        inline_markup.add(btn)
        bot.send_message(message.chat.id, 'Лучше смотри летне активности',
                         reply_markup=inline_markup)
                         '''
    elif message.text == 'О школе':
        bot.reply_to(message, 'Лови инфо о школе')
        inline_markup = types.InlineKeyboardMarkup()
        btn = types.InlineKeyboardButton(
            text = 'Инфо о школе',
            url = 'https://liczej30izhevsk-r18.gosweb.gosuslugi.ru/'
        )
        inline_markup.add(btn)
        bot.send_message(message.chat.id, 'Жми кнопку ниже',
                         reply_markup=inline_markup)    
    elif message.text == 'Успев-ть':
        bot.reply_to(message, 'У нас все учатся очень хорошо=)')

    elif message.text == 'ДЗ':
        doc = open('Kvadratnye-Uravneniya.pdf', 'rb')
        bot.send_document(message.chat.id, doc, caption='Файл с домашним заданием для самоподготовки', visible_file_name='Домашнее задание')
        # bot.reply_to(message, 'Почитай Мастер и Маргарита')

    elif message.text == 'Фото':
        try:
            doc = open('name_file.jpg', 'rb')
            bot.send_document(message.chat.id, doc, caption='Фото', visible_file_name='Фоточка.jpg')
        except FileNotFoundError:
            bot.reply_to(message, 'У вас нет последнего фото') 

    elif message.text == 'Привет':
        bot.reply_to(message, 'Привет! Как твои дела?')
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('Меню')        
        
    elif message.text == 'Умный вопрос':
        msg = bot.reply_to(message, 'Напиши умный вопрос')
        bot.register_next_step_handler(msg, giga)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('Меню')

    elif message.text == 'FAQ':
        bot.reply_to(message, 
    " - Какое расписание уроков?\n" "🕒 Уроки с 8:30 до 15:00, полное расписание на сайте school-example.ru/timetable\n"
    " - Есть ли продленка?\n" "✅ Да, группа продленного дня работает до 18:30 для 1-4 классов\n"
    " - Кто директор школы?\n" "👩‍💼 Иванова Мария Сергеевна, кандидат педагогических наук\n"
    " - Какие профильные классы?\n" "📚 С 8 класса: технологический, гуманитарный, медицинский и IT-направления\n"
    " - Есть школьная форма?\n" "👔 Да, классический стиль: темно-синий низ, светлый верх.\n"
    " - Где найти устав школы?\n" "📄 Все документы доступны на официальном сайте в разделе 'Сведения об организации'\n"
    " - Какие кружки работают?\n" "🎭 Более 20 секций: робототехника, театр, шахматы, спортивные секции. Актуальный список у классного руководителя\n"
    " - Как связаться с завучем?\n" "📞 Телефон учебной части: +7(XXX)XXX-XX-XX, часы приема: Пн-Пт 14:00-16:00\n"
    " - Когда родительское собрание?\n" "🗓️ Ближайшее собрание 15 сентября в 18:00. График на весь год в электронном дневнике\n"
    " - Есть ли психолог в школе?\n" "🧠 Да, Петрова Ольга Викторовна. Консультации по записи: каб. 215"
                     
                     )

    elif message.text == 'Меню':
        show_menu(message)

    elif message.text == 'Игра в математику':
       markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
       markup.add('Меню', "Начать!")
       msg = bot.send_message(
           message.chat.id,
           "Добро пожаловать в математический квиз\nнажмите начать",
           reply_markup=markup
       )
       bot.register_next_step_handler(msg, math_game)

    elif message.text == 'Начать обучение': 
        user_data = load_user_data()
        user_id = str(message.from_user.id)
        level = user_data[user_id]['level']
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('Меню')
        avalible_lessons = list(lessons.keys())[0:level+1]
        for lesson in avalible_lessons:
            markup.add(types.KeyboardButton(lesson))
        msg = bot.send_message(user_id, 'Выберите урок для изучения', reply_markup=markup)
        bot.register_next_step_handler(msg,lesson_selection)

    elif message.text == 'Начать тестирование':
        user_data = load_user_data()
        user_id = str(message.from_user.id)
        level = user_data[user_id]['level']
        markup = types.ReplyKeyboardMarkup()
        for i in range(level+1):
            markup.add(f'{i+1}')
        markup.add('Меню')
        msg = bot.send_message(user_id,"Выберите тест для прохождения",
                               reply_markup=markup)
        bot.register_next_step_handler(msg, test_mode)

    elif message.text == 'Показать пользователей' and str(message.from_user.id) in admin_id:
        user_data = load_user_data()
        for user in user_data.keys():
            bot.send_message(message.from_user.id,f'Пользователь ID {user}, данные {user_data[user]}')
        bot.send_message(message.from_user.id,f'Всего пользователей - {len(user_data.keys())}')

    elif message.text == 'Удалить пользователей' and str(message.from_user.id) in admin_id:
        if os.path.exists('user_data.pkl'):
           os.remove('user_data.pkl')
           bot.send_message(message.from_user.id,f'Файл удалён и создан пустым')
           save_user_data({})
        else:
            bot.send_message(message.from_user.id,f'Файл отсуствует.')

    elif message.text == 'Изучить тему':
        start_learning_session(message)

@bot.message_handler(content_types=['photo'])
def photoes(message):
    file_id = message.photo[-1].file_id    
    file_info = bot.get_file(file_id)
    download_file = bot.download_file(file_info.file_path)
    with open('name_file.jpg', 'wb') as new_f:
        new_f.write(download_file)
    bot.reply_to(message, 'Фото сохранено')


@bot.callback_query_handler(func=lambda call: call.data.startswith("learntest_"))
def handle_learning_test_answer(call):
    """Обработка ответов на вопросы теста"""
    chat_id = str(call.message.chat.id)
    session = learning_sessions.get(chat_id)
    if not session or session['stage'] != 'testing':
        return
    
    # print(call.data)
    _, q_idx, a_idx, c_idx = call.data.split('_')
    # print(q_idx,a_idx, c_idx)
    q_idx, a_idx, c_idx = map(int, (q_idx, a_idx, c_idx))
    question = session['questions'][q_idx]
    
    # Формируем ответ
    response_msg = (
        f"{call.message.text}\n\n"
        f" Ваш ответ: {a_idx+1}. {question['options'][a_idx]}\n"
    )
    
    if a_idx+1 == c_idx:
        session['correct_answers'] += 1
        response_msg += " Верно!"
    else:
        response_msg += (
            f" Неверно.\n"
            f" Правильный ответ: {c_idx}. {question['options'][c_idx-1]}"
        )
    
    # Редактируем сообщение
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=session['last_question_msg'],
        text=response_msg
    )
    
    # Следующий вопрос
    send_question_gpt(chat_id, q_idx + 1)

bot.polling() #отправка настроек в бот и его активация



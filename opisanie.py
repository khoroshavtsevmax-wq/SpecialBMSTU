# Функция выбора урока для изучения
def lesson_selection(message):
    if message.text == 'Меню':  # Проверка на запрос возврата в меню
        show_menu(message)  # Показываем главное меню
        return
    
    lesson = message.text  # Получаем название урока от пользователя
    lesson_folder = lessons[lesson]  # Получаем путь к папке урока из конфига
    
    try:
        # Отправляем материалы урока
        send_materials(message, lesson_folder)
        # Подтверждение отправки
        bot.send_message(message.chat.id, f'Файлы урока {lesson} успешно отправлены')
    except BaseException as exp:  # Обработка любых ошибок
        bot.send_message(message.chat.id, 'Ошибка при отправке файлов')
        # В реальном коде лучше логировать исключение (exp)
    
    show_menu(message)  # Возвращаем в главное меню

# Функция отправки учебных материалов
def send_materials(message, folder_path):
    # Перебираем все файлы в папке урока
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)  # Полный путь к файлу
        
        # Обработка текстовых файлов
        if filename.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as file:
                bot.send_message(message.from_user.id, f"Текст урока {file.read()}")
                
        # Обработка изображений
        elif filename.endswith(('.jpg', '.jpeg', '.png')):
            with open(file_path, 'rb') as photo:  # Открываем в бинарном режиме
                bot.send_photo(message.from_user.id, photo)  # Отправка фото
                
        # Обработка видео
        elif filename.endswith(('.mp4', '.mov')):
            with open(file_path, 'rb') as video:
                bot.send_video(message.from_user.id, video)
                
        # Обработка PDF
        elif filename.endswith('.pdf'):
            with open(file_path, 'rb') as pdf:
                bot.send_document(message.from_user.id, pdf)
                
        # Обработка аудио
        elif filename.endswith('.mp3'):
            with open(file_path, 'rb') as audio:
                bot.send_document(message.from_user.id, audio, caption='Аудио файл')

# Функция запуска тестового режима
def test_mode(message):
    if message.text == 'Меню':  # Проверка на возврат в меню
        show_menu(message)
        return
    
    global questions, user_progress  # Используем глобальные переменные
    user_id = str(message.from_user.id)  # Получаем ID как строку
    user_progress[user_id] = [0, 0, '']  # Сбрасываем прогресс: [вопрос, правильные, message_id]
    
    markup = types.ReplyKeyboardMarkup()  # Создаем клавиатуру
    markup.add('Меню')  # Добавляем кнопку меню
    
    # Получаем название урока по номеру из сообщения
    lesson_name = list(lessons.keys())[int(message.text)-1]
    bot.send_message(user_id, f"Начинает тест по уроку {lesson_name}", reply_markup=markup)
    
    try:
        # Читаем вопросы из файла (test_1.txt, test_2.txt и т.д.)
        questions = open('test_'+str(message.text)+'.txt', 'r', encoding='utf-8').readlines()
    except BaseException:
        bot.send_message(user_id, 'Ошибка чтения файла')
        show_menu(message)
        return
    
    # Отправляем первый вопрос
    send_question(message, questions[user_progress[user_id][0]])

# Функция отправки вопроса теста
def send_question(message, question):
    markup = types.InlineKeyboardMarkup()  # Создаем inline-клавиатуру
    parts = question.split('_')  # Разбиваем вопрос на части по разделителю _
    user_id = str(message.from_user.id)
    
    # Формат вопроса: "Текст вопроса_вариант1_вариант2_вариант3_вариант4_индекс правильного"
    # parts[0] - текст вопроса, parts[1:-1] - варианты, parts[-1] - правильный ответ
    
    # Создаем кнопки для каждого варианта ответа
    for i, answer in enumerate(parts[1:-1]):
        btn = types.InlineKeyboardButton(
            text=answer,  # Текст на кнопке
            # Формат callback: answer_номер вопроса_индекс ответа_правильный ответ
            callback_data=f'answer_{user_progress[user_id][0]}_{i}_{parts[-1]}'
        )
        markup.add(btn)  # Добавляем кнопку
    
    # Отправляем вопрос пользователю
    msg = bot.send_message(
        user_id,
        f'{user_progress[user_id][0]+1}. Вопрос {parts[0]}',  # Номер и текст вопроса
        reply_markup=markup
    )
    user_progress[user_id][2] = msg.message_id  # Сохраняем ID сообщения

# Обработчик ответов на тестовые вопросы
@bot.callback_query_handler(func=lambda call: call.data.startswith("answer_"))
def handle_answer(message):
    # Разбираем callback данные: answer_номер вопроса_ответ_правильный ответ
    _, ques, answ, corr = message.data.split('_')
    user_id = str(message.from_user.id)
    
    # Редактируем сообщение с вопросом, чтобы показать ответ пользователя
    bot.edit_message_text(
        chat_id=user_id,
        message_id=user_progress[user_id][2],
        text=f'{ques} \nНомер ответа - {int(answ)+1}',  # Показываем выбранный ответ
        reply_markup=None  # Убираем клавиатуру
    )
    
    user_progress[user_id][0] += 1  # Увеличиваем счетчик вопросов
    
    # Проверяем правильность ответа
    if int(answ) == int(corr):
        user_progress[user_id][1] += 1  # Увеличиваем счетчик правильных
    
    # Проверяем, остались ли вопросы
    if user_progress[user_id][0] != len(questions):
        bot.send_message(user_id, 'Следующий вопрос')
        send_question(message, questions[user_progress[user_id][0]])  # Следующий вопрос
    else:
        # Тест завершен
        bot.send_message(user_id, 'Тест завершён!')
        # Отправляем результаты
        bot.send_message(
            user_id,
            f'Ты правильно ответил на {user_progress[user_id][1]} из {len(questions)} вопросов'
        )
        
        user_data = load_user_data()  # Загружаем данные пользователя
        score = round(user_progress[user_id][1]*100/len(questions), 2)  # Процент правильных
        
        # Проверяем прохождение теста (минимум 60%)
        if score >= 60:
            user_data[user_id]['level'] += 1  # Повышаем уровень
            bot.send_message(user_id, 'Вы прошли тест по этому модулю')
        else:
            bot.send_message(user_id, 'Вы не прошли тест, попробуйте снова')
        
        save_user_data(user_data)  # Сохраняем изменения
        show_menu(message)  # Возвращаем в меню

# Обработчик ответов в математической игре
@bot.callback_query_handler(func=lambda call: call.data.startswith('math_'))
def math_answer(message):
    # Разбираем callback: math_индекс ответа_правильный индекс_текст задачи
    _, answ, corr, problem = message.data.split('_')
    user_id = str(message.from_user.id)
    
    # Редактируем сообщение с задачей, показывая ответ пользователя
    bot.edit_message_text(
        chat_id=user_id,
        message_id=user_progress[user_id][2],
        text=f'Пример {problem}, ваш ответ №{answ}',
        reply_markup=None
    )
    
    user_data = load_user_data()  # Загружаем данные пользователя
    
    # Проверяем правильность ответа
    if corr == answ:
        user_data[user_id]['score_math'] += 1  # Увеличиваем счет
        
        # Проверяем, нужно ли повысить уровень (5 правильных ответов)
        if user_data[user_id]['score_math'] >= 5:
            if user_data[user_id]['level_math'] < 2:  # Максимальный уровень - 2
                user_data[user_id]['level_math'] += 1
            user_data[user_id]['score_math'] = 0  # Сбрасываем счет
        
        save_user_data(user_data)
        bot.send_message(user_id, 'Правильно!')
    else:
        bot.send_message(user_id, 'Неверно')
    
    # Предлагаем продолжить и показываем статистику
    msg = bot.send_message(
        user_id,
        f'Продолжить? Ваши очки - {user_data[user_id]["score_math"]}, '
        f'ваш уровень - {user_data[user_id]["level_math"]}'
    )
    bot.register_next_step_handler(msg, math_game)  # Ждем ответа

# Обработчик команды /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Я тестовый бот Макса")  # Приветствие
    
    # Проверяем регистрацию и показываем соответствующее сообщение
    if is_user_registered(message.from_user.id):
        bot.send_message(message.chat.id, "Registered")
        show_menu(message)  # Показываем меню для зарегистрированных
    else:
        bot.send_message(message.chat.id, "Unregistered")
        Register_menu(message)  # Показываем меню регистрации

# Меню регистрации
@bot.message_handler(commands=['register'])
def Register_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    # Создаем кнопку для отправки номера телефона
    btn_phone = types.KeyboardButton('Отправить номер телефона', request_contact=True)
    markup.add(btn_phone)
    bot.send_message(
        message.chat.id,
        'Просьба пройти регистрацию, нажмите кнопку, введите ФИО',
        reply_markup=markup
    )

# Обработчик полученного контакта
@bot.message_handler(content_types=['contact'])
def handle_contact(message):
    user_id = str(message.from_user.id)  # Получаем ID как строку
    phone = message.contact.phone_number  # Извлекаем номер телефона
    
    user_data = load_user_data()  # Загружаем данные пользователей
    
    # Если пользователь новый - создаем запись
    if user_id not in user_data:
        user_data[user_id] = {}
    
    # Сохраняем данные
    user_data[user_id]['phone'] = phone
    user_data[user_id]['level_math'] = 0  # Начальный уровень математики
    user_data[user_id]['score_math'] = 0  # Счет в математике
    user_data[user_id]['level'] = 0  # Уровень пройденных уроков
    
    save_user_data(user_data)  # Сохраняем изменения
    bot.send_message(message.chat.id, "Вы зарегистрированы")
    show_menu(message)  # Показываем главное меню

# Основной обработчик текстовых сообщений
@bot.message_handler(func=lambda message: True)
def handle_buttons(message):
    # Обработка кнопки "Расписание"
    if message.text == 'Расписание':
        try:
            ph = open('Raspisanie.jpg', 'rb')
            bot.send_photo(message.chat.id, ph, 'Расписание картинкой')
        except FileNotFoundError:
            bot.send_message(message.chat.id, "Файл с расписанием не найден")
    
    # Обработка кнопки "О школе"
    elif message.text == 'О школе':
        bot.reply_to(message, 'Лови инфо о школе')
        inline_markup = types.InlineKeyboardMarkup()
        btn = types.InlineKeyboardButton(
            text='Инфо о школе',
            url='https://liczej30izhevsk-r18.gosweb.gosuslugi.ru/'
        )
        inline_markup.add(btn)
        bot.send_message(message.chat.id, 'Жми кнопку ниже', reply_markup=inline_markup)
    
    # Обработка кнопки "Успев-ть" (успеваемость)
    elif message.text == 'Успев-ть':
        bot.reply_to(message, 'У нас все учатся очень хорошо=)')
    
    # Обработка кнопки "ДЗ" (домашнее задание)
    elif message.text == 'ДЗ':
        try:
            doc = open('Kvadratnye-Uravneniya.pdf', 'rb')
            bot.send_document(
                message.chat.id,
                doc,
                caption='ДЗ',
                visible_file_name='Файл.pdf'
            )
        except FileNotFoundError:
            bot.reply_to(message, "Файл с домашним заданием не найден")
    
    # Обработка кнопки "Фото"
    elif message.text == 'Фото':
        try:
            doc = open('name_file.jpg', 'rb')
            bot.send_document(
                message.chat.id,
                doc,
                caption='Фото',
                visible_file_name='Фоточка.jpg'
            )
        except FileNotFoundError:
            bot.reply_to(message, 'У вас нет последнего фото')
    
    # Обработка приветствия
    elif message.text == 'Привет':
        bot.reply_to(message, 'Все чин чинарём?')
    
    # Обработка "умного вопроса" (передача GPT)
    elif message.text == 'Умный вопрос':
        msg = bot.reply_to(message, 'Напиши умный вопрос')
        bot.register_next_step_handler(msg, giga)  # Ждем следующий вопрос
    
    # Обработка FAQ (ЧаВо)
    elif message.text == 'FAQ':
        bot.reply_to(message, 'Вы попали в меню ЧАВО, выберите вопрос')
        show_questions(message)  # Показываем меню вопросов
    
    # Обработка математической игры
    elif message.text == 'Игра в математику':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('MENU', "Начать!")
        msg = bot.send_message(
            message.chat.id,
            "Добро пожаловать в математический квиз\nнажмите начать",
            reply_markup=markup
        )
        bot.register_next_step_handler(msg, math_game)  # Передаем управление в math_game
    
    # Обработка начала обучения
    elif message.text == 'Начать обучение':
        user_data = load_user_data()
        user_id = str(message.from_user.id)
        level = user_data[user_id]['level']  # Получаем текущий уровень
        
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('Меню')  # Кнопка возврата
        
        # Доступные уроки (до текущего уровня включительно)
        avalible_lessons = list(lessons.keys())[0:level+1]
        
        # Добавляем кнопки для каждого доступного урока
        for lesson in avalible_lessons:
            markup.add(types.KeyboardButton(lesson))
        
        msg = bot.send_message(
            user_id,
            'Выберите урок для изучения',
            reply_markup=markup
        )
        bot.register_next_step_handler(msg, lesson_selection)  # Ждем выбора урока
    
    # Обработка начала тестирования
    elif message.text == 'Начать тестирование':
        user_data = load_user_data()
        user_id = str(message.from_user.id)
        level = user_data[user_id]['level']  # Получаем текущий уровень
        
        markup = types.ReplyKeyboardMarkup()
        
        # Создаем кнопки для каждого доступного теста
        for i in range(level+1):
            markup.add(f'{i+1}')  # Номера тестов (1, 2, ...)
        
        markup.add('Меню')  # Кнопка возврата
        
        msg = bot.send_message(
            user_id,
            "Выберите тест для прохождения",
            reply_markup=markup
        )
        bot.register_next_step_handler(msg, test_mode)  # Передаем управление в test_mode

# Обработчик фотографий
@bot.message_handler(content_types=['photo'])
def photoes(message):
    file_id = message.photo[-1].file_id  # Берем самое качественное фото
    file_info = bot.get_file(file_id)  # Получаем информацию о файле
    download_file = bot.download_file(file_info.file_path)  # Скачиваем файл
    
    # Сохраняем фото на диск
    with open('name_file.jpg', 'wb') as new_f:
        new_f.write(download_file)
    
    bot.reply_to(message, 'Фото сохранено')

# Запуск бота
bot.polling()
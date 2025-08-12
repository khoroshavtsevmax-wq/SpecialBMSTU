import telebot
from telebot import types
from request import gpt_request

bot = telebot.TeleBot(open('api.txt').read()) #инициализация бота

def giga(message):
     bot.send_message(message.chat.id, gpt_request(message.text))

btn1 = types.KeyboardButton('Расписание')
btn2 = types.KeyboardButton('Школа')
btn3 = types.KeyboardButton('Успев-ть')
btn4 = types.KeyboardButton('ДЗ')
btn5 = types.KeyboardButton('Фото')
btn6 = types.KeyboardButton('Умный вопрос')
btn7 = types.KeyboardButton('Общие вопросы')
markup = types.ReplyKeyboardMarkup(resize_keyboard=True)#сетка для кнопок
markup.add(btn1, btn2, btn4, btn3, btn5, btn6, btn7) 

@bot.message_handler(commands=['start']) #определение реакции бота
def send_wecome(message): #функция реакции на старт
    bot.reply_to(message, "Привет! Я тестовый бот Макса") #тело программы
    bot.send_message(message.chat.id, "Выбери действие", reply_markup=markup)

# ====================== СЛОВАРИ С ОТВЕТАМИ ======================
about_school = {
    "Какое расписание уроков?": "🕒 Уроки с 8:30 до 15:00, полное расписание на сайте school-example.ru/timetable",
    "Есть ли продленка?": "✅ Да, группа продленного дня работает до 18:30 для 1-4 классов",
    "Кто директор школы?": "👩‍💼 Иванова Мария Сергеевна, кандидат педагогических наук",
    "Какие профильные классы?": "📚 С 8 класса: технологический, гуманитарный, медицинский и IT-направления",
    "Есть школьная форма?": "👔 Да, классический стиль: темно-синий низ, светлый верх. Полные требования в разделе 'Документы'",
    "Где найти устав школы?": "📄 Все документы доступны на официальном сайте в разделе 'Сведения об организации'",
    "Какие кружки работают?": "🎭 Более 20 секций: робототехника, театр, шахматы, спортивные секции. Актуальный список у классного руководителя",
    "Как связаться с завучем?": "📞 Телефон учебной части: +7(XXX)XXX-XX-XX, часы приема: Пн-Пт 14:00-16:00",
    "Когда родительское собрание?": "🗓️ Ближайшее собрание 15 сентября в 18:00. График на весь год в электронном дневнике",
    "Есть ли психолог в школе?": "🧠 Да, Петрова Ольга Викторовна. Консультации по записи: каб. 215"
}

admission = {
    "Какие документы нужны для 1 класса?": "📋 Заявление, свидетельство о рождении, медкарта, документ о регистрации ребенка",
    "Когда день открытых дверей?": "🚪 25 августа в 12:00. Обязательна предварительная регистрация на сайте",
    "Есть ли вступительные испытания?": "📝 Для 1 класса - собеседование с психологом. Для профильных классов - тестирование",
    "Как подать заявление онлайн?": "💻 Через портал gosuslugi.ru в разделе 'Запись в школу' с 1 апреля",
    "Какие льготы при поступлении?": "🎗️ Преимущество у детей сотрудников школы и проживающих на закрепленной территории",
    "Можно ли перевестись во время года?": "🔄 Да, при наличии свободных мест. Необходимо заявление и личное дело ученика",
    "Как записаться на подготовительные курсы?": "👶 Курсы 'Малышок' стартуют с октября. Запись по телефону +7(XXX)XXX-XX-XX",
    "Какие нужны прививки?": "💉 Обязателен прививочный сертификат по возрасту. Полный список в приказе №123 Минздрава",
    "Есть ли экзамены в 5 класс?": "📝 Для общеобразовательных классов - нет. Для лицейских - тестирование по математике и русскому",
    "Когда публикуют списки зачисленных?": "📢 Приказы размещаются на информационном стенде и сайте школы в течение 3 дней после приема документов"
}

canteen = {
    "Сколько стоит обед?": "💳 Комплексный обед: 1-4 классы - 150 руб, 5-11 классы - 180 руб. Есть а-ля карта",
    "Как пополнить карту питания?": "💰 Через терминалы в холле, мобильное приложение 'Школьное питание' или на сайте food.ru",
    "Можно ли приносить свою еду?": "🍱 Да, но рекомендуем пользоваться школьным питанием - оно сбалансировано и проверено",
    "Как получить льготное питание?": "👨‍👩‍👧‍👦 Для многодетных и малоимущих: подайте заявление соцпедагогу + документы до 1 сентября",
    "Где посмотреть меню?": "📋 Ежемесячное меню на стенде у столовой и в разделе 'Питание' на сайте школы",
    "Есть вегетарианское меню?": "🥦 Да, по предварительной заявке у классного руководителя за 3 дня до нужной даты",
    "Что делать, если потерял карту?": "❗ Немедленно сообщить в буфет! Временный пропуск у администратора. Новая карта - 100 руб",
    "Кто проверяет качество еды?": "🔍 Комиссия из учителей и родителей. Журнал отзывов на раздаче. Все продукты сертифицированы",
    "Есть ли буфет?": "🍪 Да, с 9:00 до 15:00: выпечка, напитки, фрукты, кисломолочная продукция",
    "Как отменить питание на день?": "📱 Предупредить классного руководителя до 9:00 утра. Средства вернутся на карту"
}

# ====================== ГЕНЕРАТОРЫ КЛАВИАТУР ======================
def gen_about_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [types.KeyboardButton(q) for q in about_school.keys()]
    buttons.append(types.KeyboardButton("🔙 Назад"))
    markup.add(*buttons)
    return markup

def gen_admission_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [types.KeyboardButton(q) for q in admission.keys()]
    buttons.append(types.KeyboardButton("🔙 Назад"))
    markup.add(*buttons)
    return markup

def gen_canteen_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [types.KeyboardButton(q) for q in canteen.keys()]
    buttons.append(types.KeyboardButton("🔙 Назад"))
    markup.add(*buttons)
    return markup

# ====================== ОБРАБОТЧИКИ СООБЩЕНИЙ ======================
@bot.message_handler(func=lambda message: message.text == 'Общие вопросы')
def handle_general_questions(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton('О школе')
    btn2 = types.KeyboardButton('Поступление')
    btn3 = types.KeyboardButton('Столовая')
    markup.add(btn1, btn2, btn3)
    bot.send_message(message.chat.id, "Выберите категорию:", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == 'О школе')
def handle_about_school(message):
    bot.send_message(message.chat.id, "🏫 Часто задаваемые вопросы о школе:", reply_markup=gen_about_keyboard())

@bot.message_handler(func=lambda message: message.text == 'Поступление')
def handle_admission(message):
    bot.send_message(message.chat.id, "📝 Вопросы о поступлении:", reply_markup=gen_admission_keyboard())

@bot.message_handler(func=lambda message: message.text == 'Столовая')
def handle_canteen(message):
    bot.send_message(message.chat.id, "🍽️ Вопросы о питании:", reply_markup=gen_canteen_keyboard())

@bot.message_handler(func=lambda message: message.text == "🔙 Назад")
def handle_back(message):
    bot.send_message(message.chat.id, "Выберите действие:", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text in about_school)
def answer_about_school(message):
    bot.send_message(message.chat.id, about_school[message.text])

@bot.message_handler(func=lambda message: message.text in admission)
def answer_admission(message):
    bot.send_message(message.chat.id, admission[message.text])

@bot.message_handler(func=lambda message: message.text in canteen)
def answer_canteen(message):
    bot.send_message(message.chat.id, canteen[message.text])

@bot.message_handler(func=lambda message:True)
def handle_buttons(message):
    if message.text == 'Расписание':
       ph = open('Raspisanie.jpg', 'rb')
       bot.send_photo(message.chat.id, ph, 'Расписание картинкой')
       bot.send_message(message.chat.id, 'Расписание ссылкой: https://ru.freepik.com/free-vector/back-school-timetable-concept_9676857.htm#fromView=keyword&page=1&position=0&uuid=2fb8a067-de3a-4ead-9e49-e82ce8f1df55&query=%D0%A0%D0%B0%D1%81%D0%BF%D0%B8%D1%81%D0%B0%D0%BD%D0%B8%D0%B5+%D0%A3%D1%80%D0%BE%D0%BA%D0%BE%D0%B2')
    elif message.text == 'Школа':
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
        bot.send_document(message.chat.id, doc, caption='ДЗ', visible_file_name='Файл.pdf')
    elif message.text == 'Фото':
        try:
            doc = open('name_file.jpg', 'rb')
            bot.send_document(message.chat.id, doc, caption='Фото', visible_file_name='Фоточка.jpg')
        except FileNotFoundError:
            bot.reply_to(message, 'У вас нет последнего фото')   
    elif message.text == 'Привет':
        bot.reply_to(message, 'Все чин чинарём?')
    elif message.text == 'Умный вопрос':
        msg = bot.reply_to(message, 'Напиши умный вопрос')
        bot.register_next_step_handler(msg, giga)

# ====================== ОБРАБОТКА НЕИЗВЕСТНЫХ КОМАНД ======================
@bot.message_handler(func=lambda message: True)
def handle_unknown(message):
    bot.send_message(message.chat.id, "❌ Пока не знаю ответа на этот вопрос\n"
                                      "Задайте его по телефону +7(XXX)XXX-XX-XX\n"
                                      "Или вернитесь в меню: /start")

@bot.message_handler(content_types=['photo'])
def photoes(message):
    file_id = message.photo[-1].file_id    
    file_info = bot.get_file(file_id)
    download_file = bot.download_file(file_info.file_path)
    with open('name_file.jpg', 'wb') as new_f:
        new_f.write(download_file)
    bot.reply_to(message, 'Фото сохранено')

bot.polling() #отправка настроек в бот и его активация
---
title: Медіафайли
---

# Медіафайли

У прикладах використано aiogram 3.30.0.

Навчимося надсилати й завантажувати файли, об’єднувати фотографії в альбоми та обробляти службові повідомлення.

## Відправка файлів {: id="uploading-media" }

Крім звичайних текстових повідомлень Telegram дозволяє обмінюватися медіафайлами різних типів: фото, відео, гіфки, 
геолокації, наклейки тощо. У більшості медіафайлів є властивості `file_id` та `file_unique_id`. Перший можна використовувати 
для повторної відправки одного й того ж файлу багато разів, причому відправка буде миттєвою, оскільки сам файл вже лежить 
на серверах Telegram. Це найпереважніший спосіб.  
Наприклад, наступний код змусить бота миттєво відповісти користувачеві тією ж гіфкою, яка була прислана: 

```python
@dp.message(F.animation)
async def echo_gif(message: Message):
    await message.reply_animation(message.animation.file_id)
```

!!! warning "Завжди використовуйте правильні file_id!"
    Бот повинен використовувати для відправки **тільки** ті `file_id`, які отримав напрямо сам, 
    наприклад, у особистому чаті від користувача або «побачивши» медіафайл у групі/каналі. При цьому, 
    якщо спробувати використати `file_id` від іншого бота, то це _може спрацювати_, але 
    через деякий час ви отримаєте помилку **wrong url/file_id specified**. Тому — 
    тільки свої `file_id`!

На відміну від `file_id`, ідентифікатор `file_unique_id` не можна використовувати для повторної відправки 
або скачування медіафайлу, але зате він однаковий у всіх ботів для конкретного медіа. 
Потрібен `file_unique_id` зазвичай тоді, коли кільком ботам потрібно знати, що їх власні `file_id` відносяться 
до одного й того ж файлу.

Якщо файл ще не існує на сервері Telegram, бот може завантажити його трьома різними 
способами: як файл у файловій системі, за посиланням і безпосередньо набір байтів. 
Для прискорення відправки і в цілому для більш бережного ставлення до серверів месенджера,
завантаження (upload) файлів Telegram правильніше виробляти один раз, а надалі використовувати `file_id`, 
який буде доступний після першого завантаження медіа. 

В aiogram 3.x присутні 3 класи для відправки файлів і медіа - `FSInputFile`, `BufferedInputFile`, 
`URLInputFile`, з ними можна ознайомитись 
в [документації](https://docs.aiogram.dev/en/dev-3.x/api/upload_file.html).

Розглянемо простий приклад відправки зображень усіма різними способами:
```python
from aiogram.types import FSInputFile, URLInputFile, BufferedInputFile

@dp.message(Command('images'))
async def upload_photo(message: Message):
    # Сюди будемо помістити file_id відправлених файлів, щоб потім ними скористатися
    file_ids = []

    # Щоб продемонструвати BufferedInputFile, скористаємось «класичним»
    # відкриттям файлу через `open()`. Але, взагалі кажучи, цей спосіб
    # найкраще підходить для відправки байтів з оперативної пам'яті
    # після проведення деяких маніпуляцій, наприклад, редагування через Pillow
    with open("buffer_emulation.jpg", "rb") as image_from_buffer:
        result = await message.answer_photo(
            BufferedInputFile(
                image_from_buffer.read(),
                filename="image from buffer.jpg"
            ),
            caption="Зображення з буфера"
        )
        file_ids.append(result.photo[-1].file_id)

    # Відправка файлу з файлової системи
    image_from_pc = FSInputFile("image_from_pc.jpg")
    result = await message.answer_photo(
        image_from_pc,
        caption="Зображення з файлу на комп'ютері"
    )
    file_ids.append(result.photo[-1].file_id)

    # Відправка файлу за посиланням
    image_from_url = URLInputFile("https://picsum.photos/seed/groosha/400/300")
    result = await message.answer_photo(
        image_from_url,
        caption="Зображення за посиланням"
    )
    file_ids.append(result.photo[-1].file_id)
    await message.answer("Відправлені файли:\n"+"\n".join(file_ids))
```

Підпис у фото, відео та GIF можна перенести нагору: 

```python
@dp.message(Command("gif"))
async def send_gif(message: Message):
    await message.answer_animation(
        animation="<file_id гіфки>",
        caption="Я сьогодні:",
        show_caption_above_media=True
    )
```

![підпис над анімацією](../images/ru/messages/caption_above_media.jpg)

## Скачування файлів {: id="downloading-media" }

Крім переможення для відправки, бот може скачати медіа собі на комп'ютер/сервер. Для цього у об'єкту типу `Bot` 
є метод `download()`. У прикладах нижче файли скачуються відразу у файлову систему, але ніхто не заважає 
замість цього зберегти в об'єкт BytesIO в пам'яті, щоб передати у якийсь додаток далі 
(наприклад, pillow). 

```python
@dp.message(F.photo)
async def download_photo(message: Message, bot: Bot):
    await bot.download(
        message.photo[-1],
        destination=f"/tmp/{message.photo[-1].file_id}.jpg"
    )


@dp.message(F.sticker)
async def download_sticker(message: Message, bot: Bot):
    await bot.download(
        message.sticker,
        # для Windows шляхи треба підправити
        destination=f"/tmp/{message.sticker.file_id}.webp"
    )
```

У випадку з зображеннями ми використали не `message.photo`, а `message.photo[-1]`, чому? 
Фотографії в Telegram у повідомленні приходять відразу в кількох екземплярах; це одне й те ж 
зображення з різним розміром. Відповідно, якщо ми беремо останній елемент (індекс -1), 
то працюємо з максимально доступним розміром фото.

!!! info "Скачування великих файлів"
    Боти, що використовують Telegram Bot API, можуть скачувати файли розміром не більше [20 мегабайт](https://core.telegram.org/bots/api#getfile). 
    Якщо ви плануєте скачувати/заливати великі файли, краще розглянути бібліотеки, що взаємодіють з 
    Telegram Client API, а не з Telegram Bot API, наприклад, [Telethon](https://docs.telethon.dev/en/latest/index.html) 
    або [Pyrogram](https://docs.pyrogram.org/).  
    Не багато хто знає, але Client API можуть використовувати не тільки звичайні аккаунти, але й 
    [боти](https://docs.telethon.dev/en/latest/concepts/botapi-vs-mtproto.html).
    
    А починаючи з Bot API версії 5.0, можна використовувати 
    [власний сервер Bot API](https://core.telegram.org/bots/api#using-a-local-bot-api-server) для роботи з 
    великими файлами.

## Альбоми {: id="albums" }

То, що ми називаємо «альбомами» (медіагрупами) у Telegram, насправді окремі повідомлення з медіа, у яких є спільний 
`media_group_id` і які візуально «склеюються» на клієнтах. Починаючи з версії 3.1, в aiogram є 
[«збирач» альбомів](https://docs.aiogram.dev/en/latest/utils/media_group.html), роботу з яким ми сейчас розглянемо. 
Але перш варто згадати кілька особливостей медіагруп:

* До них не можна прицепити інлайн-клавіатуру або відправити reply-клавіатуру разом з ними. Ніяк. Взагалі ніяк.
* У кожного медіафайлу в альбомі може бути своя підпис (caption). Якщо підпис є тільки у одного медіа, 
то вона буде виводитись як загальна підпис до всього альбому.
* Фотографії можна відправляти перемішано з відео в одному альбомі, файли (Document) та музика (Audio) не можна ні з чим 
змішувати, тільки з медіа того ж типу.
* В альбомі може бути не більше 10 (десяти) медіафайлів.

Тепер подивимось, як це зробити в aiogram:

```python
from aiogram.filters import Command
from aiogram.types import FSInputFile, Message
from aiogram.utils.media_group import MediaGroupBuilder

@dp.message(Command("album"))
async def cmd_album(message: Message):
    album_builder = MediaGroupBuilder(
        caption="Загальна підпис для майбутнього альбому"
    )
    album_builder.add(
        type="photo",
        media=FSInputFile("image_from_pc.jpg")
        # caption="Підпис до конкретного медіа"

    )
    # Якщо ми відразу знаємо тип, то замість загального add
    # можна відразу викликувати add_<тип>
    album_builder.add_photo(
        # Для посилань або file_id достатньо відразу вказати значення
        media="https://picsum.photos/seed/groosha/400/300"
    )
    album_builder.add_photo(
        media="<ваш file_id>"
    )
    await message.answer_media_group(
        # Не забудьте викликати build()
        media=album_builder.build()
    )
```

Результат: 

![Результат роботи білдера](../images/ru/messages/media_group_builder.png)

А ось зі скачуванням альбомів все набагато гірше... Як уже було сказано вище, альбоми — це просто згруповані 
окремі повідомлення, а це значить, що боту вони прилітають також у різних апдейтах. Навряд чи існує 100% надійний 
спосіб прийняти весь альбом одним куском, але можна спробувати зробити це з мінімальними втратами. Зазвичай це робиться 
через мідлвер, мою власну реалізацію прийому медіагруп можна знайти 
[за цим посиланням](https://github.com/MasterGroosha/telegram-feedback-bot-topics/blob/master/bot/middlewares/albums_collector.py).

## Службові повідомлення {: id="service" }

Повідомлення в Telegram діляться на текстові, медіафайли та служебні (вони ж — сервісні). 
Настав час поговорити про останні.

![Сервісні повідомлення](../images/ru/messages/service_messages.png)

Незважаючи на те, що вони виглядають незвично і взаємодія з ними обмежена, це все ще 
повідомлення, у яких є свої айдишники та навіть власник. Варто зазначити, що спектр застосування 
сервісних повідомлень з роками змінювався і сейчас, швидше за все, ваш бот з ними працювати не буде, 
або тільки видаляти.

Не будемо сильно заглиблюватись у деталі та розглянемо один конкретний приклад: відправка 
привітального повідомлення учаснику, що вступив. У такого служебного повідомлення буде content_type 
рівний "new_chat_members", але взагалі це об'єкт Message, у якого заповнено однойменне поле. 

```python
@dp.message(F.new_chat_members)
async def somebody_added(message: Message):
    for user in message.new_chat_members:
        # властивість full_name бере відразу ім'я І прізвище 
        # (на скриншоті вище у юзерів немає прізвища)
        await message.reply(f"Привіт, {user.full_name}")
```

![Додано кілька юзерів](../images/ru/messages/multiple_add.png)

Важливо пам'ятати, що `message.new_chat_members` є списком, тому що один користувач може 
додати відразу кількох учасників. Також не надо плутати поля `message.from_user` та 
`message.new_chat_members`. Перше — це суб'єкт, тобто той, хто вчинив дію. Друге — 
це об'єкти дії. Тобто якщо ви бачите повідомлення виду «Анна додала Бориса та Віктора», то 
`message.from_user` — це інформація про Анну, а список `message.new_chat_members` містить 
інформацію про Бориса з Віктором.

!!! warning "Не варто цілком покладатися на сервісні повідомлення!"
    У служебних повідомленнях про додавання (new_chat_members) та вихід (left_chat_member) є
    одна неприємна особливість: вони ненадійні, тобто вони можуть не створюватися взагалі.  
    Наприклад, повідомлення про new_chat_members перестає створюватися при ~10k учасниках у групі, 
    а left_chat_member вже при 50 (але при написанні цієї глави я зіткнувся з тим, що в одній 
    з груп left_chat_member не з'явився і при 9 учасниках. А через півгодини там же з'явився 
    при виході іншої людини).

    З виходом Bot API 5.0 у розробників з'явився куди надійніший спосіб бачити входи/виходи 
    учасників у групах будь-якого розміру, **а також у каналах**. Але про це поговоримо 
    [іншим разом](special-updates.md).

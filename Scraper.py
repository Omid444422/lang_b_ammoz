from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from time import sleep
from os.path import join,exists
from os import getcwd,getenv,mkdir
from dotenv import load_dotenv
from json import loads,dumps
from requests import get
from glob import glob
from pathlib import Path
from Database import Database

class Scraper:

    DOMAIN = "https://lang.b-amooz.com/"
    driver = None
    options = None
    TIMEOUT = 0

    def __init__(self):
        if not exists(join(getcwd(),'data')):
            mkdir(join(getcwd(),'data'))

        self.options = Options()
        self.driver = webdriver.Chrome(options=self.options)

        load_dotenv()
        self.TIMEOUT = getenv('TIMEOUT')


        self.driver.get(self.DOMAIN)

    def get_timeout(self):
        return int(self.TIMEOUT)

    def get_categories(self):
        self.driver.get('https://lang.b-amooz.com/de/vocabulary')

        sleep(1)

        categories = []
        category_elements = self.driver.find_elements(By.CSS_SELECTOR,'div.square-card')

        for category_el in category_elements:
            self.view_element(category_el)

            title = category_el.find_element(By.CSS_SELECTOR,'h4').text
            image = category_el.find_element(By.CSS_SELECTOR,'img').get_attribute('src')
            section_count = category_el.find_elements(By.CSS_SELECTOR,'span.badge-pill')[0].text
            lesson_count = category_el.find_elements(By.CSS_SELECTOR,'span.badge-pill')[1].text
            words_count = category_el.find_elements(By.CSS_SELECTOR,'span.badge-pill')[2].text
            desc = category_el.find_element(By.CSS_SELECTOR,'p').text
            url = category_el.find_element(By.CSS_SELECTOR,'a').get_attribute('href')


            if not exists(join(getcwd(),f'data/{title}')):
                mkdir(join(getcwd(),f'data/{title}'))

            downloaded_image = get(image).content
            open(join(getcwd(),f'data/{title}/cover.png'),'wb').write(downloaded_image)

            categories.append({
                'title': title,
                'image': join(getcwd(),f'data/{title}'),
                'section_count': section_count,
                'lesson_count': lesson_count,
                'words_count': words_count,
                'desc' : desc,
                'url': url
            })

        open('categories.json','w',encoding='utf-8').write(dumps(categories,ensure_ascii=False))

    def view_element(self,element):
        try:
            self.driver.execute_script("arguments[0].scrollIntoView();", element)

            sleep(0.3)
        except:
            pass


    def get_categories_sections(self):
        if not exists('data'):
            mkdir('data')

        if not exists('categories.json'):
            exit('categories.josn not found')

        categories = loads(open('categories.json','r',encoding='utf-8').read())

        for cat in categories:
            self.driver.get(cat['url'])

            sleep(1)

            sections = []
            cat_dir = join(getcwd(),f'data/{cat['title']}/')

            sections_el = self.driver.find_elements(By.CSS_SELECTOR,'div.faded-card')

            for section_el in sections_el:
                self.view_element(section_el)

                title = ''
                lang_title = ""
                desc = ""
                image = ""

                try:
                    title = section_el.find_element(By.CSS_SELECTOR,'h5').text
                    lang_title = section_el.find_element(By.CSS_SELECTOR,'span').text

                except:
                    title = section_el.find_element(By.CSS_SELECTOR,'h4').text
                    lang_title = section_el.find_element(By.CSS_SELECTOR,'small').text

                url = section_el.find_element(By.CSS_SELECTOR,'a').get_attribute('href')

                try:
                    desc = section_el.find_element(By.CSS_SELECTOR,'p').text

                except:
                    pass

                try:
                    image = section_el.find_element(By.CSS_SELECTOR,'img').get_attribute('src')

                    if not exists(join(cat_dir,'images')):
                        mkdir(join(cat_dir,'images'))

                    downloaded_image = get(image).content
                    open(join(cat_dir,f"images/section_{title}.png"),'wb').write(downloaded_image)

                except:
                    pass

                sections.append({
                    'title': title,
                    'lang_title': lang_title,
                    'desc': desc,
                    'image': join(cat_dir,f"images/section_{title}.png"),
                    'url': url
                })

            open(join(cat_dir,'sections.json'),'w',encoding='utf-8').write(dumps(sections,ensure_ascii=False))


    def get_sections_lessons(self):

        section_json_files = glob(join(getcwd(),'data/**/sections*.json'))

        for section_json_file in section_json_files:
            cat_dir = Path(section_json_file).parent

            section_json = loads(open(section_json_file,'r',encoding='utf-8').read())

            lessons = []
            books = []

            for section in section_json:

                self.driver.get(section['url'])
                sleep(1)

                lessons_el = self.driver.find_elements(By.CSS_SELECTOR,'div.faded-card')

                for lesson_el in lessons_el:

                    self.view_element(lesson_el)

                    try:
                        title = lesson_el.find_element(By.CSS_SELECTOR,'h4').text
                        lang_title = lesson_el.find_elements(By.CSS_SELECTOR,'small')[0].text
                        read_time = lesson_el.find_elements(By.CSS_SELECTOR,'small')[1].text
                        words_count = lesson_el.find_elements(By.CSS_SELECTOR,'small')[2].text
                        url = lesson_el.find_element(By.CSS_SELECTOR,'a').get_attribute('href')

                        lessons.append({
                            'title': title,
                            'lang_title': lang_title,
                            'read_time': read_time,
                            'words_count': words_count,
                            'url': url,
                            "section": section['title']
                        })

                    except:
                        pass


                books_el = self.driver.find_elements(By.CSS_SELECTOR,'div.faded-card')

                for book_el in books_el:
                    self.view_element(book_el)

                    title = ''
                    lang_title = ""
                    desc = ""
                    image = ""

                    try:
                        title = book_el.find_element(By.CSS_SELECTOR,'h5').text
                        lang_title = book_el.find_element(By.CSS_SELECTOR,'span').text
                        desc = book_el.find_element(By.CSS_SELECTOR,'p').text
                        image = book_el.find_element(By.CSS_SELECTOR,'img').get_attribute('src')
                        url = book_el.find_element(By.CSS_SELECTOR,'a').get_attribute('href')

                        downloaded_image = get(image).content
                        open(join(cat_dir,f"images/book_{title}.png"),'wb').write(downloaded_image)

                        books.append({
                            'title': title,
                            'lang_title': lang_title,
                            'desc': desc,
                            'section': section['title'],
                            'image': join(cat_dir,f"images/book_{title}.png"),
                            'url': url
                        })

                    except:
                        pass

            if len(books) > 0:
                open(join(cat_dir,'books.json'),'w',encoding='utf-8').write(dumps(books,ensure_ascii=False))

            if len(lessons) > 0:
                open(join(cat_dir,'lessons.json'),'w',encoding='utf-8').write(dumps(lessons,ensure_ascii=False))

    def get_books_lessons(self):

        book_json_files = glob(join(getcwd(),'data/**/books.json'))

        for book_json_file in book_json_files:

            books_json = loads(open(book_json_file,'r',encoding='utf-8').read())
            cat_dir = Path(book_json_file).parent

            for book in books_json:
                self.driver.get(book['url'])

                sleep(1)

                lessons = []

                lessons_el = self.driver.find_elements(By.CSS_SELECTOR,'div.faded-card')

                for lesson_el in lessons_el:

                    self.view_element(lesson_el)

                    try:
                        title = lesson_el.find_element(By.CSS_SELECTOR,'h4').text
                        lang_title = lesson_el.find_elements(By.CSS_SELECTOR,'small')[0].text
                        read_time = lesson_el.find_elements(By.CSS_SELECTOR,'small')[1].text
                        words_count = lesson_el.find_elements(By.CSS_SELECTOR,'small')[2].text
                        url = lesson_el.find_element(By.CSS_SELECTOR,'a').get_attribute('href')

                        lessons.append({
                            'title': title,
                            'lang_title': lang_title,
                            'read_time': read_time,
                            'words_count': words_count,
                            'url': url,
                            'book_title': book['title']
                        })

                    except:
                        pass

                open(join(cat_dir,f'{book['title']}_lessons.json'),'w',encoding='utf-8').write(dumps(lessons,ensure_ascii=False))


    def get_lesson_words(self):

        lesson_json_files = glob(join(getcwd(),'data/**/*lessons.json'))

        for lesson_json_file in lesson_json_files:
            cat_dir = Path(lesson_json_file).parent
            lesson_json = loads(open(lesson_json_file,'r',encoding='utf-8').read())

            if not exists(join(cat_dir,'words')):
                mkdir(join(cat_dir,'words'))

            if not exists(join(cat_dir,'images')):
                mkdir(join(cat_dir,'images'))

            for lesson in lesson_json:
                self.driver.get(lesson['url'])

                sleep(1)

                word_urls = []
                words_el = self.driver.find_elements(By.CSS_SELECTOR,'ul.list-group li.list-group-item.col-12')

                for word_el in words_el:
                    self.view_element(word_el)

                    url = word_el.find_element(By.CSS_SELECTOR,'a').get_attribute('href')
                    word = word_el.find_element(By.CSS_SELECTOR,'a').text.split('.')[1].replace(' ','')

                    json_files = glob(join(cat_dir,'words/*.json'))
                    is_exist = False

                    for json_file in json_files:
                        if json_file.lower().find(word.lower()) >= 0:
                            is_exist = True
                            break

                    if is_exist:
                        print(f"{word} exist")
                        continue


                    word_urls.append(url)

                for word_url in word_urls:
                    self.driver.get(word_url)

                    sleep(1)

                    word = self.driver.find_element(By.CSS_SELECTOR,'h1').text

                    json_files = glob(join(cat_dir,'words/*.json'))
                    is_exist = False

                    for json_file in json_files:
                        if json_file.lower().find(word.lower()) >= 0:
                            is_exist = True
                            break

                    if is_exist:
                        continue

                    print(word_url)

                    lang_word = None
                    word_types = []
                    word_classes = []
                    attributes = []
                    examples = []
                    related_words = []

                    word_types_el = self.driver.find_elements(By.CSS_SELECTOR,'div.word-box span.part-of-speech')

                    for word_type_el in word_types_el:
                        self.view_element(word_type_el)
                        word_types.append(word_type_el.text)

                    try:
                        lang_word = self.driver.find_elements(By.CSS_SELECTOR,'span.text-muted')[1].text
                    except:
                        pass

                    try:
                        word_classes_el = self.driver.find_elements(By.CSS_SELECTOR,'div.word-row:first-child span.badge-pill')

                        for word_class_el in word_classes_el:
                            self.view_element(word_class_el)
                            word_classes.append(word_class_el.text)

                    except:
                        pass

                    try:
                        attributes_el = self.driver.find_elements(By.CSS_SELECTOR,'div.text-muted.small.rtl span')

                        for attribute_el in attributes_el:
                            self.view_element(attribute_el)
                            attributes.append(attribute_el.text)

                    except:
                        pass

                    examples_el = self.driver.find_elements(By.CSS_SELECTOR,'div.word-row')

                    for example_index,example_el in enumerate(examples_el):

                        if example_index == 0:
                            continue

                        self.view_element(example_el)

                        example_title = None
                        example_attribute = None
                        synonyms_and_antonyms_word = []
                        example_paragraphs = []
                        example_text_cards = []
                        desc = None

                        try:
                            example_title = example_el.find_element(By.CSS_SELECTOR,'h2').text
                        except:
                            continue

                        try:
                            example_attribute = example_el.find_element(By.CSS_SELECTOR,'small.d-block.my-1').text
                        except:
                            pass

                        try:
                            example_words_el = example_el.find_elements(By.CSS_SELECTOR,'small.badge-pill')

                            for example_word_el in example_words_el:
                                self.view_element(example_word_el)
                                synonyms_and_antonyms_word.append(example_word_el.text)

                        except:
                            pass

                        example_paragraphs_el = example_el.find_elements(By.CSS_SELECTOR,'li.list-item')

                        for example_paragraph_el in example_paragraphs_el:
                            self.view_element(example_paragraph_el)
                            lang = example_paragraph_el.find_elements(By.CSS_SELECTOR,'div.col-12')[0].text
                            persian_lang = example_paragraph_el.find_elements(By.CSS_SELECTOR,'div.col-12')[1].text

                            example_paragraphs.append({
                                "lang": lang,
                                'persian_lang': persian_lang,
                            })


                        example_text_cards_el = example_el.find_elements(By.CSS_SELECTOR,'div.card')

                        for example_text_card_el in example_text_cards_el:
                            self.view_element(example_text_card_el)

                            example_text_card_lang_title = example_text_card_el.find_elements(By.CSS_SELECTOR,'div.row div')[0].text
                            example_text_card_persian_lang_title = example_text_card_el.find_elements(By.CSS_SELECTOR,'div.row div')[1].text

                            example_text_card_samples = []
                            example_text_card_samples_el = example_text_card_el.find_elements(By.CSS_SELECTOR,'li.list-group-item div')

                            for example_card_sample_el in example_text_card_samples_el:

                                try:
                                    lang = example_card_sample_el.find_elements(By.CSS_SELECTOR,'div')[0].text
                                    persian_lang = example_card_sample_el.find_elements(By.CSS_SELECTOR,'div')[1].text

                                    example_text_card_samples.append({
                                    'lang': lang,
                                    'persian_lang': persian_lang
                                    })

                                except:
                                    pass

                            example_text_cards.append({
                                'example_text_card_lang_title': example_text_card_lang_title,
                                'example_text_card_persian_lang_title': example_text_card_persian_lang_title,
                                'example_text_card_samples': example_text_card_samples
                            })

                        try:
                            desc_title = example_el.find_element(By.CSS_SELECTOR,'div.desc h6').text
                            desc_text = example_el.find_element(By.CSS_SELECTOR,'div.desc span').text

                            desc = {
                                'title': desc_title,
                                'text': desc_text
                            }

                        except:
                            pass

                        examples.append({
                        "title":example_title,
                        "attribute": example_attribute,
                        "synonyms_andـantonyms_word": synonyms_and_antonyms_word,
                        'example_paragraphs': example_paragraphs,
                        "example_text_cards":example_text_cards,
                        'desc': desc
                        })

                    related_words_el = self.driver.find_elements(By.CSS_SELECTOR,'ul.related-word-list li')

                    for related_word_el in related_words_el:
                        self.view_element(related_word_el)
                        related_words.append(related_word_el.find_element(By.CSS_SELECTOR,'span').text)

                    images_path = []
                    images = self.driver.find_elements(By.CSS_SELECTOR,'a.mdc-elevation--z2')

                    for image_index,image in enumerate(images):
                        self.view_element(image)
                        downloaded_image = get(image.get_attribute('href')).content
                        open(join(cat_dir,f'images/{word}_{image_index}.jpg'),'wb').write(downloaded_image)
                        images_path.append(join(cat_dir,f'images/{word}_{image_index}.jpg'))

                    data = {
                        "word": word,
                        'lang_word': lang_word,
                        'word_types': word_types,
                        'word_classes': word_classes,
                        'attributes':attributes,
                        'examples':examples,
                        'related_words':related_words,
                        'images': images_path
                    }

                    open(join(cat_dir,f'words/{word}.json'),'w',encoding='utf-8').write(dumps(data,ensure_ascii=False))
                    sleep(self.get_timeout())


    def save_database(self):
        DB = Database()
        DB.drop_tables()
        DB.run_defalt_migrations()

        categories_json = loads(open(join(getcwd(),'categories.json'),'r',encoding='utf-8').read())

        for category_json in categories_json:

            DB.cursor.execute("INSERT INTO categories (id,title,image,section_count,lesson_count,words_count,`desc`) VALUES (NULL,%s,%s,%s,%s,%s,%s)",[category_json['title'],category_json['image'],category_json['section_count'],category_json['lesson_count'],category_json['words_count'],category_json['desc']])
            category_id = DB.cursor.lastrowid

            cat_dir = join(getcwd(),f"data/{category_json['title']}")

            sections_json = loads(open(join(cat_dir,'sections.json'),'r',encoding='utf-8').read())

            for section_json in sections_json:
                DB.cursor.execute("INSERT INTO sections (id,title,lang_title,`desc`,image,category_id) VALUES (NULL,%s,%s,%s,%s,%s)",[section_json['title'],section_json['lang_title'],section_json['desc'],section_json['image'],category_id])

            if exists(join(cat_dir,'books.json')):

                books_json = loads(open(join(cat_dir,'books.json'),'r',encoding='utf-8').read())

                for book_json in books_json:
                    DB.cursor.execute("SELECT * FROM sections WHERE title = %s LIMIT 1",[book_json['section']])
                    section_id = DB.cursor.fetchone()

                    if section_id:
                        section_id = section_id[0]

                    DB.cursor.execute("INSERT INTO books (id,title,lang_title,`desc`,section_id,image) VALUES (NULL,%s,%s,%s,%s,%s)",[book_json['title'],book_json['lang_title'],book_json['desc'],section_id,book_json['image']])

            lesson_json_files = glob(join(cat_dir,'data/*lessons.json'))

            for lesson_json_file in lesson_json_files:

                lessons_json = loads(open(lesson_json_file,'r',encoding='utf-8').read())

                for lesson_json in lessons_json:
                    DB.cursor.execute("SELECT * FROM sections WHERE title = %s LIMIT 1",[lesson_json['section']])
                    section_id = DB.cursor.fetchone()

                    DB.cursor.execute("SELECT * FROM books WHERE title = %s",[lesson_json['book_title']])
                    book_id = DB.cursor.fetchone()

                    if book_id:
                        book_id = book_id[0]

                    if section_id:
                        section_id = section_id[0]

                    DB.cursor.execute("INSERT INTO lessons (id,title,lang_title,read_time,words_count,section_id,book_id) VALUES (NULL,%s,%s,%s,%s,%s,%s)",[lesson_json['title'],lesson_json['lang_title'],lesson_json['read_time'],lesson_json['words_count'],section_id,book_id])


            word_json_files = glob(join(cat_dir,'words/*.json'))

            for word_json_file in word_json_files:

                word_json = loads(open(word_json_file,'r',encoding='utf-8').read())

                DB.cursor.execute("INSERT INTO words (id,word,lang_word) VALUES (NULL,%s,%s)",[word_json['word'],word_json['lang_word']])
                word_id = DB.cursor.lastrowid

                for word_type in word_json['word_types']:
                    DB.cursor.execute("INSERT INTO word_type (id,type,word_id) VALUES (NULL,%s,%s)",[word_type,word_id])

                for word_class in word_json['word_classes']:
                    DB.cursor.execute("INSERT INTO word_class (id,class,word_id) VALUES (NULL,%s,%s)",[word_class,word_id])

                for word_attribute in word_json['attributes']:
                    DB.cursor.execute("INSERT INTO word_attribute (id,`name`,word_id) VALUES (NULL,%s,%s)",[word_attribute,word_id])

                for image in word_json['images']:
                    DB.cursor.execute("INSERT INTO word_image (id,image,word_id) VALUES (NULL,%s,%s)",[image,word_id])

                for example in word_json['examples']:
                    DB.cursor.execute("INSERT INTO word_example (id,title,attribute,word_id) VALUES (NULL,%s,%s,%s)",[example['title'],example['attribute'],word_id])
                    example_id = DB.cursor.lastrowid

                    for synonym_and_antonym_word in example['synonyms_andـantonyms_word']:
                        DB.cursor.execute("INSERT INTO example_synonyms_and_antonyms_word (id,name,example_id) VALUES (NULL,%s,%s)",[synonym_and_antonym_word,example_id])

                    for example_paragraph in example['example_paragraphs']:
                        DB.cursor.execute("INSERT INTO example_paragraphs (id,lang,persian_lang,example_id) VALUES (NULL,%s,%s,%s)",[example_paragraph['lang'],example_paragraph['persian_lang'],example_id])


                    for example_text_card in example['example_text_cards']:
                        DB.cursor.execute("INSERT INTO example_text_cards (id,title,lang_title,example_id) VALUES (NULL,%s,%s,%s)",[example_text_card['example_text_card_lang_title'],example_text_card['example_text_card_persian_lang_title'],example_id])
                        example_text_card_id = DB.cursor.lastrowid

                        for example_text_card_sample in example_text_card['example_text_card_samples']:
                            DB.cursor.execute("INSERT INTO example_text_card_samples (id,lang,persian_lang,example_text_card_id) VALUES (NULL,%s,%s,%s)",[example_text_card_sample['lang'],example_text_card_sample['persian_lang'],example_text_card_id])


                    if example['desc']:
                        DB.cursor.execute("INSERT INTO example_desc (id,title,`desc`,example_id) VALUES (NULL,%s,%s,%s)",[example['desc']['title'],example['desc']['text'],example_id])


        total_word_json_files = glob(join(getcwd(),'data/**/words/*.json'))

        for word_json_file in total_word_json_files:
            word_json = loads(open(word_json_file,'r',encoding='utf-8').read())

            DB.cursor.execute('SELECT * FROM words WHERE word=%s LIMIT 1',[word_json['word']])
            word = DB.cursor.fetchone()[0]

            for related_json_word in word_json['related_words']:

                DB.cursor.execute("SELECT * from words WHERE word=%s LIMIT 1",[related_json_word])
                related_word = DB.cursor.fetchone()

                if not related_word:
                    continue

                if related_word:
                    related_word = related_word[0]

                DB.cursor.execute("INSERT INTO related_word (id,word_id,related_word_id) VALUES (NULL,%s,%s)",[word,related_word])

        DB.db.commit()

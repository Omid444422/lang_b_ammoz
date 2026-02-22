from time import sleep
from os.path import join,exists
from os import getcwd,getenv,mkdir
from dotenv import load_dotenv
from json import loads,dumps
from requests import get
from glob import glob
from pathlib import Path
from Database import Database
from scrapy import Selector
from re import sub

class Scraper:

    DOMAIN = "https://lang.b-amooz.com/"
    driver = None
    options = None
    TIMEOUT = 0

    def __init__(self):
        if not exists(join(getcwd(),'data')):
            mkdir(join(getcwd(),'data'))

        load_dotenv()
        self.TIMEOUT = getenv('TIMEOUT')

    def get_timeout(self):
        return int(self.TIMEOUT)
    
    def clean_text(self,text):
        result = str(text).replace(' ','').replace('\n','')
        
        return result

    def get_categories(self):
        res = get('https://lang.b-amooz.com/de/vocabulary')

        sleep(1)

        categories = []
        category_elements = Selector(response=res).css('div.square-card').getall()

        for category_el in category_elements:
            
            title = Selector(text=category_el).css('h4::text').get().strip()
            image = Selector(text=category_el).css('img::attr(src)').get().strip()
            section_count = Selector(text=category_el).css('span.badge-pill::text').getall()[0].strip()
            lesson_count = Selector(text=category_el).css('span.badge-pill::text').getall()[1].strip()
            words_count = Selector(text=category_el).css('span.badge-pill::text').getall()[2].strip()
            desc = Selector(text=category_el).css('p::text').get().strip()
            url = Selector(text=category_el).css('a::attr(href)').get().strip()         

            if not exists(join(getcwd(),f'data/{title}')):
                mkdir(join(getcwd(),f'data/{title}'))
                
            downloaded_image = get(image).content
            open(join(getcwd(),f'data/{title}/cover.png'),'wb').write(downloaded_image)

            categories.append({
                'title': title,
                'image': join(getcwd(),f'data/{title}'),
                'section_count': self.clean_text(section_count),
                'lesson_count': self.clean_text(lesson_count),
                'words_count': self.clean_text(words_count),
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
            res = get(cat['url'])

            sleep(1)

            sections = []
            cat_dir = join(getcwd(),f'data/{cat['title']}/')

            sections_el = Selector(response=res).css('div.faded-card').getall()

            for section_el in sections_el:
                
                section_el = section_el

                title = ''
                lang_title = ""
                desc = ""
                image = ""
        
                title = Selector(text=section_el).css('h5::text').get()
                lang_title = Selector(text=section_el).css('span::text').get()

                if not title:
                    title = Selector(text=section_el).css('h4::text').get()
                
                if not lang_title:
                      lang_title = Selector(text=section_el).css('small::text').get()

                url = Selector(text=section_el).css('a::attr(href)').get()
                desc = Selector(text=section_el).css('p::text').get()
                
                if desc:
                    desc = desc.strip()

                try:
                    image = Selector(text=section_el).css('img::attr(src)').get()

                    if not exists(join(cat_dir,'images')):
                        mkdir(join(cat_dir,'images'))

                    downloaded_image = get(image).content
                    open(join(cat_dir,f"images/section_{title}.png"),'wb').write(downloaded_image)

                except:
                    pass
                
                sections.append({
                    'title': title.strip(),
                    'lang_title': lang_title.strip(),
                    'desc': desc,
                    'image': self.clean_text(join(cat_dir,f"images/section_{title}.png")),
                    'url': url.strip()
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

                res = get(section['url'])    
                sleep(1)                            
                
                print(res.url)
                
                lessons_el = Selector(response=res).css('div.faded-card').getall()

                for index,lesson_el in enumerate(lessons_el):
                    
                    title = ""
                    words_count = ""
                    
                    try:
                        title = Selector(text=lesson_el).css('h4::text').get().strip()
                    except:
                        continue
                    
                    lang_title = Selector(text=lesson_el).css('small::text').getall()[0].strip()                    
                    read_time =Selector(text=lesson_el).css('small::text').getall()[1].strip()

                    try:
                        words_count = Selector(text=lesson_el).css('small::text').getall()[2].strip()                     
                    except:
                        print(title)
                        words_count = Selector(text=lesson_el).css('small::text').getall()[1].strip()

                    url = Selector(text=lesson_el).css('a::attr(href)').get().strip()

                    lessons.append({
                            'title': title,
                            'lang_title': lang_title,
                            'read_time': self.clean_text(read_time),
                            'words_count': self.clean_text(words_count),
                            'url': url,
                            "section": section['title']
                        })
                        
                    # except:
                    #     print(index)
                    #     pass

                books_el = Selector(response=res).css('div.faded-card').getall()

                for book_el in books_el:

                    title = ''
                    lang_title = ""
                    desc = ""
                    image = ""

                    try:
                        title = Selector(text=book_el).css('h5::text').get().strip()
                    except:
                        continue   
                    
                    lang_title =Selector(text=book_el).css('span::text').get().strip()
                    
                    try:
                        desc =Selector(text=book_el).css('p::text').get().strip()
                        
                    except:
                        pass
                    
                    image = Selector(text=book_el).css('img::attr(src)').get().strip()
                    url = Selector(text=book_el).css('a::attr(href)').get().strip()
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
                res = get(book['url'])

                sleep(1)

                lessons = []

                lessons_el = Selector(response=res).css('div.faded-card').getall()

                for lesson_el in lessons_el:

                    try:
                        title = Selector(text=lesson_el).css('h4::text').get().strip()
                        lang_title = Selector(text=lesson_el).css('small::text').getall()[0].strip()
                        read_time = Selector(text=lesson_el).css('small::text').getall()[1].strip()
                        words_count = Selector(text=lesson_el).css('small::text').getall()[2].strip()
                        url = Selector(text=lesson_el).css('a::attr(href)').get().strip()

                        lessons.append({
                            'title': title,
                            'lang_title': lang_title,
                            'read_time': self.clean_text(read_time),
                            'words_count': self.clean_text(words_count),
                            'url': url,
                            'book_title': book['title']
                        })

                    except:
                        pass

                open(join(cat_dir,f'{book['title']}_lessons.json'),'w',encoding='utf-8').write(dumps(lessons,ensure_ascii=False))


    def get_lesson_words(self):

        lesson_json_files = glob(join(getcwd(),'data/**/*lessons.json'))
        
        counter = 0

        for lesson_json_file in lesson_json_files:
            cat_dir = Path(lesson_json_file).parent
            lesson_json = loads(open(lesson_json_file,'r',encoding='utf-8').read())

            if not exists(join(cat_dir,'words')):
                mkdir(join(cat_dir,'words'))

            if not exists(join(cat_dir,'images')):
                mkdir(join(cat_dir,'images'))

            for lesson in lesson_json:
                res = get(lesson['url'])

                sleep(1)

                word_urls = []
                words_el = Selector(response=res).css('ul.list-group li.list-group-item.col-12').getall()

                for word_el in words_el:

                    url = Selector(text=word_el).css('a::attr(href)').get().strip()
                    
                    word_urls.append(url)

                for word_url in word_urls:
                    word_res = get(word_url)

                    word = self.clean_text(Selector(response=word_res).css('h1::text').getall()[1].strip())
                    
                    if exists(join(cat_dir,f"words/{word}.json")):
                        counter += 1

                        print(f'skip {counter}')
                        continue
                    
                    lang_word = None
                    word_types = []
                    word_classes = []
                    attributes = []
                    examples = []
                    related_words = []

                    word_types_el = Selector(response=word_res).css('div.word-box span.part-of-speech::text').getall()

                    for word_type_el in word_types_el:
                        word_types.append(self.clean_text(word_type_el))

                    try:
                        lang_word = self.clean_text(Selector(response=word_res).css('span.text-muted::text').getall()[1].strip())
                    except:
                        pass

                    try:
                        word_classes_el = Selector(response=word_res).css('div.word-row:first-child span.badge-pill::text').getall()
                        
                        for word_class_el in word_classes_el:
                            word_classes.append(self.clean_text(word_class_el))
        
                    except:
                        pass

                    try:
                        attributes_el = Selector(response=word_res).css('div.text-muted.small.rtl span::text').getall()

                        for attribute_el in attributes_el:
                            attributes.append(self.clean_text(attribute_el))

                    except:
                        pass

                    examples_el = Selector(response=word_res).css('div.word-row').getall()

                    for example_index,example_el in enumerate(examples_el):

                        if example_index == 0:
                            continue

                        example_title = None
                        example_attribute = None
                        synonyms_and_antonyms_word = []
                        example_paragraphs = []
                        example_text_cards = []
                        desc = None

                        try:
                            example_title = self.clean_text(Selector(text=example_el).css('h2::text').get().strip())
                        except:
                            continue

                        try:
                            example_attribute = self.clean_text(Selector(text=example_el).css('small.d-block.my-1::text').get().strip())
                        except:
                            pass

                        try:
                            example_words_el = Selector(text=example_el).css('small.badge-pill::text').getall()

                            for example_word_el in example_words_el:
                                synonyms_and_antonyms_word.append(self.clean_text(example_word_el.strip()))

                        except:
                            pass

                        example_paragraphs_el = Selector(text=example_el).css('li.list-item').getall()

                        for example_paragraph_el in example_paragraphs_el:
                            lang = self.clean_text(Selector(text=example_paragraph_el).css('div.col-12::text').getall()[0].strip())
                            persian_lang = self.clean_text(Selector(text=example_paragraph_el).css('div.col-12::text').getall()[1].strip())

                            example_paragraphs.append({
                                "lang": lang,
                                'persian_lang':persian_lang,
                            })

                        # here
                        example_text_cards_el = Selector(text=example_el).css('div.card').getall()

                        for example_text_card_el in example_text_cards_el:

                            example_text_card_lang_title = self.clean_text(Selector(text=example_text_card_el).css('div.row div::text').getall()[0].strip())
                            example_text_card_persian_lang_title = self.clean_text(Selector(text=example_text_card_el).css('div.row div::text').getall()[1].strip())

                            example_text_card_samples = []
                            example_text_card_samples_el = Selector(text=example_text_card_el).css('li.list-group-item div').getall()

                            for example_card_sample_el in example_text_card_samples_el:

                                try:
                                    lang = self.clean_text(Selector(text=example_card_sample_el).css('div::text').getall()[0].strip())
                                    persian_lang = self.clean_text(Selector(text=example_card_sample_el).css('div::text').getall()[1].strip())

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
                            desc_title = self.clean_text(Selector(text=example_el).css('div.desc h6::text').get().strip())
                            desc_text = self.clean_text(Selector(text=example_el).css('div.desc span::text').get().strip())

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

                    related_words_el = Selector(response=word_res).css('ul.related-word-list li span::text').getall()

                    for related_word_el in related_words_el:
                        related_words.append(self.clean_text(related_word_el.strip()))

                    images_path = []
                    images = Selector(response=word_res).css('a.mdc-elevation--z2::attr(href)').getall()

                    for image_index,image in enumerate(images):
                        image = self.clean_text(image.strip())
                        
                        downloaded_image = get(image).content
                        try:
                            open(join(cat_dir,f'images/{word}_{image_index}.jpg'),'wb').write(downloaded_image)
                            images_path.append(join(cat_dir,f'images/{word}_{image_index}.jpg'))
                        except:
                            continue
                        
                        
                    word_sound_url = Selector(response=word_res).css('small.tts-readable::attr(data-url)').get()
                    word_sound_res = get(word_sound_url).content
                    
                    if not exists(join(cat_dir,'sounds')):
                        mkdir(join(cat_dir,'sounds'))
                        
                    
                    open(join(cat_dir,f'sounds/{word}.mp3'),'wb').write(word_sound_res)
                    

                    data = {
                        "word": word,
                        'lang_word': lang_word,
                        'word_types': word_types,
                        'word_classes': word_classes,
                        'attributes':attributes,
                        'examples':examples,
                        'related_words':related_words,
                        'images': images_path,
                        'url':word_res.url,
                        'lesson_title': lesson['title'],
                        'sound_path': join(cat_dir,f'sounds/{word}.mp3')
                    }

                    open(join(cat_dir,f'words/{word}.json'),'w',encoding='utf-8').write(dumps(data,ensure_ascii=False))
                    sleep(self.get_timeout())
                    
                    counter += 1
                    print(counter)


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

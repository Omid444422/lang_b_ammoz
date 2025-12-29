import  mysql.connector

class Database:

    db = None
    cursor = None

    def __init__(self):

        host = input("Enter host (default: 127.0.0.1): ") or "127.0.0.1"
        port_input = input("Enter port (default: 3306): ")
        port = int(port_input) if port_input else 3306
        user = input("Enter user (default: root): ") or "root"
        password = input("Enter password (default: empty): ")  # خالی مجاز
        database = input("Enter database (default: empty): ")  # خالی مجاز

        self.db = mysql.connector.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database
        )

        self.cursor = self.db.cursor()

    def __del__(self):
        try:
            if self.cursor:
                self.cursor.close()
            if self.db and self.db.is_connected():
                self.db.close()
        except Exception as e:
            print("Error closing database connection:",e)

    def check_connection(self):
        print(self.db.is_connected())

    def run_defalt_migrations(self):

        self.cursor.execute("""
       CREATE TABLE `categories` (
  `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `title` VARCHAR(255) NOT NULL,
  `image` VARCHAR(255) NOT NULL,
  `section_count` VARCHAR(255) NOT NULL,
  `lesson_count` VARCHAR(255) NOT NULL,
  `words_count` VARCHAR(255) NOT NULL,
  `desc` TEXT NULL,
  `created_at` TIMESTAMP NULL DEFAULT NULL,
  `updated_at` TIMESTAMP NULL DEFAULT NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """)


        self.cursor.execute("""
        CREATE TABLE `sections` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `title` VARCHAR(255) NOT NULL,
        `lang_title` VARCHAR(255) NOT NULL,
        `desc` TEXT NOT NULL,
        `image` VARCHAR(255) NOT NULL,
        `category_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `sections_category_id_foreign`
        FOREIGN KEY (`category_id`)
        REFERENCES `categories`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)


        self.cursor.execute("""
        CREATE TABLE `books` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `title` VARCHAR(255) NOT NULL,
        `lang_title` VARCHAR(255) NOT NULL,
        `desc` TEXT NOT NULL,
        `section_id` BIGINT UNSIGNED NOT NULL,
        `image` VARCHAR(255) NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `books_section_id_foreign`
        FOREIGN KEY (`section_id`)
        REFERENCES `sections`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """)

        self.cursor.execute("""
        CREATE TABLE `lessons` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `title` VARCHAR(255) NOT NULL,
        `lang_title` VARCHAR(255) NOT NULL,
        `read_time` VARCHAR(255) NOT NULL,
        `words_count` VARCHAR(255) NOT NULL,
        `section_id` BIGINT UNSIGNED NULL,
        `book_id` BIGINT UNSIGNED NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `lessons_section_id_foreign`
        FOREIGN KEY (`section_id`)
        REFERENCES `sections`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
        CONSTRAINT `lessons_book_id_foreign`
        FOREIGN KEY (`book_id`)
        REFERENCES `books`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
        CREATE TABLE `words` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `word` VARCHAR(255) NOT NULL,
        `lang_word` VARCHAR(255) NULL DEFAULT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
      CREATE TABLE `word_type` (
  `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `type` VARCHAR(255) NOT NULL,
  `word_id` BIGINT UNSIGNED NOT NULL,
  `created_at` TIMESTAMP NULL DEFAULT NULL,
  `updated_at` TIMESTAMP NULL DEFAULT NULL,
  CONSTRAINT `word_type_word_id_foreign`
    FOREIGN KEY (`word_id`)
    REFERENCES `words`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
        CREATE TABLE `word_class` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `class` VARCHAR(255) NOT NULL,
        `word_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `word_class_word_id_foreign`
        FOREIGN KEY (`word_id`)
        REFERENCES `words`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
        CREATE TABLE `word_attribute` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `name` VARCHAR(255) NOT NULL,
        `word_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `word_attribute_word_id_foreign`
        FOREIGN KEY (`word_id`)
        REFERENCES `words`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
        CREATE TABLE `word_example` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `title` VARCHAR(255) NOT NULL,
        `attribute` VARCHAR(255) NULL,
        `word_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `word_example_word_id_foreign`
        FOREIGN KEY (`word_id`)
        REFERENCES `words`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
        CREATE TABLE `example_synonyms_and_antonyms_word` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `name` VARCHAR(255) NOT NULL,
        `example_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `example_synonyms_and_antonyms_word_example_id_foreign`
        FOREIGN KEY (`example_id`)
        REFERENCES `word_example`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)


        self.cursor.execute("""
        CREATE TABLE `example_paragraphs` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `lang` VARCHAR(255) NOT NULL,
        `persian_lang` VARCHAR(255) NOT NULL,
        `example_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `example_paragraphs_example_id_foreign`
        FOREIGN KEY (`example_id`)
        REFERENCES `word_example`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """)


        self.cursor.execute("""
        CREATE TABLE `example_text_cards` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `title` VARCHAR(255) NOT NULL,
        `lang_title` VARCHAR(255) NOT NULL,
        `example_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `example_text_cards_example_id_foreign`
        FOREIGN KEY (`example_id`)
        REFERENCES `word_example`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
        CREATE TABLE `example_text_card_samples` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `lang` VARCHAR(255) NOT NULL,
        `persian_lang` VARCHAR(255) NOT NULL,
        `example_text_card_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `example_text_card_samples_example_text_card_id_foreign`
        FOREIGN KEY (`example_text_card_id`)
        REFERENCES `example_text_cards`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
        CREATE TABLE `example_desc` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `title` VARCHAR(255) NOT NULL,
        `desc` TEXT NOT NULL,
        `example_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `example_desc_example_id_foreign`
        FOREIGN KEY (`example_id`)
        REFERENCES `word_example`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
        CREATE TABLE `word_image` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `image` VARCHAR(255) NOT NULL,
        `word_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `word_image_word_id_foreign`
        FOREIGN KEY (`word_id`)
        REFERENCES `words`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.cursor.execute("""
        CREATE TABLE `related_word` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `word_id` BIGINT UNSIGNED NOT NULL,
        `related_word_id` BIGINT UNSIGNED NOT NULL,
        `created_at` TIMESTAMP NULL DEFAULT NULL,
        `updated_at` TIMESTAMP NULL DEFAULT NULL,
        CONSTRAINT `related_word_word_id_foreign`
        FOREIGN KEY (`word_id`)
        REFERENCES `words`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
        CONSTRAINT `related_word_related_word_id_foreign`
        FOREIGN KEY (`related_word_id`)
        REFERENCES `words`(`id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

        """)

        self.db.commit()


    def drop_tables(self):
    # 1) خاموش کردن FK
        self.cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")

    # 2) گرفتن لیست جدول‌ها
        self.cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = DATABASE();
    """)

        tables = self.cursor.fetchall()

    # 3) حذف تک تک جدول‌ها
        for (table_name,) in tables:
            self.cursor.execute(f"DROP TABLE IF EXISTS `{table_name}`;")
            print(f"Dropped: {table_name}")

    # 4) روشن کردن FK
        self.cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
        self.db.commit()


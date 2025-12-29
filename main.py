from Scraper import Scraper
import sys

def show_menu():
    print("""
====================================
Lang B-Amooz Scraper - CLI Menu
====================================

[1] Get Categories
-> Daryaft tamame category ha

[2] Get Sections of Categories
-> Daryaft section haye har category

[3] Get Lessons of Sections & Books
-> Daryaft lesson ha az section ha va book ha

[4] Get Lessons of Books
-> Daryaft lesson haye dakhele book ha

[5] Get Words of Lessons
-> Daryaft tamame kalamat + example + image

[6] Save All Data to Database
-> Zakhire kole etelaat dar database

[0] Exit
-> Khorooj az barname

====================================
    """)


def main():
    scraper = Scraper()

    while True:
        show_menu()
        choice = input(">>> Lotfan yek gozine entekhab kon: ").strip()

        try:
            if choice == "1":
                print("\n[+] Dar hale daryaft category ha ...")
                scraper.get_categories()
                print("[✓] Category ha ba movafaghiat zakhire shodand\n")

            elif choice == "2":
                print("\n[+] Dar hale daryaft section ha ...")
                scraper.get_categories_sections()
                print("[✓] Section ha ba movafaghiat zakhire shodand\n")

            elif choice == "3":
                print("\n[+] Dar hale daryaft lesson haye section ha va book ha ...")
                scraper.get_sections_lessons()
                print("[✓] Lesson ha ba movafaghiat zakhire shodand\n")

            elif choice == "4":
                print("\n[+] Dar hale daryaft lesson haye book ha ...")
                scraper.get_books_lessons()
                print("[✓] Lesson haye book ha ba movafaghiat zakhire shodand\n")

            elif choice == "5":
                print("\n[+] Dar hale daryaft kalamat (words) ...")
                scraper.get_lesson_words()
                print("[✓] Kalamat ba movafaghiat zakhire shodand\n")

            elif choice == "6":
                print("\n[+] Dar hale zakhire etelaat dar database ...")
                scraper.save_database()
                print("[✓] Etelaat ba movafaghiat dar database zakhire shod\n")

            elif choice == "0":
                print("\n👋 Khodafez! Barname baste shod.")
                scraper.driver.quit()
                sys.exit(0)

            else:
                print("\n[!] Gozine namotabar ast. Dobare talash kon.\n")

        except Exception as e:
            print("\n[✗] Error rokh dad:")
            print(e)
            print("\nDobare talash kon...\n")


if __name__ == "__main__":
    main()

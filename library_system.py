import json
from datetime import datetime, timedelta

# -----------------------------
# Book Class
# -----------------------------
class Book:
    def __init__(self, title, author, isbn, genre, quantity):
        self.title = title
        self.author = author
        self.isbn = isbn
        self.genre = genre
        self.quantity = quantity

    def update_info(self, title=None, author=None, quantity=None):
        if title:
            self.title = title
        if author:
            self.author = author
        if quantity is not None:
            self.quantity = quantity

    def to_dict(self):
        return self.__dict__

# -----------------------------
# Borrower Class
# -----------------------------
class Borrower:
    def __init__(self, name, contact, member_id):
        self.name = name
        self.contact = contact
        self.member_id = member_id

    def update_info(self, name=None, contact=None):
        if name:
            self.name = name
        if contact:
            self.contact = contact

    def to_dict(self):
        return self.__dict__

# -----------------------------
# Library Class
# -----------------------------
class Library:
    BOOK_FILE = "books.json"
    BORROWER_FILE = "borrowers.json"
    BORROWED_FILE = "borrowed.json"

    def __init__(self):
        self.books = {}          # isbn -> Book object
        self.borrowers = {}      # member_id -> Borrower object
        self.borrowed_books = {} # member_id -> list of borrowed books
        self.load_data()

    # -----------------------------
    # File Persistence
    # -----------------------------
    def save_data(self):
        with open(self.BOOK_FILE, "w") as f:
            json.dump({isbn: book.to_dict() for isbn, book in self.books.items()}, f, indent=4)

        with open(self.BORROWER_FILE, "w") as f:
            json.dump({mid: borrower.to_dict() for mid, borrower in self.borrowers.items()}, f, indent=4)

        with open(self.BORROWED_FILE, "w") as f:
            borrowed_copy = {}
            for mid, records in self.borrowed_books.items():
                borrowed_copy[mid] = []
                for r in records:
                    borrowed_copy[mid].append({
                        "isbn": r["isbn"],
                        "borrowed_on": r["borrowed_on"].strftime("%Y-%m-%d"),
                        "due_date": r["due_date"].strftime("%Y-%m-%d")
                    })
            json.dump(borrowed_copy, f, indent=4)

    def load_data(self):
        try:
            with open(self.BOOK_FILE, "r") as f:
                books_data = json.load(f)
                for isbn, data in books_data.items():
                    self.books[isbn] = Book(**data)
        except FileNotFoundError:
            pass

        try:
            with open(self.BORROWER_FILE, "r") as f:
                borrowers_data = json.load(f)
                for mid, data in borrowers_data.items():
                    self.borrowers[mid] = Borrower(**data)
        except FileNotFoundError:
            pass

        try:
            with open(self.BORROWED_FILE, "r") as f:
                borrowed_data = json.load(f)
                for mid, records in borrowed_data.items():
                    self.borrowed_books[mid] = []
                    for r in records:
                        self.borrowed_books[mid].append({
                            "isbn": r["isbn"],
                            "borrowed_on": datetime.strptime(r["borrowed_on"], "%Y-%m-%d"),
                            "due_date": datetime.strptime(r["due_date"], "%Y-%m-%d")
                        })
        except FileNotFoundError:
            pass

    # -----------------------------
    # Book Management
    # -----------------------------
    def add_book(self, book):
        if book.isbn in self.books:
            self.books[book.isbn].quantity += book.quantity
        else:
            self.books[book.isbn] = book
        self.save_data()
        print(f"Book '{book.title}' added/updated successfully!")

    def update_book(self, isbn, title=None, author=None, quantity=None):
        if isbn in self.books:
            self.books[isbn].update_info(title, author, quantity)
            self.save_data()
            print(f"Book '{isbn}' updated successfully!")
        else:
            print("Book not found.")

    def remove_book(self, isbn):
        if isbn in self.books:
            del self.books[isbn]
            self.save_data()
            print(f"Book '{isbn}' removed successfully!")
        else:
            print("Book not found.")

    # -----------------------------
    # Borrower Management
    # -----------------------------
    def add_borrower(self, borrower):
        self.borrowers[borrower.member_id] = borrower
        self.save_data()
        print(f"Borrower '{borrower.name}' added successfully!")

    def update_borrower(self, member_id, name=None, contact=None):
        if member_id in self.borrowers:
            self.borrowers[member_id].update_info(name, contact)
            self.save_data()
            print(f"Borrower '{member_id}' updated successfully!")
        else:
            print("Borrower not found.")

    def remove_borrower(self, member_id):
        if member_id in self.borrowers:
            del self.borrowers[member_id]
            self.borrowed_books.pop(member_id, None)
            self.save_data()
            print(f"Borrower '{member_id}' removed successfully!")
        else:
            print("Borrower not found.")

    # -----------------------------
    # Borrowing & Returning
    # -----------------------------
    def borrow_book(self, member_id, isbn):
        if member_id not in self.borrowers:
            print("Borrower not found.")
            return
        if isbn not in self.books:
            print("Book not found.")
            return
        if self.books[isbn].quantity <= 0:
            print("Book is currently unavailable.")
            return

        due_date = datetime.now() + timedelta(days=14)
        self.books[isbn].quantity -= 1
        self.borrowed_books.setdefault(member_id, []).append({
            "isbn": isbn,
            "borrowed_on": datetime.now(),
            "due_date": due_date
        })
        self.save_data()
        print(f"Book borrowed successfully! Due date: {due_date.strftime('%Y-%m-%d')}")

    def return_book(self, member_id, isbn):
        if member_id not in self.borrowed_books:
            print("No borrowed books for this borrower.")
            return

        for record in self.borrowed_books[member_id]:
            if record["isbn"] == isbn:
                self.borrowed_books[member_id].remove(record)
                self.books[isbn].quantity += 1
                self.save_data()
                print("Book returned successfully!")
                return

        print("This book was not borrowed by the borrower.")

    # -----------------------------
    # Book Search & Availability
    # -----------------------------
    def search_books(self, title=None, author=None, genre=None):
        results = []
        for book in self.books.values():
            if title and title.lower() not in book.title.lower():
                continue
            if author and author.lower() not in book.author.lower():
                continue
            if genre and genre.lower() not in book.genre.lower():
                continue
            results.append(book)

        if not results:
            print("No books found.")
            return

        for book in results:
            status = f"{book.quantity} available" if book.quantity > 0 else "Currently unavailable"
            print(f"Title: {book.title}, Author: {book.author}, Genre: {book.genre}, "
                  f"ISBN: {book.isbn}, Availability: {status}")

# -----------------------------
# Example Usage
# -----------------------------
if __name__ == "__main__":
    library = Library()

    # Book Management
    library.add_book(Book("The Alchemist", "Paulo Coelho", "12345", "Fiction", 5))
    library.add_book(Book("Python Programming", "John Doe", "67890", "Education", 3))
    library.update_book("12345", quantity=10)
    library.remove_book("67890")

    # Borrower Management
    library.add_borrower(Borrower("Alice", "alice@example.com", "M001"))
    library.add_borrower(Borrower("Bob", "bob@example.com", "M002"))
    library.update_borrower("M001", contact="alice_new@example.com")
    library.remove_borrower("M002")

    # Borrowing & Returning
    library.borrow_book("M001", "12345")
    library.return_book("M001", "12345")

    # Book Search & Availability
    print("\nSearch by title 'Alchemist':")
    library.search_books(title="Alchemist")

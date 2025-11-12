# Simple Library Management System (Python OOP)

This repository contains a simple library management system implemented in Python using object-oriented principles.

## Features

- **Book Management**
  - Add new books (title, author, ISBN, genre, quantity)
  - Update book info
  - Remove books
- **Borrower Management**
  - Add borrowers (name, contact, membership ID)
  - Update borrower info
  - Remove borrowers (only if no outstanding borrowings)
- **Borrowing / Returning**
  - Borrow books (records borrow date and due date)
  - Return books (updates book quantities and mark record as returned)
  - List outstanding borrows for a borrower
- **Search & Availability**
  - Search by title, author, or genre
  - Check availability (number of copies)
- **Overdue reporting**
  - List all overdue borrowings

## Files

- `library_system.py` - main implementation and demo usage.

## How to run

1. Make sure you have Python 3.8+ installed.
2. Clone or copy files into a folder.
3. Run:

```bash
python library_system.py

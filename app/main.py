from . import database as db
from .interview import InterviewApp


def main():
    db.init_db()
    app = InterviewApp()
    app.mainloop()


if __name__ == "__main__":
    main()

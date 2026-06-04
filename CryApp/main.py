import tkinter as tk
from Window import MainWindow

def main():
    window = tk.Tk()
    app = MainWindow(window)
    window.mainloop()


if __name__ == "__main__":
    main()
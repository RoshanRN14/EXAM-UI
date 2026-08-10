import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from datetime import datetime

class ExamSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("Exam Interface Simulator")
        self.root.geometry("900x700")

        self.setup_frame = tk.Frame(self.root)
        self.setup_frame.pack(expand=True, fill='both', padx=20, pady=20)

        self.word_target_var = tk.IntVar(value=400)
        self.time_var = tk.IntVar(value=20)

        # 1. Setup UI for Word count & Time
        tk.Label(self.setup_frame, text="Exam Setup", font=("Arial", 16, "bold")).pack(pady=10)

        word_frame = tk.Frame(self.setup_frame)
        word_frame.pack(pady=5)
        tk.Label(word_frame, text="Target Words:").pack(side="left", padx=5)
        tk.Radiobutton(word_frame, text="400 Words", variable=self.word_target_var, value=400, command=self.update_time_default).pack(side="left")
        tk.Radiobutton(word_frame, text="600 Words", variable=self.word_target_var, value=600, command=self.update_time_default).pack(side="left")

        time_frame = tk.Frame(self.setup_frame)
        time_frame.pack(pady=5)
        tk.Label(time_frame, text="Time Limit (minutes):").pack(side="left", padx=5)
        tk.Entry(time_frame, textvariable=self.time_var, width=5).pack(side="left")

        # 2. Inputting up to 4 Questions
        tk.Label(self.setup_frame, text="Enter Questions (max 4):", font=("Arial", 12)).pack(pady=10)
        self.question_entries = []
        for i in range(4):
            frame = tk.Frame(self.setup_frame)
            frame.pack(fill='x', pady=2)
            tk.Label(frame, text=f"Q{i+1}:", width=3).pack(side="left")
            entry = tk.Entry(frame, width=80)
            entry.pack(side="left", fill='x', expand=True)
            self.question_entries.append(entry)

        tk.Button(self.setup_frame, text="Start Exam", font=("Arial", 12, "bold"), bg="blue", fg="white", command=self.start_exam).pack(pady=20)

        self.exam_frame = tk.Frame(self.root)
        self.timer_id = None
        self.text_widgets = []

    def update_time_default(self):
        """Updates default time based on word target."""
        if self.word_target_var.get() == 400:
            self.time_var.set(20)
        else:
            self.time_var.set(30)

    def start_exam(self):
        """Hides setup and shows the exam interface."""
        self.setup_frame.pack_forget()
        self.exam_frame.pack(expand=True, fill='both')

        self.time_left = self.time_var.get() * 60
        self.target_words = self.word_target_var.get()

        self.questions = [e.get().strip() for e in self.question_entries if e.get().strip()]
        if not self.questions:
            self.questions = ["Sample Question"]
        
        questions = self.questions

        # Top Bar (Timer & Submit)
        top_bar = tk.Frame(self.exam_frame)
        top_bar.pack(fill="x", padx=20, pady=10)
        
        self.timer_label = tk.Label(top_bar, text="Time Left: --:--", font=("Arial", 16, "bold"), fg="red")
        self.timer_label.pack(side="left")

        self.submit_btn = tk.Button(top_bar, text="Submit Exam", command=self.submit_exam, bg="green", fg="white", font=("Arial", 12, "bold"))
        self.submit_btn.pack(side="right")

        # Tabs Setup
        self.notebook = ttk.Notebook(self.exam_frame)
        self.notebook.pack(expand=True, fill='both', padx=20, pady=10)

        self.text_widgets = []
        
        for i, q in enumerate(questions):
            tab = ttk.Frame(self.notebook)
            self.notebook.add(tab, text=f"Question {i+1}")
            
            tk.Label(tab, text=q, font=("Arial", 12, "bold"), wraplength=800, justify="left").pack(anchor="w", padx=10, pady=5)
            
            word_count_lbl = tk.Label(tab, text=f"Words Left: {self.target_words}", font=("Arial", 10, "bold"), fg="blue")
            word_count_lbl.pack(anchor="e", padx=10)            
            text_box = tk.Text(tab, wrap="word", font=("Arial", 12), undo=True)
            text_box.pack(expand=True, fill='both', padx=10, pady=10)
            self.apply_restrictions(text_box)
            
            text_box.bind("<KeyRelease>", lambda event, tb=text_box, lbl=word_count_lbl: self.update_word_count(tb, lbl))
            
            self.text_widgets.append(text_box)

        self.update_timer()

    def update_word_count(self, text_box, label):
        """Updates word count in reverse order."""
        content = text_box.get("1.0", tk.END)
        # Avoid counting empty strings as words
        words = len([w for w in content.split() if w.strip()])
        words_left = self.target_words - words
        label.config(text=f"Words Left: {words_left}")

    def submit_exam(self, auto=False):
        """Actions to take when the exam is submitted or time is up."""
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
            
        for tb in self.text_widgets:
            tb.config(state="disabled")
        self.submit_btn.config(state="disabled")
        
        # Save submissions to text file
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"Exam_Submission_{timestamp}.txt"
        file_msg = ""
        
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write("=" * 60 + "\n")
                f.write(f"EXAM SUBMISSION - {timestamp}\n")
                f.write("=" * 60 + "\n\n")
                
                for i, (q, tb) in enumerate(zip(self.questions, self.text_widgets)):
                    answer = tb.get("1.0", tk.END).strip()
                    word_count = len([w for w in answer.split() if w.strip()])
                    
                    f.write(f"Question {i+1}: {q}\n")
                    f.write(f"Word Count: {word_count} / {self.target_words}\n")
                    f.write("-" * 60 + "\n")
                    f.write(f"{answer}\n")
                    f.write("=" * 60 + "\n\n")
                    
            file_msg = f"\n\nAnswers saved to:\n{filename}"
        except Exception as e:
            file_msg = f"\n\nFailed to save file:\n{e}"
        
        if auto:
            messagebox.showinfo("Time Up", f"Your exam time is over. The interface is now locked and auto-submitted.{file_msg}")
        else:
            messagebox.showinfo("Submitted", f"You have successfully submitted your exam.{file_msg}")

    def update_timer(self):
        """Handles the countdown timer display."""
        mins, secs = divmod(self.time_left, 60)
        self.timer_label.config(text=f"Time Left: {mins:02d}:{secs:02d}")
        
        if self.time_left > 0:
            self.time_left -= 1
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            self.submit_exam(auto=True)

    def apply_restrictions(self, text_widget):
        """Binds specific keystrokes to custom validation functions."""
        # Restriction 1: Disable Tab key
        text_widget.bind("<Tab>", self.disable_event)
        
        # Restriction 2: Disable Ctrl + Backspace
        text_widget.bind("<Control-BackSpace>", self.disable_event)
        # MacOS alternative just in case
        text_widget.bind("<Command-BackSpace>", self.disable_event) 
        
        # Restriction 3: No space + Enter after a full stop
        text_widget.bind("<Return>", self.validate_enter)

    def disable_event(self, event):
        """Blocks the default behavior of a keypress."""
        return "break"

    def validate_enter(self, event):
        """Checks the text immediately before the cursor when Enter is pressed."""
        text_widget = event.widget
        
        # Get all text from the start of the current line up to the cursor
        current_line_text = text_widget.get("insert linestart", "insert")
        
        # Check if the text right before hitting 'Enter' ends with a dot and a space
        if current_line_text.endswith(". "):
            messagebox.showwarning(
                "Formatting Error", 
                "Typing Restriction: Do not use a space followed by 'Enter' after a full stop.\n\nSimply press 'Enter' immediately after the full stop to change lines."
            )
            return "break" # Blocks the Enter key from registering

if __name__ == "__main__":
    root = tk.Tk()
    app = ExamSimulator(root)
    
    # Optional: Force the window to stay on top (like a real proctored exam)
    # root.attributes("-topmost", True) 
    
    root.mainloop()
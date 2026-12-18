#Daniel Hansen
#CIS261
#Week 10 -- Student Calculator
import os
import sys

FILENAME = "student_grades.txt"
ESC = "\x1b"


# --------------------------------------------------------------------------
# Student class
# --------------------------------------------------------------------------
class Student:
    """Holds one student's record and calculates average and letter grade."""

    def __init__(self, name, student_id, test1, test2, test3):
        self.name = name
        self.id = student_id
        self.scores = [float(test1), float(test2), float(test3)]
        self.average = 0.0
        self.grade = "F"
        self.update()

    def update(self):
        """Recalculate the average and letter grade from the test scores."""
        self.average = calculate_average(self.scores)
        self.grade = calculate_grade(self.average)

    def to_line(self):
        """Return the record as a pipe-delimited line for the file."""
        t1, t2, t3 = self.scores
        return (f"{self.name}|{self.id}|{t1:.2f}|{t2:.2f}|{t3:.2f}|"
                f"{self.average:.2f}|{self.grade}")

    @classmethod
    def from_line(cls, line):
        """Create a Student from a pipe-delimited line. Raises ValueError if bad."""
        parts = line.strip().split("|")
        if len(parts) != 7:
            raise ValueError(f"expected 7 fields, found {len(parts)}")
        name, student_id, t1, t2, t3, _avg, _grade = parts
        if not name.strip() or not student_id.strip():
            raise ValueError("name and ID cannot be empty")
        # Average and grade are recalculated so the data is always consistent.
        return cls(name.strip(), student_id.strip(), t1, t2, t3)


# --------------------------------------------------------------------------
# Calculation functions
# --------------------------------------------------------------------------
def calculate_average(scores):
    """Return the average of a list of scores."""
    return sum(scores) / len(scores)


def calculate_grade(average):
    """Return the letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def calculate_class_statistics(students):
    """Return (highest, lowest, class_average) of student averages, or None."""
    if not students:
        return None
    averages = [s.average for s in students]
    return max(averages), min(averages), sum(averages) / len(averages)


# --------------------------------------------------------------------------
# Keyboard input
# --------------------------------------------------------------------------
def get_key():
    """
    Read a single keypress without waiting for Enter (Windows and Unix).
    Returns None if single-key input isn't available (e.g. some IDEs).
    """
    try:
        if os.name == "nt":
            import msvcrt
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):  # special key prefix (arrows, F-keys)
                msvcrt.getwch()
                return ""
            return ch
        import termios
        import tty
        if not sys.stdin.isatty():
            return None
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == ESC:
                # Swallow the rest of an escape sequence (arrow keys, etc.)
                import select
                if select.select([sys.stdin], [], [], 0.05)[0]:
                    while select.select([sys.stdin], [], [], 0.01)[0]:
                        sys.stdin.read(1)
                    return ""
            if ch == "\x03":
                raise KeyboardInterrupt
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
    except (ImportError, OSError, termios.error if os.name != "nt" else OSError):
        return None


def get_menu_choice():
    """Get the user's menu choice; returns ESC when the user wants to exit."""
    key = get_key()
    if key is None:
        # Fallback: typed input. Typing 'q' or 'esc' also exits.
        text = input("Choice: ").strip().lower()
        if text in ("q", "esc", "exit"):
            return ESC
        return text[:1]
    return key


# --------------------------------------------------------------------------
# Input validation helpers
# --------------------------------------------------------------------------
def prompt_nonempty(prompt):
    """Prompt until the user enters a non-empty value without a '|'."""
    while True:
        value = input(prompt).strip()
        if not value:
            print("  Error: this field cannot be empty.")
        elif "|" in value:
            print("  Error: the '|' character is not allowed.")
        else:
            return value


def prompt_student_id(students):
    """Prompt for a unique student ID."""
    while True:
        student_id = prompt_nonempty("Enter student ID: ")
        if any(s.id.lower() == student_id.lower() for s in students):
            print(f"  Error: a student with ID '{student_id}' already exists.")
        else:
            return student_id


def prompt_score(label):
    """Prompt for a test score between 0 and 100."""
    while True:
        text = input(f"Enter {label} score (0-100): ").strip()
        try:
            score = float(text)
        except ValueError:
            print("  Error: please enter a number.")
            continue
        if score != score or not 0 <= score <= 100:  # also rejects NaN
            print("  Error: score must be between 0 and 100.")
            continue
        return score


def ask_yes_no(prompt):
    """Ask a yes/no question; returns True for yes."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("  Please enter 'y' or 'n'.")


# --------------------------------------------------------------------------
# Feature functions
# --------------------------------------------------------------------------
def add_students(students):
    """Add one or more students. Returns True if any were added."""
    added = False
    while True:
        print("\n--- Add New Student ---")
        name = prompt_nonempty("Enter student name: ")
        student_id = prompt_student_id(students)
        t1 = prompt_score("Test 1")
        t2 = prompt_score("Test 2")
        t3 = prompt_score("Test 3")

        student = Student(name, student_id, t1, t2, t3)
        students.append(student)
        added = True
        print(f"\nAdded {student.name} (ID: {student.id}) - "
              f"Average: {student.average:.2f}, Grade: {student.grade}")

        if not ask_yes_no("\nAdd another student? (y/n): "):
            return added


TABLE_HEADER = (f"{'Name':<22}{'ID':<12}{'Test 1':>8}{'Test 2':>8}"
                f"{'Test 3':>8}{'Average':>9}{'Grade':>7}")


def print_table(students):
    """Print students in a formatted table."""
    print(TABLE_HEADER)
    print("-" * len(TABLE_HEADER))
    for s in students:
        name = s.name if len(s.name) <= 21 else s.name[:20] + "…"
        sid = s.id if len(s.id) <= 11 else s.id[:10] + "…"
        print(f"{name:<22}{sid:<12}{s.scores[0]:>8.2f}{s.scores[1]:>8.2f}"
              f"{s.scores[2]:>8.2f}{s.average:>9.2f}{s.grade:>7}")


def display_students(students):
    """Display all students in a table."""
    print("\n--- All Students ---")
    if not students:
        print("No student records to display.")
        return
    print_table(students)
    print(f"\nTotal students: {len(students)}")


def display_statistics(students):
    """Display highest, lowest and class average."""
    print("\n--- Class Statistics ---")
    stats = calculate_class_statistics(students)
    if stats is None:
        print("No student records available for statistics.")
        return
    highest, lowest, class_avg = stats
    top = [s.name for s in students if s.average == highest]
    bottom = [s.name for s in students if s.average == lowest]
    print(f"Number of students : {len(students)}")
    print(f"Highest average    : {highest:.2f} ({', '.join(top)})")
    print(f"Lowest average     : {lowest:.2f} ({', '.join(bottom)})")
    print(f"Class average      : {class_avg:.2f} "
          f"(Grade: {calculate_grade(class_avg)})")


def search_student(students):
    """Search for students by name (case-insensitive, partial matches allowed)."""
    print("\n--- Search Student ---")
    if not students:
        print("No student records to search.")
        return
    term = input("Enter name to search for: ").strip().lower()
    if not term:
        print("Search cancelled: no name entered.")
        return
    matches = [s for s in students if term in s.name.lower()]
    if not matches:
        print(f"No students found matching '{term}'.")
        return
    print(f"\nFound {len(matches)} match(es):\n")
    print_table(matches)


def save_students(students):
    """Save all records to the file. Returns True on success."""
    try:
        with open(FILENAME, "w", encoding="utf-8") as f:
            for s in students:
                f.write(s.to_line() + "\n")
    except PermissionError:
        print(f"Error: permission denied when writing to '{FILENAME}'.")
    except OSError as e:
        print(f"Error: could not save to '{FILENAME}': {e}")
    else:
        print(f"Saved {len(students)} record(s) to '{FILENAME}'.")
        return True
    return False


def load_students():
    """Load records from the file. Returns a list of Student objects."""
    students = []
    if not os.path.exists(FILENAME):
        print(f"No existing '{FILENAME}' found. Starting with an empty list.")
        return students
    try:
        with open(FILENAME, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                if not line.strip():
                    continue
                try:
                    students.append(Student.from_line(line))
                except ValueError as e:
                    print(f"Warning: skipped line {line_num} ({e}).")
    except PermissionError:
        print(f"Error: permission denied when reading '{FILENAME}'.")
    except (OSError, UnicodeDecodeError) as e:
        print(f"Error: could not read '{FILENAME}': {e}")
    else:
        print(f"Loaded {len(students)} record(s) from '{FILENAME}'.")
    return students


# --------------------------------------------------------------------------
# Main program
# --------------------------------------------------------------------------
def show_menu():
    print("\n" + "=" * 40)
    print("        STUDENT GRADE CALCULATOR")
    print("=" * 40)
    print("  1. Add new student(s)")
    print("  2. Display all students")
    print("  3. Show class statistics")
    print("  4. Search for a student by name")
    print("  5. Save records to file")
    print("  ESC. Exit")
    print("-" * 40)
    print("Press a key (1-5, or ESC to exit): ", end="", flush=True)


def main():
    students = load_students()
    unsaved = False

    while True:
        show_menu()
        choice = get_menu_choice()
        print()  # move to a new line after the keypress

        if choice == ESC:
            if unsaved:
                print("You have unsaved changes - saving before exit...")
                save_students(students)
            print("Goodbye!")
            break
        elif choice == "1":
            if add_students(students):
                unsaved = True
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_statistics(students)
        elif choice == "4":
            search_student(students)
        elif choice == "5":
            if save_students(students):
                unsaved = False
        else:
            print("Invalid choice. Please press 1-5, or ESC to exit.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram interrupted. Goodbye!")
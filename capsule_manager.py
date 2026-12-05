import json
import os
from datetime import datetime, date


class Capsule:
    """Represents a digital time capsule with a title, message, and unlock date."""

    DATE_FORMAT = "%d-%m-%Y"

    def __init__(self, title, message, unlock_date_str):
        self.title = title.strip()
        self.message = message
        self.unlock_date = datetime.strptime(unlock_date_str.strip(), self.DATE_FORMAT).date()

    def is_ready(self):
        """Returns True if today's date is on or after the unlock date."""
        return date.today() >= self.unlock_date

    def get_status(self):
        """Returns 'Ready' or 'Locked' based on the current date."""
        return "Ready" if self.is_ready() else "Locked"

    def days_remaining(self):
        """Returns the number of days left until unlock (0 if already ready)."""
        delta = (self.unlock_date - date.today()).days
        return max(0, delta)

    def to_dict(self):
        """Converts the Capsule object into a dictionary for file storage."""
        return {
            "title": self.title,
            "message": self.message,
            "unlock_date": self.unlock_date.strftime(self.DATE_FORMAT),
        }

    @classmethod
    def from_dict(cls, data):
        """Creates a Capsule object from a dictionary loaded from file."""
        return cls(data["title"], data["message"], data["unlock_date"])


class CapsuleStorage:
    """Manages saving, loading, and searching Capsule objects."""

    def __init__(self, filename="capsules.json"):
        self.filename = filename
        self.capsules = []  # List holding Capsule objects
        self.load_capsules()

    def load_capsules(self):
        """Loads capsules from file if it exists; starts with an empty list if missing."""
        if not os.path.exists(self.filename):
            self.capsules = []
            return
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data_list = json.load(f)
                self.capsules = [Capsule.from_dict(item) for item in data_list]
        except (json.JSONDecodeError, KeyError, ValueError):
            print(f"Warning: '{self.filename}' was corrupted or empty. Starting fresh.")
            self.capsules = []

    def save_capsules(self):
        """Saves all capsules as a list of dictionaries to the file."""
        data_list = [cap.to_dict() for cap in self.capsules]
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(data_list, f, indent=4)

    def title_exists(self, title):
        """Checks if a capsule with the given title already exists (case-insensitive)."""
        clean_title = title.strip().lower()
        return any(cap.title.lower() == clean_title for cap in self.capsules)

    def add_capsule(self, title, message, unlock_date_str):
        """Validates inputs, creates a new Capsule, appends it, and saves immediately."""
        if not title or not title.strip():
            raise ValueError("Title cannot be empty.")
        if self.title_exists(title):
            raise ValueError("A capsule with this title already exists.")
        if not message or not message.strip():
            raise ValueError("Message cannot be empty.")

        try:
            parsed_date = datetime.strptime(unlock_date_str.strip(), Capsule.DATE_FORMAT).date()
        except ValueError:
            raise ValueError("Invalid date format. Please use DD-MM-YYYY (e.g., 15-01-2027).")

        if parsed_date < date.today():
            raise ValueError("Unlock date cannot be in the past.")

        new_capsule = Capsule(title, message, unlock_date_str)
        self.capsules.append(new_capsule)
        self.save_capsules()
        return new_capsule

    def find_capsule(self, title):
        """Searches for a capsule by title (case-insensitive)."""
        clean_title = title.strip().lower()
        for cap in self.capsules:
            if cap.title.lower() == clean_title:
                return cap
        return None

    def get_next_to_unlock(self):
        """Finds the locked capsule with the earliest upcoming unlock date."""
        locked_capsules = [cap for cap in self.capsules if not cap.is_ready()]
        if not locked_capsules:
            return None
        return min(locked_capsules, key=lambda cap: cap.unlock_date)
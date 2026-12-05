from capsule_manager import CapsuleStorage, Capsule


def display_menu():
    print("\n===== TIME CAPSULE =====")
    print("1. Create a capsule")
    print("2. View all capsules")
    print("3. Open a capsule")
    print("4. Next capsule to unlock")
    print("5. Exit")


def main():
    storage = CapsuleStorage("capsules.json")

    while True:
        display_menu()
        try:
            choice = int(input("Enter your choice:\n>> "))
        except ValueError:
            print("Invalid choice. Please enter a number from 1 to 5.")
            continue

        if choice == 1:
            title = input("Enter title:\n>> ")
            message = input("Enter message:\n>> ")
            unlock_date = input("Enter unlock date (DD-MM-YYYY):\n>> ")
            try:
                storage.add_capsule(title, message, unlock_date)
                print("Capsule sealed.")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == 2:
            if not storage.capsules:
                print("No capsules found.")
            else:
                print("\n--- All Time Capsules ---")
                print(f"{'Title':<28} {'Unlock Date':<14} {'Status'}")
                print("-" * 52)
                for cap in storage.capsules:
                    date_str = cap.unlock_date.strftime(Capsule.DATE_FORMAT)
                    print(f"{cap.title:<28} {date_str:<14} {cap.get_status()}")

        elif choice == 3:
            if not storage.capsules:
                print("No capsules available to open.")
                continue
            title = input("Enter title:\n>> ")
            cap = storage.find_capsule(title)
            if cap is None:
                print("Capsule not found.")
            elif cap.is_ready():
                print(f"\n--- Capsule Opened: {cap.title} ---")
                print(f"Message: {cap.message}")
            else:
                days = cap.days_remaining()
                day_word = "day" if days == 1 else "days"
                print(f"This capsule is locked. Come back in {days} {day_word}.")

        elif choice == 4:
            next_cap = storage.get_next_to_unlock()
            if next_cap is None:
                print("No locked capsules waiting to unlock.")
            else:
                date_str = next_cap.unlock_date.strftime(Capsule.DATE_FORMAT)
                days = next_cap.days_remaining()
                day_word = "day" if days == 1 else "days"
                print(
                    f"Next capsule to unlock: '{next_cap.title}' on {date_str} ({days} {day_word} remaining)."
                )

        elif choice == 5:
            print("Exiting Time Capsule. See you in the future!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
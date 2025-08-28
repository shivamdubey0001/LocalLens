#main.py

import json
import os
import sys
from datetime import datetime

class BusinessManager:
    def __init__(self, storage):
        self.storage = storage

    def add_business(self, business_data):
        """Add a new business to the directory"""
        businesses = self.storage.load_data()

        # Generate a new ID
        if businesses["businesses"]:
            new_id = max(b["id"] for b in businesses["businesses"]) + 1
        else:
            new_id = 1

        business_data["id"] = new_id
        businesses["businesses"].append(business_data)

        if self.storage.save_data(businesses):
            print("✅ Business added successfully!")
            return True
        return False

    def update_business(self, business_id, updated_data):
        """Update an existing business"""
        businesses = self.storage.load_data()

        for business in businesses["businesses"]:
            if business["id"] == business_id:
                business.update(updated_data)
                if self.storage.save_data(businesses):
                    print("✅ Business updated successfully!")
                    return True
                return False

        print("❌ Business not found!")
        return False

    def delete_business(self, business_id):
        """Delete a business from the directory"""
        businesses = self.storage.load_data()

        for i, business in enumerate(businesses["businesses"]):
            if business["id"] == business_id:
                del businesses["businesses"][i]
                if self.storage.save_data(businesses):
                    print("✅ Business deleted successfully!")
                    return True
                return False

        print("❌ Business not found!")
        return False

class Search:
    def __init__(self, storage):
        self.storage = storage

    def search_businesses(self, query=None, category=None, min_rating=0):
        """Search businesses based on query, category, and minimum rating"""
        businesses = self.storage.load_data()
        results = []

        for business in businesses["businesses"]:
            # Skip if rating is too low
            if business["rating"] < min_rating:
                continue

            # Skip if category doesn't match
            if category and business["category"].lower() != category.lower():
                continue

            # Check if query matches name or address
            if query:
                query_lower = query.lower()
                if (query_lower in business["name"].lower() or 
                    query_lower in business["address"].lower()):
                    results.append(business)
            else:
                results.append(business)

        return results

    def get_categories(self):
        """Get all available categories"""
        businesses = self.storage.load_data()
        categories = set()

        for business in businesses["businesses"]:
            categories.add(business["category"])

        return sorted(categories)

class JSONStorage:
    def __init__(self, filename="data.json"):
        self.filename = filename
        self.ensure_data_file()

    def ensure_data_file(self):
        """Create data file with empty structure if it doesn't exist"""
        if not os.path.exists(self.filename):
            initial_data = {"businesses": []}
            with open(self.filename, "w") as f:
                json.dump(initial_data, f, indent=2)

    def load_data(self):
        """Load data from JSON file"""
        try:
            with open(self.filename, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"businesses": []}

    def save_data(self, data):
        """Save data to JSON file"""
        try:
            with open(self.filename, "w") as f:
                json.dump(data, f, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error saving data: {e}")
            return False

class Utils:
    @staticmethod
    def validate_business_data(data):
        """Validate business data before saving"""
        required_fields = ["name", "category", "address"]
        for field in required_fields:
            if field not in data or not data[field].strip():
                return False, f"Missing required field: {field}"

        # Validate rating
        if "rating" in data:
            try:
                rating = float(data["rating"])
                if rating < 0 or rating > 5:
                    return False, "Rating must be between 0 and 5"
            except ValueError:
                return False, "Rating must be a number"

        return True, "Valid"

    @staticmethod
    def format_business_display(business):
        """Format business information for display"""
        return f"""
📋 {business['name']}
🏷️  Category: {business['category']}
⭐ Rating: {business.get('rating', 'No ratings yet')}
📍 Address: {business['address']}
📞 Phone: {business.get('phone', 'Not provided')}
⏰ Timing: {business.get('timing', 'Not specified')}
------------------------
"""

def main():
    storage = JSONStorage()
    business_manager = BusinessManager(storage)
    search = Search(storage)
    utils = Utils()

    print("""
    🌟 Welcome to LocalLens - Smart City & Business Finder 🌟

    Find the best local businesses and services in your area!
    """)

    while True:
        print("\nPlease choose an option:")
        print("1. 🔍 Search for businesses")
        print("2. ➕ Add a new business")
        print("3. ✏️  Update a business")
        print("4. 🗑️  Delete a business")
        print("5. 📋 View all businesses")
        print("6. 🏷️  View all categories")
        print("7. 🚪 Exit")

        choice = input("\nEnter your choice (1-7): ").strip()

        if choice == "1":
            # Search for businesses
            query = input("Enter search query (name or address, press Enter to skip): ").strip()

            print("\nAvailable categories:")
            categories = search.get_categories()
            for i, cat in enumerate(categories, 1):
                print(f"{i}. {cat}")

            cat_choice = input("\nEnter category number (press Enter to skip): ").strip()
            category = categories[int(cat_choice)-1] if cat_choice and cat_choice.isdigit() and 1 <= int(cat_choice) <= len(categories) else None

            min_rating_input = input("Minimum rating (0-5, press Enter for 0): ").strip()
            min_rating = float(min_rating_input) if min_rating_input else 0

            results = search.search_businesses(query, category, min_rating)

            print(f"\n🔎 Found {len(results)} businesses:")
            for business in results:
                print(utils.format_business_display(business))

        elif choice == "2":
            # Add a new business
            print("\n➕ Add a new business:")
            business_data = {}
            business_data["name"] = input("Business Name: ").strip()
            business_data["category"] = input("Category: ").strip()
            business_data["address"] = input("Address: ").strip()
            business_data["phone"] = input("Phone (optional): ").strip()
            business_data["timing"] = input("Timing (optional): ").strip()

            rating_input = input("Rating (0-5, optional): ").strip()
            if rating_input:
                business_data["rating"] = float(rating_input)

            # Validate data
            is_valid, message = utils.validate_business_data(business_data)
            if not is_valid:
                print(f"❌ Validation error: {message}")
                continue

            # Add the business
            business_manager.add_business(business_data)

        elif choice == "3":
            # Update a business
            print("\n✏️ Update a business:")
            business_id = input("Enter business ID to update: ").strip()

            if not business_id.isdigit():
                print("❌ Please enter a valid numeric ID")
                continue

            # Load current data to check if business exists
            businesses = storage.load_data()
            business_exists = any(b["id"] == int(business_id) for b in businesses["businesses"])

            if not business_exists:
                print("❌ Business not found!")
                continue

            print("Enter new values (press Enter to keep current value):")
            updated_data = {}
            updated_data["name"] = input("Business Name: ").strip()
            updated_data["category"] = input("Category: ").strip()
            updated_data["address"] = input("Address: ").strip()
            updated_data["phone"] = input("Phone: ").strip()
            updated_data["timing"] = input("Timing: ").strip()

            rating_input = input("Rating (0-5): ").strip()
            if rating_input:
                updated_data["rating"] = float(rating_input)

            # Remove empty fields
            updated_data = {k: v for k, v in updated_data.items() if v}

            # Validate data if there are updates to validated fields
            if any(key in updated_data for key in ["name", "category", "address", "rating"]):
                validation_data = {**businesses["businesses"][0], **updated_data}  # Mock merge for validation
                is_valid, message = utils.validate_business_data(validation_data)
                if not is_valid:
                    print(f"❌ Validation error: {message}")
                    continue

            # Update the business
            business_manager.update_business(int(business_id), updated_data)

        elif choice == "4":
            # Delete a business
            print("\n🗑️ Delete a business:")
            business_id = input("Enter business ID to delete: ").strip()

            if not business_id.isdigit():
                print("❌ Please enter a valid numeric ID")
                continue

            confirm = input("Are you sure you want to delete this business? (y/N): ").strip().lower()
            if confirm == "y":
                business_manager.delete_business(int(business_id))
            else:
                print("Deletion cancelled.")

        elif choice == "5":
            # View all businesses
            businesses = storage.load_data()
            print(f"\n📋 All businesses ({len(businesses['businesses'])} total):")
            for business in businesses["businesses"]:
                print(utils.format_business_display(business))

        elif choice == "6":
            # View all categories
            categories = search.get_categories()
            print(f"\n🏷️ Available categories ({len(categories)} total):")
            for i, category in enumerate(categories, 1):
                print(f"{i}. {category}")

        elif choice == "7":
            # Exit
            print("\n🙏 Thank you for using LocalLens! Goodbye! 👋")
            break

        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
# business_manager.py

import json
import os
from typing import Dict, List, Optional, Union

class BusinessManager:
    def __init__(self, data_file: str = "data.json"):
        """
        Initialize the BusinessManager with a data file.

        Args:
            data_file (str): Path to the JSON data file. Defaults to "data.json".
        """
        self.data_file = data_file
        self._ensure_data_file_exists()

    def _ensure_data_file_exists(self) -> None:
        """
        Create the data file with empty structure if it doesn't exist.
        """
        if not os.path.exists(self.data_file):
            initial_data = {"businesses": []}
            with open(self.data_file, "w") as f:
                json.dump(initial_data, f, indent=2)

    def _load_data(self) -> Dict:
        """
        Load data from the JSON file.

        Returns:
            Dict: The loaded data as a dictionary.
        """
        try:
            with open(self.data_file, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"businesses": []}

    def _save_data(self, data: Dict) -> bool:
        """
        Save data to the JSON file.

        Args:
            data (Dict): The data to save.

        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            with open(self.data_file, "w") as f:
                json.dump(data, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving data: {e}")
            return False

    def _generate_id(self, businesses: List[Dict]) -> int:
        """
        Generate a new unique ID for a business.

        Args:
            businesses (List[Dict]): List of existing businesses.

        Returns:
            int: The new unique ID.
        """
        if not businesses:
            return 1
        return max(business["id"] for business in businesses) + 1

    def _validate_business_data(self, business_data: Dict) -> tuple:
        """
        Validate business data before adding or updating.

        Args:
            business_data (Dict): The business data to validate.

        Returns:
            tuple: (is_valid: bool, message: str)
        """
        required_fields = ["name", "category", "address"]
        for field in required_fields:
            if field not in business_data or not business_data[field].strip():
                return False, f"Missing required field: {field}"

        # Validate rating if provided
        if "rating" in business_data:
            try:
                rating = float(business_data["rating"])
                if rating < 0 or rating > 5:
                    return False, "Rating must be between 0 and 5"
            except ValueError:
                return False, "Rating must be a number"

        return True, "Valid"

    def add_business(self, business_data: Dict) -> bool:
        """
        Add a new business to the directory.

        Args:
            business_data (Dict): The business data to add.

        Returns:
            bool: True if successful, False otherwise.
        """
        # Validate the business data
        is_valid, message = self._validate_business_data(business_data)
        if not is_valid:
            print(f"Validation error: {message}")
            return False

        # Load existing data
        data = self._load_data()

        # Generate a new ID
        business_data["id"] = self._generate_id(data["businesses"])

        # Add the business
        data["businesses"].append(business_data)

        # Save the updated data
        if self._save_data(data):
            print("✅ Business added successfully!")
            return True
        return False

    def update_business(self, business_id: int, updated_data: Dict) -> bool:
        """
        Update an existing business.

        Args:
            business_id (int): The ID of the business to update.
            updated_data (Dict): The updated business data.

        Returns:
            bool: True if successful, False otherwise.
        """
        # Validate the updated data if it contains validated fields
        if any(key in updated_data for key in ["name", "category", "address", "rating"]):
            # Create a mock business with the updated data for validation
            mock_business = {"name": "", "category": "", "address": ""}
            mock_business.update(updated_data)

            is_valid, message = self._validate_business_data(mock_business)
            if not is_valid:
                print(f"Validation error: {message}")
                return False

        # Load existing data
        data = self._load_data()

        # Find and update the business
        for business in data["businesses"]:
            if business["id"] == business_id:
                business.update(updated_data)
                if self._save_data(data):
                    print("✅ Business updated successfully!")
                    return True
                return False

        print("❌ Business not found!")
        return False

    def delete_business(self, business_id: int) -> bool:
        """
        Delete a business from the directory.

        Args:
            business_id (int): The ID of the business to delete.

        Returns:
            bool: True if successful, False otherwise.
        """
        # Load existing data
        data = self._load_data()

        # Find and delete the business
        for i, business in enumerate(data["businesses"]):
            if business["id"] == business_id:
                del data["businesses"][i]
                if self._save_data(data):
                    print("✅ Business deleted successfully!")
                    return True
                return False

        print("❌ Business not found!")
        return False

    def get_business(self, business_id: int) -> Optional[Dict]:
        """
        Get a business by its ID.

        Args:
            business_id (int): The ID of the business to retrieve.

        Returns:
            Optional[Dict]: The business data if found, None otherwise.
        """
        data = self._load_data()

        for business in data["businesses"]:
            if business["id"] == business_id:
                return business

        return None

    def get_all_businesses(self) -> List[Dict]:
        """
        Get all businesses in the directory.

        Returns:
            List[Dict]: List of all businesses.
        """
        data = self._load_data()
        return data["businesses"]

    def get_businesses_by_category(self, category: str) -> List[Dict]:
        """
        Get all businesses in a specific category.

        Args:
            category (str): The category to filter by.

        Returns:
            List[Dict]: List of businesses in the specified category.
        """
        data = self._load_data()
        return [business for business in data["businesses"] 
                if business["category"].lower() == category.lower()]

    def get_categories(self) -> List[str]:
        """
        Get all available categories.

        Returns:
            List[str]: List of all categories.
        """
        data = self._load_data()
        categories = set()

        for business in data["businesses"]:
            categories.add(business["category"])

        return sorted(categories)

    def add_review(self, business_id: int, review: str) -> bool:
        """
        Add a review to a business.

        Args:
            business_id (int): The ID of the business to review.
            review (str): The review text.

        Returns:
            bool: True if successful, False otherwise.
        """
        if not review.strip():
            print("❌ Review cannot be empty!")
            return False

        # Load existing data
        data = self._load_data()

        # Find the business and add the review
        for business in data["businesses"]:
            if business["id"] == business_id:
                if "reviews" not in business:
                    business["reviews"] = []
                business["reviews"].append(review)

                if self._save_data(data):
                    print("✅ Review added successfully!")
                    return True
                return False

        print("❌ Business not found!")
        return False

# Example usage
if __name__ == "__main__":
    # Create a BusinessManager instance
    manager = BusinessManager()

    # Example: Add a new business
    new_business = {
        "name": "Sharma General Store",
        "category": "Grocery",
        "address": "Near Bus Stand, Lucknow",
        "phone": "+91-9876543210",
        "timing": "9 AM - 9 PM",
        "rating": 4.5,
        "reviews": ["Good service!", "Affordable rates"]
    }

    # Add the business
    manager.add_business(new_business)

    # Example: Get all businesses
    all_businesses = manager.get_all_businesses()
    print(f"Total businesses: {len(all_businesses)}")

    # Example: Get businesses by category
    grocery_businesses = manager.get_businesses_by_category("Grocery")
    print(f"Grocery businesses: {len(grocery_businesses)}")

    # Example: Get all categories
    categories = manager.get_categories()
    print(f"Available categories: {categories}")
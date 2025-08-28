#search.py

import json
import os
from typing import Dict, List, Optional, Tuple
from utils import format_business_display

class Search:
    def __init__(self, data_file: str = "data.json"):
        """
        Initialize the Search class with a data file.

        Args:
            data_file (str): Path to the JSON data file. Defaults to "data.json".
        """
        self.data_file = data_file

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
            print("❌ Data file not found or corrupted. Starting with empty data.")
            return {"businesses": []}

    def search_businesses(self, query: Optional[str] = None, 
                         category: Optional[str] = None, 
                         min_rating: float = 0.0,
                         max_distance: Optional[float] = None) -> List[Dict]:
        """
        Search businesses based on various criteria.

        Args:
            query (str, optional): Search term to match against name or address.
            category (str, optional): Filter by business category.
            min_rating (float): Minimum rating threshold (0-5).
            max_distance (float, optional): Maximum distance in km (not implemented yet).

        Returns:
            List[Dict]: List of businesses matching the criteria.
        """
        data = self._load_data()
        results = []

        for business in data["businesses"]:
            # Skip if rating is too low
            if "rating" in business and business["rating"] < min_rating:
                continue

            # Skip if category doesn't match (case-insensitive)
            if category and "category" in business:
                if business["category"].lower() != category.lower():
                    continue

            # Check if query matches name, address, or category
            if query:
                query_lower = query.lower()
                name_match = "name" in business and query_lower in business["name"].lower()
                address_match = "address" in business and query_lower in business["address"].lower()
                category_match = "category" in business and query_lower in business["category"].lower()

                if not (name_match or address_match or category_match):
                    continue

            results.append(business)

        return results

    def get_categories(self) -> List[str]:
        """
        Get all available categories from the business data.

        Returns:
            List[str]: List of all unique categories.
        """
        data = self._load_data()
        categories = set()

        for business in data["businesses"]:
            if "category" in business:
                categories.add(business["category"])

        return sorted(categories)

    def search_by_location(self, latitude: float, longitude: float, 
                          radius_km: float = 5.0) -> List[Dict]:
        """
        Search for businesses within a certain radius of given coordinates.
        Note: This is a placeholder implementation as we don't have real coordinates.

        Args:
            latitude (float): Latitude of the search center.
            longitude (float): Longitude of the search center.
            radius_km (float): Search radius in kilometers.

        Returns:
            List[Dict]: List of businesses within the radius.
        """
        print("📍 Location-based search is not fully implemented yet.")
        print("In a real application, this would use coordinates from each business.")

        # For now, return all businesses as we don't have coordinates in our data
        data = self._load_data()
        return data["businesses"]

    def advanced_search(self, filters: Dict) -> List[Dict]:
        """
        Perform an advanced search with multiple filters.

        Args:
            filters (Dict): Dictionary of filters to apply.
                Possible keys: query, category, min_rating, max_rating, has_phone, has_hours

        Returns:
            List[Dict]: List of businesses matching all filters.
        """
        data = self._load_data()
        results = []

        for business in data["businesses"]:
            match = True

            # Apply query filter
            if "query" in filters and filters["query"]:
                query = filters["query"].lower()
                name_match = "name" in business and query in business["name"].lower()
                address_match = "address" in business and query in business["address"].lower()
                category_match = "category" in business and query in business["category"].lower()

                if not (name_match or address_match or category_match):
                    match = False

            # Apply category filter
            if match and "category" in filters and filters["category"]:
                if "category" not in business or business["category"].lower() != filters["category"].lower():
                    match = False

            # Apply minimum rating filter
            if match and "min_rating" in filters:
                if "rating" not in business or business["rating"] < filters["min_rating"]:
                    match = False

            # Apply maximum rating filter
            if match and "max_rating" in filters:
                if "rating" in business and business["rating"] > filters["max_rating"]:
                    match = False

            # Apply phone availability filter
            if match and "has_phone" in filters:
                has_phone = "phone" in business and business["phone"].strip()
                if filters["has_phone"] and not has_phone:
                    match = False

            # Apply hours availability filter
            if match and "has_hours" in filters:
                has_hours = "timing" in business and business["timing"].strip()
                if filters["has_hours"] and not has_hours:
                    match = False

            if match:
                results.append(business)

        return results

    def display_results(self, businesses: List[Dict], detailed: bool = False) -> None:
        """
        Display search results in a user-friendly format.

        Args:
            businesses (List[Dict]): List of businesses to display.
            detailed (bool): Whether to show detailed information.
        """
        if not businesses:
            print("❌ No businesses found matching your criteria.")
            return

        print(f"\n🔍 Found {len(businesses)} businesses:")

        for i, business in enumerate(businesses, 1):
            print(f"\n{i}. {format_business_display(business, detailed)}")

    def sort_results(self, businesses: List[Dict], sort_by: str = "name", 
                    ascending: bool = True) -> List[Dict]:
        """
        Sort search results by various criteria.

        Args:
            businesses (List[Dict]): List of businesses to sort.
            sort_by (str): Field to sort by (name, rating, category).
            ascending (bool): Whether to sort in ascending order.

        Returns:
            List[Dict]: Sorted list of businesses.
        """
        if not businesses:
            return []

        # Determine the key function for sorting
        if sort_by == "rating":
            key_func = lambda b: b.get("rating", 0)
        elif sort_by == "category":
            key_func = lambda b: b.get("category", "")
        else:  # Default to name
            key_func = lambda b: b.get("name", "")

        # Sort the businesses
        try:
            sorted_businesses = sorted(businesses, key=key_func, reverse=not ascending)
        except Exception as e:
            print(f"❌ Error sorting results: {e}")
            return businesses

        return sorted_businesses

# Example usage and demonstration
if __name__ == "__main__":
    # Create a Search instance
    search = Search()

    # Get all categories
    categories = search.get_categories()
    print("🏷️ Available categories:", categories)

    # Simple search example
    print("\n🔍 Searching for 'store':")
    results = search.search_businesses(query="store")
    search.display_results(results)

    # Category search example
    print("\n🔍 Searching in 'Grocery' category:")
    results = search.search_businesses(category="Grocery")
    search.display_results(results)

    # Rating search example
    print("\n🔍 Searching with minimum rating of 4.0:")
    results = search.search_businesses(min_rating=4.0)
    search.display_results(results)

    # Advanced search example
    print("\n🔍 Advanced search:")
    filters = {
        "query": "store",
        "min_rating": 4.0,
        "has_phone": True
    }
    results = search.advanced_search(filters)
    search.display_results(results, detailed=True)

    # Sort results example
    print("\n🔍 Sorted by rating (highest first):")
    results = search.search_businesses()
    sorted_results = search.sort_results(results, sort_by="rating", ascending=False)
    search.display_results(sorted_results)
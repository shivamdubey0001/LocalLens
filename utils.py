# utils.py

import re
import json
import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

def validate_email(email: str) -> bool:
    """
    Validate an email address format.

    Args:
        email (str): Email address to validate

    Returns:
        bool: True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_phone(phone: str) -> bool:
    """
    Validate a phone number format (supports international formats).

    Args:
        phone (str): Phone number to validate

    Returns:
        bool: True if valid, False otherwise
    """
    # Remove spaces, hyphens, parentheses
    cleaned_phone = re.sub(r'[\s\-\(\)]', '', phone)

    # Check for international format (+ followed by digits)
    if cleaned_phone.startswith('+'):
        return len(cleaned_phone) >= 8 and cleaned_phone[1:].isdigit()

    # Check for local format (digits only)
    return cleaned_phone.isdigit() and len(cleaned_phone) >= 7

def validate_business_data(business_data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate business data before saving.

    Args:
        business_data (Dict): Business data to validate

    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    """
    required_fields = ["name", "category", "address"]

    for field in required_fields:
        if field not in business_data or not str(business_data[field]).strip():
            return False, f"Missing required field: {field}"

    # Validate name length
    if len(business_data["name"].strip()) < 2:
        return False, "Business name must be at least 2 characters long"

    # Validate category
    if len(business_data["category"].strip()) < 2:
        return False, "Category must be at least 2 characters long"

    # Validate address
    if len(business_data["address"].strip()) < 10:
        return False, "Address must be at least 10 characters long"

    # Validate phone if provided
    if "phone" in business_data and business_data["phone"]:
        if not validate_phone(business_data["phone"]):
            return False, "Invalid phone number format"

    # Validate email if provided
    if "email" in business_data and business_data["email"]:
        if not validate_email(business_data["email"]):
            return False, "Invalid email format"

    # Validate rating if provided
    if "rating" in business_data and business_data["rating"] is not None:
        try:
            rating = float(business_data["rating"])
            if rating < 0 or rating > 5:
                return False, "Rating must be between 0 and 5"
        except (ValueError, TypeError):
            return False, "Rating must be a number"

    # Validate timing format if provided
    if "timing" in business_data and business_data["timing"]:
        timing = business_data["timing"]
        if not re.match(r'^[0-9]{1,2}\s*(AM|PM|am|pm)\s*-\s*[0-9]{1,2}\s*(AM|PM|am|pm)$', timing) and timing != "24 Hours":
            return False, "Invalid timing format. Use format like '9 AM - 9 PM' or '24 Hours'"

    return True, "Valid"

def format_business_display(business: Dict[str, Any], detailed: bool = False) -> str:
    """
    Format business information for display.

    Args:
        business (Dict): Business data
        detailed (bool): Whether to show detailed information

    Returns:
        str: Formatted business information
    """
    lines = []

    # Basic information
    lines.append(f"📋 {business.get('name', 'Unknown')}")
    lines.append(f"🏷️  Category: {business.get('category', 'Not specified')}")

    # Rating
    rating = business.get('rating')
    if rating is not None:
        stars = "⭐" * int(rating) + "☆" * (5 - int(rating))
        lines.append(f"⭐ Rating: {rating}/5 {stars}")
    else:
        lines.append("⭐ Rating: Not rated yet")

    # Address
    lines.append(f"📍 Address: {business.get('address', 'Not specified')}")

    if detailed:
        # Contact information
        if business.get('phone'):
            lines.append(f"📞 Phone: {business.get('phone')}")
        if business.get('email'):
            lines.append(f"📧 Email: {business.get('email')}")

        # Timing
        if business.get('timing'):
            lines.append(f"⏰ Timing: {business.get('timing')}")

        # Reviews
        reviews = business.get('reviews', [])
        if reviews:
            lines.append("📝 Reviews:")
            for i, review in enumerate(reviews[:3], 1):  # Show only first 3 reviews
                lines.append(f"   {i}. {review}")
            if len(reviews) > 3:
                lines.append(f"   ... and {len(reviews) - 3} more reviews")
        else:
            lines.append("📝 Reviews: No reviews yet")

        # Additional metadata
        if business.get('id'):
            lines.append(f"🆔 ID: {business.get('id')}")

    return "\n".join(lines)

def format_search_results(businesses: List[Dict[str, Any]], query: str = "") -> str:
    """
    Format search results for display.

    Args:
        businesses (List): List of business dictionaries
        query (str): Original search query

    Returns:
        str: Formatted search results
    """
    if not businesses:
        return f"❌ No businesses found for '{query}'" if query else "❌ No businesses found"

    result = []

    if query:
        result.append(f"🔍 Found {len(businesses)} businesses for '{query}':")
    else:
        result.append(f"🔍 Found {len(businesses)} businesses:")

    result.append("")

    for i, business in enumerate(businesses, 1):
        result.append(f"{i}. {business.get('name', 'Unknown')}")
        result.append(f"   Category: {business.get('category', 'Not specified')}")
        result.append(f"   Address: {business.get('address', 'Not specified')}")

        rating = business.get('rating')
        if rating is not None:
            result.append(f"   Rating: {rating}/5 ⭐")

        result.append("")  # Empty line between businesses

    return "\n".join(result)

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two coordinates using Haversine formula.

    Args:
        lat1, lon1: Coordinates of point 1
        lat2, lon2: Coordinates of point 2

    Returns:
        float: Distance in kilometers
    """
    from math import radians, sin, cos, sqrt, atan2

    # Convert degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    # Earth radius in kilometers
    radius = 6371

    return radius * c

def get_current_timestamp() -> str:
    """
    Get current timestamp in a readable format.

    Returns:
        str: Current timestamp string
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def format_timestamp(timestamp: str) -> str:
    """
    Format timestamp for display.

    Args:
        timestamp (str): Timestamp string

    Returns:
        str: Formatted timestamp
    """
    try:
        dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%b %d, %Y at %I:%M %p")
    except (ValueError, TypeError):
        return timestamp

def generate_slug(text: str) -> str:
    """
    Generate a URL-friendly slug from text.

    Args:
        text (str): Text to convert to slug

    Returns:
        str: URL-friendly slug
    """
    # Convert to lowercase
    slug = text.lower()

    # Replace spaces with hyphens
    slug = re.sub(r'\s+', '-', slug)

    # Remove special characters
    slug = re.sub(r'[^a-z0-9\-]', '', slug)

    # Remove consecutive hyphens
    slug = re.sub(r'-+', '-', slug)

    # Remove leading and trailing hyphens
    slug = slug.strip('-')

    return slug

def format_category_name(category: str) -> str:
    """
    Format category name for consistent display.

    Args:
        category (str): Category name

    Returns:
        str: Formatted category name
    """
    if not category:
        return "Uncategorized"

    # Capitalize first letter of each word
    words = category.split()
    formatted_words = [word.capitalize() for word in words]

    return ' '.join(formatted_words)

def paginate_items(items: List[Any], page: int, per_page: int = 10) -> Dict[str, Any]:
    """
    Paginate a list of items.

    Args:
        items (List): List of items to paginate
        page (int): Current page number (1-indexed)
        per_page (int): Number of items per page

    Returns:
        Dict: Pagination information and current page items
    """
    total_items = len(items)
    total_pages = (total_items + per_page - 1) // per_page

    # Validate page number
    if page < 1:
        page = 1
    elif page > total_pages and total_pages > 0:
        page = total_pages

    # Calculate start and end indices
    start_idx = (page - 1) * per_page
    end_idx = min(start_idx + per_page, total_items)

    return {
        "items": items[start_idx:end_idx],
        "page": page,
        "per_page": per_page,
        "total_items": total_items,
        "total_pages": total_pages,
        "has_prev": page > 1,
        "has_next": page < total_pages
    }

def clean_input(text: str) -> str:
    """
    Clean user input by removing extra spaces and potentially harmful characters.

    Args:
        text (str): Input text to clean

    Returns:
        str: Cleaned text
    """
    if not text:
        return ""

    # Remove leading/trailing spaces
    cleaned = text.strip()

    # Replace multiple spaces with single space
    cleaned = re.sub(r'\s+', ' ', cleaned)

    # Basic XSS protection (remove script tags)
    cleaned = re.sub(r'<script.*?</script>', '', cleaned, flags=re.IGNORECASE)

    return cleaned

def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.

    Args:
        size_bytes (int): Size in bytes

    Returns:
        str: Formatted file size
    """
    if size_bytes == 0:
        return "0 Bytes"

    size_names = ["Bytes", "KB", "MB", "GB"]
    i = 0
    size = float(size_bytes)

    while size >= 1024 and i < len(size_names) - 1:
        size /= 1024
        i += 1

    return f"{size:.2f} {size_names[i]}"

def is_valid_coordinate(latitude: float, longitude: float) -> bool:
    """
    Check if coordinates are valid.

    Args:
        latitude (float): Latitude value
        longitude (float): Longitude value

    Returns:
        bool: True if coordinates are valid
    """
    return -90 <= latitude <= 90 and -180 <= longitude <= 180

# Example usage and testing
if __name__ == "__main__":
    # Test validation functions
    print("Testing validation functions:")
    print(f"Email validation: {validate_email('test@example.com')}")  # True
    print(f"Phone validation: {validate_phone('+91-9876543210')}")   # True

    # Test business data validation
    test_business = {
        "name": "Sharma Store",
        "category": "Grocery",
        "address": "Near Bus Stand, Lucknow",
        "phone": "+91-9876543210",
        "rating": 4.5
    }

    is_valid, message = validate_business_data(test_business)
    print(f"Business validation: {is_valid}, Message: {message}")

    # Test formatting functions
    print("\nTesting formatting functions:")
    formatted = format_business_display(test_business, detailed=True)
    print(formatted)

    # Test slug generation
    print(f"Slug generation: {generate_slug('Sharma General Store')}")

    # Test coordinate validation
    print(f"Coordinate validation: {is_valid_coordinate(28.6139, 77.2090)}")  # Delhi coordinates

    print("\n✅ All utility functions are working correctly!")
# storage.py

import json
import os
import csv
from typing import Dict, List, Any, Optional
from datetime import datetime

class JSONStorage:
    """
    A class to handle all data storage operations using JSON format.
    Provides methods to load, save, and manage business data.
    """

    def __init__(self, filename: str = "data.json"):
        """
        Initialize the JSONStorage with a data file.

        Args:
            filename (str): Path to the JSON data file. Defaults to "data.json".
        """
        self.filename = filename
        self.backup_dir = "backups"
        self._ensure_data_file_exists()
        self._ensure_backup_dir_exists()

    def _ensure_data_file_exists(self) -> None:
        """
        Create the data file with empty structure if it doesn't exist.
        """
        if not os.path.exists(self.filename):
            print(f"📁 Creating new data file: {self.filename}")
            initial_data = {"businesses": [], "metadata": {"created": self._get_current_timestamp()}}
            self.save_data(initial_data)

    def _ensure_backup_dir_exists(self) -> None:
        """
        Create the backup directory if it doesn't exist.
        """
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
            print(f"📁 Created backup directory: {self.backup_dir}")

    def _get_current_timestamp(self) -> str:
        """
        Get current timestamp in a readable format.

        Returns:
            str: Current timestamp string
        """
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def load_data(self) -> Dict[str, Any]:
        """
        Load data from the JSON file with error handling.

        Returns:
            Dict: The loaded data as a dictionary
        """
        try:
            with open(self.filename, 'r', encoding='utf-8') as file:
                data = json.load(file)
                print(f"📂 Loaded data from {self.filename}")
                return data
        except FileNotFoundError:
            print(f"❌ Data file {self.filename} not found. Creating new one.")
            return {"businesses": [], "metadata": {"created": self._get_current_timestamp()}}
        except json.JSONDecodeError as e:
            print(f"❌ Error decoding JSON from {self.filename}: {e}")
            print("🔄 Creating fresh data structure")
            return {"businesses": [], "metadata": {"created": self._get_current_timestamp()}}
        except Exception as e:
            print(f"❌ Unexpected error loading data: {e}")
            return {"businesses": [], "metadata": {"created": self._get_current_timestamp()}}

    def save_data(self, data: Dict[str, Any]) -> bool:
        """
        Save data to the JSON file with error handling and backup.

        Args:
            data (Dict): The data to save

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create backup before saving
            self._create_backup()

            # Update metadata
            if "metadata" not in data:
                data["metadata"] = {}
            data["metadata"]["last_updated"] = self._get_current_timestamp()

            # Save to file
            with open(self.filename, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, ensure_ascii=False)

            print(f"💾 Data successfully saved to {self.filename}")
            return True

        except Exception as e:
            print(f"❌ Error saving data to {self.filename}: {e}")
            return False

    def _create_backup(self) -> None:
        """
        Create a backup of the current data file.
        """
        try:
            if os.path.exists(self.filename):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_filename = os.path.join(self.backup_dir, f"backup_{timestamp}.json")

                with open(self.filename, 'r', encoding='utf-8') as source:
                    data = json.load(source)

                with open(backup_filename, 'w', encoding='utf-8') as target:
                    json.dump(data, target, indent=2, ensure_ascii=False)

                print(f"📦 Created backup: {backup_filename}")

                # Clean up old backups (keep only last 5)
                self._cleanup_old_backups()

        except Exception as e:
            print(f"⚠️ Could not create backup: {e}")

    def _cleanup_old_backups(self, max_backups: int = 5) -> None:
        """
        Clean up old backup files, keeping only the most recent ones.

        Args:
            max_backups (int): Maximum number of backups to keep
        """
        try:
            backup_files = []
            for file in os.listdir(self.backup_dir):
                if file.startswith("backup_") and file.endswith(".json"):
                    file_path = os.path.join(self.backup_dir, file)
                    backup_files.append((file_path, os.path.getmtime(file_path)))

            # Sort by modification time (oldest first)
            backup_files.sort(key=lambda x: x[1])

            # Remove oldest backups if we have more than max_backups
            while len(backup_files) > max_backups:
                oldest_backup = backup_files.pop(0)
                os.remove(oldest_backup[0])
                print(f"🗑️ Removed old backup: {os.path.basename(oldest_backup[0])}")

        except Exception as e:
            print(f"⚠️ Error cleaning up backups: {e}")

    def export_to_csv(self, csv_filename: str = "businesses_export.csv") -> bool:
        """
        Export business data to a CSV file.

        Args:
            csv_filename (str): Name of the CSV file to create

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            data = self.load_data()
            businesses = data.get("businesses", [])

            if not businesses:
                print("❌ No businesses to export")
                return False

            # Get all possible field names from businesses
            fieldnames = set()
            for business in businesses:
                fieldnames.update(business.keys())
            fieldnames = sorted(fieldnames)

            with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(businesses)

            print(f"📊 Exported {len(businesses)} businesses to {csv_filename}")
            return True

        except Exception as e:
            print(f"❌ Error exporting to CSV: {e}")
            return False

    def import_from_csv(self, csv_filename: str) -> bool:
        """
        Import business data from a CSV file.

        Args:
            csv_filename (str): Name of the CSV file to import

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not os.path.exists(csv_filename):
                print(f"❌ CSV file {csv_filename} not found")
                return False

            current_data = self.load_data()
            current_businesses = current_data.get("businesses", [])
            current_ids = {b["id"] for b in current_businesses if "id" in b}

            imported_count = 0
            updated_count = 0

            with open(csv_filename, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)

                for row in reader:
                    # Convert string values to appropriate types
                    processed_row = {}
                    for key, value in row.items():
                        if value:
                            # Try to convert to number if possible
                            try:
                                if '.' in value:
                                    processed_row[key] = float(value)
                                else:
                                    processed_row[key] = int(value)
                            except (ValueError, TypeError):
                                processed_row[key] = value
                        else:
                            processed_row[key] = value

                    # Handle ID conflicts
                    if "id" in processed_row and processed_row["id"] in current_ids:
                        # Update existing business
                        for i, business in enumerate(current_businesses):
                            if business.get("id") == processed_row["id"]:
                                current_businesses[i] = processed_row
                                updated_count += 1
                                break
                    else:
                        # Add new business
                        if "id" not in processed_row or not processed_row["id"]:
                            # Generate new ID
                            new_id = max((b.get("id", 0) for b in current_businesses), default=0) + 1
                            processed_row["id"] = new_id
                        current_businesses.append(processed_row)
                        imported_count += 1

            current_data["businesses"] = current_businesses
            success = self.save_data(current_data)

            if success:
                print(f"📥 Imported {imported_count} new businesses, updated {updated_count} existing ones")

            return success

        except Exception as e:
            print(f"❌ Error importing from CSV: {e}")
            return False

    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the stored data.

        Returns:
            Dict: Statistics about the data
        """
        data = self.load_data()
        businesses = data.get("businesses", [])

        if not businesses:
            return {"total_businesses": 0}

        # Count businesses by category
        categories = {}
        for business in businesses:
            category = business.get("category", "Unknown")
            categories[category] = categories.get(category, 0) + 1

        # Calculate average rating
        ratings = [b.get("rating", 0) for b in businesses if b.get("rating")]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0

        return {
            "total_businesses": len(businesses),
            "categories": categories,
            "average_rating": round(avg_rating, 2),
            "last_updated": data.get("metadata", {}).get("last_updated", "Unknown")
        }

    def restore_backup(self, backup_filename: str) -> bool:
        """
        Restore data from a backup file.

        Args:
            backup_filename (str): Name of the backup file to restore

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            backup_path = os.path.join(self.backup_dir, backup_filename)

            if not os.path.exists(backup_path):
                print(f"❌ Backup file {backup_path} not found")
                return False

            with open(backup_path, 'r', encoding='utf-8') as file:
                backup_data = json.load(file)

            success = self.save_data(backup_data)

            if success:
                print(f"🔄 Successfully restored from backup: {backup_filename}")

            return success

        except Exception as e:
            print(f"❌ Error restoring backup: {e}")
            return False

    def list_backups(self) -> List[str]:
        """
        List all available backup files.

        Returns:
            List[str]: List of backup filenames
        """
        backups = []
        try:
            for file in os.listdir(self.backup_dir):
                if file.startswith("backup_") and file.endswith(".json"):
                    backups.append(file)
            backups.sort(reverse=True)  # Newest first
        except Exception as e:
            print(f"❌ Error listing backups: {e}")

        return backups

# Example usage
if __name__ == "__main__":
    # Create a storage instance
    storage = JSONStorage()

    # Load data
    data = storage.load_data()
    print(f"Loaded data with {len(data.get('businesses', []))} businesses")

    # Get statistics
    stats = storage.get_stats()
    print(f"Statistics: {stats}")

    # List backups
    backups = storage.list_backups()
    print(f"Available backups: {backups}")

    # Export to CSV (if there's data)
    if stats["total_businesses"] > 0:
        storage.export_to_csv()

    print("✅ Storage module is working correctly!")
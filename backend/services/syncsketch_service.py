"""
SyncSketch service for interacting with the SyncSketch API.

This module provides a service layer for all SyncSketch operations including:
- Review management and retrieval
- Item listing and manipulation
- Version addition from URLs
- Item deletion and reordering
"""

import re
from typing import Dict, List, Optional, Any
from urllib.parse import urlparse

import syncsketch
from backend.config import get_settings


class SyncSketchService:
    """
    Service class for interacting with SyncSketch API.

    This class provides methods to manage reviews, items, and versions
    in SyncSketch. It handles authentication and API communication.
    """

    def __init__(self):
        """Initialize SyncSketch service with credentials from config."""
        settings = get_settings()
        self.api_key = settings.syncsketch_api_key
        self.username = settings.syncsketch_username

        # Initialize SyncSketch client
        self.client = syncsketch.SyncSketchAPI(
            username=self.username,
            api_key=self.api_key
        )

    def _parse_review_url(self, url: str) -> Optional[int]:
        """
        Parse a SyncSketch review URL to extract the review ID.

        Supports various SyncSketch URL formats:
        - https://syncsketch.com/sketch/{review_id}/
        - https://syncsketch.com/sketch/{review_id}
        - https://www.syncsketch.com/sketch/{review_id}/
        - https://{workspace}.syncsketch.com/sketch/{review_id}/

        Args:
            url: The SyncSketch review URL to parse

        Returns:
            The review ID as an integer, or None if parsing fails

        Raises:
            ValueError: If the URL format is invalid or review ID cannot be extracted
        """
        if not url:
            raise ValueError("URL cannot be empty")

        try:
            # Parse the URL
            parsed = urlparse(url)

            # Check if it's a syncsketch.com domain
            if 'syncsketch.com' not in parsed.netloc:
                raise ValueError(f"Invalid SyncSketch URL domain: {parsed.netloc}")

            # Extract path and look for review ID pattern
            path = parsed.path.strip('/')

            # Pattern: sketch/{review_id} or sketch/{review_id}/...
            match = re.search(r'sketch/(\d+)', path)
            if match:
                return int(match.group(1))

            raise ValueError(f"Could not extract review ID from URL path: {path}")

        except Exception as e:
            raise ValueError(f"Failed to parse SyncSketch URL: {str(e)}")

    async def get_review_by_url(self, url: str) -> Dict[str, Any]:
        """
        Get review data by parsing the review URL.

        Args:
            url: The SyncSketch review URL

        Returns:
            Dictionary containing review data including:
            - id: Review ID
            - name: Review name
            - description: Review description
            - status: Review status
            - items: List of items in the review
            - Other review metadata

        Raises:
            ValueError: If URL is invalid or review ID cannot be extracted
            Exception: If API call fails or review is not found
        """
        try:
            # Parse URL to get review ID
            review_id = self._parse_review_url(url)

            # Get review data from API
            review_data = self.client.get_review(review_id)

            if not review_data:
                raise Exception(f"Review not found with ID: {review_id}")

            return review_data

        except ValueError as e:
            raise ValueError(f"Invalid review URL: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to get review: {str(e)}")

    async def get_current_items(self, review_id: int) -> List[Dict[str, Any]]:
        """
        Get all items currently in a review.

        Args:
            review_id: The ID of the review

        Returns:
            List of dictionaries, each containing item data:
            - id: Item ID
            - name: Item name
            - status: Item status
            - creator: Item creator information
            - created_at: Creation timestamp
            - Other item metadata

        Raises:
            ValueError: If review_id is invalid
            Exception: If API call fails
        """
        if not review_id or not isinstance(review_id, int):
            raise ValueError(f"Invalid review_id: {review_id}")

        try:
            # Get items from the review
            items = self.client.get_items_by_review(review_id)

            if items is None:
                return []

            # Ensure we return a list
            if not isinstance(items, list):
                items = [items]

            return items

        except Exception as e:
            raise Exception(f"Failed to get items for review {review_id}: {str(e)}")

    async def add_version_by_url(
        self,
        review_id: int,
        video_url: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Add a new version to a review by providing a video URL.

        Args:
            review_id: The ID of the review to add the version to
            video_url: URL of the video to add
            metadata: Optional metadata for the item including:
                - name: Item name
                - description: Item description
                - status: Item status
                - tags: List of tags
                - Other custom metadata

        Returns:
            Dictionary containing the created item data:
            - id: New item ID
            - name: Item name
            - status: Item status
            - Other item metadata

        Raises:
            ValueError: If review_id or video_url is invalid
            Exception: If API call fails
        """
        if not review_id or not isinstance(review_id, int):
            raise ValueError(f"Invalid review_id: {review_id}")

        if not video_url or not isinstance(video_url, str):
            raise ValueError(f"Invalid video_url: {video_url}")

        try:
            # Prepare the item data
            item_data = metadata.copy() if metadata else {}

            # Add the video URL to the item data
            item_data['url'] = video_url

            # Add default name if not provided
            if 'name' not in item_data:
                item_data['name'] = f"Item from {video_url}"

            # Create the item in the review
            result = self.client.add_media(
                review_id=review_id,
                filepath=video_url,
                **item_data
            )

            if not result:
                raise Exception("Failed to create item - no result returned")

            return result

        except Exception as e:
            raise Exception(f"Failed to add version to review {review_id}: {str(e)}")

    async def delete_item(self, review_id: int, item_id: int) -> bool:
        """
        Delete an item from a review.

        Args:
            review_id: The ID of the review containing the item
            item_id: The ID of the item to delete

        Returns:
            True if deletion was successful, False otherwise

        Raises:
            ValueError: If review_id or item_id is invalid
            Exception: If API call fails
        """
        if not review_id or not isinstance(review_id, int):
            raise ValueError(f"Invalid review_id: {review_id}")

        if not item_id or not isinstance(item_id, int):
            raise ValueError(f"Invalid item_id: {item_id}")

        try:
            # Delete the item
            result = self.client.delete_item(item_id)

            # The API might return different values for success
            # Check if result is truthy or if it's a successful response
            return bool(result) or result is None

        except Exception as e:
            raise Exception(f"Failed to delete item {item_id} from review {review_id}: {str(e)}")

    async def reorder_items(
        self,
        review_id: int,
        item_ids_order: List[int]
    ) -> List[Dict[str, Any]]:
        """
        Reorder items in a review.

        If the SyncSketch API doesn't support direct reordering,
        this method will use a delete and re-add strategy to achieve
        the desired order.

        Args:
            review_id: The ID of the review
            item_ids_order: List of item IDs in the desired order

        Returns:
            List of item data dictionaries in the new order

        Raises:
            ValueError: If review_id or item_ids_order is invalid
            Exception: If API call fails
        """
        if not review_id or not isinstance(review_id, int):
            raise ValueError(f"Invalid review_id: {review_id}")

        if not item_ids_order or not isinstance(item_ids_order, list):
            raise ValueError(f"Invalid item_ids_order: {item_ids_order}")

        if not all(isinstance(item_id, int) for item_id in item_ids_order):
            raise ValueError("All item IDs must be integers")

        try:
            # First, try to use native reordering if available
            try:
                result = self.client.reorder_items(review_id, item_ids_order)
                if result:
                    return result
            except AttributeError:
                # Method doesn't exist, fall back to delete/re-add strategy
                pass

            # Fallback: Get all current items
            current_items = await self.get_current_items(review_id)

            # Create a mapping of item_id to item data
            items_map = {item['id']: item for item in current_items}

            # Validate that all requested IDs exist
            missing_ids = set(item_ids_order) - set(items_map.keys())
            if missing_ids:
                raise ValueError(f"Items not found in review: {missing_ids}")

            # Delete and re-add items in the desired order
            reordered_items = []

            for item_id in item_ids_order:
                item = items_map[item_id]

                # Delete the item
                await self.delete_item(review_id, item_id)

                # Re-add the item with its original data
                metadata = {
                    'name': item.get('name', ''),
                    'description': item.get('description', ''),
                    'status': item.get('status', ''),
                }

                # Get the media URL from the item
                media_url = item.get('url') or item.get('media_url') or item.get('file_url')

                if not media_url:
                    raise Exception(f"Could not find media URL for item {item_id}")

                # Re-add the item
                new_item = await self.add_version_by_url(
                    review_id=review_id,
                    video_url=media_url,
                    metadata=metadata
                )

                reordered_items.append(new_item)

            return reordered_items

        except Exception as e:
            raise Exception(f"Failed to reorder items in review {review_id}: {str(e)}")


# Singleton instance
_syncsketch_service_instance: Optional[SyncSketchService] = None


def get_syncsketch_service() -> SyncSketchService:
    """
    Get the singleton instance of SyncSketchService.

    This function implements the singleton pattern to ensure
    only one instance of the service exists throughout the application.

    Returns:
        The SyncSketchService singleton instance
    """
    global _syncsketch_service_instance

    if _syncsketch_service_instance is None:
        _syncsketch_service_instance = SyncSketchService()

    return _syncsketch_service_instance


# Wrapper functions for router use
async def connect_to_review(url: str) -> Dict[str, Any]:
    """
    Connect to a SyncSketch review by URL.

    Args:
        url: The SyncSketch review URL

    Returns:
        Dict containing review info and current items
    """
    service = get_syncsketch_service()
    review_data = await service.get_review_by_url(url)
    current_items = await service.get_current_items(review_data['id'])

    return {
        'review_id': review_data['id'],
        'review_name': review_data.get('name', ''),
        'project_info': review_data.get('project'),
        'current_items': current_items
    }


async def add_version_to_review(
    review_id: int,
    video_url: str,
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Add a version to a SyncSketch review.

    Args:
        review_id: The review ID
        video_url: URL to the video file
        metadata: Optional metadata for the version

    Returns:
        Dict containing item_id and success status
    """
    service = get_syncsketch_service()
    result = await service.add_version_by_url(review_id, video_url, metadata)

    return {
        'item_id': result.get('id'),
        'success': True,
        'message': 'Version added successfully'
    }


async def remove_version_from_review(review_id: int, item_id: int) -> Dict[str, Any]:
    """
    Remove a version from a SyncSketch review.

    Args:
        review_id: The review ID
        item_id: The item ID to remove

    Returns:
        Dict containing success status
    """
    service = get_syncsketch_service()
    success = await service.delete_item(review_id, item_id)

    return {
        'success': success,
        'message': 'Version removed successfully' if success else 'Failed to remove version'
    }


async def reorder_review_items(review_id: int, item_ids_order: List[int]) -> Dict[str, Any]:
    """
    Reorder items in a SyncSketch review.

    Args:
        review_id: The review ID
        item_ids_order: List of item IDs in desired order

    Returns:
        Dict containing success status
    """
    service = get_syncsketch_service()
    await service.reorder_items(review_id, item_ids_order)

    return {
        'success': True,
        'message': 'Items reordered successfully'
    }

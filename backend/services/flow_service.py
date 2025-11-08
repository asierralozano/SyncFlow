"""
Flow (ShotGrid) Service Implementation

This module provides a service layer for interacting with ShotGrid/Flow Production Tracking.
It uses the shotgun-api3 library to communicate with the ShotGrid API.
"""

import logging
from typing import Dict, List, Optional, Any
from shotgun_api3 import Shotgun
from backend.config import get_settings

logger = logging.getLogger(__name__)


class FlowService:
    """
    Service class for interacting with Flow Production Tracking (ShotGrid).

    This class provides methods to query projects, versions, shots, and other
    entities from ShotGrid. It implements a singleton pattern to reuse the
    ShotGrid connection across the application.
    """

    _instance: Optional['FlowService'] = None

    def __init__(self):
        """
        Initialize the Flow service with ShotGrid connection.

        Raises:
            Exception: If connection to ShotGrid fails
        """
        settings = get_settings()

        try:
            self.sg = Shotgun(
                settings.flow_url,
                script_name=settings.flow_script_name,
                api_key=settings.flow_api_key
            )
            logger.info(f"Connected to ShotGrid at {settings.flow_url}")
        except Exception as e:
            logger.error(f"Failed to connect to ShotGrid: {str(e)}")
            raise

    @classmethod
    def get_instance(cls) -> 'FlowService':
        """
        Get the singleton instance of FlowService.

        Returns:
            FlowService: The singleton instance
        """
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    async def get_projects(self) -> List[Dict[str, Any]]:
        """
        Get all active projects from ShotGrid.

        Returns:
            List[Dict[str, Any]]: List of project dictionaries with id, code, and name

        Raises:
            Exception: If the ShotGrid query fails
        """
        try:
            logger.info("Fetching all projects from ShotGrid")

            filters = [
                ['sg_status', 'is', 'Active']
            ]

            fields = ['id', 'code', 'name']

            projects = self.sg.find('Project', filters, fields)

            logger.info(f"Retrieved {len(projects)} projects")
            return projects

        except Exception as e:
            logger.error(f"Error fetching projects: {str(e)}")
            raise

    async def get_versions_by_filters(
        self,
        project_id: int,
        filters_dict: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Get versions by applying custom filters.

        This is a generic query method that allows flexible filtering of versions.
        The filters_dict is converted into ShotGrid filter format.

        Args:
            project_id: The ID of the project to query
            filters_dict: Optional dictionary of filters to apply
                         Format: {'field_name': value} or {'field_name': {'operator': 'value'}}

        Returns:
            List[Dict[str, Any]]: List of version dictionaries with specified fields

        Raises:
            Exception: If the ShotGrid query fails
        """
        try:
            logger.info(f"Fetching versions for project {project_id} with filters: {filters_dict}")

            # Base filter for project
            filters = [
                ['project', 'is', {'type': 'Project', 'id': project_id}]
            ]

            # Add custom filters if provided
            if filters_dict:
                for field, value in filters_dict.items():
                    if isinstance(value, dict) and 'operator' in value:
                        # Handle complex filters with operators
                        operator = value.get('operator', 'is')
                        filter_value = value.get('value')
                        filters.append([field, operator, filter_value])
                    else:
                        # Simple equality filter
                        filters.append([field, 'is', value])

            # Fields to return
            fields = [
                'id',
                'code',
                'sg_status_list',
                'sg_task',
                'entity',
                'sg_uploaded_movie',
                'image',
                'created_at'
            ]

            versions = self.sg.find('Version', filters, fields)

            logger.info(f"Retrieved {len(versions)} versions")
            return versions

        except Exception as e:
            logger.error(f"Error fetching versions: {str(e)}")
            raise

    async def get_shot_by_code(
        self,
        project_id: int,
        shot_code: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get a shot entity by its code.

        Args:
            project_id: The ID of the project
            shot_code: The code of the shot to retrieve

        Returns:
            Optional[Dict[str, Any]]: Shot dictionary if found, None otherwise

        Raises:
            Exception: If the ShotGrid query fails
        """
        try:
            logger.info(f"Fetching shot '{shot_code}' from project {project_id}")

            filters = [
                ['project', 'is', {'type': 'Project', 'id': project_id}],
                ['code', 'is', shot_code]
            ]

            fields = ['id', 'code', 'sg_status_list', 'description', 'sg_sequence']

            shot = self.sg.find_one('Shot', filters, fields)

            if shot:
                logger.info(f"Found shot: {shot['code']}")
            else:
                logger.warning(f"Shot '{shot_code}' not found in project {project_id}")

            return shot

        except Exception as e:
            logger.error(f"Error fetching shot by code: {str(e)}")
            raise

    async def get_adjacent_shots(
        self,
        project_id: int,
        shot_code: str,
        range: int = 2
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get adjacent shots before and after a given shot.

        This method finds the specified shot and returns N shots before and after it
        based on the shot code ordering within the same sequence.

        Args:
            project_id: The ID of the project
            shot_code: The code of the reference shot
            range: Number of shots to retrieve before and after (default: 2)

        Returns:
            Dict[str, List[Dict[str, Any]]]: Dictionary with 'before', 'current', and 'after' keys
                                             containing lists of shot dictionaries

        Raises:
            Exception: If the ShotGrid query fails or shot not found
        """
        try:
            logger.info(f"Fetching adjacent shots for '{shot_code}' with range={range}")

            # First, get the current shot to find its sequence
            current_shot = await self.get_shot_by_code(project_id, shot_code)

            if not current_shot:
                raise ValueError(f"Shot '{shot_code}' not found in project {project_id}")

            # Get the sequence if available
            sequence = current_shot.get('sg_sequence')

            # Build filters for shots in the same sequence (or all shots if no sequence)
            filters = [
                ['project', 'is', {'type': 'Project', 'id': project_id}]
            ]

            if sequence:
                filters.append(['sg_sequence', 'is', sequence])

            fields = ['id', 'code', 'sg_status_list', 'description', 'sg_sequence']

            # Get all shots in the sequence, ordered by code
            all_shots = self.sg.find(
                'Shot',
                filters,
                fields,
                order=[{'field_name': 'code', 'direction': 'asc'}]
            )

            # Find the index of the current shot
            current_index = None
            for i, shot in enumerate(all_shots):
                if shot['code'] == shot_code:
                    current_index = i
                    break

            if current_index is None:
                raise ValueError(f"Could not find shot '{shot_code}' in sequence")

            # Get shots before and after
            before_start = max(0, current_index - range)
            after_end = min(len(all_shots), current_index + range + 1)

            shots_before = all_shots[before_start:current_index]
            shots_after = all_shots[current_index + 1:after_end]

            result = {
                'before': shots_before,
                'current': current_shot,
                'after': shots_after
            }

            logger.info(
                f"Found {len(shots_before)} shots before and "
                f"{len(shots_after)} shots after '{shot_code}'"
            )

            return result

        except Exception as e:
            logger.error(f"Error fetching adjacent shots: {str(e)}")
            raise

    async def get_version_by_id(self, version_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a single version by its ID.

        Args:
            version_id: The ID of the version to retrieve

        Returns:
            Optional[Dict[str, Any]]: Version dictionary if found, None otherwise

        Raises:
            Exception: If the ShotGrid query fails
        """
        try:
            logger.info(f"Fetching version with ID {version_id}")

            filters = [
                ['id', 'is', version_id]
            ]

            fields = [
                'id',
                'code',
                'sg_status_list',
                'sg_task',
                'entity',
                'sg_uploaded_movie',
                'image',
                'created_at',
                'description',
                'user',
                'project'
            ]

            version = self.sg.find_one('Version', filters, fields)

            if version:
                logger.info(f"Found version: {version['code']}")
            else:
                logger.warning(f"Version with ID {version_id} not found")

            return version

        except Exception as e:
            logger.error(f"Error fetching version by ID: {str(e)}")
            raise


# Singleton instance accessor
def get_flow_service() -> FlowService:
    """
    Get the singleton instance of FlowService.

    This is a convenience function for accessing the FlowService singleton.

    Returns:
        FlowService: The singleton instance
    """
    return FlowService.get_instance()


# Wrapper functions for router use
async def get_flow_projects() -> List[Dict[str, Any]]:
    """
    Get all active projects from Flow.

    Returns:
        List[Dict[str, Any]]: List of project dictionaries
    """
    service = get_flow_service()
    return await service.get_projects()


async def search_flow_versions(
    project_id: int,
    filters_dict: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """
    Search for versions with filters.

    Args:
        project_id: The ID of the project
        filters_dict: Optional filters to apply

    Returns:
        List[Dict[str, Any]]: List of version dictionaries
    """
    service = get_flow_service()
    return await service.get_versions_by_filters(project_id, filters_dict)

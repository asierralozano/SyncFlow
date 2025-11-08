"""Quick Actions Service Implementation

This module provides a service layer for loading and executing quick actions
defined in the quick_actions.yaml configuration file. Quick actions allow users
to define reusable queries with placeholder support for dynamic filtering.
"""

import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from backend.services.flow_service import get_flow_service
from backend.services.version_parser import parse_version_name

logger = logging.getLogger(__name__)


class QuickActionsService:
    """
    Service class for managing and executing quick actions.

    Quick actions are pre-defined queries loaded from quick_actions.yaml that
    support placeholder resolution based on selected items. This enables users
    to create reusable, context-aware queries without modifying code.

    Supported placeholders:
    - {shot}: Shot entity from the selected item
    - {task}: Task entity from the selected item
    - {sequence}: Sequence entity from the shot
    - {version_number}: Version number (e.g., v003)
    - {adjacent_shots:N}: List of N shots before and after the current shot
    """

    _instance: Optional['QuickActionsService'] = None

    def __init__(self):
        """
        Initialize the Quick Actions service.

        Loads and validates the quick_actions.yaml file at initialization.

        Raises:
            FileNotFoundError: If quick_actions.yaml is not found
            yaml.YAMLError: If YAML file is malformed
            ValueError: If YAML structure is invalid
        """
        self.quick_actions: List[Dict[str, Any]] = []
        self.flow_service = get_flow_service()
        self._load_quick_actions()

    @classmethod
    def get_instance(cls) -> 'QuickActionsService':
        """
        Get the singleton instance of QuickActionsService.

        Returns:
            QuickActionsService: The singleton instance
        """
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _load_quick_actions(self) -> None:
        """
        Load and parse the quick_actions.yaml file.

        The YAML file is expected to be in the project root directory.
        It searches for either quick_actions.yaml or quick_actions.example.yaml.

        Raises:
            FileNotFoundError: If no quick actions YAML file is found
            yaml.YAMLError: If YAML parsing fails
            ValueError: If YAML structure validation fails
        """
        try:
            # Resolve path to quick_actions.yaml relative to backend directory
            backend_dir = Path(__file__).parent.parent
            project_root = backend_dir.parent

            yaml_path = project_root / "quick_actions.yaml"

            # Fall back to example file if main file doesn't exist
            if not yaml_path.exists():
                yaml_path = project_root / "quick_actions.example.yaml"
                logger.warning(
                    "quick_actions.yaml not found, using quick_actions.example.yaml"
                )

            if not yaml_path.exists():
                raise FileNotFoundError(
                    f"Quick actions configuration file not found at {project_root}. "
                    "Expected quick_actions.yaml or quick_actions.example.yaml"
                )

            logger.info(f"Loading quick actions from {yaml_path}")

            with open(yaml_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)

            # Validate structure
            if not isinstance(config, dict):
                raise ValueError("YAML root must be a dictionary")

            if 'quick_actions' not in config:
                raise ValueError("YAML must contain 'quick_actions' key")

            if not isinstance(config['quick_actions'], list):
                raise ValueError("'quick_actions' must be a list")

            # Validate each action
            for action in config['quick_actions']:
                self._validate_action(action)

            self.quick_actions = config['quick_actions']
            logger.info(f"Loaded {len(self.quick_actions)} quick actions successfully")

        except FileNotFoundError as e:
            logger.error(f"Quick actions file not found: {e}")
            raise
        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML file: {e}")
            raise
        except Exception as e:
            logger.error(f"Error loading quick actions: {e}")
            raise

    def _validate_action(self, action: Dict[str, Any]) -> None:
        """
        Validate the structure of a quick action definition.

        Args:
            action: Quick action dictionary to validate

        Raises:
            ValueError: If action structure is invalid
        """
        required_fields = ['name', 'description', 'filters']

        for field in required_fields:
            if field not in action:
                raise ValueError(
                    f"Quick action missing required field '{field}': {action}"
                )

        if not isinstance(action['filters'], list):
            raise ValueError(
                f"Quick action 'filters' must be a list: {action['name']}"
            )

        # Validate each filter
        for filter_def in action['filters']:
            if not isinstance(filter_def, dict):
                raise ValueError(
                    f"Each filter must be a dictionary: {action['name']}"
                )

            required_filter_fields = ['field', 'operator', 'value']
            for field in required_filter_fields:
                if field not in filter_def:
                    raise ValueError(
                        f"Filter missing required field '{field}' in action: {action['name']}"
                    )

    def load_quick_actions(self) -> List[Dict[str, Any]]:
        """
        Load and return the quick actions configuration.

        This method can be called to reload the configuration or get the current
        loaded actions.

        Returns:
            List[Dict[str, Any]]: List of quick action definitions
        """
        if not self.quick_actions:
            self._load_quick_actions()
        return self.quick_actions

    def get_available_actions(self) -> List[Dict[str, str]]:
        """
        Get list of available quick actions for UI display.

        Returns a simplified list containing only the fields needed for
        displaying quick action buttons in the UI.

        Returns:
            List[Dict[str, str]]: List of actions with name, description, and icon
        """
        return [
            {
                'name': action['name'],
                'description': action['description'],
                'icon': action.get('icon', 'default')
            }
            for action in self.quick_actions
        ]

    async def execute_action(
        self,
        action_name: str,
        selected_item: Dict[str, Any],
        project_id: int
    ) -> List[Dict[str, Any]]:
        """
        Execute a quick action by name.

        This method resolves placeholders in the action's filters based on the
        selected item, then executes the query against Flow Production Tracking.

        Args:
            action_name: Name of the quick action to execute
            selected_item: The selected item containing metadata (version info)
            project_id: ID of the Flow project to query

        Returns:
            List[Dict[str, Any]]: List of versions matching the query

        Raises:
            ValueError: If action not found or placeholder resolution fails
            Exception: If Flow query fails
        """
        try:
            logger.info(f"Executing quick action: {action_name}")

            # Find the action
            action = None
            for qa in self.quick_actions:
                if qa['name'] == action_name:
                    action = qa
                    break

            if not action:
                raise ValueError(f"Quick action '{action_name}' not found")

            # Resolve placeholders in filters
            resolved_filters = await self.resolve_placeholders(
                action['filters'],
                selected_item,
                project_id
            )

            logger.debug(f"Resolved filters: {resolved_filters}")

            # Convert to Flow service filter format
            filters_dict = self._convert_to_flow_filters(resolved_filters)

            # Execute query
            versions = await self.flow_service.get_versions_by_filters(
                project_id,
                filters_dict
            )

            # Apply sort if specified
            if 'sort' in action:
                versions = self._apply_sort(versions, action['sort'])

            # Apply limit if specified
            if 'limit' in action:
                versions = versions[:action['limit']]

            logger.info(f"Quick action '{action_name}' returned {len(versions)} versions")
            return versions

        except Exception as e:
            logger.error(f"Error executing quick action '{action_name}': {e}")
            raise

    async def resolve_placeholders(
        self,
        filters: List[Dict[str, Any]],
        selected_item: Dict[str, Any],
        project_id: int
    ) -> List[Dict[str, Any]]:
        """
        Resolve placeholders in filter values.

        Supported placeholders:
        - {shot}: Shot entity from selected item
        - {task}: Task entity from selected item
        - {sequence}: Sequence entity from shot
        - {version_number}: Version number (e.g., v003)
        - {adjacent_shots:N}: List of shot codes N positions before/after

        Args:
            filters: List of filter definitions with potential placeholders
            selected_item: Selected item containing version metadata
            project_id: Flow project ID for queries

        Returns:
            List[Dict[str, Any]]: Filters with resolved placeholder values

        Raises:
            ValueError: If placeholder cannot be resolved
        """
        resolved_filters = []

        for filter_def in filters:
            resolved_filter = filter_def.copy()
            value = filter_def['value']

            # Check if value contains a placeholder
            if isinstance(value, str) and value.startswith('{') and value.endswith('}'):
                placeholder = value[1:-1]  # Remove { and }

                try:
                    resolved_value = await self._resolve_placeholder(
                        placeholder,
                        selected_item,
                        project_id
                    )
                    resolved_filter['value'] = resolved_value
                except Exception as e:
                    logger.error(f"Error resolving placeholder '{value}': {e}")
                    raise ValueError(f"Failed to resolve placeholder '{value}': {e}")

            resolved_filters.append(resolved_filter)

        return resolved_filters

    async def _resolve_placeholder(
        self,
        placeholder: str,
        selected_item: Dict[str, Any],
        project_id: int
    ) -> Any:
        """
        Resolve a single placeholder value.

        Args:
            placeholder: Placeholder string without braces (e.g., "shot", "adjacent_shots:2")
            selected_item: Selected item metadata
            project_id: Flow project ID

        Returns:
            Any: Resolved value (entity dict, string, list, etc.)

        Raises:
            ValueError: If placeholder type is unknown or resolution fails
        """
        # Handle adjacent_shots:N pattern
        adjacent_match = re.match(r'adjacent_shots:(\d+)', placeholder)
        if adjacent_match:
            range_value = int(adjacent_match.group(1))
            return await self._resolve_adjacent_shots(
                selected_item,
                project_id,
                range_value
            )

        # Handle simple placeholders
        if placeholder == 'shot':
            return self._extract_shot_entity(selected_item)

        elif placeholder == 'task':
            return self._extract_task_entity(selected_item)

        elif placeholder == 'sequence':
            return await self._extract_sequence_entity(selected_item, project_id)

        elif placeholder == 'version_number':
            return self._extract_version_number(selected_item)

        else:
            raise ValueError(f"Unknown placeholder type: {placeholder}")

    def _extract_shot_entity(self, selected_item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract shot entity from selected item.

        Args:
            selected_item: Selected item metadata

        Returns:
            Dict[str, Any]: Shot entity dict with type and id

        Raises:
            ValueError: If shot entity cannot be extracted
        """
        # Try direct entity field
        if 'entity' in selected_item and selected_item['entity']:
            entity = selected_item['entity']
            if entity.get('type') == 'Shot':
                return entity

        # Try parsing version name
        if 'code' in selected_item:
            parsed = parse_version_name(selected_item['code'])
            if parsed.shot_code:
                # We have the shot code, but need the entity
                # This would require a lookup - for now return the code
                # The calling code will need to handle this
                logger.warning(
                    f"Could only extract shot code '{parsed.shot_code}', not full entity. "
                    "Consider providing full entity in selected_item."
                )
                return {'type': 'Shot', 'code': parsed.shot_code}

        raise ValueError("Could not extract shot entity from selected item")

    def _extract_task_entity(self, selected_item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract task entity from selected item.

        Args:
            selected_item: Selected item metadata

        Returns:
            Dict[str, Any]: Task entity dict with type and id

        Raises:
            ValueError: If task entity cannot be extracted
        """
        if 'sg_task' in selected_item and selected_item['sg_task']:
            return selected_item['sg_task']

        # Try parsing version name for task name
        if 'code' in selected_item:
            parsed = parse_version_name(selected_item['code'])
            if parsed.task_name:
                logger.warning(
                    f"Could only extract task name '{parsed.task_name}', not full entity. "
                    "Consider providing full entity in selected_item."
                )
                return {'type': 'Task', 'name': parsed.task_name}

        raise ValueError("Could not extract task entity from selected item")

    async def _extract_sequence_entity(
        self,
        selected_item: Dict[str, Any],
        project_id: int
    ) -> Dict[str, Any]:
        """
        Extract sequence entity from shot in selected item.

        Args:
            selected_item: Selected item metadata
            project_id: Flow project ID

        Returns:
            Dict[str, Any]: Sequence entity dict

        Raises:
            ValueError: If sequence cannot be extracted
        """
        # First get the shot entity
        shot_entity = self._extract_shot_entity(selected_item)

        # If shot entity has sequence already
        if 'sg_sequence' in shot_entity and shot_entity['sg_sequence']:
            return shot_entity['sg_sequence']

        # Need to query Flow for the shot to get its sequence
        if 'id' in shot_entity:
            shot = await self.flow_service.get_shot_by_code(
                project_id,
                shot_entity.get('code', '')
            )
            if shot and 'sg_sequence' in shot:
                return shot['sg_sequence']

        # Try parsing from version name
        if 'code' in selected_item:
            parsed = parse_version_name(selected_item['code'])
            if parsed.sequence_code:
                logger.warning(
                    f"Could only extract sequence code '{parsed.sequence_code}', not full entity"
                )
                return {'type': 'Sequence', 'code': parsed.sequence_code}

        raise ValueError("Could not extract sequence entity from selected item")

    def _extract_version_number(self, selected_item: Dict[str, Any]) -> str:
        """
        Extract version number from selected item.

        Args:
            selected_item: Selected item metadata

        Returns:
            str: Version number (e.g., "v003")

        Raises:
            ValueError: If version number cannot be extracted
        """
        if 'code' in selected_item:
            parsed = parse_version_name(selected_item['code'])
            if parsed.version_number:
                return parsed.version_number

        raise ValueError("Could not extract version number from selected item")

    async def _resolve_adjacent_shots(
        self,
        selected_item: Dict[str, Any],
        project_id: int,
        range_value: int
    ) -> List[str]:
        """
        Resolve adjacent shots placeholder.

        Gets shot codes for N shots before and after the current shot.

        Args:
            selected_item: Selected item metadata
            project_id: Flow project ID
            range_value: Number of shots before and after

        Returns:
            List[str]: List of shot codes including current shot

        Raises:
            ValueError: If shot code cannot be determined or query fails
        """
        # Extract shot code
        shot_entity = self._extract_shot_entity(selected_item)
        shot_code = shot_entity.get('code')

        if not shot_code:
            raise ValueError("Cannot resolve adjacent_shots without shot code")

        # Query Flow for adjacent shots
        adjacent_shots = await self.flow_service.get_adjacent_shots(
            project_id,
            shot_code,
            range_value
        )

        # Compile list of shot codes
        shot_codes = []

        # Add shots before
        for shot in adjacent_shots.get('before', []):
            shot_codes.append(shot['code'])

        # Add current shot
        shot_codes.append(adjacent_shots['current']['code'])

        # Add shots after
        for shot in adjacent_shots.get('after', []):
            shot_codes.append(shot['code'])

        logger.debug(f"Adjacent shots for {shot_code}: {shot_codes}")
        return shot_codes

    def _convert_to_flow_filters(
        self,
        filters: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Convert quick action filter format to Flow service filter format.

        Quick actions use a list of filter dictionaries, while flow_service
        expects a dictionary format for the filters_dict parameter.

        Args:
            filters: List of filter definitions

        Returns:
            Dict[str, Any]: Filters in flow_service format
        """
        filters_dict = {}

        for filter_def in filters:
            field = filter_def['field']
            operator = filter_def['operator']
            value = filter_def['value']

            # If operator is 'is', use simple format
            if operator == 'is':
                filters_dict[field] = value
            else:
                # Use complex format with operator
                filters_dict[field] = {
                    'operator': operator,
                    'value': value
                }

        return filters_dict

    def _apply_sort(
        self,
        versions: List[Dict[str, Any]],
        sort_config: List[Dict[str, str]]
    ) -> List[Dict[str, Any]]:
        """
        Apply sorting to version results.

        Args:
            versions: List of versions to sort
            sort_config: Sort configuration with field and direction

        Returns:
            List[Dict[str, Any]]: Sorted versions
        """
        if not sort_config:
            return versions

        # Apply each sort in reverse order (last sort has priority)
        sorted_versions = versions.copy()
        for sort_def in reversed(sort_config):
            field = sort_def['field']
            direction = sort_def.get('direction', 'asc')
            reverse = direction.lower() == 'desc'

            sorted_versions = sorted(
                sorted_versions,
                key=lambda v: v.get(field, ''),
                reverse=reverse
            )

        return sorted_versions


# Singleton instance accessor
def get_quick_actions_service() -> QuickActionsService:
    """
    Get the singleton instance of QuickActionsService.

    This is a convenience function for accessing the QuickActionsService singleton.

    Returns:
        QuickActionsService: The singleton instance
    """
    return QuickActionsService.get_instance()


# Wrapper functions for router use
async def get_available_quick_actions() -> List[Dict[str, str]]:
    """
    Get list of available quick actions.

    Returns:
        List of quick actions with name, description, and icon
    """
    service = get_quick_actions_service()
    return service.get_available_actions()


async def execute_quick_action(
    action_id: str,
    context: Optional[Dict[str, Any]] = None,
    parameters: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Execute a quick action by ID.

    Args:
        action_id: The ID/name of the quick action
        context: Context data (selected item, etc.)
        parameters: Additional parameters

    Returns:
        Dict containing execution results
    """
    service = get_quick_actions_service()

    # Extract project_id and selected_item from context
    if not context:
        raise ValueError("Context is required to execute quick action")

    project_id = context.get('project_id')
    selected_item = context.get('selected_item', {})

    if not project_id:
        raise ValueError("project_id is required in context")

    # Execute the action
    versions = await service.execute_action(action_id, selected_item, project_id)

    return {
        'success': True,
        'message': f'Quick action "{action_id}" executed successfully',
        'data': {'versions': versions},
        'action_id': action_id
    }

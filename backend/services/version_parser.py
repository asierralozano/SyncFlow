"""Version name parser for Flow Production Tracking versions.

Parses version names following common naming conventions to extract
shot code, task/department, and version number.
"""
import re
from typing import Optional
from dataclasses import dataclass


@dataclass
class ParsedVersion:
    """Result of parsing a version name."""

    original_name: str
    shot_code: Optional[str] = None
    task_name: Optional[str] = None
    version_number: Optional[str] = None
    sequence_code: Optional[str] = None

    @property
    def is_valid(self) -> bool:
        """Check if parsing was successful."""
        return bool(self.shot_code or self.task_name or self.version_number)


class VersionNameParser:
    """Parser for version naming conventions.

    Supports various naming patterns like:
    - SH010_FX_v003
    - sq010_sh020_comp_v005
    - 010_lighting_v001
    - SH010_comp_v001
    """

    # Common patterns for version names
    PATTERNS = [
        # Pattern: SH010_FX_v003 or sh010_fx_v003
        re.compile(
            r"(?P<shot>(?:SH|sh)?_?(?P<shot_num>\d+))_"
            r"(?P<task>\w+)_"
            r"v(?P<version>\d+)",
            re.IGNORECASE
        ),
        # Pattern: sq010_sh020_comp_v005
        re.compile(
            r"(?P<seq>(?:SQ|sq)_?(?P<seq_num>\d+))_"
            r"(?P<shot>(?:SH|sh)_?(?P<shot_num>\d+))_"
            r"(?P<task>\w+)_"
            r"v(?P<version>\d+)",
            re.IGNORECASE
        ),
        # Pattern: 010_lighting_v001 (shot number, task, version)
        re.compile(
            r"(?P<shot_num>\d+)_"
            r"(?P<task>\w+)_"
            r"v(?P<version>\d+)",
            re.IGNORECASE
        ),
        # Pattern: SH010_v003 (no task)
        re.compile(
            r"(?P<shot>(?:SH|sh)?_?(?P<shot_num>\d+))_"
            r"v(?P<version>\d+)",
            re.IGNORECASE
        ),
    ]

    def parse(self, version_name: str) -> ParsedVersion:
        """Parse a version name to extract components.

        Args:
            version_name: The version name to parse.

        Returns:
            ParsedVersion object with extracted components.
        """
        version_name = version_name.strip()

        for pattern in self.PATTERNS:
            match = pattern.search(version_name)
            if match:
                return self._extract_from_match(version_name, match)

        # If no pattern matches, return empty result
        return ParsedVersion(original_name=version_name)

    def _extract_from_match(
        self,
        original_name: str,
        match: re.Match
    ) -> ParsedVersion:
        """Extract version components from regex match.

        Args:
            original_name: Original version name.
            match: Regex match object.

        Returns:
            ParsedVersion with extracted data.
        """
        groups = match.groupdict()

        # Extract shot code
        shot_code = None
        if "shot" in groups and groups["shot"]:
            shot_code = groups["shot"]
        elif "shot_num" in groups and groups["shot_num"]:
            shot_code = f"SH{groups['shot_num']}"

        # Extract sequence code
        sequence_code = None
        if "seq" in groups and groups["seq"]:
            sequence_code = groups["seq"]
        elif "seq_num" in groups and groups["seq_num"]:
            sequence_code = f"SQ{groups['seq_num']}"

        # Extract task name
        task_name = groups.get("task")

        # Extract version number
        version_number = None
        if "version" in groups and groups["version"]:
            version_number = f"v{groups['version']}"

        return ParsedVersion(
            original_name=original_name,
            shot_code=shot_code,
            task_name=task_name,
            version_number=version_number,
            sequence_code=sequence_code
        )

    def extract_shot_code(self, version_name: str) -> Optional[str]:
        """Quick helper to extract just the shot code.

        Args:
            version_name: Version name to parse.

        Returns:
            Shot code or None.
        """
        parsed = self.parse(version_name)
        return parsed.shot_code

    def extract_task_name(self, version_name: str) -> Optional[str]:
        """Quick helper to extract just the task name.

        Args:
            version_name: Version name to parse.

        Returns:
            Task name or None.
        """
        parsed = self.parse(version_name)
        return parsed.task_name

    def extract_version_number(self, version_name: str) -> Optional[str]:
        """Quick helper to extract just the version number.

        Args:
            version_name: Version name to parse.

        Returns:
            Version number (e.g., 'v003') or None.
        """
        parsed = self.parse(version_name)
        return parsed.version_number


# Singleton instance
_parser = VersionNameParser()


def parse_version_name(version_name: str) -> ParsedVersion:
    """Parse a version name (convenience function).

    Args:
        version_name: Version name to parse.

    Returns:
        ParsedVersion object.
    """
    return _parser.parse(version_name)

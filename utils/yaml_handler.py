"""YAML load/save operations with rolling backup support"""

import yaml
import os
import shutil
import glob
from datetime import datetime


class YAMLHandler:
    """Handles YAML file operations for resume data with version management"""

    MAX_VERSIONS = 3

    @staticmethod
    def get_version_path(filepath: str, version: int) -> str:
        """Get path for version file (1=most recent, 3=oldest)"""
        directory = os.path.dirname(filepath)
        name, ext = os.path.splitext(os.path.basename(filepath))
        return os.path.join(directory, f"{name}.v{version}{ext}")

    @staticmethod
    def load(filepath: str) -> dict:
        """Load resume data from YAML file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}

    @staticmethod
    def save(filepath: str, data: dict):
        """Save resume data to YAML file"""
        with open(filepath, 'w', encoding='utf-8') as f:
            yaml.dump(
                data,
                f,
                default_flow_style=False,
                allow_unicode=True,
                sort_keys=False,
                width=120
            )

    @staticmethod
    def to_yaml_string(data: dict) -> str:
        """Convert data dict to YAML string"""
        return yaml.dump(
            data,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
            width=120
        )

    @staticmethod
    def from_yaml_string(yaml_string: str) -> dict:
        """Parse YAML string to data dict"""
        return yaml.safe_load(yaml_string) or {}

    @staticmethod
    def validate_yaml(yaml_string: str) -> tuple:
        """Validate YAML string syntax

        Returns:
            (is_valid: bool, error_message: str or None)
        """
        try:
            yaml.safe_load(yaml_string)
            return True, None
        except yaml.YAMLError as e:
            return False, str(e)

    @staticmethod
    def backup(filepath: str) -> str:
        """Create rolling backup (rotate v1→v2→v3, delete oldest)

        Returns path to the new v1 backup
        """
        if not os.path.exists(filepath):
            return None

        # Rotate existing versions
        for v in range(YAMLHandler.MAX_VERSIONS, 0, -1):
            version_path = YAMLHandler.get_version_path(filepath, v)

            if v == YAMLHandler.MAX_VERSIONS:
                # Delete the oldest version
                if os.path.exists(version_path):
                    os.remove(version_path)
            else:
                # Rename v(n) to v(n+1)
                if os.path.exists(version_path):
                    next_version_path = YAMLHandler.get_version_path(filepath, v + 1)
                    shutil.move(version_path, next_version_path)

        # Copy current to v1
        v1_path = YAMLHandler.get_version_path(filepath, 1)
        shutil.copy2(filepath, v1_path)

        return v1_path

    @staticmethod
    def list_versions(filepath: str) -> list:
        """List available versions with metadata

        Returns:
            List of dicts: [{'version': 1, 'path': '...', 'modified': datetime, 'modified_str': '...'}, ...]
        """
        versions = []

        for v in range(1, YAMLHandler.MAX_VERSIONS + 1):
            version_path = YAMLHandler.get_version_path(filepath, v)

            if os.path.exists(version_path):
                modified_time = datetime.fromtimestamp(os.path.getmtime(version_path))

                # Create human-readable time string
                now = datetime.now()
                delta = now - modified_time

                if delta.days == 0:
                    if delta.seconds < 60:
                        time_str = "Just now"
                    elif delta.seconds < 3600:
                        mins = delta.seconds // 60
                        time_str = f"{mins} minute{'s' if mins > 1 else ''} ago"
                    else:
                        hours = delta.seconds // 3600
                        time_str = f"{hours} hour{'s' if hours > 1 else ''} ago"
                elif delta.days == 1:
                    time_str = "Yesterday"
                else:
                    time_str = f"{delta.days} days ago"

                versions.append({
                    'version': v,
                    'path': version_path,
                    'modified': modified_time,
                    'modified_str': time_str,
                    'modified_full': modified_time.strftime("%Y-%m-%d %H:%M:%S")
                })

        return versions

    @staticmethod
    def restore_version(filepath: str, version: int) -> bool:
        """Restore a specific version to current file

        This also creates a backup of the current state before restoring.

        Returns:
            True if successful, False otherwise
        """
        version_path = YAMLHandler.get_version_path(filepath, version)

        if not os.path.exists(version_path):
            return False

        # Backup current state before restoring
        YAMLHandler.backup(filepath)

        # Copy version to current
        shutil.copy2(version_path, filepath)

        return True

    @staticmethod
    def cleanup_old_backups(filepath: str) -> int:
        """Remove old timestamped backups (resume_backup_*.yaml format)

        Returns:
            Number of files removed
        """
        directory = os.path.dirname(filepath)
        name, ext = os.path.splitext(os.path.basename(filepath))

        # Pattern for old backup format
        pattern = os.path.join(directory, f"{name}_backup_*{ext}")
        old_backups = glob.glob(pattern)

        removed_count = 0
        for backup_path in old_backups:
            try:
                os.remove(backup_path)
                removed_count += 1
            except OSError:
                pass  # Ignore errors removing files

        return removed_count

    @staticmethod
    def get_version_preview(filepath: str, version: int) -> dict:
        """Load and return the data from a specific version

        Returns:
            Data dict from the version file, or empty dict if not found
        """
        version_path = YAMLHandler.get_version_path(filepath, version)

        if os.path.exists(version_path):
            return YAMLHandler.load(version_path)

        return {}

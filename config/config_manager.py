"""
Production-grade configuration management system.
Implements type-safe configuration with environment variable overrides,
validation, and hot-reloading capabilities.
"""

import json
import logging
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Type, TypeVar
import sys

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

logger = logging.getLogger("config")


class LogLevel(Enum):
    """Logging levels."""
    DEBUG = "debug"
    INFO = "info"
    WARN = "warn"
    ERROR = "error"


class EditorType(Enum):
    """Supported game editors."""
    UNITY = "unity"
    UNREAL = "unreal"
    GODOT = "godot"
    CUSTOM = "custom"


class StorageType(Enum):
    """Storage types."""
    HDD = "hdd"
    SSD = "ssd"
    NVME = "nvme"


@dataclass
class LLMConfig:
    """Configuration for LLM settings."""
    model: str = "claude-sonnet-4-20250514"
    temperature: float = 0.7
    max_tokens: int = 100000
    timeout_ms: int = 120000
    enable_cache: bool = True
    cache_ttl_seconds: int = 3600

    def __post_init__(self):
        """Validate LLM configuration."""
        if not self.model:
            raise ValueError("model cannot be empty")
        if not 0 <= self.temperature <= 2:
            raise ValueError("temperature must be between 0 and 2")
        if self.max_tokens < 1:
            raise ValueError("max_tokens must be positive")
        if self.timeout_ms < 1000:
            raise ValueError("timeout_ms must be at least 1000")


@dataclass
class PerformanceConfig:
    """Configuration for performance settings."""
    enable_cache: bool = True
    cache_ttl_seconds: int = 3600
    max_concurrent_skills: int = 4
    context_window_budget: int = 100000
    enable_smart_truncation: bool = True
    token_allocation_strategy: str = "priority"

    def __post_init__(self):
        """Validate performance configuration."""
        if self.cache_ttl_seconds < 0:
            raise ValueError("cache_ttl_seconds cannot be negative")
        if self.max_concurrent_skills < 1:
            raise ValueError("max_concurrent_skills must be at least 1")
        if self.context_window_budget < 1000:
            raise ValueError("context_window_budget must be at least 1000")


@dataclass
class QualityConfig:
    """Configuration for quality gates."""
    strict_mode: bool = False
    auto_fix_enabled: bool = True
    max_retries_per_gate: int = 2
    degradation_threshold: float = 0.7
    require_disclosure: bool = True
    require_citations: bool = True
    min_academic_sources: int = 1

    def __post_init__(self):
        """Validate quality configuration."""
        if not 0 <= self.degradation_threshold <= 1:
            raise ValueError("degradation_threshold must be between 0 and 1")
        if self.max_retries_per_gate < 0:
            raise ValueError("max_retries_per_gate cannot be negative")


@dataclass
class LoggingConfig:
    """Configuration for logging."""
    level: LogLevel = LogLevel.INFO
    structured: bool = True
    include_tokens: bool = True
    include_timing: bool = True
    output_file: Optional[str] = None
    max_file_size_mb: int = 10
    backup_count: int = 5

    def __post_init__(self):
        """Validate logging configuration."""
        if isinstance(self.level, str):
            self.level = LogLevel(self.level.lower())
        if self.max_file_size_mb < 1:
            raise ValueError("max_file_size_mb must be at least 1")


@dataclass
class SkillConfig:
    """Main configuration container."""
    name: str = "game-creator-tool-performance-optimization"
    version: str = "1.0.0"
    environment: str = "production"

    # Sub-configurations
    llm: LLMConfig = field(default_factory=LLMConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    quality: QualityConfig = field(default_factory=QualityConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)

    # Domain-specific settings
    supported_editors: List[str] = field(default_factory=lambda: ["unity", "unreal", "godot"])
    default_language: str = "en"
    max_analysis_duration_minutes: int = 30

    # Feature flags
    enable_hooks: bool = True
    enable_tool_executor: bool = True
    enable_chain_of_thought: bool = True
    enable_graceful_degradation: bool = True

    def __post_init__(self):
        """Validate configuration."""
        if not self.name:
            raise ValueError("name cannot be empty")
        if self.environment not in ["development", "staging", "production"]:
            raise ValueError("environment must be development, staging, or production")
        if self.default_language not in ["en", "vi"]:
            raise ValueError("default_language must be en or vi")


class ConfigManager:
    """
    Manages application configuration with validation and environment overrides.
    Implements singleton pattern for consistent access across the application.
    """

    _instance: Optional["ConfigManager"] = None
    _config: Optional[SkillConfig] = None

    def __new__(cls) -> "ConfigManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._config is None:
            self._load_config()

    def _load_config(self) -> None:
        """Load configuration from file and environment variables."""
        config_file = Path(__file__).parent / "skill-config.json"
        config_data = {}

        # Load from file if exists
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                logger.info(f"Loaded configuration from: {config_file}")
            except Exception as e:
                logger.warning(f"Error loading config file: {e}")

        # Apply environment overrides
        config_data = self._apply_env_overrides(config_data)

        # Create configuration object
        self._config = self._create_config_from_dict(config_data)
        logger.info("Configuration initialized successfully")

    def _apply_env_overrides(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply environment variable overrides to configuration."""
        overrides = {
            # LLM settings
            "LLM_MODEL": ("llm", "model"),
            "LLM_TEMPERATURE": ("llm", "temperature"),
            "LLM_MAX_TOKENS": ("llm", "max_tokens"),
            "LLM_TIMEOUT_MS": ("llm", "timeout_ms"),

            # Performance settings
            "PERF_CACHE_ENABLED": ("performance", "enable_cache"),
            "PERF_CACHE_TTL": ("performance", "cache_ttl_seconds"),
            "PERF_MAX_CONCURRENT": ("performance", "max_concurrent_skills"),
            "PERF_CONTEXT_BUDGET": ("performance", "context_window_budget"),

            # Quality settings
            "QUALITY_STRICT_MODE": ("quality", "strict_mode"),
            "QUALITY_AUTO_FIX": ("quality", "auto_fix_enabled"),
            "QUALITY_MAX_RETRIES": ("quality", "max_retries_per_gate"),

            # Logging settings
            "LOG_LEVEL": ("logging", "level"),
            "LOG_STRUCTURED": ("logging", "structured"),
            "LOG_INCLUDE_TOKENS": ("logging", "include_tokens"),
        }

        for env_var, (section, key) in overrides.items():
            value = os.environ.get(env_var)
            if value is not None:
                if section not in config_data:
                    config_data[section] = {}

                # Type conversion
                if value.lower() in ("true", "false"):
                    config_data[section][key] = value.lower() == "true"
                elif value.isdigit():
                    config_data[section][key] = int(value)
                elif value.replace(".", "", 1).isdigit():
                    config_data[section][key] = float(value)
                else:
                    config_data[section][key] = value

                logger.debug(f"Applied env override: {env_var} = {value}")

        return config_data

    def _create_config_from_dict(self, data: Dict[str, Any]) -> SkillConfig:
        """Create SkillConfig from dictionary."""
        llm_data = data.get("llm", {})
        perf_data = data.get("performance", {})
        quality_data = data.get("quality", {})
        logging_data = data.get("logging", {})

        # Convert log level string to enum
        if "level" in logging_data and isinstance(logging_data["level"], str):
            logging_data["level"] = LogLevel(logging_data["level"].lower())

        return SkillConfig(
            name=data.get("name", "game-creator-tool-performance-optimization"),
            version=data.get("version", "1.0.0"),
            environment=data.get("environment", "production"),

            llm=LLMConfig(**llm_data) if llm_data else LLMConfig(),
            performance=PerformanceConfig(**perf_data) if perf_data else PerformanceConfig(),
            quality=QualityConfig(**quality_data) if quality_data else QualityConfig(),
            logging=LoggingConfig(**logging_data) if logging_data else LoggingConfig(),

            supported_editors=data.get("supported_editors", ["unity", "unreal", "godot"]),
            default_language=data.get("default_language", "en"),
            max_analysis_duration_minutes=data.get("max_analysis_duration_minutes", 30),

            enable_hooks=data.get("enable_hooks", True),
            enable_tool_executor=data.get("enable_tool_executor", True),
            enable_chain_of_thought=data.get("enable_chain_of_thought", True),
            enable_graceful_degradation=data.get("enable_graceful_degradation", True)
        )

    @property
    def config(self) -> SkillConfig:
        """Get the current configuration."""
        if self._config is None:
            self._load_config()
        return self._config

    def reload(self) -> None:
        """Reload configuration from disk."""
        logger.info("Reloading configuration...")
        self._load_config()

    def save(self, output_path: Optional[Path] = None) -> None:
        """Save current configuration to file."""
        path = output_path or Path(__file__).parent / "skill-config.json"
        path.parent.mkdir(parents=True, exist_ok=True)

        config_dict = {
            "name": self._config.name,
            "version": self._config.version,
            "environment": self._config.environment,

            "llm": {
                "model": self._config.llm.model,
                "temperature": self._config.llm.temperature,
                "max_tokens": self._config.llm.max_tokens,
                "timeout_ms": self._config.llm.timeout_ms,
                "enable_cache": self._config.llm.enable_cache,
                "cache_ttl_seconds": self._config.llm.cache_ttl_seconds
            },

            "performance": {
                "enable_cache": self._config.performance.enable_cache,
                "cache_ttl_seconds": self._config.performance.cache_ttl_seconds,
                "max_concurrent_skills": self._config.performance.max_concurrent_skills,
                "context_window_budget": self._config.performance.context_window_budget,
                "enable_smart_truncation": self._config.performance.enable_smart_truncation,
                "token_allocation_strategy": self._config.performance.token_allocation_strategy
            },

            "quality": {
                "strict_mode": self._config.quality.strict_mode,
                "auto_fix_enabled": self._config.quality.auto_fix_enabled,
                "max_retries_per_gate": self._config.quality.max_retries_per_gate,
                "degradation_threshold": self._config.quality.degradation_threshold,
                "require_disclosure": self._config.quality.require_disclosure,
                "require_citations": self._config.quality.require_citations,
                "min_academic_sources": self._config.quality.min_academic_sources
            },

            "logging": {
                "level": self._config.logging.level.value,
                "structured": self._config.logging.structured,
                "include_tokens": self._config.logging.include_tokens,
                "include_timing": self._config.logging.include_timing,
                "output_file": self._config.logging.output_file,
                "max_file_size_mb": self._config.logging.max_file_size_mb,
                "backup_count": self._config.logging.backup_count
            },

            "supported_editors": self._config.supported_editors,
            "default_language": self._config.default_language,
            "max_analysis_duration_minutes": self._config.max_analysis_duration_minutes,

            "enable_hooks": self._config.enable_hooks,
            "enable_tool_executor": self._config.enable_tool_executor,
            "enable_chain_of_thought": self._config.enable_chain_of_thought,
            "enable_graceful_degradation": self._config.enable_graceful_degradation,

            "_metadata": {
                "last_saved": datetime.now(timezone.utc).isoformat(),
                "saved_by": "config_manager"
            }
        }

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=2)

        logger.info(f"Configuration saved to: {path}")

    def validate(self) -> List[str]:
        """Validate current configuration and return any errors."""
        errors = []

        try:
            # Validate main config
            if not self._config.name:
                errors.append("Configuration name is empty")

            # Validate sub-configs (they have their own validation)
            self._config.llm
            self._config.performance
            self._config.quality
            self._config.logging

            # Cross-field validation
            if self._config.performance.context_window_budget > self._config.llm.max_tokens:
                errors.append("context_window_budget cannot exceed max_tokens")

            if self._config.quality.min_academic_sources < 1:
                errors.append("min_academic_sources must be at least 1")

        except Exception as e:
            errors.append(f"Validation error: {str(e)}")

        return errors

    def get_value(self, path: str) -> Any:
        """
        Get a configuration value by dot-separated path.
        Example: get_value("llm.temperature")
        """
        parts = path.split(".")
        value = self._config

        for part in parts:
            if isinstance(value, dict):
                value = value.get(part)
            else:
                value = getattr(value, part, None)

            if value is None:
                return None

        return value

    def set_value(self, path: str, value: Any) -> None:
        """
        Set a configuration value by dot-separated path.
        Changes are in-memory only until save() is called.
        """
        parts = path.split(".")
        obj = self._config

        for part in parts[:-1]:
            if isinstance(obj, dict):
                if part not in obj:
                    obj[part] = {}
                obj = obj[part]
            else:
                obj = getattr(obj, part)

        last_part = parts[-1]
        if isinstance(obj, dict):
            obj[last_part] = value
        else:
            setattr(obj, last_part, value)

        logger.debug(f"Set config value: {path} = {value}")


def get_config_manager() -> ConfigManager:
    """Get the global configuration manager instance."""
    return ConfigManager()


def get_config() -> SkillConfig:
    """Get the current configuration."""
    return get_config_manager().config


# Initialize default config file
def initialize_default_config() -> None:
    """Create default configuration file if it doesn't exist."""
    config_path = Path(__file__).parent / "skill-config.json"
    if config_path.exists():
        return

    manager = get_config_manager()
    manager.save()
    logger.info(f"Created default configuration at: {config_path}")

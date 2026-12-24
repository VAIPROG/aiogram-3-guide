import tomllib
from enum import StrEnum
from pathlib import Path
from typing import Any, Tuple, Type

from pydantic import BaseModel, SecretStr
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
)


class LogRenderer(StrEnum):
    JSON = "json"
    CONSOLE = "console"


class BotConfig(BaseModel):
    token: SecretStr


class LogConfig(BaseModel):
    project_name: str
    show_datetime: bool
    datetime_format: str
    show_debug_logs: bool
    time_in_utc: bool
    use_colors_in_console: bool
    renderer: LogRenderer
    allow_third_party_logs: bool


class TomlConfigSettingsSource(PydanticBaseSettingsSource):
    """
    从项目根目录读取与 bot 包同级的 settings.toml。
    """

    def get_field_value(
        self, field: Any, field_name: str
    ) -> Tuple[Any, str, bool]:
        return None, field_name, False

    def __call__(self) -> dict[str, Any]:
        file_path = Path(__file__).resolve().parent.parent.joinpath("settings.toml")
        if not file_path.exists():
            return {}
        with file_path.open("rb") as f:
            return tomllib.load(f)


class Settings(BaseSettings):
    # 配置文件中的各个部分。
    bot: BotConfig
    logs: LogConfig

    """
    环境变量中用两个下划线分隔嵌套的键。
    例如，BOT__TOKEN 对应 bot.token。
    忽略模型中未定义的键。

    """
    model_config = SettingsConfigDict(
        env_nested_delimiter="__",
        extra="ignore",
    )

    # 依次优先读取构造参数、环境变量和 TOML 文件。
    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: Type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (
            init_settings,
            env_settings,
            TomlConfigSettingsSource(settings_cls),
        )

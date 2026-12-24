from pathlib import Path

from fluent.runtime import FluentLocalization, FluentResourceLoader


def get_fluent_localization() -> FluentLocalization:
    """
    Завантаження файлу з локалями 'locale.ftl' з каталогу 'l10n' в поточному розташуванні
    :return: об'єкт FluentLocalization
    """

    # Перевірки, щоб впевнитися
    # у наявності правильного файлу в правильному каталозі
    locale_dir = Path(__file__).parent.joinpath("l10n")
    if not locale_dir.exists():
        error = "Каталог 'l10n' не знайдено"
        raise FileNotFoundError(error)
    if not locale_dir.is_dir():
        error = "Шлях 'l10n' не вказує на каталог"
        raise NotADirectoryError(error)
    locale_file = Path(locale_dir, "locale.ftl")
    if not locale_file.exists():
        error = "Файл locale.ftl не знайдено"
        raise FileNotFoundError(error)

    # Створення необхідних об'єктів та повернення об'єкту FluentLocalization
    l10n_loader = FluentResourceLoader(
        str(locale_file.absolute()),
    )
    return FluentLocalization(
        locales=["uk"],
        resource_ids=[str(locale_file.absolute())],
        resource_loader=l10n_loader
    )

"""Keep Material's blog pages attached when static-i18n copies MkDocs files."""
from mkdocs.plugins import CombinedEvent, event_priority


@event_priority(-110)
def attach_blog_pages(files, config):
    blog = config.plugins["material/blog"].blog
    for page in (blog, *blog.posts):
        localized = files.get_file_from_path(page.file.src_uri)
        if localized is not None:
            localized.abs_src_path = page.file.abs_src_path
            page.file = localized
            localized.page = page


@event_priority(-40)
def select_blog_language(files, config):
    """Let Material read translated post metadata before it creates its views."""
    lang = config.plugins["i18n"].current_language
    locales = set(config.plugins["i18n"].all_languages)
    for source in list(files):
        locale, _, path = source.src_uri.partition("/")
        if locale not in locales or not path.startswith("blog/") or not path.endswith(".md"):
            continue
        original = files.get_file_from_path(path)
        if original is not None:
            if locale == lang:
                original.abs_src_path = source.abs_src_path
            files.remove(source)


on_files = CombinedEvent(select_blog_language, attach_blog_pages)

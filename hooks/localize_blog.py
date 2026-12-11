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
    prefix = f"{lang}/blog/"
    for source in list(files):
        if source.src_uri.startswith(prefix) and source.src_uri.endswith(".md"):
            original = files.get_file_from_path(source.src_uri[len(lang) + 1:])
            if original is not None:
                original.abs_src_path = source.abs_src_path
                files.remove(source)


on_files = CombinedEvent(
    select_blog_language, attach_blog_pages
)

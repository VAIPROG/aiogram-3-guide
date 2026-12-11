"""Keep Material's blog pages attached when static-i18n copies MkDocs files."""
from mkdocs.plugins import event_priority


@event_priority(-110)
def on_files(files, config):
    blog = config.plugins["material/blog"].blog
    for page in (blog, *blog.posts):
        localized = files.get_file_from_path(page.file.src_uri)
        if localized is not None:
            page.file = localized
            localized.page = page

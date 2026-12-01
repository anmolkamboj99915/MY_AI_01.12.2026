__all__ = [
    "doc_scrape",
    "git_scrape",
    "KnowledgeBuilder"
]


def __getattr__(name):
    if name == "doc_scrape":
        from .doc_scrapper import doc_scrape

        globals()[name] = doc_scrape
        return doc_scrape

    if name == "git_scrape":
        from .github_scrapper import git_scrape

        globals()[name] = git_scrape
        return git_scrape

    if name == "KnowledgeBuilder":
        from .knowledge_builder import KnowledgeBuilder

        globals()[name] = KnowledgeBuilder
        return KnowledgeBuilder

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

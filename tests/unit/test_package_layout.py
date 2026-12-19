import docsync
import docsync.cli
import docsync.generator
import docsync.parser
import docsync.validator


def test_package_layout_imports() -> None:
    assert docsync.__name__ == "docsync"
    assert docsync.cli.__name__ == "docsync.cli"
    assert docsync.generator.__name__ == "docsync.generator"
    assert docsync.parser.__name__ == "docsync.parser"
    assert docsync.validator.__name__ == "docsync.validator"

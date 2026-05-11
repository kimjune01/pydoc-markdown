"""
Test case for issue #296: Google style docstring code block rendering
"""
import io
import textwrap

import docspec
from docspec_python import parse_python_module

from pydoc_markdown import PydocMarkdown
from pydoc_markdown.contrib.processors.filter import FilterProcessor
from pydoc_markdown.contrib.processors.google import GoogleProcessor
from pydoc_markdown.contrib.renderers.markdown import MarkdownRenderer
from pydoc_markdown.interfaces import Context


def test_google_examples_codeblock_indentation():
    """Test that code blocks in Google Examples section preserve indentation correctly."""
    source = '''
def str_test(in_str, num):
    """
    Prints something to the screen.

    Args:
        in_str (str): any string
        num (int): number of repetitions

    Returns:
        str: String with 'something' added

    Example:

        How to use:

        ```python
        # A comment
        msg = str_test("Hello", 2)
        print(msg)
        ```

    """
    msg = str(in_str)
    for i in range(num):
        msg = f"{msg} something"
    return msg
    '''

    config = PydocMarkdown()
    assert isinstance(config.renderer, MarkdownRenderer)
    config.init(Context("."))
    config.renderer.insert_header_anchors = False
    config.renderer.render_module_header = False
    config.renderer.signature_code_block = False

    filter_processor = next(x for x in config.processors if isinstance(x, FilterProcessor))
    filter_processor.documented_only = False

    modules = [
        parse_python_module(
            io.StringIO(textwrap.dedent(source)),
            filename="<string>",
            module_name="_inline",
            options=None,
        )
    ]

    config.process(modules)
    result = config.renderer.render_to_string(modules)

    # Code block should be properly formatted with correct indentation
    assert "```python" in result
    assert "# A comment" in result
    assert 'msg = str_test("Hello", 2)' in result

    # Code block should NOT have extra leading spaces that would break rendering
    # The code should start flush with the backticks
    lines = result.split('\n')
    in_codeblock = False
    for line in lines:
        if line.strip() == '```python':
            in_codeblock = True
            continue
        if in_codeblock and line.strip() == '```':
            break
        if in_codeblock and line.strip():
            # Code lines should not start with "    " (4+ spaces) as that would render as nested code
            assert not line.startswith('    '), f"Code line has too much indentation: {repr(line)}"

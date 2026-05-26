import unittest
from markdown_parser import (
    split_nodes_delimiter,
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
    markdown_to_blocks,
    block_to_block_type,
    BlockType,
    markdown_to_html_node,
    extract_title,
)
from textnode import TextNode, TextType


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_bold(self):
        node = TextNode("This is **bold** text", TextType.PLAIN)
        result = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(result, [
            TextNode("This is ", TextType.PLAIN),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.PLAIN),
        ])

    def test_italic(self):
        node = TextNode("This is _italic_ text", TextType.PLAIN)
        result = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertEqual(result, [
            TextNode("This is ", TextType.PLAIN),
            TextNode("italic", TextType.ITALIC),
            TextNode(" text", TextType.PLAIN),
        ])

    def test_code(self):
        node = TextNode("Use `code` here", TextType.PLAIN)
        result = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(result, [
            TextNode("Use ", TextType.PLAIN),
            TextNode("code", TextType.CODE),
            TextNode(" here", TextType.PLAIN),
        ])

    def test_multiple_bold_sections(self):
        node = TextNode("**first** and **second**", TextType.PLAIN)
        result = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(result, [
            TextNode("", TextType.PLAIN),
            TextNode("first", TextType.BOLD),
            TextNode(" and ", TextType.PLAIN),
            TextNode("second", TextType.BOLD),
            TextNode("", TextType.PLAIN),
        ])

    def test_non_plain_passthrough(self):
        node = TextNode("already bold", TextType.BOLD)
        result = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(result, [node])

    def test_no_delimiter_passthrough(self):
        node = TextNode("no delimiters here", TextType.PLAIN)
        result = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(result, [node])

    def test_empty_between_delimiters(self):
        node = TextNode("before **** after", TextType.PLAIN)
        result = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(result, [
            TextNode("before ", TextType.PLAIN),
            TextNode("", TextType.BOLD),
            TextNode(" after", TextType.PLAIN),
        ])

    def test_incomplete_delimiter(self):
        node = TextNode("This is **bold text", TextType.PLAIN)
        result = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(result, [
            TextNode("This is ", TextType.PLAIN),
            TextNode("bold text", TextType.BOLD),
        ])


class TestExtractMarkdownImages(unittest.TestCase):
    def test_single_image(self):
        text = "Here is an image ![alt text](https://example.com/img.png) in the text"
        result = extract_markdown_images(text)
        self.assertEqual(result, [("alt text", "https://example.com/img.png")])

    def test_multiple_images(self):
        text = "![first](https://example.com/1.png) and ![second](https://example.com/2.png)"
        result = extract_markdown_images(text)
        self.assertEqual(result, [
            ("first", "https://example.com/1.png"),
            ("second", "https://example.com/2.png"),
        ])

    def test_no_images(self):
        text = "This text has no images at all"
        result = extract_markdown_images(text)
        self.assertEqual(result, [])

    def test_empty_alt_text(self):
        text = "![](https://example.com/img.png)"
        result = extract_markdown_images(text)
        self.assertEqual(result, [("", "https://example.com/img.png")])

    def test_not_a_link(self):
        text = "This is a [link](https://example.com) not an image"
        result = extract_markdown_images(text)
        self.assertEqual(result, [])


class TestExtractMarkdownLinks(unittest.TestCase):
    def test_single_link(self):
        text = "Here is a [link](https://example.com) in the text"
        result = extract_markdown_links(text)
        self.assertEqual(result, [("link", "https://example.com")])

    def test_multiple_links(self):
        text = "[first](https://example.com/1) and [second](https://example.com/2)"
        result = extract_markdown_links(text)
        self.assertEqual(result, [
            ("first", "https://example.com/1"),
            ("second", "https://example.com/2"),
        ])

    def test_no_links(self):
        text = "This text has no links at all"
        result = extract_markdown_links(text)
        self.assertEqual(result, [])

    def test_empty_link_text(self):
        text = "[](https://example.com)"
        result = extract_markdown_links(text)
        self.assertEqual(result, [("", "https://example.com")])

    def test_image_syntax_does_not_match(self):
        text = "![alt](https://example.com/img.png)"
        result = extract_markdown_links(text)
        self.assertEqual(result, [])

    def test_images_mixed_with_links(self):
        text = "![img](https://example.com/i.png) and [link](https://example.com/l)"
        result = extract_markdown_links(text)
        self.assertEqual(result, [("link", "https://example.com/l")])


class TestSplitNodesImage(unittest.TestCase):
    def test_single_image(self):
        node = TextNode("Here is an image ![alt](https://example.com/img.png) in text", TextType.PLAIN)
        result = split_nodes_image([node])
        self.assertEqual(result, [
            TextNode("Here is an image ", TextType.PLAIN),
            TextNode("alt", TextType.IMAGE, "https://example.com/img.png"),
            TextNode(" in text", TextType.PLAIN),
        ])

    def test_no_images(self):
        node = TextNode("No images here", TextType.PLAIN)
        result = split_nodes_image([node])
        self.assertEqual(result, [node])

    def test_non_plain_passthrough(self):
        node = TextNode("already bold", TextType.BOLD)
        result = split_nodes_image([node])
        self.assertEqual(result, [node])

    def test_image_at_start(self):
        node = TextNode("![alt](https://example.com/img.png) after image", TextType.PLAIN)
        result = split_nodes_image([node])
        self.assertEqual(result, [
            TextNode("alt", TextType.IMAGE, "https://example.com/img.png"),
            TextNode(" after image", TextType.PLAIN),
        ])

    def test_image_at_end(self):
        node = TextNode("Before image ![alt](https://example.com/img.png)", TextType.PLAIN)
        result = split_nodes_image([node])
        self.assertEqual(result, [
            TextNode("Before image ", TextType.PLAIN),
            TextNode("alt", TextType.IMAGE, "https://example.com/img.png"),
        ])

    def test_multiple_images(self):
        node = TextNode("![first](https://example.com/1.png) and ![second](https://example.com/2.png)", TextType.PLAIN)
        result = split_nodes_image([node])
        self.assertEqual(result, [
            TextNode("first", TextType.IMAGE, "https://example.com/1.png"),
            TextNode(" and ", TextType.PLAIN),
            TextNode("second", TextType.IMAGE, "https://example.com/2.png"),
        ])


class TestSplitNodesLink(unittest.TestCase):
    def test_single_link(self):
        node = TextNode("Here is a [link text](https://example.com) in text", TextType.PLAIN)
        result = split_nodes_link([node])
        self.assertEqual(result, [
            TextNode("Here is a ", TextType.PLAIN),
            TextNode("link text", TextType.LINK, "https://example.com"),
            TextNode(" in text", TextType.PLAIN),
        ])

    def test_no_links(self):
        node = TextNode("No links here", TextType.PLAIN)
        result = split_nodes_link([node])
        self.assertEqual(result, [node])

    def test_non_plain_passthrough(self):
        node = TextNode("already italic", TextType.ITALIC)
        result = split_nodes_link([node])
        self.assertEqual(result, [node])

    def test_link_at_start(self):
        node = TextNode("[link](https://example.com) after link", TextType.PLAIN)
        result = split_nodes_link([node])
        self.assertEqual(result, [
            TextNode("link", TextType.LINK, "https://example.com"),
            TextNode(" after link", TextType.PLAIN),
        ])

    def test_link_at_end(self):
        node = TextNode("Before link [link](https://example.com)", TextType.PLAIN)
        result = split_nodes_link([node])
        self.assertEqual(result, [
            TextNode("Before link ", TextType.PLAIN),
            TextNode("link", TextType.LINK, "https://example.com"),
        ])

    def test_multiple_links(self):
        node = TextNode("[first](https://example.com/1) and [second](https://example.com/2)", TextType.PLAIN)
        result = split_nodes_link([node])
        self.assertEqual(result, [
            TextNode("first", TextType.LINK, "https://example.com/1"),
            TextNode(" and ", TextType.PLAIN),
            TextNode("second", TextType.LINK, "https://example.com/2"),
        ])

    def test_does_not_match_image(self):
        node = TextNode("![alt](https://example.com/img.png)", TextType.PLAIN)
        result = split_nodes_link([node])
        self.assertEqual(result, [node])

    def test_multiple_nodes(self):
        node1 = TextNode("Text with [link](https://a.com)", TextType.PLAIN)
        node2 = TextNode("![img](https://b.png)", TextType.PLAIN)
        result = split_nodes_link([node1, node2])
        self.assertEqual(result, [
            TextNode("Text with ", TextType.PLAIN),
            TextNode("link", TextType.LINK, "https://a.com"),
            TextNode("![img](https://b.png)", TextType.PLAIN),
        ])

    def test_same_link_twice(self):
        node = TextNode("[same](https://x.com) and [same](https://x.com)", TextType.PLAIN)
        result = split_nodes_link([node])
        self.assertEqual(result, [
            TextNode("same", TextType.LINK, "https://x.com"),
            TextNode(" and ", TextType.PLAIN),
            TextNode("same", TextType.LINK, "https://x.com"),
        ])


class TestSplitNodesImageAndLink(unittest.TestCase):
    def test_mixed_in_same_text(self):
        node = TextNode("![img](https://i.png) and [link](https://l.com)", TextType.PLAIN)
        result = split_nodes_image([node])
        self.assertEqual(result, [
            TextNode("img", TextType.IMAGE, "https://i.png"),
            TextNode(" and [link](https://l.com)", TextType.PLAIN),
        ])


class TestTextToTextNodes(unittest.TestCase):
    def test_plain_text(self):
        text = "Just plain text with no markdown"
        result = text_to_textnodes(text)
        self.assertEqual(result, [TextNode("Just plain text with no markdown", TextType.PLAIN)])

    def test_single_image(self):
        text = "Here is an image ![alt](https://example.com/img.png) in text"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("Here is an image ", TextType.PLAIN),
            TextNode("alt", TextType.IMAGE, "https://example.com/img.png"),
            TextNode(" in text", TextType.PLAIN),
        ])

    def test_single_link(self):
        text = "Here is a [link](https://example.com) in text"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("Here is a ", TextType.PLAIN),
            TextNode("link", TextType.LINK, "https://example.com"),
            TextNode(" in text", TextType.PLAIN),
        ])

    def test_multiple_images(self):
        text = "![first](https://example.com/1.png) and ![second](https://example.com/2.png)"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("first", TextType.IMAGE, "https://example.com/1.png"),
            TextNode(" and ", TextType.PLAIN),
            TextNode("second", TextType.IMAGE, "https://example.com/2.png"),
        ])

    def test_multiple_links(self):
        text = "[first](https://example.com/1) and [second](https://example.com/2)"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("first", TextType.LINK, "https://example.com/1"),
            TextNode(" and ", TextType.PLAIN),
            TextNode("second", TextType.LINK, "https://example.com/2"),
        ])

    def test_mixed_images_and_links(self):
        text = "![img](https://i.png) and [link](https://l.com)"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("img", TextType.IMAGE, "https://i.png"),
            TextNode(" and ", TextType.PLAIN),
            TextNode("link", TextType.LINK, "https://l.com"),
        ])

    def test_empty_string(self):
        text = ""
        result = text_to_textnodes(text)
        self.assertEqual(result, [TextNode("", TextType.PLAIN)])

    def test_image_at_start(self):
        text = "![alt](https://example.com/img.png) after"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("alt", TextType.IMAGE, "https://example.com/img.png"),
            TextNode(" after", TextType.PLAIN),
        ])

    def test_link_at_end(self):
        text = "Before [link](https://example.com)"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("Before ", TextType.PLAIN),
            TextNode("link", TextType.LINK, "https://example.com"),
        ])

    def test_adjacent_image_and_link(self):
        text = "![img](https://i.png)[link](https://l.com)"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("img", TextType.IMAGE, "https://i.png"),
            TextNode("link", TextType.LINK, "https://l.com"),
        ])

    def test_bold_text(self):
        text = "This is **bold** text"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("This is ", TextType.PLAIN),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.PLAIN),
        ])

    def test_italic_text(self):
        text = "This is _italic_ text"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("This is ", TextType.PLAIN),
            TextNode("italic", TextType.ITALIC),
            TextNode(" text", TextType.PLAIN),
        ])

    def test_code_text(self):
        text = "Use `code` here"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("Use ", TextType.PLAIN),
            TextNode("code", TextType.CODE),
            TextNode(" here", TextType.PLAIN),
        ])

    def test_mixed_bold_italic_code_image_link(self):
        text = "**bold** _italic_ `code` ![img](https://i.png) [link](https://l.com)"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("", TextType.PLAIN),
            TextNode("bold", TextType.BOLD),
            TextNode(" ", TextType.PLAIN),
            TextNode("italic", TextType.ITALIC),
            TextNode(" ", TextType.PLAIN),
            TextNode("code", TextType.CODE),
            TextNode(" ", TextType.PLAIN),
            TextNode("img", TextType.IMAGE, "https://i.png"),
            TextNode(" ", TextType.PLAIN),
            TextNode("link", TextType.LINK, "https://l.com"),
        ])

    def test_bold_and_link_together(self):
        text = "**bold** and [link](https://example.com)"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("", TextType.PLAIN),
            TextNode("bold", TextType.BOLD),
            TextNode(" and ", TextType.PLAIN),
            TextNode("link", TextType.LINK, "https://example.com"),
        ])

    def test_italic_and_image_together(self):
        text = "_italic_ and ![alt](https://example.com/img.png)"
        result = text_to_textnodes(text)
        self.assertEqual(result, [
            TextNode("", TextType.PLAIN),
            TextNode("italic", TextType.ITALIC),
            TextNode(" and ", TextType.PLAIN),
            TextNode("alt", TextType.IMAGE, "https://example.com/img.png"),
        ])


class TestMarkdownToBlocks(unittest.TestCase):
    def test_single_block(self):
        markdown = "This is a single block of text"
        result = markdown_to_blocks(markdown)
        self.assertEqual(result, ["This is a single block of text"])

    def test_multiple_blocks(self):
        markdown = "First block\n\nSecond block\n\nThird block"
        result = markdown_to_blocks(markdown)
        self.assertEqual(result, ["First block", "Second block", "Third block"])

    def test_empty_string(self):
        markdown = ""
        result = markdown_to_blocks(markdown)
        self.assertEqual(result, [])

    def test_extra_whitespace(self):
        markdown = "  Block with whitespace  \n\n   Another block   "
        result = markdown_to_blocks(markdown)
        self.assertEqual(result, ["Block with whitespace", "Another block"])

    def test_empty_lines_between_blocks(self):
        markdown = "Block one\n\n\n\nBlock two"
        result = markdown_to_blocks(markdown)
        self.assertEqual(result, ["Block one", "Block two"])

    def test_leading_and_trailing_newlines(self):
        markdown = "\n\nFirst block\n\nSecond block\n\n"
        result = markdown_to_blocks(markdown)
        self.assertEqual(result, ["First block", "Second block"])

    def test_markdown_to_blocks_full(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )


class TestBlockToBlockType(unittest.TestCase):
    def test_heading(self):
        block = "# This is a heading"
        self.assertEqual(block_to_block_type(block), BlockType.HEADING)

    def test_heading_level_6(self):
        block = "###### Level 6"
        self.assertEqual(block_to_block_type(block), BlockType.HEADING)

    def test_heading_level_7_not_heading(self):
        block = "####### Level 7"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_code_block(self):
        block = "```python\nprint(1)\n```"
        self.assertEqual(block_to_block_type(block), BlockType.CODE)

    def test_quote_block(self):
        block = "> This is a quote\n> with multiple lines"
        self.assertEqual(block_to_block_type(block), BlockType.QUOTE)

    def test_quote_block_missing_line(self):
        block = "> This is a quote\nwithout proper continuation"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_unordered_list_dash(self):
        block = "- Item 1\n- Item 2\n- Item 3"
        self.assertEqual(block_to_block_type(block), BlockType.UNORDERED_LIST)

    def test_unordered_list_star(self):
        block = "* Item 1\n* Item 2"
        self.assertEqual(block_to_block_type(block), BlockType.UNORDERED_LIST)

    def test_unordered_list_plus(self):
        block = "+ Item 1\n+ Item 2"
        self.assertEqual(block_to_block_type(block), BlockType.UNORDERED_LIST)

    def test_unordered_list_missing_bullet(self):
        block = "- Item 1\nNot an item"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_ordered_list(self):
        block = "1. First\n2. Second\n3. Third"
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_ordered_list_not_starting_at_1(self):
        block = "5. Fifth\n6. Sixth"
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_ordered_list_missing_number(self):
        block = "1. First\nNot numbered"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_paragraph(self):
        block = "This is just a regular paragraph."
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_paragraph_with_inline_markdown(self):
        block = "This paragraph has **bold** and _italic_ text."
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_heading_without_space(self):
        block = "#Not a heading"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)


class TestMarkdownToHtmlNode(unittest.TestCase):
    def test_single_paragraph(self):
        md = "Just a paragraph."
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>Just a paragraph.</p></div>",
        )

    def test_multiple_paragraphs(self):
        md = "First paragraph.\n\nSecond paragraph."
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>First paragraph.</p><p>Second paragraph.</p></div>",
        )

    def test_paragraph_with_raw_markdown(self):
        md = "This has **bold** and _italic_ text"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This has <b>bold</b> and <i>italic</i> text</p></div>",
        )

    def test_heading_1(self):
        md = "# Heading 1"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><h1>Heading 1</h1></div>",
        )

    def test_heading_6(self):
        md = "###### Heading 6"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><h6>Heading 6</h6></div>",
        )

    def test_multiple_headings(self):
        md = "# H1\n\n## H2\n\n### H3"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><h1>H1</h1><h2>H2</h2><h3>H3</h3></div>",
        )

    def test_code_block(self):
        md = "```\nprint('hello')\n```"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre>\nprint('hello')\n</pre></div>",
        )

    def test_code_block_with_inline_markdown(self):
        md = "```\nThis has **bold** text\n```"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre>\nThis has **bold** text\n</pre></div>",
        )

    def test_quote_block(self):
        md = "> This is a quote"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><blockquote>This is a quote</blockquote></div>",
        )

    def test_quote_block_multiline(self):
        md = "> Line 1\n> Line 2"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><blockquote>Line 1\nLine 2</blockquote></div>",
        )

    def test_unordered_list(self):
        md = "- Item 1\n- Item 2"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><ul><li>Item 1</li><li>Item 2</li></ul></div>",
        )

    def test_unordered_list_star(self):
        md = "* Item 1\n* Item 2"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><ul><li>Item 1</li><li>Item 2</li></ul></div>",
        )

    def test_ordered_list(self):
        md = "1. First\n2. Second"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><ol><li>First</li><li>Second</li></ol></div>",
        )

    def test_mixed_blocks(self):
        md = "# Heading\n\nA paragraph.\n\n> A quote"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><h1>Heading</h1><p>A paragraph.</p><blockquote>A quote</blockquote></div>",
        )

    def test_empty_markdown(self):
        md = ""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div></div>",
        )


class TestExtractTitle(unittest.TestCase):
    def test_simple_title(self):
        markdown = "# Hello World"
        self.assertEqual(extract_title(markdown), "Hello World")

    def test_title_with_extra_whitespace(self):
        markdown = "#   Hello World   "
        self.assertEqual(extract_title(markdown), "Hello World")

    def test_title_among_other_blocks(self):
        markdown = "# My Title\n\nSome paragraph here\n\nAnother paragraph"
        self.assertEqual(extract_title(markdown), "My Title")

    def test_title_not_first_block(self):
        markdown = "Some paragraph\n\n# The Title\n\nAnother paragraph"
        self.assertEqual(extract_title(markdown), "The Title")

    def test_no_h1_raises_exception(self):
        markdown = "## Heading 2\n\nSome text"
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertEqual(str(context.exception), "No h1 header found")

    def test_no_headers_raises_exception(self):
        markdown = "Just a paragraph with no headers"
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertEqual(str(context.exception), "No h1 header found")

    def test_empty_markdown_raises_exception(self):
        markdown = ""
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertEqual(str(context.exception), "No h1 header found")

    def test_h2_only_raises_exception(self):
        markdown = "## This is h2\n\n### This is h3"
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertEqual(str(context.exception), "No h1 header found")

    def test_h1_without_space(self):
        markdown = "#Not a title"
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertEqual(str(context.exception), "No h1 header found")

    def test_h1_with_inline_markdown(self):
        markdown = "# Title with **bold** text"
        self.assertEqual(extract_title(markdown), "Title with **bold** text")


if __name__ == "__main__":
    unittest.main()

import unittest
from textnode import TextNode, TextType


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node1 = TextNode("This is a text node", TextType.PLAIN)
        node2 = TextNode("This is a text node", TextType.PLAIN)
        self.assertEqual(node1, node2)

    def test_eq_with_url(self):
        node1 = TextNode("Click here", TextType.LINK, "https://example.com")
        node2 = TextNode("Click here", TextType.LINK, "https://example.com")
        self.assertEqual(node1, node2)

    def test_not_eq_different_url(self):
        node1 = TextNode("Click here", TextType.LINK, "https://example.com")
        node2 = TextNode("Click here", TextType.LINK)
        self.assertNotEqual(node1, node2)

    def test_not_eq_different_text_type(self):
        node1 = TextNode("Bold text", TextType.BOLD)
        node2 = TextNode("Bold text", TextType.ITALIC)
        self.assertNotEqual(node1, node2)

    def test_repr(self):
        node = TextNode("Image alt", TextType.IMAGE, "img.png")
        self.assertEqual(repr(node), "TextNode(Image alt, image, img.png)")

if __name__ == "__main__":
    unittest.main()

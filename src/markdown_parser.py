from pprint import PrettyPrinter
from pydoc import text
import re
from enum import Enum
from textnode import TextNode, TextType
from htmlnode import LeafNode, ParentNode
import os

class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for node in old_nodes:
        if node.text_type == TextType.PLAIN:
            text = node.text
            if delimiter in text:
                parts = text.split(delimiter)
                for i, part in enumerate(parts):
                    new_nodes.append(TextNode(part, text_type if i % 2 == 1 else TextType.PLAIN))
            else:
                new_nodes.append(node)
        else:
            new_nodes.append(node)
    return new_nodes

def extract_markdown_images(text):
    images = []
    matches = re.findall(r"!\[(.*?)\]\((.*?)\)", text)
    for match in matches:
        images.append((match[0], match[1]))
    return images

def extract_markdown_links(text):
    links = []
    matches = re.findall(r"(?<!!)\[(.*?)\]\((.*?)\)", text)
    for match in matches:
        links.append((match[0], match[1]))
    return links

def split_nodes_image(old_nodes):
    new_nodes = []
    for node in old_nodes:
        if node.text_type == TextType.PLAIN:
            text = node.text
            images = extract_markdown_images(text)
            if not images:
                new_nodes.append(node)
                continue

            remaining_text = text
            for alt, url in images:
                image_md = f"![{alt}]({url})"
                parts = remaining_text.split(image_md, 1)
                if parts[0]:
                    new_nodes.append(TextNode(parts[0], TextType.PLAIN))
                new_nodes.append(TextNode(alt, TextType.IMAGE, url))
                remaining_text = parts[1] if len(parts) > 1 else ""

            if remaining_text:
                new_nodes.append(TextNode(remaining_text, TextType.PLAIN))
        else:
            new_nodes.append(node)
    return new_nodes


def split_nodes_link(old_nodes):
    new_nodes = []
    for node in old_nodes:
        if node.text_type == TextType.PLAIN:
            text = node.text
            links = extract_markdown_links(text)
            if not links:
                new_nodes.append(node)
                continue

            remaining_text = text
            for link_text, url in links:
                link_md = f"[{link_text}]({url})"
                parts = remaining_text.split(link_md, 1)
                if parts[0]:
                    new_nodes.append(TextNode(parts[0], TextType.PLAIN))
                new_nodes.append(TextNode(link_text, TextType.LINK, url))
                remaining_text = parts[1] if len(parts) > 1 else ""

            if remaining_text:
                new_nodes.append(TextNode(remaining_text, TextType.PLAIN))
        else:
            new_nodes.append(node)
    return new_nodes

def text_to_textnodes(text):
    nodes = [TextNode(text, TextType.PLAIN)]
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    return nodes

def markdown_to_blocks(markdown):
    blocks = markdown.split("\n\n")
    return [block.strip() for block in blocks if block.strip()]

def block_to_block_type(block):
    lines = block.split("\n")
    if re.match(r"^#{1,6} ", block):
        return BlockType.HEADING
    if re.match(r"^```[\s\S]*```$", block):
        return BlockType.CODE
    if all(re.match(r"^>", line) for line in lines):
        return BlockType.QUOTE
    if all(re.match(r"^(?:\*|\-|\+) ", line) for line in lines):
        return BlockType.UNORDERED_LIST
    if all(re.match(r"^\d+\. ", line) for line in lines):
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH


def text_node_to_html_node(text_node):
    match text_node.text_type:
        case TextType.PLAIN:
            return LeafNode(None, text_node.text)
        case TextType.BOLD:
            return LeafNode("b", text_node.text)
        case TextType.ITALIC:
            return LeafNode("i", text_node.text)
        case TextType.CODE:
            return LeafNode("code", text_node.text)
        case TextType.LINK:
            return LeafNode("a", text_node.text, props={"href": text_node.url})
        case TextType.IMAGE:
            return LeafNode("img", "", props={"src": text_node.url, "alt": text_node.text})
        case _:
            raise ValueError(f"Unsupported text type: {text_node.text_type}")


def block_to_html_node(block, block_type):
    match block_type:
        case BlockType.HEADING:
            level = len(block.split(' ')[0])
            text = block[level + 1:]
            return ParentNode(f"h{level}", text_to_children(text))
        case BlockType.CODE:
            return LeafNode("pre", block[3:-3])
        case BlockType.QUOTE:
            lines = block.split("\n")
            cleaned_lines = []
            for line in lines:
                cleaned = re.sub(r"^\s*>\s?", "", line.strip())
                cleaned_lines.append(cleaned)
            quoted_text = "\n".join(cleaned_lines)
            children = text_to_children(quoted_text)
            return ParentNode("blockquote", children)
        case BlockType.UNORDERED_LIST:
            lines = block.split("\n")
            children = []
            for line in lines:
                line = line.strip()
                children.append(ParentNode("li", text_to_children(line[2:])))
            return ParentNode("ul", children)
        case BlockType.ORDERED_LIST:
            lines = block.split("\n")
            children = []
            for line in lines:
                line = line.strip()
                line = re.sub(r"^\d+\.\s+", "", line)
                children.append(ParentNode("li", text_to_children(line)))
            return ParentNode("ol", children)
        case BlockType.PARAGRAPH:
            children = text_to_children(block)
            return ParentNode("p", children)
        case _:
            raise ValueError(f"Unsupported block type: {block_type}")

def extract_title(markdown):
    if os.path.exists(markdown):
        with open(markdown, "r") as f:
            markdown_content = f.read()
    else:
        markdown_content = markdown
    for block in markdown_to_blocks(markdown_content):
        if block.startswith("# "):
            return block[2:].strip()
    raise ValueError("No h1 header found")

def text_to_children(text):
    """converts inline markdown text into a list of HTML nodes."""
    text_nodes = text_to_textnodes(text)
    return [text_node_to_html_node(node) for node in text_nodes]

def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    children = []
    for block in blocks:
        block_type = block_to_block_type(block)
        children.append(block_to_html_node(block, block_type))

    parent = ParentNode("div", children)
    return parent

def generate_page(markdown, template_path, output_path, base_path):
    print(f"Generating page from {markdown} to {output_path} using {template_path}")
    template = open(template_path, "r").read()
    markdown_content = open(markdown, "r").read()
    html = markdown_to_html_node(markdown_content).to_html()
    title = extract_title(markdown)
    output = template.replace("{{ Title }}", title).replace("{{ Content }}", html)
    href_string = "href=\"\""
    source_string = "src=\"\""
    if href_string in output:
        output = output.replace(href_string, f"href=\"{base_path}\"")
    if source_string in output:
        output = output.replace(source_string, f"src=\"{base_path}\"")

    if not os.path.exists(os.path.dirname(output_path)):
        os.makedirs(os.path.dirname(output_path))
    with open(output_path, "w") as f:
        f.write(output)

def generate_pages_recursive(base_content_url, template_path, base_output_url, base_path):
    list_dir = os.listdir(base_content_url)
    for item in list_dir:
        item_path = os.path.join(base_content_url, item)
        if os.path.isfile(item_path):
            if item.endswith(".md"):
                output_file_name = item.replace(".md", ".html")
                output_path = os.path.join(base_output_url, output_file_name)
                print(f"Generating page from {item_path} to {output_path}")
                generate_page(item_path, template_path, output_path, base_path)
        elif os.path.isdir(item_path):
            dest_dir_path = os.path.join(base_output_url, item)
            generate_pages_recursive(item_path, template_path, dest_dir_path, base_path)

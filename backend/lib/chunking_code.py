"""
AST-aware code chunking using tree-sitter for Java and TypeScript/JavaScript.
Extracts function/method and class-level chunks with rich metadata.
"""

from __future__ import annotations
import logging
from pathlib import Path

log = logging.getLogger(__name__)

# ── tree-sitter setup ──────────────────────────────────
_parsers: dict = {}


def _get_parser(language: str):
    """Lazy-init tree-sitter parser for the given language."""
    if language in _parsers:
        return _parsers[language]

    import tree_sitter
    if language == "java":
        import tree_sitter_java as ts_java
        lang = tree_sitter.Language(ts_java.language())
    elif language in ("typescript", "javascript"):
        import tree_sitter_typescript as ts_ts
        if language == "typescript":
            lang = tree_sitter.Language(ts_ts.language_typescript())
        else:
            lang = tree_sitter.Language(ts_ts.language_tsx())
    else:
        raise ValueError(f"Unsupported language: {language}")

    parser = tree_sitter.Parser(lang)
    _parsers[language] = parser
    return parser


# ── Node types of interest ────────────────────────────
JAVA_TARGETS = {
    "method_declaration",
    "constructor_declaration",
    "class_declaration",
    "interface_declaration",
}

TS_TARGETS = {
    "function_declaration",
    "method_definition",
    "class_declaration",
    "arrow_function",
    "call_expression",      # for test(), describe(), it()
    "export_statement",
}

TEST_CALL_NAMES = {"test", "it", "describe", "beforeAll", "beforeEach", "afterAll", "afterEach"}


def _extract_text(source_bytes: bytes, node) -> str:
    return source_bytes[node.start_byte:node.end_byte].decode("utf-8", errors="replace")


def _get_annotations(source_bytes: bytes, node) -> list[str]:
    """Extract Java annotations preceding a method/class node."""
    annotations = []
    sibling = node.prev_named_sibling
    while sibling and sibling.type in ("marker_annotation", "annotation"):
        annotations.append(_extract_text(source_bytes, sibling))
        sibling = sibling.prev_named_sibling
    return annotations


def _find_symbol_name(node) -> str:
    """Try to extract a meaningful name from a tree-sitter node."""
    # Direct name child
    for child in node.children:
        if child.type in ("identifier", "property_identifier"):
            return child.text.decode("utf-8", errors="replace")
    # For call_expression, the first child is usually the function name
    if node.type == "call_expression" and node.children:
        fn = node.children[0]
        if fn.type == "identifier":
            return fn.text.decode("utf-8", errors="replace")
        if fn.type == "member_expression":
            return _extract_text(node.children[0].end_byte and b"" or b"", fn).split(".")[-1] if False else fn.text.decode("utf-8", errors="replace")
    return "<anonymous>"


def _node_kind(node, language: str) -> str:
    """Map tree-sitter node type to a human-readable kind."""
    mapping = {
        "method_declaration": "method",
        "constructor_declaration": "constructor",
        "class_declaration": "class",
        "interface_declaration": "interface",
        "function_declaration": "function",
        "method_definition": "method",
        "arrow_function": "arrow_function",
        "call_expression": "test_block",
        "export_statement": "export",
    }
    return mapping.get(node.type, node.type)


def _walk_nodes(node, targets: set, language: str, source_bytes: bytes, max_chunk: int = 1500):
    """
    Recursively walk the AST and yield chunks for target node types.
    If a node exceeds max_chunk, recurse into its children.
    """
    if node.type in targets:
        text = _extract_text(source_bytes, node)

        # For call_expression, only capture test-related calls
        if node.type == "call_expression":
            name = _find_symbol_name(node)
            if name not in TEST_CALL_NAMES:
                # Not a test call, skip but recurse children
                for child in node.children:
                    yield from _walk_nodes(child, targets, language, source_bytes, max_chunk)
                return

        if len(text) <= max_chunk:
            yield {
                "node": node,
                "text": text,
                "symbol": _find_symbol_name(node),
                "kind": _node_kind(node, language),
                "start_line": node.start_point[0] + 1,
                "end_line": node.end_point[0] + 1,
            }
            return
        # Too large — recurse into children
        for child in node.children:
            yield from _walk_nodes(child, targets, language, source_bytes, max_chunk)
    else:
        for child in node.children:
            yield from _walk_nodes(child, targets, language, source_bytes, max_chunk)


def chunk_java_file(filepath: str | Path) -> list[dict]:
    """
    Parse a .java file and return AST-aware chunks.
    Each chunk: {text, symbol, kind, start_line, end_line, annotations, path}
    """
    filepath = Path(filepath)
    source = filepath.read_bytes()
    parser = _get_parser("java")
    tree = parser.parse(source)

    chunks = []
    for item in _walk_nodes(tree.root_node, JAVA_TARGETS, "java", source):
        annotations = _get_annotations(source, item["node"])
        chunks.append({
            "text": item["text"],
            "symbol": item["symbol"],
            "kind": item["kind"],
            "start_line": item["start_line"],
            "end_line": item["end_line"],
            "annotations": annotations,
            "path": str(filepath),
        })

    # If no AST nodes found (e.g. enums, constants), fall back to whole-file chunk
    if not chunks and len(source) > 10:
        chunks.append({
            "text": source.decode("utf-8", errors="replace")[:1500],
            "symbol": filepath.stem,
            "kind": "file",
            "start_line": 1,
            "end_line": source.count(b"\n") + 1,
            "annotations": [],
            "path": str(filepath),
        })

    return chunks


def chunk_ts_file(filepath: str | Path) -> list[dict]:
    """
    Parse a .ts/.js file and return AST-aware chunks.
    Each chunk: {text, symbol, kind, start_line, end_line, test_title, path}
    """
    filepath = Path(filepath)
    source = filepath.read_bytes()

    lang = "typescript" if filepath.suffix == ".ts" else "javascript"
    parser = _get_parser(lang)
    tree = parser.parse(source)

    chunks = []
    for item in _walk_nodes(tree.root_node, TS_TARGETS, lang, source):
        # Try to extract test title for test blocks
        test_title = ""
        if item["kind"] == "test_block":
            node = item["node"]
            if len(node.children) >= 2:
                arg = node.children[1]
                if arg.type == "arguments" and arg.children:
                    first_arg = arg.children[1] if len(arg.children) > 1 else arg.children[0]
                    if first_arg.type in ("string", "template_string"):
                        test_title = first_arg.text.decode("utf-8", errors="replace").strip("'\"`")

        chunks.append({
            "text": item["text"],
            "symbol": item["symbol"],
            "kind": item["kind"],
            "start_line": item["start_line"],
            "end_line": item["end_line"],
            "test_title": test_title,
            "path": str(filepath),
        })

    # Fallback
    if not chunks and len(source) > 10:
        chunks.append({
            "text": source.decode("utf-8", errors="replace")[:1500],
            "symbol": filepath.stem,
            "kind": "file",
            "start_line": 1,
            "end_line": source.count(b"\n") + 1,
            "test_title": "",
            "path": str(filepath),
        })

    return chunks

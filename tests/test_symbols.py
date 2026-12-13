from pathlib import Path

from symbols import find_in_file, find_symbols, language_for

FIXTURES = Path(__file__).parent / "fixtures"


def names(path: Path) -> dict[str, tuple[str, int]]:
    return {s.name: (s.kind, s.line) for s in find_in_file(str(path))}


def test_symbols_py_js_go_fixtures() -> None:
    py = names(FIXTURES / "sample.py")
    assert py["MAX_RETRIES"] == ("constant", 4)
    assert py["ConfigLoader"] == ("class", 7)
    assert py["load"] == ("function", 8)
    assert py["fetch_user"] == ("function", 12)

    js = names(FIXTURES / "sample.js")
    assert js["DEFAULT_TIMEOUT"][0] == "constant"
    assert js["parseConfig"] == ("function", 5)
    assert js["Cache"] == ("class", 9)
    assert js["retry"][0] == "function"

    go = names(FIXTURES / "sample.go")
    assert go["MaxItems"][0] == "constant"
    assert go["Store"] == ("type", 7)
    assert go["NewStore"][0] == "function"
    assert go["Get"][0] == "function"


def test_symbols_rust_java_php_lines() -> None:
    assert find_symbols(["pub async fn serve(port: u16) {"], "rust")[0].name == "serve"
    assert find_symbols(["pub struct Server {"], "rust")[0].kind == "type"
    assert find_symbols(["public class OrderService {"], "java")[0].name == "OrderService"
    assert find_symbols(["    public List<Order> findAll(int limit) {"], "java")[0].name == "findAll"
    assert find_symbols(["    public static function boot() {"], "php")[0].name == "boot"
    assert find_symbols(["final class Plugin {"], "php")[0].kind == "class"


def test_symbols_ignore_plain_statements() -> None:
    assert find_symbols(["    x = compute(1)", "return value"], "python") == []
    assert find_symbols(["  if (ok) { run(); }"], "javascript") == []


def test_language_for_is_case_insensitive() -> None:
    assert language_for("src/App.TSX") == "typescript"
    assert language_for("README.md") is None

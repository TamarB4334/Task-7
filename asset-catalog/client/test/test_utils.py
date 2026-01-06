from pathlib import Path
from client.src.client.utils import file_hash


def test_file_hash_same_content(tmp_path):
    file1 = tmp_path / "a.txt"
    file2 = tmp_path / "b.txt"

    file1.write_text("hello world")
    file2.write_text("hello world")

    assert file_hash(file1) == file_hash(file2)


def test_file_hash_different_content(tmp_path):
    file1 = tmp_path / "a.txt"
    file2 = tmp_path / "b.txt"

    file1.write_text("hello world")
    file2.write_text("goodbye world")

    assert file_hash(file1) != file_hash(file2)


def test_file_hash_empty_file(tmp_path):
    file = tmp_path / "empty.txt"
    file.write_text("")

    h = file_hash(file)
    assert isinstance(h, str)
    assert len(h) == 64  # sha256 length


def test_file_hash_large_file(tmp_path):
    file = tmp_path / "big.bin"
    file.write_bytes(b"A" * 10_000_000)  # 10MB

    h = file_hash(file)
    assert isinstance(h, str)
    assert len(h) == 64
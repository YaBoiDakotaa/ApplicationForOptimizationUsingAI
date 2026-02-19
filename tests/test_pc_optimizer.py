from pathlib import Path

from pc_optimizer import bytes_to_human, cleanup_directory, directory_size


def test_bytes_to_human():
    assert bytes_to_human(1024) == "1.00 KB"
    assert bytes_to_human(1024 * 1024) == "1.00 MB"


def test_directory_size_and_cleanup(tmp_path: Path):
    (tmp_path / "a.txt").write_bytes(b"abcd")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.bin").write_bytes(b"123456")

    assert directory_size(tmp_path) == 10

    result = cleanup_directory(tmp_path)
    assert result.freed_bytes >= 10
    assert result.removed_files >= 1
    assert result.removed_dirs >= 1
    assert list(tmp_path.iterdir()) == []

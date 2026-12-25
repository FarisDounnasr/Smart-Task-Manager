import storage
import json
import pytest


def test_load_tasks_when_file_missing(isolated_storage):
    # Arrange
    assert not isolated_storage.exists()  # Ensure the file does not exist

    # Act
    tasks = storage.load_tasks()

    # Assert
    assert tasks == []
    assert not isolated_storage.exists()  # Ensure the file was not created

def test_load_existing_tasks(isolated_storage, sample_tasks):
    # Arrange
    with isolated_storage.open("w", encoding="utf-8") as file:
        json.dump([task.to_record() for task in sample_tasks], file)

    # Act
    loaded_tasks = storage.load_tasks()

    # Assert
    assert len(loaded_tasks) == 4
    assert loaded_tasks == sample_tasks

def test_save_tasks_to_new_file(isolated_storage, sample_tasks):
    # Arrange
    assert not isolated_storage.exists()

    # Act
    storage.save_tasks(sample_tasks)

    # Assert
    assert isolated_storage.exists()

    with isolated_storage.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == [task.to_record() for task in sample_tasks]

def test_overwrite_existing_tasks(isolated_storage, sample_tasks, sample_task):
    # Arrange
    with isolated_storage.open("w", encoding="utf-8") as file:
        json.dump([task.to_record() for task in sample_tasks], file)

    updated_tasks = [sample_task]

    # Act
    storage.save_tasks(updated_tasks)

    # Assert
    with isolated_storage.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert len(saved_data) == 1
    assert saved_data == [task.to_record() for task in updated_tasks]

def test_save_and_load_empty_tasks(isolated_storage, sample_tasks):
    # Arrange
    storage.save_tasks(sample_tasks)

    # Act
    storage.save_tasks([])
    loaded_tasks = storage.load_tasks()

    # Assert
    assert isolated_storage.exists()
    assert loaded_tasks == []

    with isolated_storage.open("r", encoding="utf-8") as file:
        assert json.load(file) == []

def test_load_corrupted_json(isolated_storage):
    # Arrange
    corrupted_data = '{"title": "Incomplete task"'
    isolated_storage.write_text(corrupted_data, encoding="utf-8")

    # Act and Assert
    with pytest.raises(json.JSONDecodeError):
        storage.load_tasks()

    # Verify the corrupted file remains untouched
    assert isolated_storage.read_text(encoding="utf-8") == corrupted_data


def test_migration_preserves_records_and_assigns_permanent_ids(
    isolated_storage, sample_tasks
):
    from uuid import UUID

    records = [task.to_record() for task in sample_tasks]
    for record in records:
        record.pop("id")
    records[1]["last_completed_date"] = None  # Old one-time task format.
    original = json.dumps(records, indent=2).encode("utf-8")
    isolated_storage.write_bytes(original)

    loaded = storage.load_tasks()
    ids = [task.id for task in loaded]
    assert len(set(ids)) == len(records)
    assert all(UUID(identifier).version == 4 for identifier in ids)

    for record, task in zip(records, loaded):
        migrated = task.to_record()
        migrated.pop("id")
        record["last_completed_date"] = (
            record["completed_dates"][-1] if record["completed_dates"] else None
        )
        assert migrated == record

    backups = list(isolated_storage.parent.glob("tasks.json.pre-model-*.bak"))
    assert len(backups) == 1
    assert backups[0].read_bytes() == original

    migrated_bytes = isolated_storage.read_bytes()
    assert storage.load_tasks() == loaded
    assert isolated_storage.read_bytes() == migrated_bytes
    assert list(isolated_storage.parent.glob("tasks.json.pre-model-*.bak")) == backups


def test_migration_preserves_existing_ids_and_duplicate_titles(
    isolated_storage, sample_task
):
    first = sample_task.to_record()
    second = first.copy()
    second.pop("id")
    isolated_storage.write_text(json.dumps([first, second]), encoding="utf-8")

    loaded = storage.load_tasks()
    assert loaded[0].title == loaded[1].title
    assert loaded[0].id == sample_task.id
    assert loaded[1].id != sample_task.id
    assert storage.load_tasks() == loaded


def test_ids_survive_task_changes_and_reordering(isolated_storage, sample_tasks):
    import task_service

    original_ids = {task.title: task.id for task in sample_tasks}
    task_service.complete_task(sample_tasks[0], completed_date="2027-01-18")
    sample_tasks.reverse()
    storage.save_tasks(sample_tasks)

    assert {task.title: task.id for task in storage.load_tasks()} == original_ids


@pytest.mark.parametrize("records", [
    {"tasks": []},
    [{"title": "Read", "unrecognised": "retain me"}],
    [{"title": "Read", "completed_dates": "2027-01-18"}],
    [{"title": "Read", "completed_dates": [42]}],
    [{"done": True}],
    [{"title": "Read", "completed_dates": ["2027-01-17"],
      "last_completed_date": "2027-01-18"}],
    [{"title": "Read", "id": "invalid"}],
    [42],
])
def test_invalid_migration_leaves_source_untouched(isolated_storage, records):
    original = json.dumps(records).encode("utf-8")
    isolated_storage.write_bytes(original)

    with pytest.raises(ValueError):
        storage.load_tasks()

    assert isolated_storage.read_bytes() == original
    assert list(isolated_storage.parent.iterdir()) == [isolated_storage]


def test_duplicate_saved_ids_are_not_silently_reassigned(
    isolated_storage, sample_task
):
    record = sample_task.to_record()
    original = json.dumps([record, record]).encode("utf-8")
    isolated_storage.write_bytes(original)

    with pytest.raises(ValueError, match="Duplicate task IDs"):
        storage.load_tasks()

    assert isolated_storage.read_bytes() == original


def test_save_rejects_duplicate_ids(isolated_storage, sample_task):
    with pytest.raises(ValueError, match="Duplicate task IDs"):
        storage.save_tasks([sample_task, sample_task])

    assert not isolated_storage.exists()


def test_failed_save_preserves_original_file(
    isolated_storage, monkeypatch, sample_task
):
    storage.save_tasks([sample_task])
    original = isolated_storage.read_bytes()
    sample_task.title = "Changed"

    def fail_replace(*args):
        raise OSError("Simulated replacement failure")

    monkeypatch.setattr(storage.os, "replace", fail_replace)
    with pytest.raises(OSError):
        storage.save_tasks([sample_task])

    assert isolated_storage.read_bytes() == original
    assert list(isolated_storage.parent.iterdir()) == [isolated_storage]


def test_failed_migration_keeps_original_and_backup(
    isolated_storage, monkeypatch
):
    original = b'[{"title": "Read"}]'
    isolated_storage.write_bytes(original)

    def fail_replace(*args):
        raise OSError("Simulated replacement failure")

    monkeypatch.setattr(storage.os, "replace", fail_replace)
    with pytest.raises(OSError):
        storage.load_tasks()

    assert isolated_storage.read_bytes() == original
    backups = list(isolated_storage.parent.glob("tasks.json.pre-model-*.bak"))
    assert len(backups) == 1
    assert backups[0].read_bytes() == original
    assert not list(isolated_storage.parent.glob("*.tmp"))


def test_current_records_are_not_rewritten_on_load(isolated_storage, sample_task):
    original = json.dumps([sample_task.to_record()], indent=2).encode("utf-8")
    isolated_storage.write_bytes(original)

    assert storage.load_tasks() == [sample_task]
    assert isolated_storage.read_bytes() == original
    assert list(isolated_storage.parent.iterdir()) == [isolated_storage]


def test_legacy_migration_preserves_unicode_and_repeated_completions(
    isolated_storage
):
    record = {
        "title": "Réviser 📚",
        "done": True,
        "is_recurring": True,
        "completed_dates": ["2027-01-18", "2027-01-18"],
        "last_completed_date": "2027-01-18",
    }
    original = json.dumps([record], ensure_ascii=False).encode("utf-8")
    isolated_storage.write_bytes(original)

    loaded = storage.load_tasks()
    assert loaded[0].title == record["title"]
    assert loaded[0].completed_dates == record["completed_dates"]
    assert storage.load_tasks() == loaded
    assert list(isolated_storage.parent.glob("*.bak"))[0].read_bytes() == original

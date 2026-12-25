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
        json.dump(sample_tasks, file)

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

    assert saved_data == sample_tasks

def test_overwrite_existing_tasks(isolated_storage, sample_tasks, sample_task):
    # Arrange
    with isolated_storage.open("w", encoding="utf-8") as file:
        json.dump(sample_tasks, file)

    updated_tasks = [sample_task]

    # Act
    storage.save_tasks(updated_tasks)

    # Assert
    with isolated_storage.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert len(saved_data) == 1
    assert saved_data == updated_tasks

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
"""Validation and file operations shared by the command-line tools."""

import csv
import io
import json
import math
import os
from pathlib import Path
import re
import tempfile
from contextlib import ExitStack, contextmanager


def unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field '{key}'")
        result[key] = value
    return result


def invalid_json_constant(value):
    raise ValueError(f"Invalid JSON numeric constant: {value}")


def load_data(filename):
    path = Path(filename)
    if path.suffix.lower() not in {".csv", ".json"}:
        raise ValueError(f"{path}: expected a CSV or JSON file")
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            if path.suffix.lower() == ".json":
                data = json.load(file, object_pairs_hook=unique_json_object, parse_constant=invalid_json_constant)
                if not isinstance(data, (dict, list)) or not data:
                    raise ValueError("Expected a nonempty JSON object or array")
                return data
            reader = csv.DictReader(file, strict=True)
            fields = reader.fieldnames
            if not fields or any(not field.strip() or "\0" in field for field in fields):
                raise ValueError("Missing or invalid CSV column name")
            if len(set(fields)) != len(fields):
                raise ValueError("Duplicate CSV column names")
            rows = []
            for row in reader:
                if None in row or None in row.values() or any("\0" in value for value in row.values()):
                    raise ValueError(f"Malformed CSV row ending at line {reader.line_num}")
                rows.append(row)
            if not rows:
                raise ValueError("No CSV data rows")
            return rows
    except (csv.Error, ValueError, RecursionError) as error:
        raise ValueError(f"{path}: {error}") from error


def integer(value, field, minimum):
    if isinstance(value, str) and re.fullmatch(r"[0-9]+", value.strip()):
        value = int(value)
    if type(value) is not int or value < minimum:
        raise ValueError(f"'{field}' must be an integer >= {minimum}")
    return value


def index_records(rows, id_field="jira_id", source="records"):
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"{source}: expected a nonempty array of records")
    indexed = {}
    for number, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"{source}, row {number}: expected an object")
        try:
            jira_id = integer(row.get(id_field), id_field, 1)
        except ValueError as error:
            raise ValueError(f"{source}, row {number}: {error}") from error
        if jira_id in indexed:
            raise ValueError(f"{source}, row {number}: duplicate Jira ID {jira_id}")
        indexed[jira_id] = row
    return indexed


def coverage_score(value):
    try:
        if isinstance(value, bool):
            raise ValueError
        result = float(value)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError("'coverage_percentage' must be a number from 0 to 100") from error
    if not math.isfinite(result) or not 0 <= result <= 100:
        raise ValueError("'coverage_percentage' must be a number from 0 to 100")
    return result


@contextmanager
def record_context(source, jira_id):
    try:
        yield
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise ValueError(f"{source}, Jira ID {jira_id}: {error}") from error


@contextmanager
def cli_errors(parser):
    try:
        yield
    except (KeyError, ValueError, OSError) as error:
        parser.error(str(error))


def output_exists(path):
    return path.exists() or path.is_symlink()


def new_run_directory(path, protected=()):
    """Claim a fresh directory for a run that produces several files."""
    destination = path.resolve()
    if any(destination.is_relative_to(source.resolve()) for source in protected):
        raise ValueError("Choose an output directory outside the project input data")
    try:
        path.mkdir(parents=True, exist_ok=False)
    except FileExistsError as error:
        raise ValueError(f"Output directory already exists: {path}. Choose a new --output directory.") from error
    return path


@contextmanager
def reserve_outputs(paths, overwrite=False, *, inputs=()):
    """Lock destinations before starting work, including the first API request."""
    inputs = tuple(Path(source).resolve() for source in inputs)
    for path in paths:
        if path.resolve() in inputs or (path.is_file() and any(path.samefile(source) for source in inputs if source.is_file())):
            raise ValueError(f"Output would replace an input file: {path}")
    with ExitStack() as stack:
        for path in sorted(paths):
            path.parent.mkdir(parents=True, exist_ok=True)
            lock = path.with_name(f".{path.name}.lock")
            try:
                with lock.open("x", encoding="utf-8") as file:
                    stack.callback(lock.unlink, missing_ok=True)
                    file.write(f"PID {os.getpid()}\n")
            except FileExistsError as error:
                raise ValueError(f"Output is locked: {path} (lock: {lock})") from error
        for path in paths:
            if path.is_symlink() or path.is_dir():
                raise ValueError(f"Output must be a regular file: {path}")
            if output_exists(path) and not overwrite:
                raise ValueError(f"Output already exists: {path}. Choose another name or use --overwrite.")
        yield


@contextmanager
def staged_text(path, newline=None):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline=newline,
                                     prefix=f".{path.name}.", suffix=".tmp",
                                     dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            yield temporary, file
        finally:
            file.close()
            temporary.unlink(missing_ok=True)


def publish(temporary, path, overwrite):
    if overwrite:
        os.replace(temporary, path)
    elif os.name == "nt":
        os.rename(temporary, path)
    else:
        os.link(temporary, path)


def flush_output(file):
    file.flush()
    os.fsync(file.fileno())
    file.close()


def write_text(path, text, overwrite=False):
    with staged_text(path, newline="") as (temporary, file):
        file.write(text)
        flush_output(file)
        publish(temporary, path, overwrite)


def write_json(path, data, *, indent=2, overwrite=False):
    write_text(path, json.dumps(data, indent=indent, ensure_ascii=False, allow_nan=False) + "\n", overwrite)


def csv_text(rows, fields):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()

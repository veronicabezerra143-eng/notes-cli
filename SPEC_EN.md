# Notes CLI — Technical Specification

## 1. Project Overview

| Attribute | Description |
|-----------|-------------|
| **Name** | notes-cli |
| **Type** | Python command-line note management tool |
| **Core Functionality** | Lightweight note management with taxonomy tagging, full-text search, and persistent storage |
| **Target Audience** | Developers and technical users who prefer terminal-centric workflows |

## 2. Data Model

### Note Entity

```json
{
  "id": "uuid4-string",
  "title": "Note title",
  "content": "Note content (supports multiline)",
  "tags": ["tag1", "tag2"],
  "created_at": "ISO8601 timestamp",
  "updated_at": "ISO8601 timestamp"
}
```

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | UUID v4 (string) | Auto-generated on creation, immutable |
| `title` | string | Required, non-empty |
| `content` | string | Optional, supports multiline text |
| `tags` | array<string> | Optional, zero or more tags per note |
| `created_at` | ISO 8601 timestamp | Immutable, set at creation |
| `updated_at` | ISO 8601 timestamp | Updated on every mutation |

### Storage Architecture

| File | Purpose |
|------|---------|
| `~/.notes/notes.json` | Primary data file — serialized array of Note objects |
| `~/.notes/meta.json` | Metadata index — tag catalog and usage statistics |

> **Implementation Note:** The current implementation consolidates all note data into `notes.json`. The `meta.json` file is reserved for future indexing optimizations.

## 3. Feature Specification

### 3.1 CRUD Operations

| Command | Arguments | Behavior |
|---------|-----------|----------|
| `notes new <title>` | `-t, --tag` (repeatable), `-c, --content` | Creates a new Note with auto-generated UUID and timestamps |
| `notes list` | `--tag` (filter), `--search` (keyword) | Lists notes in tabular format; supports filtering and full-text search |
| `notes view <id>` | `-k, --keyword` (highlight) | Displays note details; accepts full UUID or unambiguous short prefix |
| `notes edit <id>` | `-t, --tag` (replace), `-c, --content` | Modifies title, content, or tags; updates `updated_at` |
| `notes delete <id>` | — | Prompts for confirmation, then permanently removes the note |
| `notes tags` | — | Lists all tags with associated note counts, sorted by frequency |

### 3.2 Search & Retrieval

- **Fuzzy matching** on title field (case-insensitive substring match)
- **Fuzzy matching** on content field (case-insensitive substring match)
- **Tag-based filtering** — exact match, notes must contain the specified tag
- **Keyword highlighting** — search terms are highlighted in terminal output using ANSI color codes
- **Short-ID resolution** — `view` and `edit` commands accept the shortest unique prefix of a UUID

### 3.3 Tagging System

- **Multi-tag support**: Each note may have zero or more tags
- **Tag extraction**: Tags are user-defined via CLI flags; no automatic NLP extraction is implemented
- **Tag statistics**: Aggregated count of notes per tag, sorted in descending order by frequency

## 4. CLI Interface

```bash
# Help and discovery
notes --help

# Create
notes new "My Note Title" -t work -t python -c "Implementation details..."

# Read / List
notes list
notes list --tag work
notes list --search python

# Read / Detail
notes view <uuid>
notes view <short-id> -k keyword

# Update
notes edit <uuid> -t updated-tags -c "Revised content"

# Delete
notes delete <uuid>

# Metadata
notes tags
```

## 5. Persistence Layer

| Aspect | Specification |
|--------|---------------|
| **Storage path** | `~/.notes/notes.json` |
| **Directory creation** | Lazy initialization on first run (`pathlib.Path.mkdir(parents=True, exist_ok=True)`) |
| **Write strategy** | Immediate flush — every mutating operation triggers atomic file write (tempfile + `os.rename`) |
| **Caching** | None — all reads hit the filesystem directly |
| **Corruption handling** | Invalid JSON triggers automatic backup to `notes.json.corrupted`; empty database is initialized |

## 6. Acceptance Criteria

- [x] Create note with auto-generated UUID v4
- [x] Edit note title, content, and tags with timestamp update
- [x] Delete note with interactive confirmation prompt
- [x] Filter notes by tag (exact match)
- [x] Search notes by keyword across title and content fields
- [x] Render note list with ID, title, tags, and last updated time
- [x] Persist all data to JSON file on disk
- [x] Auto-initialize storage directory on first use
- [x] Atomic write operation prevents data corruption on interrupted I/O
- [x] Graceful handling of malformed JSON with backup recovery

## 7. Technology Stack

| Layer | Technology | Rationale |
|-------|------------|-----------|
| **Language** | Python 3.12+ | Type hint support, modern stdlib features |
| **CLI Framework** | [Click](https://palletsprojects.com/p/click/) | Declarative command routing, built-in help generation, parameter validation |
| **Identifier Generation** | `uuid.uuid4()` | RFC 4122 compliant random UUIDs |
| **Serialization** | `json` (stdlib) | Human-readable, portable, no external dependency |
| **Path Handling** | `pathlib.Path` | Cross-platform path abstraction |
| **Database** | None (file-based) | Zero-config deployment, single-user workload |

## 8. Error Handling & Edge Cases

| Scenario | Behavior |
|----------|----------|
| Storage file corrupted on load | Backup to `.corrupted`, initialize empty database |
| Invalid UUID prefix (ambiguous or nonexistent) | Exit with error code and descriptive message |
| Empty title on `new` | Rejected by Click parameter validation (`required=True`) |
| Interrupt during file write | Atomic rename guarantees file consistency |
| Missing `~/.notes/` directory | Transparently created on first mutating operation |

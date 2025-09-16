# PyPI Scout Feature Roadmap

## Current Status: v0.1.0 ✅
- [x] Basic PyPI package information lookup
- [x] Package version history 
- [x] Basic package search (name suggestions)
- [x] Clean error handling and input validation
- [x] MCP server integration with auto-approval

## Upcoming: Function Signatures & API Documentation

### Phase 1: Foundation & Modularization 🏗️
**Goal**: Prepare architecture for complex features while staying under 500-line limits

- [x] **1.1**: Create `FEATURES.md` roadmap document ✅
- [x] **1.2**: Refactor current code into modules: ✅
  - [x] `pypi_api.py` - PyPI API calls and data fetching (221 lines)
  - [x] `formatters.py` - Output formatting functions (252 lines)
  - [x] `server.py` - Main MCP server (tools only, 175 lines)
- [x] **1.3**: Add repository URL extraction from PyPI metadata ✅
- [x] **1.4**: Test that existing functionality still works after refactoring ✅

### Phase 2: Basic Source Code Access 🔍
**Goal**: Get access to package source code for analysis

- [x] **2.1**: Add GitHub API integration for source code fetching ✅
- [x] **2.2**: Create `source_fetcher.py` module for repository operations (320 lines) ✅
- [x] **2.3**: Implement `get_repo_info()` - extract repo URLs from PyPI ✅
- [x] **2.4**: Implement basic file listing for packages ✅
- [x] **2.5**: New MCP tool: `analyze_package_source()` - comprehensive source analysis ✅

### Phase 3: AST Parsing Foundation 🔬
**Goal**: Parse Python source code to extract basic information

- [x] **3.1**: Create `source_analyzer.py` module with AST parsing (370 lines) ✅
- [x] **3.2**: Parse a single Python file and extract function names ✅
- [x] **3.3**: Extract basic function signatures (name + parameters) ✅
- [x] **3.4**: Handle simple type hints and default values ✅
- [x] **3.5**: Test AST parsing with real package files (requests package) ✅

### Phase 4: Function Signature Tool 🛠️
**Goal**: Add new MCP tool for function signature lookup

- [x] **4.1**: New MCP tool: `get_function_signatures(package_name, module=None)` ✅
- [x] **4.2**: Format function signatures for human readability ✅
- [x] **4.3**: Handle edge cases (parsing errors, missing files) ✅
- [x] **4.4**: Add proper docstring extraction ✅  
- [x] **4.5**: Test with multiple real packages (requests: 12 functions found!) ✅

### Phase 5: Class & Method Analysis 🏛️
**Goal**: Extend to classes, methods, and object-oriented APIs

- [x] **5.1**: Extract class definitions and inheritance ✅
- [x] **5.2**: Parse class methods and properties ✅
- [x] **5.3**: New MCP tool: `get_class_info(package_name, class_name)` ✅
- [x] **5.4**: Handle static methods, class methods, properties ✅
- [x] **5.5**: Format class hierarchies nicely ✅

**⚠️ REFACTORING NEEDED**: `source_analyzer.py` reached 674 lines - exceeds 500-line limit!

### Phase 6: Module Structure Overview 📋
**Goal**: Provide high-level package API overview

- [x] **6.1**: New MCP tool: `get_module_structure(package_name)` ✅
- [x] **6.2**: Show available modules, classes, and main functions ✅
- [x] **6.3**: Create package API "table of contents" ✅
- [x] **6.4**: Handle `__init__.py` imports and public API detection ✅
- [x] **6.5**: Show package architecture overview ✅

### Phase 7: Enhanced Features 🚀
**Goal**: Polish and advanced capabilities

- [ ] **7.1**: Support for popular package hosting (not just GitHub)
- [ ] **7.2**: Caching strategy for source code (avoid repeated downloads)
- [ ] **7.3**: Support for compiled extensions (show what's possible)
- [ ] **7.4**: Integration with docstring formatting (Sphinx, Google style)
- [ ] **7.5**: Handle versioned API differences

## Technical Architecture

### Module Responsibilities
- **`server.py`** (~150 lines): MCP tool definitions only
- **`pypi_api.py`** (~250 lines): PyPI JSON API interactions
- **`source_fetcher.py`** (~200 lines): Repository and source code access  
- **`source_analyzer.py`** (~400 lines): AST parsing and signature extraction
- **`formatters.py`** (~250 lines): Human-readable output formatting
- **`utils.py`** (~100 lines): Shared helper functions

### Design Principles
1. **One feature at a time**: Implement, test, commit, repeat
2. **Modular architecture**: Each file has clear responsibility under 500 lines
3. **Graceful degradation**: Features work even when source code unavailable
4. **No caching initially**: Keep it simple, optimize later
5. **Human-readable output**: Always format nicely for AI consumption

### Testing Strategy
- Test each feature individually before moving on
- Use well-known packages for testing (requests, django, flask)
- Manually refresh MCP server between changes
- Verify existing functionality remains intact

## Success Criteria
- [ ] Get function signature for `requests.get()`
- [ ] Show methods available on `requests.Session` class  
- [ ] Display module structure of a complex package like `django`
- [ ] Handle edge cases gracefully (private repos, parsing errors)
- [ ] Maintain clean, readable output format

---

*This roadmap will evolve as we implement features and discover new requirements.*

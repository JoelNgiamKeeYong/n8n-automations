# Requirements: n8n Automations Cleanup

**Defined:** 2026-02-04
**Core Value:** Cleaner, more maintainable code without breaking existing behavior

## v1 Requirements

Requirements for this refactoring pass. Each maps to roadmap phases.

### Exception Handling

- [ ] **EXCP-01**: Replace bare `except:` clauses with `except Exception:`
- [ ] **EXCP-02**: Add KeyboardInterrupt handler in main() for graceful Ctrl+C
- [ ] **EXCP-03**: Fix urllib exception order (HTTPError before URLError)

### Type Hints

- [ ] **TYPE-01**: Add return type hints to all functions (`-> bool`, `-> None`)
- [ ] **TYPE-02**: Type module constants with `Final[str]`
- [ ] **TYPE-03**: Use Python 3.10+ union syntax (`X | None`)

### Code Organization

- [ ] **ORG-01**: Enhance module docstring with usage message
- [ ] **ORG-02**: Add one-line docstrings to all functions
- [ ] **ORG-03**: Add section comments (# Helper functions, # Command functions)
- [ ] **ORG-04**: Reorganize imports per PEP 8 (grouped, alphabetized)

### Cleanup

- [ ] **CLN-01**: Remove `scripts/notify.py` redundant wrapper
- [ ] **CLN-02**: Extract magic numbers to named constants (DOCKER_TIMEOUT, BOOT_TIMEOUT)

## v2 Requirements

Deferred to future. Not in current scope.

- **MOD-01**: Convert if/elif dispatch to match-case (Python 3.10+)
- **MOD-02**: Add explicit encoding to subprocess calls for Windows compatibility
- **TEST-01**: Add basic tests for refactored code

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| New CLI features | This is cleanup only, no functionality changes |
| argparse/click migration | Over-engineering for 6 simple commands |
| Splitting into multiple files | Script is ~140 lines, single file is appropriate |
| Adding external dependencies | Stdlib is sufficient |
| Modifying n8n workflow JSON | Not part of Python cleanup |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| EXCP-01 | Phase 1 | Complete |
| EXCP-02 | Phase 1 | Complete |
| EXCP-03 | Phase 1 | Complete |
| TYPE-01 | Phase 1 | Complete |
| TYPE-02 | Phase 1 | Complete |
| TYPE-03 | Phase 1 | N/A (no unions needed) |
| ORG-01 | Phase 2 | Complete |
| ORG-02 | Phase 2 | Complete |
| ORG-03 | Phase 2 | Complete |
| ORG-04 | Phase 2 | Complete |
| CLN-01 | Phase 3 | Complete |
| CLN-02 | Phase 3 | Complete |

**Coverage:**
- v1 requirements: 12 total
- Mapped to phases: 12
- Unmapped: 0

---
*Requirements defined: 2026-02-04*
*Last updated: 2026-02-04 after roadmap creation*

# Roadmap: n8n Automations Cleanup

## Overview

This refactoring journey transforms the n8n automation control scripts from working-but-rough to polished and maintainable, without changing any external behavior. The path moves through three phases: first fixing critical exception handling and adding type safety (zero behavior change, high safety), then improving code organization with docstrings and structure (readability), and finally cleaning up redundancies and extracting magic numbers (consistency). All existing CLI commands work identically throughout.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Exception Handling and Type Safety** - Fix bare except clauses and add type hints throughout
- [x] **Phase 2: Code Organization** - Add docstrings, section comments, and reorganize structure
- [x] **Phase 3: Cleanup and Consistency** - Remove redundant wrapper and extract magic numbers

## Phase Details

### Phase 1: Exception Handling and Type Safety
**Goal**: Critical exception handling is fixed and all code has type hints
**Depends on**: Nothing (first phase)
**Requirements**: EXCP-01, EXCP-02, EXCP-03, TYPE-01, TYPE-02, TYPE-03
**Success Criteria** (what must be TRUE):
  1. No bare `except:` clauses remain in codebase (all use specific exceptions or BaseException)
  2. Ctrl+C interrupts the script gracefully without being caught by exception handlers
  3. All functions have return type hints (-> bool, -> None, -> int)
  4. All module constants have Final type annotations
  5. urllib exception handling respects hierarchy (HTTPError caught before URLError)
**Plans**: 1 plan

Plans:
- [x] 01-01-PLAN.md - Exception handling and type safety improvements

### Phase 2: Code Organization
**Goal**: Code structure is clear and consistently documented
**Depends on**: Phase 1
**Requirements**: ORG-01, ORG-02, ORG-03, ORG-04
**Success Criteria** (what must be TRUE):
  1. Module docstring includes usage message showing all available commands
  2. Every function has a one-line docstring explaining its purpose
  3. Code sections are clearly separated with section comments (imports, constants, helpers, commands, main)
  4. Imports follow PEP 8 organization (stdlib grouped and alphabetized)
**Plans**: 1 plan

Plans:
- [x] 02-01-PLAN.md - Code organization: docstrings, section comments, PEP 8 imports

### Phase 3: Cleanup and Consistency
**Goal**: Redundancies removed and magic numbers replaced with named constants
**Depends on**: Phase 2
**Requirements**: CLN-01, CLN-02
**Success Criteria** (what must be TRUE):
  1. The redundant `scripts/notify.py` wrapper no longer exists
  2. All timeout values use named constants (DOCKER_TIMEOUT, BOOT_TIMEOUT) instead of hardcoded numbers
  3. All existing CLI commands (start, stop, status, notify, boot, test) work identically to original
**Plans**: 1 plan

Plans:
- [x] 03-01-PLAN.md - Remove redundant wrapper and extract magic numbers to constants

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Exception Handling and Type Safety | 1/1 | Complete | 2026-02-04 |
| 2. Code Organization | 1/1 | Complete | 2026-02-04 |
| 3. Cleanup and Consistency | 1/1 | Complete | 2026-02-04 |

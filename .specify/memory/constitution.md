<!--
Sync Impact Report
- Version change: unversioned scaffold → 1.0.0
- Modified principles: none; this is the initial ratification
- Added sections: Core Principles; Supported Platform and Safety Constraints; Development Workflow and Quality Gates; Governance
- Removed sections: none
- Follow-up TODOs: none
-->

# Monoleaf Constitution

## Core Principles

### I. Reading First and Stability

Clear text, responsive page turns, predictable battery life, and preservation of reading progress
MUST take priority over new features. Every change MUST protect the core reading path: opening a
book, turning pages, changing typography, resuming progress, sleeping, and waking. A feature that
causes an unresolved regression in these paths MUST NOT be promoted as stable. Visual changes MUST
remain legible on the supported E-Ink display and MUST NOT sacrifice readability for decoration or
benchmark results.

### II. Supported Hardware and Safe Updates

Firmware images MUST target only the Metalio E-Ink 4 Plus international `470-global` profile unless
another device has an explicit, tested support contract. Installers and update code MUST distinguish
full images from OTA images and MUST validate chip, project, version, partition, and resource
compatibility before writing. Destructive installation and restore flows MUST clearly disclose data
loss, require deliberate confirmation, and preserve a documented USB recovery path. Rollback,
settings retention, and recovery capabilities MUST be described only to the extent verified on real
hardware.

### III. Evidence Before Release

Every change MUST pass the relevant automated build, host-test, and artifact-validation checks.
Release candidates MUST additionally satisfy the applicable hardware qualification in
`docs/STABILITY.md`, with the firmware revision, test conditions, and results recorded. Performance
or reliability claims MUST come from reproducible measurements rather than anecdote. A successful
build alone MUST NOT trigger stable promotion; release approval MUST follow review of required
evidence, checksums, installer discovery, and OTA behavior.

### IV. User Control and Data Minimization

Books, credentials, settings, reading activity, and device identifiers MUST NOT be collected or
exposed without a documented user-facing purpose. Network features MUST transmit only the data
required for their stated function, and analytics MUST remain anonymous, bounded, and incapable of
blocking installation. Secrets and administrative tokens MUST stay outside source control, URLs,
and public logs. Backup and restore interfaces MUST warn that full-flash backups can contain private
credentials and MUST NOT encourage sharing them.

### V. Simple, Traceable, and Open Maintenance

Changes MUST use the smallest maintainable design that satisfies the requirement and MUST preserve
the overlay's clear boundary with its pinned upstream firmware. Generated assets and release outputs
MUST be reproducible through repository tooling rather than undocumented manual edits. New
dependencies MUST have a concrete need and a compatible license. Upstream notices, font and content
licenses, attribution, and share-alike obligations MUST remain intact whenever code or assets change.

## Supported Platform and Safety Constraints

The firmware build remains an overlay on the pinned Cloud Zao upstream revision and uses the ESP-IDF
version and `470-global` build profile declared by the repository workflows. Changes to flash
partitions, bootloaders, rollback configuration, waveforms, or font/resource formats require focused
review and explicit compatibility validation. Full and OTA artifacts MUST have unambiguous names,
matching release notes, and published SHA-256 checksums. The last known-good full image and a working
USB recovery procedure MUST remain available during release qualification.

Network and storage features MUST fail recoverably without corrupting books, settings, or reading
progress. Interruptible operations such as downloads, transfers, and updates MUST leave the device in
a usable state. Documentation MUST identify unsupported hardware, destructive operations, and any
safety-critical behavior that has not completed real-device verification.

## Development Workflow and Quality Gates

Before implementation, contributors MUST identify the affected reading, installation, update, or data
safety paths and define observable acceptance criteria. During review, contributors MUST run the
relevant repository checks and exercise the changed behavior end to end; code compilation alone is
insufficient for user-facing or device-facing changes. Tests MUST include failure cases for trust
boundaries such as malformed images, interrupted transfers, incompatible assets, and invalid network
responses when those paths are affected.

A release candidate MUST freeze unrelated feature work while qualification is underway. Regressions
and critical fixes MUST be measured or reproduced against a known baseline where practical.
User-visible changes MUST update the corresponding documentation and release notes. Unverified
hardware behavior MUST remain explicitly marked as unverified until evidence is recorded.

## Governance

This constitution governs design, implementation, review, and release decisions. Amendments require
a documented rationale, a semantic version change, and a Sync Impact Report identifying affected
principles and sections. MAJOR versions denote backward-incompatible governance changes or principle
removals; MINOR versions add or materially expand principles or sections; PATCH versions clarify
wording without changing obligations. Amendments that invalidate existing plans or releases MUST
include a migration or requalification expectation.

Every proposal and review MUST check compliance with these principles, and any exception MUST be
documented with its scope, rationale, and remediation before approval. Complexity beyond the smallest
maintainable solution MUST be justified. `docs/STABILITY.md` provides the detailed release-validation
guidance used to apply this constitution; conflicts MUST be resolved in favor of user safety and
recorded through an amendment when the governance rule itself changes.

**Version**: 1.0.0 | **Ratified**: 2026-12-30 | **Last Amended**: 2026-12-30

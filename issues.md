# Issues

- [ ] Only the MAJOR.MINOR.PATCH numbers are compared for order, so 1.2.0-rc.1 and 1.2.0 are treated as the same version for ordering and would be reported as a duplicate.
- [ ] Link definitions are matched by the version text only; a definition with a different case, such as `[Unreleased]` written `[unreleased]`, is not found.
- [ ] `unknown-change-type` only checks `###` headings under a version. A type heading placed directly under `## [Unreleased]` is not checked.
- [ ] `tag-mismatch` compares the highest version to the tag list, not to the latest tag in time order, so a maintenance release on an older line is not detected.
- [ ] The `packaging` library named in the plan is not used; the regex parser accepts the common SemVer forms but not every valid SemVer string.

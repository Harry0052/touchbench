# Security policy

TouchBench is an offline benchmark and a static page. It does not take accounts, store personal data, or call a paid API. The robot recordings are public UCI files covered by CC BY 4.0.

## Reporting

If you find a vulnerability in the loader, the static page, or the workflows, use a [private GitHub security advisory](https://github.com/Harry0052/touchbench/security/advisories/new) on this repository.

Use a public issue only for low-sensitivity hardening notes (for example a missing header on the static page). Do not include an exploit, a credential, or an unpublished recording in a public issue.

## Scope

In scope: untrusted-file handling in `src/dataio.py`, the static page's content security policy and anything that would execute remote content, and GitHub Actions workflow permissions.

Out of scope: the accuracy of the classifier, the scientific limits recorded in `docs/validation.md`, and availability of the UCI download host. A wrong abstention decision is a benchmark result, not a vulnerability.

## Secrets

Do not open a pull request that adds an API token, a private dataset, or a credential file. None of the supported commands need one. The data fetch uses anonymous HTTP to the UCI archive.

## Supported state

The maintained line is the default branch. Older commits are not patched in place.

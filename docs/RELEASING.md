# Release procedure

GitHub Releases are published by the existing gateway verification workflow only after a push to main passes the unit/browser, real local integration, Compose, and distribution jobs. Fork and pull-request workflows remain read-only.

1. Choose the next stable X.Y.Z version based on the changes actually merged.
2. Set the version in `pyproject.toml`, add a matching changelog entry, and update `RELEASE_NOTES.md` starting with `## vX.Y.Z`. Describe limitations and credit accepted contributors.
3. Make a release preparation pull request and wait for all verification jobs to pass. The package job checks exactly one wheel and one source distribution, compares embedded metadata with the declared version, confirms the wheel contains the demo, and installs the wheel in an isolated environment.
4. Merge after verification. The main-branch CI run creates the versioned GitHub release with the verified artifacts, browser recording and benchmark evidence. Existing release assets are not overwritten. Review the release job and published assets before announcing the release.

For local preflight with Python 3.12, run `python -m build`, `python -m twine check dist/*`, and `python scripts/verify_distribution.py` in a clean checkout with build and twine installed. Remove old build artifacts before making a new distribution set.

PyPI publication is not enabled. It requires package-name ownership and a separately configured trusted publishing workflow; do not upload credentials or claim the package is on PyPI before a verified publication.

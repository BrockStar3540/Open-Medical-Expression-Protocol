# Rebuilding the reference edition

Run [the local checks](testing.md). The downloadable library contains the publisher ID and preferred name for each entry. Run python3 library.py --check to validate the bundled files before use. Keep the publisher notices and [licenses](../LICENSING.md) with every distribution.



Build SDK packages only from the isolated staging list with `python3 scripts/package_sdks.py`. Install build, setuptools 77 or newer and wheel in the builder environment first. npm is also required. Inspect the archives in `dist/sdk`. Use `python3 -m pip install --no-index --no-deps path/to/wheel.whl` with the actual filename. Installing the source tarball offline also requires the build dependencies and `--no-build-isolation`. Use `npm install --ignore-scripts --offline ./path/to/package.tgz` for Node. Both SDKs are 0.1.0. Import the npm package as `@brockstar3540/omep-dictionary`.

The SDKs include MIT code and teaching packs. Use the source archive for the lookup tool, publisher edition and Rdactor. Extract each portable contributor ZIP in its own folder. Check its README. Full SDK and pair-specific pack fingerprints differ.

After editing scripts/demo.template.html run python3 scripts/build_demo.py --write. Run it again without --write to confirm the offline copy matches. Distribute the complete source tree with notices and tools. The dist directory alone is a local preview.

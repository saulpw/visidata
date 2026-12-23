# Release process for the next `stable` version

1. Merge `stable` to `develop` (if necessary)

2. Verify that documentation/docstrings are up-to-date on features and functionality

    a. CHANGELOG;

     git log --pretty=format:"%s :%ae" $(git tag | tail -1)..HEAD

    b. manpage;

    c. visidata.org; (formats?)
        - remember to check the tables with prettier: https://github.com/saulpw/visidata/pull/2056

3. Ensure `develop` automated tests run correctly with dev/test.sh

4. Go through the manual tests checklist

5. Verify that setup.py is up-to-date with requirements.

    a. Review current dependency versions and if a new version of Python has been released.

    b. Update any new plugins or extras in setup.py

5. Set version number to next most reasonable number (v#.#.#)

   a. add to front of CHANGELOG, along with the release date and bullet points of major changes;

   b. update the date in the manpage;

   c. update version number on README

   d. bump version in `__version__` in source code (visidata/main.py, visidata/__init__.py) and setup.py;

6. Run `make man` to build the man pages and docs/man.md
    - the sdist build also generates man pages automatically, and fails if it can't
    - keep docs/man.md for the GitHub release (step 15)

7. Merge `develop` to stable

14. motd
    a. Add `motd/motd-<version>` for the new version and the next dev version (usually a copy of the previous one); update the message in older versions' files.
    b. First time only: install awscli, and add a `motd-visidata-org` profile to `~/.aws/credentials`, with an access key that can write to the `motd.visidata.org` S3 bucket (never commit the keys):

        [motd-visidata-org]
        aws_access_key_id = <access key id>
        aws_secret_access_key = <secret access key>

    c. Upload with `dev/upload-motd.sh` (`-n` for a dry run; name files to upload only those).  `vd` fetches `visidata.org/motd-<version>`, which redirects to the `motd.visidata.org` S3 bucket (CloudFront in front).  Each object needs a public-read ACL (the bucket has no policy); the script sets it.
    d. Test that VisiData downloads motd: `curl -L https://visidata.org/motd-<version>` returns the motd, not 403.  Overwriting a motd that has already been served also needs a CloudFront invalidation.


8. Merge `stable` back into other branches

    a. if the branch works with minimal conflicts, keep the branch

    b. otherwise, clean out the branch


9. Push code to stable

10. Push `stable` to pypi

    Pushing the `v#.#.#` tag (step 12) runs `.github/workflows/publish.yml`, which builds with `make dist` and publishes via PyPI trusted publishing.  The job waits on the `pypi` environment: a required reviewer approves it in the run's "Review deployments".

    Local fallback (needs `build`, `twine`, groff, man-db, and a `~/.pypirc`): `make upload`.  `make dist` alone builds and checks without uploading; it fails if the wheel or sdist lacks `visidata/man/vd.1` or `vd.txt` (#3189).

11. Test install/upgrade from pypi

  a. Build and deploy the website

   b. Ask someone else to test install

12. Create a tag `v#.#.#` for that commit

```
git tag v#.#.#
git push --tags
```

13. Write the release notes as the GitHub release body (draft in `.meta/promo/v#.#-github-release.md`).  In `~/git/visidata.org`, `make release VER=#.#` creates `site/blog/<year>/v#.#.md` from `blog-release-tmpl.md`; fill it from the release body and commit.  The `releases` tag lists it on the home and releases pages.


15. Upload docs/man.md to the GitHub release (`gh release upload v#.#.# docs/man.md`); the website build fetches /man from the latest release.  Then update the website by pushing to master.
    - release notes

16. Comb through issues and close the ones that have been solved, referencing the version number

17. Post github release notes on patreon.

18. Update the other distributions.

# conda

Registry: https://github.com/conda-forge/visidata-feedstock/

1. Fork https://github.com/conda-forge/visidata-feedstock. Open the recipe/meta.yaml.

2. Update the VisiData version and sha256.

3. Make any necessary removals, additions or modifications to the dependencies -> note that a dependency must be part of conda.

4. Make a PR.

5. Comment `@conda-forge-admin, please rerender` in the PR.

6. Merge the PR, when everything is green.


# Homebrew

Registry: https://github.com/saulpw/homebrew-vd

1. Open the Formula/visidata.rb file. Update the link in url to the new visidata tar.gz file.
2. Update the sha256 and version in visidata.rb. Update the version in README.md.
3. For major version ships, check each dependency and see if it has been updated. If so, update the url and sha256 for the newest version.
4. On a mac, test the formula with `brew install --build-from-source visidata`. Fix as needed.
5. Audit the formula with `brew audit --new-formula visidata`
6. Add and commit the formula.

## Debian
1. Download the visidata tar.gz file from pypi
2. tar -xzmf visidata.tar.gz
3. cp visidata.ver.tar.gz visidata_ver.orig.tar.gz
4. cd visidata-ver/
5. Place there the contents of the debian directory from git@salsa.debian.org:anjakefala/visidata.git
6. Update changelog
```
dch -v new_version
```

where new_version = "$version"-1

Edit as necessary. I usually set stability to unstable, and urgency to low, and add a small changelog.
7. Run debuild. Fix errors as they come up.
8. If a package fails to import a module, it must be added to the build dependencies as python3-modules
9. cd ..
10. If unsigned by debuild, sign the changes files
```
debsign -k keycode visidata_ver.changes
```

anjakefala has the key and password.
11. Upload to debian mentors and contact the mentor, [Martin](https://qa.debian.org/developer.php?email=debacle%40debian.org).
```
dput mentors visidata_ver.changes
```

12. Copy the fresh contents of the debian folder back into visidata/dev/debian and in debian-visidata (https://salsa.debian.org/anjakefala/visidata).

## deb-vd
Private registry: https://github.com/saulpw/deb-vd
1. Enter saulpw/deb-vd.
2. Run the command reprepro includedeb sid new-vd.deb
3. Update the README.md with the new version, commit *all* the changes and push to master.

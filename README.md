# starlinghq/.github

Organization profile and shared community files for [StarlingHq](https://github.com/starlinghq).

- `profile/README.md` is the landing page shown at https://github.com/starlinghq.
- `profile/banner-{light,dark}.svg` are the animated header banners. GitHub picks one based on the viewer's theme.

## Release profile review

From the root, use Python 3.10+ with the standard library. The first two steps
are offline. Include the last step before shipping and again after merge.

```sh
python3 tools/test_profile.py -v
python3 tools/check_profile.py
python3 tools/check_profile.py --live
```

Pull requests run the offline steps. Check live AUTH lines even on success. The inventory covers
inline Markdown, URL reference definitions, bare HTTP(S) URLs and HTML href,
src and srcset as used here in both READMEs and the conduct guide. Local file
checks resolve from the referring document. Review fragments and new Markdown
syntax in the rendered page. Both SVGs must parse and match the expected theme
and view box. The profile digest flags **any** copy change for human review.
It records the reviewed baseline and cannot judge prose.

Live mode makes anonymous HTTPS GETs to reviewed hosts (five workers, 12 second
socket timeout, up to three attempts for transient failures). It checks public
headings, release markers, the demo page, exact versions in NuGet indexes,
the tagged catalog and selected generated capability records. For issue creation
expect GitHub login and check the separate public form sources. Verify the
signed-in chooser manually without submitting. Direct Shields 403s require
the corresponding badge on the live GitHub profile to match. New badges may
need post-merge verification. Report transport failures separately from 404s.

### Updating tools/profile.json

1. Compare the public release tag and package assets with NuGet for each ID.
   Update packages, badge titles, tag, source URLs and exact markers together.
   Confirm the versioned quickstart package, browser demo and linked docs.
   An index entry alone does not establish installation or runtime behavior.
2. Read Starling's tagged docs/releases record and docs/support-policy.md,
   including exceptions. Copy the exact ID and maturity for each profile from
   docs/catalog/README.md. Check the corresponding registry manifest and
   ai-dotnet/src package ProfileCapabilities.g.cs for each advertised feature,
   including provider, OS and precision. Extend capabilities for new claims.
   Keep package availability separate from profile maturity. For Tokenizers,
   review the tagged README and docs/benchmarks run for input set, machine,
   runtime, reference version and timing method.
3. Reconcile LINK output with links, checking public visibility, request forms,
   contributor guides, the good-first-issue label, security reporting and
   .github/CODEOWNERS. Limit llms.txt claims to repositories with verified files.
   After reviewing prose and evidence, set review_sha256 to the UTF-8 LF digest
   from `sha256sum profile/README.md` on an LF checkout. Rerun the checks.
4. Inspect the signed-out organization page at phone and desktop widths in both
   themes. Check banner selection, badges, table scrolling and each next action.
   Record the commit, versions, results and outstanding exceptions.
